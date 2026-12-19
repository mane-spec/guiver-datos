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
| Lado de 1, 2 y 3 semanas (anexo 6) | r6_sem*.json | ninguna aprueba. Pista: ciclo de tipos (2Y a 3 meses) a 2 y 3 semanas, mejora +0,007/+0,011, p 0,013/0,015 (umbral 0,0018), positiva en las dos mitades; en 2012–26 se diluye (p 0,2/0,03). Descriptivo 2020–26: 2Y subiendo > 25 pb → 51–52 % on en las 2–3 semanas siguientes; bajando > 25 pb → 73–78 % on; en 2014–19 no se ve |
| Día completo con lo sabido en la víspera (anexo 7) | r7_vispera.json | ninguna aprueba; todas juntas, 51–52 % frente al 55 % de la constante |
| Tendencia mensual + días intensos a favor (anexo 8) | r8_tendencia.json | no: el mes siguiente sigue al anterior el 50 % (siempre on 59 %); los días fuertes van con la tendencia de 20 días el 52 % (siempre on 53 %). Descriptivo: con el 2Y bajando y tendencia on, 77 % de días fuertes on (2020–26, pocos casos) |
