# Resultados del laboratorio

Actualizado: 2026-12-30 19:57 UTC · 52 experimentos (14 con error)

## Mejores (por dev)

| # | modelo | disp. | técnicas | dev | gsm8k | arc | holdout | tok/s |
|---|---|---|---|---|---|---|---|---|
| 25 | Qwen3-4B | gpu | auto_consistencia{"k":3,"temperatura":0.5} | **92.5%** | 95.0% | 90.0% | 88.5% | 80.6 |
| 42 | Qwen3-4B | gpu | razonamiento{"estilo":"paso_a_paso"}, auto_consistencia{"k":8,"temperatura":0.9} | **92.5%** | 95.0% | 90.0% | — | 81.2 |
| 51 | Qwen3-4B | gpu | auto_consistencia{"k":3,"temperatura":0.9}, cuantizacion{"bits":4} | **88.8%** | 90.0% | 87.5% | — | 74.5 |
| 20 | Qwen3-1.7B | gpu | auto_consistencia{"k":8,"temperatura":0.5}, cuantizacion{"bits":8} | **80.0%** | 77.5% | 82.5% | 79.0% | 34.6 |
| 2 | Qwen3-1.7B | cpu | base | **77.5%** | 72.5% | 82.5% | 80.0% | 6.6 |
| 22 | Qwen3-1.7B | gpu | base | **77.5%** | 72.5% | 82.5% | — | 103.1 |
| 28 | Qwen3-1.7B | cpu | razonamiento{"estilo":"paso_a_paso"} | **77.5%** | 72.5% | 82.5% | — | 6.0 |
| 7 | Qwen3-0.6B | cpu | razonamiento{"estilo":"plan_y_resuelve"} | **57.5%** | 50.0% | 65.0% | — | 14.4 |
| 26 | Qwen3-4B | gpu | razonamiento{"estilo":"directo"}, poda_capas{"quitar":3} | **56.2%** | 22.5% | 90.0% | — | 102.5 |
| 1 | Qwen3-0.6B | cpu | base | **53.8%** | 47.5% | 60.0% | 51.0% | 10.8 |
| 38 | Qwen3-0.6B | gpu | auto_consistencia{"k":5,"temperatura":0.7}, cuantizacion{"bits":8} | **53.8%** | 50.0% | 57.5% | — | 32.7 |
| 32 | Qwen3-1.7B | cpu | razonamiento{"estilo":"directo"} | **52.5%** | 25.0% | 80.0% | — | 6.6 |
| 33 | Qwen3-1.7B | gpu | razonamiento{"estilo":"directo"} | **52.5%** | 25.0% | 80.0% | — | 108.0 |
| 3 | SmolLM2-1.7B-Instruct | cpu | base | **41.2%** | 27.5% | 55.0% | — | 5.1 |
| 19 | SmolLM2-1.7B-Instruct | gpu | poda_capas{"quitar":1} | **33.8%** | 17.5% | 50.0% | — | 163.3 |

## Referencias sin técnicas

| # | modelo | disp. | técnicas | dev | gsm8k | arc | holdout | tok/s |
|---|---|---|---|---|---|---|---|---|
| 1 | Qwen3-0.6B | cpu | base | **53.8%** | 47.5% | 60.0% | 51.0% | 10.8 |
| 2 | Qwen3-1.7B | cpu | base | **77.5%** | 72.5% | 82.5% | 80.0% | 6.6 |
| 3 | SmolLM2-1.7B-Instruct | cpu | base | **41.2%** | 27.5% | 55.0% | — | 5.1 |

## Últimos 10

| # | modelo | disp. | técnicas | dev | gsm8k | arc | holdout | tok/s |
|---|---|---|---|---|---|---|---|---|
| 42 | Qwen3-4B | gpu | razonamiento{"estilo":"paso_a_paso"}, auto_consistencia{"k":8,"temperatura":0.9} | **92.5%** | 95.0% | 90.0% | — | 81.2 |
| 43 | Qwen3-0.6B | cpu | auto_consistencia{"k":3,"temperatura":0.5}, poda_capas{"quitar":6} | **0.0%** | 0.0% | 0.0% | — | 24.4 |
| 44 | Qwen3-0.6B | cpu | poda_capas{"quitar":3} | **10.0%** | 0.0% | 20.0% | — | 23.4 |
| 45 | Qwen3-0.6B | gpu | razonamiento{"estilo":"directo"}, auto_consistencia{"k":8,"temperatura":0.7} | **26.2%** | 2.5% | 50.0% | — | 91.3 |
| 46 | Qwen3-0.6B | cpu | poda_capas{"quitar":6}, cuantizacion{"bits":8} | **0.0%** | 0.0% | 0.0% | — | 86.3 |
| 48 | SmolLM2-1.7B-Instruct | cpu | poda_capas{"quitar":4}, cuantizacion{"bits":4} | **2.5%** | 0.0% | 5.0% | — | 33.5 |
| 49 | SmolLM2-1.7B-Instruct | cpu | auto_consistencia{"k":3,"temperatura":0.5}, cuantizacion{"bits":8} | **5.0%** | 0.0% | 10.0% | — | 5.3 |
| 50 | Qwen3-1.7B | cpu | auto_consistencia{"k":8,"temperatura":0.7}, cuantizacion{"bits":4} | **6.2%** | 5.0% | 7.5% | — | 27.8 |
| 51 | Qwen3-4B | gpu | auto_consistencia{"k":3,"temperatura":0.9}, cuantizacion{"bits":4} | **88.8%** | 90.0% | 87.5% | — | 74.5 |
| 52 | SmolLM2-1.7B-Instruct | cpu | auto_consistencia{"k":3,"temperatura":0.7}, cuantizacion{"bits":8} | **3.8%** | 0.0% | 7.5% | — | 3.7 |
