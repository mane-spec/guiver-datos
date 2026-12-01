# Día de actas del FOMC según el repricing del 2Y desde la reunión

Fecha: 2026-11-15 · id: `actas-repricing-2y-2026-11-15`

## Hallazgo
Sin más información el día de actas es algo alcista. Con el 2Y ≥ +10 pb desde la reunión, el S&P cierra risk-off más a menudo; con el 2Y ≤ −10 pb, risk-on.

## Cifras
- Día de actas sin filtro: S&P off 15 % frente a 21 % de un día cualquiera (85 actas 2016–2026)
- 2Y ≥ +10 pb desde la reunión: S&P risk-off 32 % (Nasdaq 18 %)
- 2Y ≤ −10 pb: risk-on 46 % (S&P) y 60 % (Nasdaq); correlación Δ2Y–retorno −0,29 / −0,32 (p < 0,03)

## Cuándo aplica
- Disparadores: ids ['actas_repricing_hawkish', 'actas_repricing_dovish']; texto ['\\bactas\\b', 'FOMC minutes', '\\bminutes\\b']
- Activos: S&P 500, Nasdaq 100

## Fiabilidad y límites
media: 85 actas; estudio completo en registro/estudio-actas-2026-11-15.md del proyecto

## Relación con el motor
ya puntúa en el motor desde P-035 (v6.7): actas_repricing_hawkish off +1, actas_repricing_dovish on +2

## Fuente
registro/estudio-actas-2026-11-15.md del proyecto (estudio completo) y P-035 en registro/propuestas.md.

Uso: solo contexto en el informe (sección «Precedentes»). No cambia probabilidades.
