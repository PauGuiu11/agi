"""Ejecuta UN experimento descrito en JSON y escribe su resultado.

  python lab/experimento.py spec.json --salida resultado.json [--n 4]

spec = {"modelo": "Qwen/Qwen3-0.6B", "dispositivo": "cpu"|"gpu",
        "tecnicas": {"poda_capas": {"quitar": 2}, "auto_consistencia": {"k": 5, "temperatura": 0.7}, ...},
        "record_dev": 0.42}   # si dev supera el récord, se evalúa también el holdout
Las técnicas se aplican en el orden de espacio.yaml. Solo se ejecuta código de este repo.
"""
import argparse, collections, json, math, os, re, resource, sys, time
from pathlib import Path

import torch
import yaml
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer

AQUI = Path(__file__).parent
ESPACIO = yaml.safe_load((AQUI / "espacio.yaml").read_text())
GPU = torch.cuda.is_available()
DEV = "cuda" if GPU else "cpu"

# ---------------------------------------------------------------- datos
def datos(tarea, particion, n):
    ev = ESPACIO["evaluacion"]
    if tarea == "gsm8k":
        ds = load_dataset("openai/gsm8k", "main", split="test")
        filas = [{"pregunta": r["question"], "oro": r["answer"].split("####")[-1].strip().replace(",", "")} for r in ds]
    else:
        ds = load_dataset("allenai/ai2_arc", "ARC-Challenge", split="test")
        filas = []
        for r in ds:
            ops = "\n".join(f"{l}. {t}" for l, t in zip(r["choices"]["label"], r["choices"]["text"]))
            filas.append({"pregunta": f"{r['question']}\n{ops}", "oro": r["answerKey"], "etiquetas": r["choices"]["label"]})
    # dev = primeros n_dev; holdout = últimos n_test (sin solapamiento)
    sel = filas[: ev["n_dev"]] if particion == "dev" else filas[-ev["n_test"]:]
    return sel[:n] if n else sel


def datos_entrenamiento(n=2000):
    g = load_dataset("openai/gsm8k", "main", split="train")
    a = load_dataset("allenai/ai2_arc", "ARC-Challenge", split="train")
    out = []
    for r in list(g)[: n // 2]:
        razon, sol = r["answer"].split("####")
        razon = re.sub(r"<<.*?>>", "", razon).strip()
        out.append((prompt("gsm8k", r["question"], "paso_a_paso"), f"{razon}\nAnswer: {sol.strip()}"))
    for r in list(a)[: n // 2]:
        ops = "\n".join(f"{l}. {t}" for l, t in zip(r["choices"]["label"], r["choices"]["text"]))
        out.append((prompt("arc", f"{r['question']}\n{ops}", "paso_a_paso"), f"Answer: {r['answerKey']}"))
    return out

# ---------------------------------------------------------------- prompts y respuestas
ESTILOS = {
    "directo": "Give only the final answer on one line as 'Answer: <answer>'.",
    "paso_a_paso": "Think step by step, briefly. End with a line 'Answer: <answer>'.",
    "plan_y_resuelve": "First write a short plan, then carry it out step by step, then check the result. End with a line 'Answer: <answer>'.",
}

def prompt(tarea, pregunta, estilo):
    extra = " The answer is a number." if tarea == "gsm8k" else " The answer is the letter of the correct option."
    return f"{pregunta}\n\n{ESTILOS[estilo]}{extra}"


def extraer(tarea, texto, etiquetas=None):
    m = re.findall(r"answer\s*(?:is)?\s*[:：]?\s*\**\(?([^\n*)]+)", texto, re.I)
    cand = m[-1] if m else texto
    if tarea == "gsm8k":
        nums = re.findall(r"-?\d[\d,]*\.?\d*", cand) or re.findall(r"-?\d[\d,]*\.?\d*", texto)
        if not nums:
            return None
        try:
            return float(nums[-1].replace(",", "").rstrip("."))
        except ValueError:
            return None
    etq = etiquetas or list("ABCDE")
    for ch in re.findall(r"\b([A-E1-5])\b", cand):
        if ch in etq:
            return ch
    return None


def acierto(tarea, pred, oro):
    if pred is None:
        return False
    if tarea == "gsm8k":
        try:
            return math.isclose(pred, float(oro), abs_tol=1e-4)
        except ValueError:
            return False
    return pred == oro

# ---------------------------------------------------------------- modelo
def cargar(nombre, cuant_gpu=None):
    tok = AutoTokenizer.from_pretrained(nombre)
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    kw = {}
    if GPU:
        kw["torch_dtype"] = torch.float16
        kw["device_map"] = "cuda"
        if cuant_gpu:
            from transformers import BitsAndBytesConfig
            kw["quantization_config"] = (BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
                                         if cuant_gpu == 4 else BitsAndBytesConfig(load_in_8bit=True))
    else:
        kw["torch_dtype"] = torch.float32
    m = AutoModelForCausalLM.from_pretrained(nombre, **kw)
    m.eval()
    return m, tok


def capas(model):
    return model.model.layers


def lora_sft(model, tok, pasos, rango, lr, registro):
    from peft import LoraConfig, get_peft_model
    cfg = LoraConfig(r=rango, lora_alpha=2 * rango, lora_dropout=0.05, task_type="CAUSAL_LM",
                     target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
    pm = get_peft_model(model, cfg)
    for p in pm.parameters():
        if p.requires_grad:
            p.data = p.data.float()
    pm.train()
    ejemplos = datos_entrenamiento()
    opt = torch.optim.AdamW([p for p in pm.parameters() if p.requires_grad], lr=lr)
    escala = torch.amp.GradScaler("cuda", enabled=GPU)
    g = torch.Generator().manual_seed(0)
    perdidas = []
    for paso in range(pasos):
        lote = [ejemplos[i] for i in torch.randint(len(ejemplos), (4,), generator=g).tolist()]
        ids, etiquetas = [], []
        for p, r in lote:
            pi = tok.apply_chat_template([{"role": "user", "content": p}], add_generation_prompt=True, tokenize=True, **plantilla_kw(tok))
            ri = tok(r + (tok.eos_token or ""), add_special_tokens=False)["input_ids"]
            x = (pi + ri)[:512]
            ids.append(x); etiquetas.append(([-100] * len(pi) + ri)[:512])
        L = max(map(len, ids))
        X = torch.tensor([x + [tok.pad_token_id] * (L - len(x)) for x in ids], device=DEV)
        Y = torch.tensor([y + [-100] * (L - len(y)) for y in etiquetas], device=DEV)
        A = (torch.arange(L)[None, :] < torch.tensor([len(x) for x in ids])[:, None]).to(DEV)
        with torch.autocast(DEV, dtype=torch.float16, enabled=GPU):
            perdida = pm(input_ids=X, attention_mask=A, labels=Y).loss
        escala.scale(perdida).backward()
        escala.step(opt); escala.update(); opt.zero_grad()
        perdidas.append(perdida.item())
        if paso % 25 == 0:
            print(f"  lora paso {paso} pérdida {sum(perdidas[-25:]) / len(perdidas[-25:]):.3f}", flush=True)
    registro["lora_perdida_final"] = round(sum(perdidas[-20:]) / len(perdidas[-20:]), 4)
    model = pm.merge_and_unload()
    model.eval()
    return model


def poda_capas(model, tok, quitar, registro):
    """ShortGPT: influencia de bloque = 1 - cos(h_entrada, h_salida); se quitan las menos influyentes."""
    textos = [r[0] + "\n" + r[1] for r in datos_entrenamiento(64)][::2][:24]
    n = len(capas(model))
    infl = torch.zeros(n)
    with torch.no_grad():
        for t in textos:
            x = tok(t, return_tensors="pt", truncation=True, max_length=256).to(DEV)
            hs = model(**x, output_hidden_states=True).hidden_states
            for i in range(n):
                infl[i] += 1 - torch.nn.functional.cosine_similarity(hs[i].float(), hs[i + 1].float(), dim=-1).mean().cpu()
    candidatas = [i for i in range(1, n - 1)]          # nunca la primera ni la última
    fuera = sorted(sorted(candidatas, key=lambda i: infl[i])[:quitar])
    quedan = [i for i in range(n) if i not in fuera]
    model.model.layers = torch.nn.ModuleList([capas(model)[i] for i in quedan])
    for j, capa in enumerate(capas(model)):
        if hasattr(capa, "self_attn") and hasattr(capa.self_attn, "layer_idx"):
            capa.self_attn.layer_idx = j
    model.config.num_hidden_layers = len(quedan)
    if getattr(model.config, "layer_types", None):
        model.config.layer_types = [model.config.layer_types[i] for i in quedan]
    registro["capas_quitadas"] = fuera
    registro["capas"] = f"{len(quedan)}/{n}"
    return model


def plantilla_kw(tok):
    return {"enable_thinking": False} if "enable_thinking" in (tok.chat_template or "") else {}

# ---------------------------------------------------------------- generación y evaluación
def generar(model, tok, prompts, max_new, temperatura=None, lote=None):
    lote = lote or (16 if GPU else 8)
    salidas, ntok = [None] * len(prompts), 0
    textos = [tok.apply_chat_template([{"role": "user", "content": p}], add_generation_prompt=True, tokenize=False, **plantilla_kw(tok)) for p in prompts]
    orden = sorted(range(len(textos)), key=lambda i: len(textos[i]))
    for s in range(0, len(orden), lote):
        idx = orden[s:s + lote]
        x = tok([textos[i] for i in idx], return_tensors="pt", padding=True).to(DEV)
        kw = dict(max_new_tokens=max_new, pad_token_id=tok.pad_token_id)
        kw.update(dict(do_sample=True, temperature=temperatura, top_p=0.95) if temperatura else dict(do_sample=False, temperature=None, top_p=None, top_k=None))
        with torch.no_grad():
            out = model.generate(**x, **kw)
        nuevos = out[:, x["input_ids"].shape[1]:]
        for k, i in enumerate(idx):
            salidas[i] = tok.decode(nuevos[k], skip_special_tokens=True)
        ntok += int((nuevos != tok.pad_token_id).sum())
    return salidas, ntok


def evaluar(model, tok, tecnicas, particion, n):
    estilo = tecnicas.get("razonamiento", {}).get("estilo", "paso_a_paso")
    ac = tecnicas.get("auto_consistencia")
    max_new = 96 if estilo == "directo" else ESPACIO["evaluacion"]["max_tokens"]
    res, ejemplos, ntok, t0 = {}, [], 0, time.time()
    for tarea in ESPACIO["tareas"]:
        filas = datos(tarea, particion, n)
        prompts = [prompt(tarea, f["pregunta"], estilo) for f in filas]
        if ac:
            votos = [collections.Counter() for _ in filas]
            for _ in range(ac["k"]):
                outs, nt = generar(model, tok, prompts, max_new, ac["temperatura"]); ntok += nt
                for v, o, f in zip(votos, outs, filas):
                    p = extraer(tarea, o, f.get("etiquetas"))
                    if p is not None:
                        v[p] += 1
            preds = [v.most_common(1)[0][0] if v else None for v in votos]
            muestras = outs
        else:
            muestras, nt = generar(model, tok, prompts, max_new); ntok += nt
            preds = [extraer(tarea, o, f.get("etiquetas")) for o, f in zip(muestras, filas)]
        aciertos = [acierto(tarea, p, f["oro"]) for p, f in zip(preds, filas)]
        res[tarea] = round(sum(aciertos) / len(aciertos), 4)
        ejemplos += [{"tarea": tarea, "salida": muestras[i][-400:], "pred": preds[i], "oro": filas[i]["oro"]} for i in range(min(2, len(filas)))]
        print(f"  {particion} {tarea}: {res[tarea]:.1%} ({len(filas)})", flush=True)
    seg = time.time() - t0
    return {"puntuacion": round(sum(res.values()) / len(res), 4), "por_tarea": res,
            "tokens_por_segundo": round(ntok / max(seg, 1e-6), 1), "segundos": round(seg)}, ejemplos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("--salida", required=True); ap.add_argument("--n", type=int, default=0)
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    tecnicas = spec.get("tecnicas", {})
    registro, t0 = {}, time.time()
    torch.manual_seed(0)

    cq = tecnicas.get("cuantizacion", {}).get("bits")
    modificar = "lora_sft" in tecnicas or "poda_capas" in tecnicas
    model, tok = cargar(spec["modelo"], cq if (GPU and cq and not modificar) else None)
    registro["parametros_M"] = round(sum(p.numel() for p in model.parameters()) / 1e6, 1)

    if "lora_sft" in tecnicas:
        if not GPU:
            raise SystemExit("lora_sft requiere GPU")
        t = tecnicas["lora_sft"]
        model = lora_sft(model, tok, t["pasos"], t["rango"], t["lr"], registro)
    if "poda_capas" in tecnicas:
        model = poda_capas(model, tok, tecnicas["poda_capas"]["quitar"], registro)
    if cq:
        if GPU and modificar:                     # guardar y recargar cuantizado
            tmp = "/tmp/modelo_modificado"; model.save_pretrained(tmp); tok.save_pretrained(tmp)
            del model; torch.cuda.empty_cache()
            model, tok = cargar(tmp, cq)
        elif not GPU:
            model = torch.ao.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)
            registro["cuantizacion_cpu"] = "int8 dinámica"
    registro["parametros_final_M"] = round(sum(p.numel() for p in model.parameters()) / 1e6, 1)

    dev, ejemplos = evaluar(model, tok, tecnicas, "dev", a.n)
    r = {"spec": spec, "dev": dev, "registro": registro, "ejemplos": ejemplos}
    # Holdout solo si bate el récord en dev (evita sobreajustar la búsqueda al conjunto de test)
    if spec.get("holdout") or dev["puntuacion"] > spec.get("record_dev", 1.0):
        r["test"], _ = evaluar(model, tok, tecnicas, "test", a.n)
    r["memoria_pico_GB"] = round((torch.cuda.max_memory_allocated() / 1e9) if GPU else resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e9 if sys.platform == "darwin" else 1e6), 2)
    r["dispositivo_real"] = torch.cuda.get_device_name(0) if GPU else f"cpu x{os.cpu_count()}"
    r["minutos"] = round((time.time() - t0) / 60, 1)
    Path(a.salida).write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(json.dumps({k: r[k] for k in ("dev", "minutos")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
