Biblioteca histórica caso por caso (ampliación: ISM manufacturero y ventas minoristas de EE. UU.). Para cada mes de tu rango y para cada uno de los dos datos, rellena con tu conocimiento histórico el CONTEXTO DE LA VÍSPERA. No describas qué hizo el mercado ese día ni después: eso lo pone otro proceso con datos. Si no sabes algo, pon null; no inventes cifras.

Datos:
- "ism": ISM manufacturero (PMI), publicado normalmente el primer día hábil del mes a las 10:00 de Nueva York. La cifra es el índice (por ejemplo 52.3).
- "ventas": ventas minoristas avanzadas de EE. UU. (Census), publicadas a las 8:30 de Nueva York hacia mediados de mes. La cifra es el cambio m/m del total en %.

Clave: "AAAA-MM-DD|ism" o "AAAA-MM-DD|ventas", con la FECHA REAL DE PUBLICACIÓN. Si no estás seguro del día exacto, pon tu mejor estimación y en "fecha_segura" pon false.

Campos (valores cerrados donde se indica):
- "real", "consenso": cifra publicada y consenso de analistas, en las mismas unidades. null si no lo sabes.
- "fecha_segura": true | false
- "confianza_consenso": "alta" | "media" | "baja"
- "descontado": lo que el mercado descontaba para la Fed en los próximos 3 meses: "subidas" | "nada" | "recortes"
- "que_manda": qué preocupaba más al mercado esa semana: "inflacion" | "crecimiento" | "estabilidad_financiera" | "mixto"
- "geopolitica": "calma" | "tension" | "shock"
- "macro_global": "expansion" | "desaceleracion" | "recesion" | "recuperacion"
- "liquidez": "abundante" | "normal" | "escasa"
- "riesgo_de_fondo": "complacencia" | "normal" | "miedo"
- "importancia": peso del dato esa semana: "alta" | "media" | "baja"
- "si_caliente": lado del riesgo que un analista de la época esperaría si el dato sale por encima del consenso: "on" | "off" | "neutro"
- "si_frio": lo mismo si sale por debajo
- "nota": 1 frase de contexto de esa semana

Escribe un JSON {"AAAA-MM-DD|tipo": {campos...}, ...} en el archivo que se te indique y comprueba que es JSON válido.
