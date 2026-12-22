# ¿Cuándo una tensión de liquidez acaba en risk-on? (22-dic-2026, escrito antes de ver resultados)
Mario: dejar de buscar risk-on en general y buscar cuándo un off de liquidez acaba en on. Consejo (5 asesores): los cinco proponen cambiar el reloj. Hasta ahora se midió desde el PRIMER día de tensión; el on debería llegar cuando la tensión cede. Solo se han contado casos, no resultados: alivios sin FOMC 68 (abr-2018 a 10-dic-2025) y 23 (desde 11-dic-2025).
Tensión: SOFR ≥ IORB (T0 del protocolo). Todo se conoce la mañana de D+1.
- **H1 alivio:** primer día D con SOFR < IORB tras tensión.
- **H2 alivio con daño previo:** H1 y además la suma de la nota de la cesta desde el inicio del episodio hasta D es negativa (había algo que recomprar). Control: días sin tensión con la suma de las 4 sesiones anteriores negativa.
- **H3 el mercado aguanta:** tras un primer día de tensión D, en D+1 suben AUDJPY y S&P. Se conoce al cierre de D+1; se mide D+2..D+4. Control: D+1 igual de alcista sin tensión.
- **H4 pico pasado:** sigue tensa, pero caen a la vez SOFR−IORB y la cola (p99−SOFR); primera vez en el episodio. Control: días sin tensión; y aparte, otros días tensos que no son el primero.
Salida principal: lado on de la cesta v2.1 (≥ 2 de 3 días on o lateral alcista) en D+1..D+3 (H3: D+2..D+4). Secundarias: lado off, algún on fuerte, D+2..D+4 y canales de D a D+3 (S&P, Nasdaq, VIX, AUDJPY, dólar, 10 años, WTI, HY si hay dato).
Control general: días sin tensión y sin alivio en las 3 sesiones previas, mismo calendario y misma bolsa (media 200), mismo periodo. FOMC y día siguiente fuera.
Periodos: B = abr-2018 a 10-dic-2025; A = desde 11-dic-2025 (el que se opera).
Aprueba: diferencia ≥ +10 puntos, p < 0,0125 (4 hipótesis) en el total, y mismo signo en A y B. Pista: ≥ +10 y p < 0,05. En A, con ~23 casos, solo se ve un efecto grande.
Tue Dec 22 13:20:56 UTC 2026
## Anexo exploratorio (DESPUÉS de ver medir.py; no aprueba nada, solo pistas)
1) HY tras el alivio partido por reloj: D→D+1 (ya pasado al saberse) y D+1→D+3. 2) Pico en D+2..D+4. 3) Cuántas veces cae/sube todo en D+1 tras un primer día de tensión. 4) Alivio según contexto: SRF ≥ 1.000 M en el episodio, episodio de 1–2 días o más, alivio en los 5 primeros días del mes, 10 años bajando en el episodio.
## Anexo 2 (sensibilidad, tras ver lo anterior: ¿falla la medición y no la idea?)
Otras tres formas de definir «cede»: SOFR ≤ IORB −2 pb; caída a la mitad del pico en episodios con pico ≥ 3 pb; fin de la tensión con la regla del motor (SOFR ≥ IORB y además ≥ +5 pb o subida ≥ +2 pb). Y D+1 tras el primer día de tensión: % de días que caen a la vez S&P y AUDJPY, y lado de la cesta en D+1, con prueba por sorteo y ventanas anteriores.
## Anexo 3 (escrito antes de verlo): ¿se puede operar el día D+1?
Velas H1 de VT Markets de Mario (H1 real desde oct-2024; hora del servidor = Nueva York + 7). El SOFR de D sale a las 8:00 de Nueva York de D+1 = vela de las 15:00. Se parte D+1 en antes (cierre de D → 15:00) y después (15:00 → cierre de D+1, D+2 y D+3) en S&P, Nasdaq, AUDJPY, NZDJPY, GBPAUD y AUDNZD. Primer día de tensión frente a días normales.
