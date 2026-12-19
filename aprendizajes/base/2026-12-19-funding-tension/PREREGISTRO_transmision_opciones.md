# Preregistro: ¿las opciones dicen si la tensión de funding se transmite? (19-dic-2026, antes de calcular)

Pregunta de Mario: si las opciones no mejoran la previsión de la tensión, ¿mejoran al menos la de la transmisión?

- Muestra: días tensos con la regla P-065 (R2), jul-2021 a dic-2026 (unos 174). Secundarias: R1 y R3.
- Se transmite = la pata de bolsa de la cesta acaba a la baja de D a D+2 (principal). Secundarias: el diferencial de crédito BAA−10Y se amplía de D a D+2; el VIX sube de D a D+2.
- Señal, con el cierre de D−1 (la bolsa de D empieza en ese cierre, sin solape): opciones nerviosas = log(VIX/VIX3M) por encima de su mediana de las 250 sesiones anteriores.
- Hipótesis única (α 0,05, una cola, bootstrap por bloques de 20 sesiones): en los días tensos con opciones nerviosas hay más transmisión que en los días tensos con opciones tranquilas.
- Control obligatorio: la misma diferencia en los días de calma. Si es igual, es efecto de las opciones sobre la bolsa y no de la transmisión; se informa la diferencia de diferencias con su p.
- Exploratorio, sin decidir: cambio del VIX en 5 sesiones > 0, VIX9D > VIX, VVIX y SKEW sobre su mediana de 250.
- El histórico de transmisión ya se ha mirado sin opciones (funding.py); esta partición no. Si pasa, va al registro en vivo como pista; si no, las opciones quedan fuera también aquí.
