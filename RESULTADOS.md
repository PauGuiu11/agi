# Resultados del laboratorio

Actualizado: 2026-12-21 16:38 UTC · 31 experimentos (9 con error)

## Mejores (por dev)

| # | modelo | disp. | técnicas | dev | gsm8k | arc | holdout | tok/s |
|---|---|---|---|---|---|---|---|---|
| 25 | Qwen3-4B | gpu | auto_consistencia{"k":3,"temperatura":0.5} | **92.5%** | 95.0% | 90.0% | 88.5% | 80.6 |
| 20 | Qwen3-1.7B | gpu | auto_consistencia{"k":8,"temperatura":0.5}, cuantizacion{"bits":8} | **80.0%** | 77.5% | 82.5% | 79.0% | 34.6 |
| 2 | Qwen3-1.7B | cpu | base | **77.5%** | 72.5% | 82.5% | 80.0% | 6.6 |
| 22 | Qwen3-1.7B | gpu | base | **77.5%** | 72.5% | 82.5% | — | 103.1 |
| 28 | Qwen3-1.7B | cpu | razonamiento{"estilo":"paso_a_paso"} | **77.5%** | 72.5% | 82.5% | — | 6.0 |
| 7 | Qwen3-0.6B | cpu | razonamiento{"estilo":"plan_y_resuelve"} | **57.5%** | 50.0% | 65.0% | — | 14.4 |
| 26 | Qwen3-4B | gpu | razonamiento{"estilo":"directo"}, poda_capas{"quitar":3} | **56.2%** | 22.5% | 90.0% | — | 102.5 |
| 1 | Qwen3-0.6B | cpu | base | **53.8%** | 47.5% | 60.0% | 51.0% | 10.8 |
| 3 | SmolLM2-1.7B-Instruct | cpu | base | **41.2%** | 27.5% | 55.0% | — | 5.1 |
| 19 | SmolLM2-1.7B-Instruct | gpu | poda_capas{"quitar":1} | **33.8%** | 17.5% | 50.0% | — | 163.3 |
| 8 | Qwen3-0.6B | cpu | razonamiento{"estilo":"directo"} | **27.5%** | 5.0% | 50.0% | — | 8.4 |
| 18 | SmolLM2-1.7B-Instruct | cpu | auto_consistencia{"k":3,"temperatura":0.7}, poda_capas{"quitar":3} | **21.2%** | 7.5% | 35.0% | — | 4.4 |
| 31 | SmolLM2-1.7B-Instruct | cpu | razonamiento{"estilo":"directo"}, auto_consistencia{"k":8,"temperatura":0.7}, poda_capas{"quitar":4}, cuantizacion{"bits":4} | **11.2%** | 0.0% | 22.5% | — | 27.9 |
| 11 | Qwen3-0.6B | cpu | poda_capas{"quitar":3}, cuantizacion{"bits":8} | **8.8%** | 0.0% | 17.5% | — | 62.3 |
| 16 | Qwen3-0.6B | cpu | auto_consistencia{"k":3,"temperatura":0.9}, poda_capas{"quitar":3}, cuantizacion{"bits":8} | **8.8%** | 0.0% | 17.5% | — | 53.5 |

## Referencias sin técnicas

| # | modelo | disp. | técnicas | dev | gsm8k | arc | holdout | tok/s |
|---|---|---|---|---|---|---|---|---|
| 1 | Qwen3-0.6B | cpu | base | **53.8%** | 47.5% | 60.0% | 51.0% | 10.8 |
| 2 | Qwen3-1.7B | cpu | base | **77.5%** | 72.5% | 82.5% | 80.0% | 6.6 |
| 3 | SmolLM2-1.7B-Instruct | cpu | base | **41.2%** | 27.5% | 55.0% | — | 5.1 |

## Últimos 10

| # | modelo | disp. | técnicas | dev | gsm8k | arc | holdout | tok/s |
|---|---|---|---|---|---|---|---|---|
| 16 | Qwen3-0.6B | cpu | auto_consistencia{"k":3,"temperatura":0.9}, poda_capas{"quitar":3}, cuantizacion{"bits":8} | **8.8%** | 0.0% | 17.5% | — | 53.5 |
| 18 | SmolLM2-1.7B-Instruct | cpu | auto_consistencia{"k":3,"temperatura":0.7}, poda_capas{"quitar":3} | **21.2%** | 7.5% | 35.0% | — | 4.4 |
| 19 | SmolLM2-1.7B-Instruct | gpu | poda_capas{"quitar":1} | **33.8%** | 17.5% | 50.0% | — | 163.3 |
| 20 | Qwen3-1.7B | gpu | auto_consistencia{"k":8,"temperatura":0.5}, cuantizacion{"bits":8} | **80.0%** | 77.5% | 82.5% | 79.0% | 34.6 |
| 22 | Qwen3-1.7B | gpu | base | **77.5%** | 72.5% | 82.5% | — | 103.1 |
| 25 | Qwen3-4B | gpu | auto_consistencia{"k":3,"temperatura":0.5} | **92.5%** | 95.0% | 90.0% | 88.5% | 80.6 |
| 26 | Qwen3-4B | gpu | razonamiento{"estilo":"directo"}, poda_capas{"quitar":3} | **56.2%** | 22.5% | 90.0% | — | 102.5 |
| 28 | Qwen3-1.7B | cpu | razonamiento{"estilo":"paso_a_paso"} | **77.5%** | 72.5% | 82.5% | — | 6.0 |
| 30 | Qwen3-1.7B | cpu | poda_capas{"quitar":3}, cuantizacion{"bits":8} | **1.2%** | 0.0% | 2.5% | — | 43.0 |
| 31 | SmolLM2-1.7B-Instruct | cpu | razonamiento{"estilo":"directo"}, auto_consistencia{"k":8,"temperatura":0.7}, poda_capas{"quitar":4}, cuantizacion{"bits":4} | **11.2%** | 0.0% | 22.5% | — | 27.9 |
