"""Una ronda del laboratorio (la ejecuta GitHub Actions periódicamente):
1) recoge resultados de experimentos GPU pendientes en Kaggle
2) el agente propone el siguiente experimento a partir del historial
3) lo ejecuta en la CPU del runner o lo lanza en Kaggle
4) actualiza resultados/historial.jsonl, BITACORA.md y RESULTADOS.md

  python lab/laboratorio.py            # ronda normal
  python lab/laboratorio.py --humo     # prueba rápida (3 problemas por tarea), no toca el historial
"""
import json, os, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI))
import agente, kaggle_gpu

R = AQUI.parent / "resultados"; R.mkdir(exist_ok=True)
HIST, PEND, BIT, TABLA = R / "historial.jsonl", R / "pendientes.json", AQUI.parent / "BITACORA.md", AQUI.parent / "RESULTADOS.md"
LIMITE_CPU_MIN = int(os.getenv("LIMITE_CPU_MIN", "300"))


def leer_historial():
    return [json.loads(l) for l in HIST.read_text().splitlines() if l.strip()] if HIST.exists() else []


def guardar(h):
    with open(HIST, "a") as f:
        f.write(json.dumps(h, ensure_ascii=False) + "\n")


def ahora():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def ejecutar_cpu(spec, n=0):
    spec_f, out_f = R / "_spec.json", R / "_resultado.json"
    spec_f.write_text(json.dumps(spec)); out_f.unlink(missing_ok=True)
    cmd = [sys.executable, str(AQUI / "experimento.py"), str(spec_f), "--salida", str(out_f)] + (["--n", str(n)] if n else [])
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=LIMITE_CPU_MIN * 60)
        print(p.stdout[-3000:]); print(p.stderr[-3000:], file=sys.stderr)
        if out_f.exists():
            return json.loads(out_f.read_text()), None
        return None, (p.stderr or p.stdout)[-1500:]
    except subprocess.TimeoutExpired:
        return None, f"superó el límite de {LIMITE_CPU_MIN} min en CPU"
    finally:
        spec_f.unlink(missing_ok=True); out_f.unlink(missing_ok=True)


def record_dev(historial):
    return max([(h.get("dev") or {}).get("puntuacion", 0) for h in historial] or [0])


def anotar(historial, entrada):
    guardar(entrada); historial.append(entrada)
    nota = agente.reflexionar(historial, BIT.read_text() if BIT.exists() else "")
    d = entrada.get("dev") or {}
    with open(BIT, "a") as f:
        f.write(f"\n### #{entrada['id']} · {entrada['fecha']} · {entrada['spec']['modelo']} ({entrada['spec']['dispositivo']})\n"
                f"- Técnicas: `{json.dumps(entrada['spec']['tecnicas'], ensure_ascii=False)}`\n"
                f"- Hipótesis: {entrada['spec'].get('hipotesis', '')}\n"
                f"- Resultado: {'dev ' + format(d.get('puntuacion', 0), '.1%') + ' ' + json.dumps(d.get('por_tarea')) if d else 'ERROR'}"
                f"{' · test ' + format(entrada['test']['puntuacion'], '.1%') if entrada.get('test') else ''}\n"
                f"- Conclusión: {nota}\n")


def tabla(historial):
    ok = [h for h in historial if h.get("dev")]
    fmt = lambda x: f"{x:.1%}" if isinstance(x, (int, float)) else "—"
    def fila(h):
        d = h["dev"]; t = h.get("test") or {}
        tec = ", ".join(f"{k}{json.dumps(v, separators=(',', ':')) if v else ''}" for k, v in h["spec"]["tecnicas"].items()) or "base"
        return (f"| {h['id']} | {h['spec']['modelo'].split('/')[-1]} | {h['spec']['dispositivo']} | {tec} | **{fmt(d['puntuacion'])}** | "
                f"{fmt(d['por_tarea'].get('gsm8k'))} | {fmt(d['por_tarea'].get('arc'))} | {fmt(t.get('puntuacion'))} | {d.get('tokens_por_segundo', '—')} |")
    cab = "| # | modelo | disp. | técnicas | dev | gsm8k | arc | holdout | tok/s |\n|---|---|---|---|---|---|---|---|---|"
    mejores = sorted(ok, key=lambda h: -h["dev"]["puntuacion"])[:15]
    base = {}
    for h in ok:
        if not h["spec"]["tecnicas"]:
            base.setdefault(h["spec"]["modelo"], h)
    txt = [f"# Resultados del laboratorio\n\nActualizado: {ahora()} · {len(historial)} experimentos ({len(historial) - len(ok)} con error)\n",
           "## Mejores (por dev)\n", cab, *map(fila, mejores),
           "\n## Referencias sin técnicas\n", cab, *map(fila, base.values()),
           "\n## Últimos 10\n", cab, *map(fila, [h for h in ok][-10:])]
    TABLA.write_text("\n".join(txt) + "\n")


def main():
    humo = "--humo" in sys.argv
    if humo:
        spec = {"modelo": "Qwen/Qwen3-0.6B", "dispositivo": "cpu", "tecnicas": {"poda_capas": {"quitar": 1}}, "record_dev": 1.0}
        res, err = ejecutar_cpu(spec, n=3)
        (R / "humo.json").write_text(json.dumps({"fecha": ahora(), "resultado": res, "error": err}, ensure_ascii=False, indent=1))
        print("HUMO", "OK" if res else f"ERROR {err}")
        sys.exit(0 if res else 1)

    historial = leer_historial()
    gpu = kaggle_gpu.configurado()
    pend = json.loads(PEND.read_text()) if PEND.exists() else []

    # 1) Recoger GPU pendientes
    for p in list(pend):
        try:
            est = kaggle_gpu.estado(p["ref"])
        except Exception as e:
            print(f"kaggle estado: {e}"); continue
        print(f"pendiente #{p['id']} en Kaggle: {est}")
        if est in ("COMPLETE", "ERROR", "CANCEL"):
            res, err = kaggle_gpu.recoger(p["ref"])
            entrada = {"id": p["id"], "fecha": ahora(), "spec": p["spec"]}
            entrada.update({k: res[k] for k in ("dev", "test", "registro", "minutos", "memoria_pico_GB", "dispositivo_real") if res and k in res} if res else {"error": err})
            anotar(historial, entrada); pend.remove(p)
        elif time.time() - p["lanzado"] > 3 * 86400:
            anotar(historial, {"id": p["id"], "fecha": ahora(), "spec": p["spec"], "error": f"Kaggle no lo ejecutó en 3 días ({est})"}); pend.remove(p)

    # 2) Proponer
    gpu_libre = gpu and not pend
    spec = agente.proponer(historial, BIT.read_text() if BIT.exists() else "", gpu_libre)
    spec["record_dev"] = record_dev(historial)
    nid = max([h["id"] for h in historial] + [p["id"] for p in pend] + [0]) + 1
    print(f"experimento #{nid}: {json.dumps(spec, ensure_ascii=False)}")

    # 3) Ejecutar
    if spec["dispositivo"] == "gpu":
        try:
            ref = kaggle_gpu.lanzar(spec, os.getenv("GITHUB_SHA") or subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
            pend.append({"id": nid, "ref": ref, "spec": spec, "lanzado": time.time()})
        except Exception as e:
            anotar(historial, {"id": nid, "fecha": ahora(), "spec": spec, "error": f"no se pudo lanzar en Kaggle: {e}"})
    else:
        res, err = ejecutar_cpu(spec)
        entrada = {"id": nid, "fecha": ahora(), "spec": spec}
        entrada.update({k: res[k] for k in ("dev", "test", "registro", "minutos", "memoria_pico_GB", "dispositivo_real", "ejemplos") if k in res} if res else {"error": err})
        anotar(historial, entrada)

    PEND.write_text(json.dumps(pend, ensure_ascii=False, indent=1))
    tabla(historial)


if __name__ == "__main__":
    main()
