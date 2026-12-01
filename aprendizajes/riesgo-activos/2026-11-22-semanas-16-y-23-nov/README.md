# Riesgo de caída por activo (S&P, Nasdaq, Russell): semanas 16 y 23-nov

Fecha: 2026-11-22 · id: `riesgo-activos-2026-11-22`

## Hallazgo
Método para la probabilidad de caída por activo: ½ prob. off del día + ½ frecuencia de caída con la volatilidad de 20 sesiones; ajuste a medias por estacionalidad (Thanksgiving). Sin histórico propio para inclinar un índice frente a otro por IA o working capital.

## Cifras
- Semana 23-nov (S&P/Nasdaq/Russell): lun 33/33/30 · mar 38/38/35 · mié 35/35/33 (PCE + PIB + 7Y) · jue cerrado (Thanksgiving) · vie 36/36/32
- Semana 16-nov: mié S&P 36 %, Nasdaq 27 %; jue Russell 44 %, Semis 44 %, Nasdaq 40 %

## Cuándo aplica
- Disparadores: ids —; texto ['Thanksgiving', 'Acción de Gracias', '\\bPCE\\b']
- Activos: S&P 500, Nasdaq 100, Russell 2000

## Fiabilidad y límites
baja: método propio, sin evaluación todavía

## Fuente
datos3.riesgo_activos de las semanas 16-nov y 23-nov y claude/contexto.md del proyecto.

Uso: solo contexto en el informe (sección «Precedentes»). No cambia probabilidades.
