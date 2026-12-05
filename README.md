# agi: laboratorio automático de optimización de modelos

Este repositorio es un laboratorio que funciona solo. Cada 6 horas, un agente revisa todo lo que se ha probado hasta ahora, propone el siguiente experimento con una hipótesis concreta, lo ejecuta y anota la conclusión. El objetivo es exprimir la **capacidad de razonamiento por unidad de cómputo** de modelos abiertos pequeños.

> **Sobre el nombre.** Este laboratorio no va a producir una AGI. Lo que hace es más modesto y medible: automatiza el ciclo de *hipótesis → experimento → medición → conclusión*. Es el tipo de bucle de auto-mejora que se puede escalar después con más cómputo, mejores técnicas y mejores evaluaciones.

## Cómo funciona

| Pieza | Qué hace |
|---|---|
| [`lab/espacio.yaml`](lab/espacio.yaml) | Define el espacio de búsqueda: qué modelos, técnicas, parámetros y tareas se pueden usar. |
| [`lab/agente.py`](lab/agente.py) | Es el cerebro. Un LLM pequeño (Qwen3-1.7B) en la propia CPU del runner, gratis y sin claves, lee el historial y la bitácora y propone un experimento en JSON. Si la propuesta no es válida, explora al azar. Empieza midiendo la referencia base de cada modelo. |
| [`lab/experimento.py`](lab/experimento.py) | Ejecuta el experimento: carga el modelo, aplica las técnicas y lo evalúa en GSM8K y ARC-Challenge. |
| [`lab/kaggle_gpu.py`](lab/kaggle_gpu.py) | Lanza en una **GPU T4 de Kaggle** los experimentos que necesitan GPU y recoge su resultado en la siguiente ronda. |
| [`lab/laboratorio.py`](lab/laboratorio.py) | Orquesta cada ronda y actualiza [`RESULTADOS.md`](RESULTADOS.md) y [`BITACORA.md`](BITACORA.md). |

El agente **solo elige valores del espacio de búsqueda**: nunca escribe ni ejecuta código propio.

**Técnicas disponibles:**
- razonamiento guiado por el prompt;
- auto-consistencia (cómputo en inferencia, con voto entre k muestras);
- poda de capas al estilo ShortGPT;
- cuantización: int8 en CPU, NF4 o int8 en GPU;
- ajuste fino LoRA (solo en GPU).

Se pueden combinar entre sí.

**Rigor:**
- La búsqueda se hace sobre un conjunto *dev*.
- El *holdout* (test) solo se evalúa cuando un experimento bate el récord en dev. Así la búsqueda no se sobreajusta al conjunto de test.

## Cómputo (capa gratuita)

- **GitHub Actions:** en un repo público, los runners de 4 CPU y 16 GB son gratis y sin límite de minutos. Bastan para modelos de hasta ~1,7B. GitHub no ofrece GPU gratis.
- **Kaggle:** unas 30 h/semana de GPU T4 gratis, para LoRA y modelos de 4B.

## Puesta en marcha

1. **Kaggle (opcional, para GPU):**
   1. En kaggle.com → Settings → API → *Create New Token*.
   2. Copia el token.
   3. En este repo: Settings → Secrets and variables → Actions → *New repository secret*, con nombre `KAGGLE_API_TOKEN`.
2. **Actions:** en la pestaña Actions, habilítalas si hace falta.
3. **Primera ronda:** ejecuta *laboratorio* → *Run workflow*. Puedes dejar el modo `ronda` o elegir `humo` para una prueba rápida.

Cada cambio en `lab/` lanza una prueba de humo automática. Las rondas normales se ejecutan solas cada 6 horas.

> GitHub desactiva los workflows programados tras 60 días sin actividad en el repo. Si ocurre, basta con reactivarlos desde la pestaña Actions.
