# Si cae la IA, ¿cae más el Nasdaq que el Russell? (front end)

Fecha: 2026-11-25 · id: `ia-nasdaq-vs-russell-2026-11-25`

## Hallazgo
Un susto de la IA golpea primero al Nasdaq; si baja la rentabilidad del 2Y (front end), el Russell, endeudado a tipo variable, aguanta mejor. Falla si el susto llega al crédito: entonces el Russell suele caer más.

## Cifras
- Contraste: semana 16-nov Nasdaq −10,8 % frente a Russell −7,7 %
- Comprobación en vivo: QQQ/IWM baja + rentabilidad del 2Y baja + precio de HYG aguanta frente a IEI = rotación; ambos caen + HYG cae frente a IEI = estrés

## Cuándo aplica
- Disparadores: ids —; texto ['\\bIA\\b', 'inteligencia artificial', '\\bAI\\b', 'semiconductor', 'NVIDIA', 'Anthropic', 'OpenAI']
- Condición: solo si el miedo no llega al crédito (HY y CCC sin ampliar con fuerza)
- Activos: Nasdaq 100, Russell 2000, Treasury 2Y

## Fiabilidad y límites
baja: mecanismo explicado, sin estudio estadístico

## Fuente
Explicación al usuario del 25 y 26-nov (claude/contexto.md) y resultado de la semana 16-nov.

Uso: solo contexto en el informe (sección «Precedentes»). No cambia probabilidades.
