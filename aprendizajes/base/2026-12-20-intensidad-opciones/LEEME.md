# Opciones frente a volatilidad realizada en la intensidad (20-dic-2026)

Preregistrado en PREREGISTRO.md antes de calcular (consejo 31). Código: intensidad.py → resultados.json.

Prueba 2016–2026 hacia delante por años, 2.723 días, 16,3 % fuertes. Información del cierre del viernes para cada día de la semana siguiente. Brier de día fuerte (menor es mejor):

| Modelo | Brier |
|---|---|
| Frecuencia | 0,13691 |
| Solo calendario | 0,13679 |
| R: calendario + volatilidad reciente de la cesta | 0,13596 |
| O: calendario + opciones (VIX, percentil, VIX/VIX3M, VIX9D/VIX) | 0,13456 |
| RO: las dos | 0,13450 |

- **Hipótesis: se cumple.** RO mejora a R en 0,00146 (p 0,004, bootstrap por semanas). Positiva en 2016–20 (+0,0008, p 0,17) y en 2021–26 (+0,0020, p 0,0015).
- Las opciones solas ganan a la volatilidad reciente (p 0,036) y a la frecuencia (p 0,005). La volatilidad reciente no añade nada a las opciones (p 0,45) y sola no gana con claridad a la frecuencia (p 0,12).
- Tamaño: 1,8 % de mejora del Brier frente a la frecuencia. En la práctica, el quinto de días con más probabilidad (29 % prevista) tiene un 23 % de días fuertes y el quinto con menos (10 % prevista) un 10 %. Exagera algo arriba.
- Por día de antelación frente a la frecuencia: mejora todos los días, más de martes a jueves; ninguno es concluyente por separado.

Conclusión: las opciones aportan información propia sobre la intensidad, no es solo que la volatilidad persista. Es el primer contraste preregistrado del proyecto que aprueba. No dice nada del lado ni del funding. Criterio para sacar el motor 7 de la sombra: que en vivo no pierda frente al modelo R.
