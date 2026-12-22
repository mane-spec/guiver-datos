# ¿Cuándo una tensión de liquidez acaba en risk-on? (22-dic-2026)
Pregunta de Mario. Preregistro en PREREGISTRO.md (H1–H4 antes de ver resultados; los tres anexos, después). Código: comun.py, medir.py, anexo.py, anexo2.py, h1.py. Casos: casos_alivio.csv. Cesta v2.1; «lado on» = 2 de 3 días on o lateral alcista. A = desde 11-dic-2025; B = abr-2018 a 10-dic-2025.

## Preregistrado: ninguna de las cuatro aprueba
| Condición | Casos | Lado on (normal) | A | B |
|---|---|---|---|---|
| H1 la tensión cede (SOFR vuelve bajo el IORB) | 89 | 29 % (28 %), p 0,81 | 41 (27), n 22 | 25 (28) |
| H2 cede y la cesta había caído | 34 | 32 % (29 %), p 0,71 | 55 (26), n 11, p 0,04 | 22 (31), signo contrario |
| H3 S&P y AUDJPY suben al día siguiente | 35 | 29 % (27 %), p 1 | n 4 | 29 (29) |
| H4 pico pasado, aún tensa | 34 | 38 % (29 %), p 0,26 | 38 (27), n 8 | 38 (29) |
- H2 en A también sube el off (27 % frente a 7 %): más movimiento, no más on.
- Con otras tres definiciones de «cede» tampoco. Al caer a la mitad del pico (n 39) suben el on fuerte (41 % frente a 22 %) y el lado off (41 % frente a 20 %): da movimiento, no dirección.
- H4 en el S&P: sube el 74 % frente al 55 % (p 0,037, mismo signo en A y B), pero desde D+2 desaparece y la cesta no acompaña. Solo nota.
- HY tras el alivio en A: se estrecha el 77 % frente al 38 % (p < 0,001, n 22), pero en B 59 frente a 55, y desde D+1, cuando ya se sabe, 48 frente a 36. No es operable.

## Lo que sí se ve (exploratorio): todo pasa en D+1, y ahí se dio la vuelta
| Día siguiente al primer día de tensión | Antes de dic-2025 (n 68) | Desde dic-2025 (n 22) |
|---|---|---|
| Cesta on o lateral alcista | **51 % (35 %), p 0,005** | 23 % (34 %) |
| Cesta off o lateral bajista | 22 % (29 %) | **59 % (21 %), p < 0,001** |
| Off fuerte | 0 de 68 (6 %) | 1 de 22 (2 %) |
| Caen a la vez S&P y AUDJPY | 15 % (26 %) | 59 % (21 %) |
- Placebo: en 35 ventanas de 12 meses que empiezan entre may-2018 y dic-2024, la diferencia de «caen a la vez» llega como mucho a +8 puntos; en A es +38.
- Son los mismos 22 casos de H1 del protocolo: detalla cuándo pasa, no es una prueba independiente.
- Si en A caen los dos en D+1 (n 13), el S&P sube después (D+1 a D+4) el 46 % frente al 74 % normal: no hay el rebote habitual.
- Velas H1: operable desde que sale el SOFR (8:00 NY), el efecto es pequeño. S&P al cierre de D+1: mediana −0,12 % frente a +0,04 % (p 0,13). A D+3 ya está normal (64 % frente a 59 %). NZDJPY al cierre de D+2: sube el 36 % frente al 61 % en A (p 0,026) y el 77 % frente al 44 % de nov-2024 a dic-2025 (p 0,023, n 13). Entre 48 comparaciones: pista.

## Lectura
Con la red actual no hay una condición que convierta la tensión en on. El on tras la tensión era propio del régimen anterior. Lo que habría que vigilar es que la Fed cambie la red, y D+1 como día clave.
