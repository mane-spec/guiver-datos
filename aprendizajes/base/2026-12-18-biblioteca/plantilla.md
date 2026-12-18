Biblioteca histórica caso por caso. Para cada evento de tu lista (fecha AAAA-MM-DD y tipo: cpi = IPC de EE. UU., nfp = informe de empleo, fomc = decisión de la Fed), rellena con tu conocimiento histórico del CONTEXTO DE LA VÍSPERA. No describas qué hizo el mercado ese día ni después (eso lo pone otro proceso con datos). Si no sabes algo, pon null; no inventes cifras.

Campos (valores cerrados donde se indica):
- "real": cifra publicada ese día tal como salió (cpi: IPC subyacente m/m en %; nfp: nóminas en miles; fomc: cambio del tipo en pb). null si no la sabes.
- "consenso": previsión de consenso de analistas para esa cifra (mismas unidades). null si no la sabes.
- "confianza_consenso": "alta" | "media" | "baja"
- "descontado": lo que el mercado descontaba para la Fed en los próximos 3 meses: "subidas" | "nada" | "recortes"
- "que_manda": qué preocupaba más al mercado esa semana: "inflacion" | "crecimiento" | "estabilidad_financiera" | "mixto"
- "geopolitica": "calma" | "tension" | "shock"
- "macro_global": "expansion" | "desaceleracion" | "recesion" | "recuperacion"
- "liquidez": "abundante" | "normal" | "escasa"
- "riesgo_de_fondo": "complacencia" | "normal" | "miedo"
- "importancia": peso del dato esa semana: "alta" | "media" | "baja"
- "si_caliente": lado del riesgo que un analista de la época esperaría si el dato sale por encima del consenso (fomc: más duro): "on" | "off" | "neutro"
- "si_frio": lo mismo si sale por debajo (fomc: más blando)
- "nota": 1-2 frases de contexto de esa semana (temas, eventos)
Escribe un JSON {"AAAA-MM-DD|tipo": {campos...}, ...} en el archivo que se te indique.
