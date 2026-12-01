# Aprendizajes · base de eventos especiales (fase 7)

Aquí se guarda cada estudio puntual que el usuario pide (una IPO grande, la NFP en ciclo de subidas, las actas del FOMC, un susto de la IA…): qué se miró, con qué datos, qué salió y con qué límites.

Cada semana, después de la Parte 3, el orquestador ejecuta `sistema/precedentes.py`. El script mira los eventos de la semana objetivo (`datos3.json`) y busca en `indice.json` los estudios que se parecen. Lo que encuentra va a `precedentes.json` de la semana y a la sección «Precedentes» del informe final.

## Reglas
1. **Un estudio, una carpeta:** `aprendizajes/<tema>/<AAAA-MM-DD>-<nombre>/README.md`, con pregunta, datos, método, resultado, límites y fuente.
2. **Índice obligatorio:** cada estudio tiene su entrada en `indice.json`, con sus `disparadores`: ids del catálogo del motor y/o expresiones que se buscan en el texto de los eventos. Sin entrada en el índice, el sistema no lo encuentra.
3. **Nada toca el motor.** Los precedentes son contexto: no cambian las probabilidades principales ni el riesgo por activo mientras el método esté congelado (revisión hacia el 20-dic-2026). Si un estudio debe pasar a puntuar, se propone en registro/propuestas.md y decide el usuario.
4. **Honestidad sobre los datos:** si un estudio se reconstruyó desde otros documentos o le faltan los datos de cálculo, se dice en su README y en el campo `fiabilidad` del índice.
5. Un cambio en esta carpeta pasa los tests (`sistema/comprobar.py`) y solo llega al informe cuando se mueve la marca «vigente».
