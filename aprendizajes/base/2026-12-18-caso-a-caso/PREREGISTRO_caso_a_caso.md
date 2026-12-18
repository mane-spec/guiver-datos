# Preregistro (18-dic-2026, antes de construir datos ni mirar resultados): lectura del contexto caso por caso

Petición de Mario: reconstruir, para cada dato macro histórico, el contexto completo que había antes (PMIs, empleo, inflación,
actividad, consumo, tipos y lo que se descontaba, macro global, geopolítica, liquidez) y medir qué día, qué lado y con qué
probabilidad. Diseño aprobado por el consejo 14.

## Resultado que se mide
- Etiqueta v2.1 del día del evento (congelada). Dos niveles: lado amplio (alcista = on + lateral alcista; bajista = off +
  lateral bajista; plano aparte) y día fuerte (on / off).
- Eventos: IPC, empleo (Employment Situation) y FOMC programados, 2007–2026 (calendario oficial ya depurado).
  Se pueden añadir ventas minoristas e ISM/encuestas regionales como eventos solo si tienen fechas oficiales de publicación.

## Información permitida (sin mirar el futuro)
- Todo dato macro, en su valor de **primera publicación o el último conocido la víspera** (ALFRED / Real-Time Data Set de la
  Fed de Filadelfia). Si una serie no tiene vintages (encuestas regionales, GPR, EPU), se declara como posible fuga leve.
- Mercados: cierre de la víspera.

## Preguntas (se puntúan por separado y juntas)
1. **P(sorpresa)**: ¿sale el dato por encima o por debajo de lo esperado? «Esperado» = sustituto del consenso, calculado solo
   con lo conocido antes (tendencia de primeras publicaciones, peticiones de paro, encuestas regionales, nowcast de Cleveland si
   tiene histórico por fecha). La sorpresa real = dato publicado − ese esperado.
2. **P(lado | sorpresa, contexto)**: tabla de escenarios por contexto.
3. **P(lado del día)** = combinación de 1 y 2. Esto es lo que pide Mario: qué día, qué lado, qué probabilidad.

## Métodos (todos congelados antes de mirar la prueba)
- M1 mecánico: reglas y modelos simples (logística con pocos ejes) entrenados con datos hasta el año anterior (walk-forward).
- M2 lectura caso por caso con agentes de IA: ficha por evento sin fechas ni nombres, niveles en percentiles de los 10 años
  anteriores y variaciones. **Prueba de fuga**: otro agente intenta adivinar el año; si acierta ±1 año en más del 30 % de una
  muestra, se quitan campos hasta que deje de acertar. Cada ficha la leen 3 agentes; vale la mediana. La lectura sigue el
  procedimiento de Mario (contexto macro → qué descuenta el mercado → escenarios → probabilidad).
- M3 los informes antiguos de Mario (si los manda): se extrae cada previsión con su fecha y se puntúa igual.
- En vivo: desde el próximo evento, M1 y M2 dejan su previsión registrada antes del dato.

## Cómo se juzga
- Reserva **2022–2026**, que no se mira hasta el final y se evalúa una sola vez. Desarrollo con 2007–2021.
- Probabilidades: Brier y calibración. Bases: «siempre alcista» y frecuencia de clases por tipo de evento.
- Acierto de lado: binomial unilateral frente a la base del tipo de evento.
- Umbral **p < 0,003** (más de 15 pruebas ya hechas en el proyecto). Bootstrap por bloques de meses para los intervalos.
- Se informa por tipo de evento. Se dice de antemano: con unos 50–60 eventos por tipo en la reserva solo se detectan ventajas
  grandes (≈15 puntos). Un «no significativo» no demuestra que el método no funcione.
- Los eventos posteriores a junio de 2026 (fuera del conocimiento del modelo) se informan aparte como la parte más limpia de M2.
