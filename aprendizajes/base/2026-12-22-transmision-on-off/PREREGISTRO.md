# Transmisión a on y a off, día por día (22-dic-2026)
Escrito antes de calcular. Mario quiere ver el domingo, para cada día, la probabilidad de que la liquidez se transmita como risk on y como risk off.

- **Unidad:** el día. Lado del día con la cesta v2.1: off = off o lateral bajista; on = on o lateral alcista; el resto, plano.
- **Tensión:** la definición única del motor (SOFR ≥ IORB y además ≥ +5 pb o subida ≥ +2 pb). **Ventana:** las 3 sesiones siguientes a un día tenso (cualquiera, no solo el primero: es lo que se sabe en vivo).
- **Grupos:** en ventana sin SRF ≥ 5 bn; en ventana con SRF ≥ 5 bn en el último día tenso (la Fed absorbe); fuera de ventana = normal.
- **Periodo:** desde el 11-dic-2025 (SRF sin tope), que es el que se usará; 2019 a dic-2025 al lado, para ver si se repite.
- **Encogido:** 20 días hacia lo normal. Intervalo por episodios.
- **Descriptivo, sin umbral de aprobado:** se enseña como provisional. No se prueban más grupos.
