"""Cerebro del laboratorio: lee el historial y propone el siguiente experimento.

Usa GitHub Models (gratis, con el GITHUB_TOKEN de la Action). La propuesta es SOLO un JSON
que se valida contra espacio.yaml: el agente nunca escribe ni ejecuta código.
Si la API falla o la propuesta no es válida, se elige un experimento aleatorio válido (exploración).
"""
import json, os, random, re, urllib.request
from pathlib import Path
import yaml

AQUI = Path(__file__).parent
ESPACIO = yaml.safe_load((AQUI / "espacio.yaml").read_text())
MODELOS_LLM = ["openai/gpt-4.1", "openai/gpt-4.1-mini", "openai/gpt-4o-mini"]

SISTEMA = """Eres el director científico de un laboratorio automático de optimización de modelos de lenguaje pequeños.
Objetivo a largo plazo: maximizar la capacidad de razonamiento general (puntuación media en GSM8K y ARC-Challenge)
por unidad de cómputo, combinando técnicas: cómputo en inferencia, poda, cuantización y ajuste fino LoRA.
Cada ronda eliges UN experimento. Piensa como un investigador: formula una hipótesis concreta y comprobable a partir
de los resultados previos (no repitas experimentos ya hechos; explora combinaciones prometedoras; confirma hallazgos
sorprendentes). Reglas: solo valores del espacio de búsqueda; lora_sft solo en dispositivo gpu; "gpu" solo si se indica
que está disponible. Responde SOLO con JSON:
{"hipotesis": "...", "modelo": "...", "dispositivo": "cpu|gpu", "tecnicas": {"<tecnica>": {<parámetros>}, ...}}"""


def _llamar(mensajes):
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("sin GITHUB_TOKEN")
    ultimo = None
    for m in MODELOS_LLM:
        try:
            req = urllib.request.Request(
                "https://models.github.ai/inference/chat/completions",
                data=json.dumps({"model": m, "messages": mensajes, "temperature": 0.7}).encode(),
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                         "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)["choices"][0]["message"]["content"], m
        except Exception as e:      # límite diario, modelo no disponible…
            ultimo = e
    raise RuntimeError(f"GitHub Models no respondió: {ultimo}")


def valido(p, gpu_disponible):
    """Devuelve el experimento normalizado o None si no cumple el espacio de búsqueda."""
    try:
        disp = p["dispositivo"]
        if disp not in ("cpu", "gpu") or (disp == "gpu" and not gpu_disponible):
            return None
        if p["modelo"] not in ESPACIO["modelos"][disp]:
            return None
        tec = {}
        for nombre, params in (p.get("tecnicas") or {}).items():
            if nombre not in ESPACIO["tecnicas"]:
                return None
            esp = ESPACIO["tecnicas"][nombre]
            params = params or {}
            if set(params) != set(esp):
                return None
            if any(params[k] not in esp[k] for k in esp):
                return None
            tec[nombre] = {k: params[k] for k in esp}
        if "lora_sft" in tec and disp != "gpu":
            return None
        tec.pop("base", None)
        return {"modelo": p["modelo"], "dispositivo": disp, "tecnicas": tec, "hipotesis": str(p.get("hipotesis", ""))[:500]}
    except (KeyError, TypeError):
        return None


def aleatorio(rng, gpu_disponible):
    disp = "gpu" if gpu_disponible and rng.random() < 0.5 else "cpu"
    tec = {}
    for nombre, esp in ESPACIO["tecnicas"].items():
        if nombre == "base" or (nombre == "lora_sft" and disp != "gpu") or rng.random() > 0.35:
            continue
        tec[nombre] = {k: rng.choice(v) for k, v in esp.items()}
    return {"modelo": rng.choice(ESPACIO["modelos"][disp]), "dispositivo": disp, "tecnicas": tec,
            "hipotesis": "exploración aleatoria (la propuesta del agente no fue válida o no hubo API)"}


def clave(e):
    return json.dumps([e["modelo"], e["dispositivo"], e["tecnicas"]], sort_keys=True)


def proponer(historial, bitacora, gpu_disponible, rng=random.Random()):
    hechos = {clave(h["spec"]) for h in historial if "spec" in h}
    filas = []
    for h in historial[-40:]:
        d = h.get("dev") or {}
        filas.append({"id": h.get("id"), "modelo": h["spec"]["modelo"], "disp": h["spec"]["dispositivo"], "tecnicas": h["spec"]["tecnicas"],
                      "dev": d.get("puntuacion"), "por_tarea": d.get("por_tarea"), "tok_s": d.get("tokens_por_segundo"),
                      "test": (h.get("test") or {}).get("puntuacion"), "error": h.get("error"), "hipotesis": h["spec"].get("hipotesis", "")[:160]})
    usuario = (f"ESPACIO DE BÚSQUEDA:\n{yaml.safe_dump({'modelos': ESPACIO['modelos'], 'tecnicas': ESPACIO['tecnicas']}, allow_unicode=True)}\n"
               f"GPU (Kaggle T4) disponible esta ronda: {'sí' if gpu_disponible else 'no'}\n\n"
               f"HISTORIAL (últimos {len(filas)} experimentos):\n{json.dumps(filas, ensure_ascii=False)}\n\n"
               f"BITÁCORA (conclusiones previas):\n{bitacora[-3000:] or '(vacía: es la primera ronda; empieza por las referencias base)'}\n\n"
               "Propón el siguiente experimento.")
    try:
        texto, llm = _llamar([{"role": "system", "content": SISTEMA}, {"role": "user", "content": usuario}])
        j = json.loads(re.search(r"\{.*\}", texto, re.S).group(0))
        p = valido(j, gpu_disponible)
        if p and clave(p) not in hechos:
            p["cerebro"] = llm
            return p
        print(f"propuesta no válida o repetida: {texto[:300]}")
    except Exception as e:
        print(f"agente sin respuesta útil: {e}")
    for _ in range(50):
        p = aleatorio(rng, gpu_disponible)
        if clave(p) not in hechos:
            p["cerebro"] = "aleatorio"
            return p
    return p


def reflexionar(historial, bitacora):
    """Tras cada resultado, el agente escribe 1-3 frases de conclusión para la bitácora."""
    ultimos = [{"modelo": h["spec"]["modelo"], "tecnicas": h["spec"]["tecnicas"], "hipotesis": h["spec"].get("hipotesis"),
                "dev": (h.get("dev") or {}).get("puntuacion"), "por_tarea": (h.get("dev") or {}).get("por_tarea"),
                "tok_s": (h.get("dev") or {}).get("tokens_por_segundo"), "error": h.get("error")} for h in historial[-8:]]
    try:
        texto, _ = _llamar([{"role": "system", "content": "Eres el director científico del laboratorio. Escribe en español 1-3 frases con la "
                                                        "conclusión del ÚLTIMO experimento respecto a su hipótesis y qué conviene probar después. Sin preámbulos."},
                            {"role": "user", "content": f"Bitácora previa:\n{bitacora[-1500:]}\n\nÚltimos experimentos (el último es el nuevo):\n{json.dumps(ultimos, ensure_ascii=False)}"}])
        return texto.strip()
    except Exception as e:
        return f"(sin reflexión: {e})"
