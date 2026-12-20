# Versión candidata medida contra la liquidez (20-dic-2026)

Prerregistro en PREREGISTRO.md. Script: `python3 -I candidata.py <carpeta REPORTES POR PARTES> <motor.py de main>`. Los datos (historial.json del proyecto REPORTES POR PARTES) no se suben al repo.

## Paso 0
Con la fórmula de motor.py de main y los componentes guardados se reproducen 31 de 35 días emitidos. No cuadran 4-nov, 6-nov, 9-dic y 10-dic (probabilidades cambiadas después de la emisión).

## Contra la liquidez (27 días con dato, 2-nov a 10-dic; 14 con presión o más, 10 tensos o más)
AUC = probabilidad de que un día con presión tenga más puntuación que uno en calma (0,5 = azar). Entre corchetes, intervalo del 90 %.

| Variante | Presión o más | Tenso o más |
|---|---|---|
| V0 informe actual (off − on) | 0,62 [0,43–0,81] | 0,71 [0,51–0,89] |
| V1 solo liquidez (funding de fondo + catalizador de caja) | 0,68 [0,54–0,82] | 0,64 [0,48–0,81] |
| V2 = V1 con presión el jueves | 0,65 [0,48–0,82] | 0,64 [0,46–0,81] |
| V3 solo persistencia (jueves) | 0,40 [0,26–0,55] | 0,45 [0,28–0,60] |
| V4 solo catalizador de caja | 0,68 [0,54–0,82] | 0,64 [0,49–0,80] |

Por celdas (presión el jueves anterior, catalizador de caja ese día): n, días con presión, días tensos.
- sin presión, sin catalizador: 5, 2, 1
- sin presión, con catalizador: 4, 4, 3
- con presión, sin catalizador: 13, 5, 4
- con presión, con catalizador: 5, 3, 2

Días con catalizador: 7 de 9 con presión (78 %). Sin catalizador: 7 de 18 (39 %).

Lectura: el informe ordena los días de liquidez mejor que el azar, sobre todo los tensos, pero con 27 días el intervalo roza el 0,5. Lo que hace el trabajo es el catalizador de caja (absorción neta, fin de mes). El estado del jueves anterior no ayuda en esta muestra (la presión se había ido la semana siguiente dos veces). Quitar macro, crédito y tipos (V1) no mejora de forma clara al informe actual. Ninguna variante gana a otra con esta muestra.

## Contra la cesta de activos (22 días puntuados), Brier de 3 clases
- emitido 0,664; fórmula actual 0,650; base usada 0,529
- M1 fuerza de los puntos 0,1: 0,581
- M2 modo tensión solo con segunda capa fuera del funding: 0,653
- M3 M1 + M2: 0,582

Bajar la fuerza de los puntos a la mitad quita 0,07 de error pero sigue por detrás de la base. M2 casi no cambia nada. El lado no mejora: 16 días inclinados a off, 1 off.

## Qué se concluye
Nada aprueba ni suspende con 27 y 22 días. Son dos cosas distintas: el informe prevé la liquidez razonablemente (por el catalizador de caja) y no prevé la cesta. Lo coherente con el objetivo de Mario es dar la liquidez on/off como salida propia y juzgarla contra la liquidez. Ningún cambio en main.
