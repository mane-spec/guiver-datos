# ¿Qué variables dan el lado on/off de cada día? (19-dic-2026)

Petición de Mario: un motor que diga qué días serán on u off (lateral alcista = on, lateral bajista = off), pero solo
con variables que demuestren ventaja estadística. Criterio fijado antes de mirar: PREREGISTRO_lado_variables.md
(con 4 anexos, todos escritos antes de ver su parte).

Datos: etiqueta v2.1 (copiada de 2026-12-18-etiqueta-v2/dias_v21.csv), FRED de 2026-12-18-*/datos, Cboe, calendario
de 2026-12-18-datos-opciones-calendario, biblioteca de 2026-12-18-biblioteca, GPR diario en datos/ (workflow
estudio-lado-variables.yml). Los scripts esperan todo en una carpeta plana (ver nombres en el código).

| Prueba | Archivo | Resultado |
|---|---|---|
| 26 variables, 2012–2026 | resultados_2007_2026_viernes.json | ninguna aprueba |
| 28 variables, 2020–2026, ventana 6 años | resultados_reciente.json | ninguna aprueba |
| Ídem, lado swing D..D+2 | resultados_reciente_swing.json | ninguna aprueba |
| Dato × contexto (antes y con sorpresa), cesta/bolsa/dólar, día y swing | resultados_dato_contexto.json | ninguna aprueba |
| Descuento previo (desde el lunes) y canales | resultados_ventanas_canales.json | ninguna aprueba |
| Solo días de alta convicción (anexo 5) | resultados_reciente*_conviccion.json | ninguna aprueba (las individuales casi nunca se separan de la constante; las combinaciones, 53–54 % frente a 52–55 %) |

Consejo 24 (19-dic): no construir el motor de lado; la pista del funding (p = 0,029, 54 casos 2025-26) se queda como
hipótesis congelada a validar con datos nuevos, controlando el fin de mes. Siguiente paso: medir las operaciones reales.
