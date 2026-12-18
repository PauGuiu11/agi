# Resultados del laboratorio

Actualizado: 2026-12-18 05:45 UTC · 20 experimentos (4 con error)

## Mejores (por dev)

| # | modelo | disp. | técnicas | dev | gsm8k | arc | holdout | tok/s |
|---|---|---|---|---|---|---|---|---|
| 20 | Qwen3-1.7B | gpu | auto_consistencia{"k":8,"temperatura":0.5}, cuantizacion{"bits":8} | **80.0%** | 77.5% | 82.5% | 79.0% | 34.6 |
| 2 | Qwen3-1.7B | cpu | base | **77.5%** | 72.5% | 82.5% | 80.0% | 6.6 |
| 7 | Qwen3-0.6B | cpu | razonamiento{"estilo":"plan_y_resuelve"} | **57.5%** | 50.0% | 65.0% | — | 14.4 |
| 1 | Qwen3-0.6B | cpu | base | **53.8%** | 47.5% | 60.0% | 51.0% | 10.8 |
| 3 | SmolLM2-1.7B-Instruct | cpu | base | **41.2%** | 27.5% | 55.0% | — | 5.1 |
| 19 | SmolLM2-1.7B-Instruct | gpu | poda_capas{"quitar":1} | **33.8%** | 17.5% | 50.0% | — | 163.3 |
| 8 | Qwen3-0.6B | cpu | razonamiento{"estilo":"directo"} | **27.5%** | 5.0% | 50.0% | — | 8.4 |
| 18 | SmolLM2-1.7B-Instruct | cpu | auto_consistencia{"k":3,"temperatura":0.7}, poda_capas{"quitar":3} | **21.2%** | 7.5% | 35.0% | — | 4.4 |
| 11 | Qwen3-0.6B | cpu | poda_capas{"quitar":3}, cuantizacion{"bits":8} | **8.8%** | 0.0% | 17.5% | — | 62.3 |
| 16 | Qwen3-0.6B | cpu | auto_consistencia{"k":3,"temperatura":0.9}, poda_capas{"quitar":3}, cuantizacion{"bits":8} | **8.8%** | 0.0% | 17.5% | — | 53.5 |
| 12 | Qwen3-1.7B | cpu | poda_capas{"quitar":1}, cuantizacion{"bits":8} | **7.5%** | 10.0% | 5.0% | — | 34.9 |
| 6 | Qwen3-1.7B | cpu | cuantizacion{"bits":4}, poda_capas{"quitar":1} | **5.0%** | 5.0% | 5.0% | — | 63.9 |
| 5 | Qwen3-1.7B | cpu | poda_capas{"quitar":2}, cuantizacion{"bits":8} | **3.8%** | 0.0% | 7.5% | — | 52.0 |
| 10 | Qwen3-0.6B | cpu | auto_consistencia{"k":5,"temperatura":0.9}, poda_capas{"quitar":4} | **1.2%** | 0.0% | 2.5% | — | 22.8 |
| 13 | Qwen3-1.7B | cpu | poda_capas{"quitar":6}, cuantizacion{"bits":4} | **1.2%** | 2.5% | 0.0% | — | 53.9 |

## Referencias sin técnicas

| # | modelo | disp. | técnicas | dev | gsm8k | arc | holdout | tok/s |
|---|---|---|---|---|---|---|---|---|
| 1 | Qwen3-0.6B | cpu | base | **53.8%** | 47.5% | 60.0% | 51.0% | 10.8 |
| 2 | Qwen3-1.7B | cpu | base | **77.5%** | 72.5% | 82.5% | 80.0% | 6.6 |
| 3 | SmolLM2-1.7B-Instruct | cpu | base | **41.2%** | 27.5% | 55.0% | — | 5.1 |

## Últimos 10

| # | modelo | disp. | técnicas | dev | gsm8k | arc | holdout | tok/s |
|---|---|---|---|---|---|---|---|---|
| 8 | Qwen3-0.6B | cpu | razonamiento{"estilo":"directo"} | **27.5%** | 5.0% | 50.0% | — | 8.4 |
| 10 | Qwen3-0.6B | cpu | auto_consistencia{"k":5,"temperatura":0.9}, poda_capas{"quitar":4} | **1.2%** | 0.0% | 2.5% | — | 22.8 |
| 11 | Qwen3-0.6B | cpu | poda_capas{"quitar":3}, cuantizacion{"bits":8} | **8.8%** | 0.0% | 17.5% | — | 62.3 |
| 12 | Qwen3-1.7B | cpu | poda_capas{"quitar":1}, cuantizacion{"bits":8} | **7.5%** | 10.0% | 5.0% | — | 34.9 |
| 13 | Qwen3-1.7B | cpu | poda_capas{"quitar":6}, cuantizacion{"bits":4} | **1.2%** | 2.5% | 0.0% | — | 53.9 |
| 14 | Qwen3-1.7B | cpu | razonamiento{"estilo":"directo"}, poda_capas{"quitar":3}, cuantizacion{"bits":4} | **1.2%** | 0.0% | 2.5% | — | 44.1 |
| 16 | Qwen3-0.6B | cpu | auto_consistencia{"k":3,"temperatura":0.9}, poda_capas{"quitar":3}, cuantizacion{"bits":8} | **8.8%** | 0.0% | 17.5% | — | 53.5 |
| 18 | SmolLM2-1.7B-Instruct | cpu | auto_consistencia{"k":3,"temperatura":0.7}, poda_capas{"quitar":3} | **21.2%** | 7.5% | 35.0% | — | 4.4 |
| 19 | SmolLM2-1.7B-Instruct | gpu | poda_capas{"quitar":1} | **33.8%** | 17.5% | 50.0% | — | 163.3 |
| 20 | Qwen3-1.7B | gpu | auto_consistencia{"k":8,"temperatura":0.5}, cuantizacion{"bits":8} | **80.0%** | 77.5% | 82.5% | 79.0% | 34.6 |
