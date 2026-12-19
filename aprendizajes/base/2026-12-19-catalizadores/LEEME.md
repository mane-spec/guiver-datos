# Días de catalizador frente al resto (19-dic-2026, petición de Mario)
Mario: «cómo no va a acertar cuando hay risk-off en fin de mes, IPC, empleo… lo macro mueve la mayor cantidad de SRF». Etiqueta v2.1, 2007-01 a 2026-12-11 (5.000 días); fechas de IPC, empleo y FOMC de la biblioteca (669 casos, sorpresa con ALFRED). `python3 catalizadores.py ../2026-12-18-etiqueta-v2/dias_v21.csv ../2026-12-18-biblioteca/biblioteca.csv`.

| Grupo | n | % fuertes | % on | % off | off entre fuertes | bajista entre días con lado | p (fuertes) | p (lado) |
|---|---|---|---|---|---|---|---|---|
| Resto | 3912 | 16,9 | 9,1 | 7,8 | 46 % | 46,4 % | | |
| Empleo | 232 | **26,3** | 13,8 | 12,5 | 48 % | 44,0 % | **0,0003** | 0,56 |
| Inicio de mes | 239 | **25,5** | 13,0 | 12,6 | 49 % | 42,3 % | **0,0007** | 0,29 |
| IPC | 237 | 17,7 | 10,1 | 7,6 | 43 % | 40,8 % | 0,76 | 0,19 |
| FOMC | 159 | 11,9 | 8,2 | 3,8 | 32 % | **33,7 %** (sesgo on) | 0,10 | **0,012** |
| Fin de mes | 239 | 15,9 | 6,3 | 9,6 | **60 %** | 53,0 % | 0,67 | 0,12 |

Con la sorpresa ya conocida:
| | n | off entre fuertes | bajista entre días con lado | nota media |
|---|---|---|---|---|
| Empleo frío | 68 | **82 %** | 60 % | −0,27 |
| Empleo caliente | 86 | 30 % | 28 % | +0,30 |
| IPC frío | 78 | 38 % | 27 % (alcista) | +0,23 |
| IPC caliente | 61 | 33 % | 46 % | +0,08 |

Conclusión:
- El empleo y el primer día del mes suben la intensidad (26 % de días fuertes frente al 17 %). El motor 7 ya lo usa (variables empleo e inicio_mes).
- Antes del dato, ninguno da lado. El fin de mes se inclina a off (60 % de los fuertes), pero no es significativo (p = 0,12, unos 38 fuertes). El FOMC se inclina a on.
- Con la sorpresa conocida, el lado sí se lee: empleo frío → off; IPC frío y empleo caliente → on.
- SRF en las 6 semanas: los días con uso ≥ 1 bn (27-nov a 3-dic, de 23 a 42 bn el 27 al 1) acabaron nc (prov. on), alcista, on, alcista y plano. Ninguno off. No hay serie histórica del SRF (empezó en 2021).
