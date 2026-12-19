# Motor 7 v2.1+VIX9D frente a v6.9 en las semanas publicadas (19-dic-2026, petición de Mario antes de fusionar)

v6.9 no se puede repetir hacia atrás: depende de lo que el analista mete cada semana. Las únicas probabilidades de v6.9 guardadas son las de 3 semanas publicadas: cortes del 31-oct, 7-nov y 14-nov (copias-sistema/historial-antes-18nov.json). Son 14 días con etiqueta v2.1 (el 11-nov fue festivo).

Motor 7 v2.1+VIX9D, calculado con el código de la rama integracion-motor7-v21 y los VIX de Cboe hasta cada viernes. Métricas acordadas: RPS de 3 clases con laterales suaves, Brier con laterales y Brier del día fuerte (on u off).

| | RPS | Brier con laterales | Brier del día fuerte |
|---|---|---|---|
| v6.9 publicado | **0,140** | **0,453** | 0,316 |
| Motor 7 v2.1+VIX9D | 0,162 | 0,573 | **0,268** |
| Base (frecuencia 15 % fuerte, 58 % on) | 0,167 | 0,599 | 0,273 |

- En esas 3 semanas hubo 4 días fuertes de 14 (29 %, el doble de lo normal) y casi todos los demás fueron laterales. Eso favorece a v6.9, que reparte más probabilidad hacia on y off. El motor 7 da un ~80 % de neutral casi todos los días.
- El motor 7 acierta mejor CUÁNTO se mueve el día (Brier del día fuerte) y v6.9 mejor la forma de 3 clases.
- Con 14 días no se puede decidir. En la validación larga (2016–2026), el motor 7 mejora a la frecuencia un 1,45 % en el día fuerte, pero contra v6.9 no hay historia comparable.
