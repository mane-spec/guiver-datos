# Fuentes nuevas para el lado on/off (19-dic-2026)

Preregistro escrito antes de ver datos: PREREGISTRO_fuentes_nuevas.md. Prueba: fuentes_nuevas.py, resultados en resultados_fuentes_nuevas.json.

Etiqueta v2.1, día completo, lado = signo de la nota. Walk-forward anual con ventana de 6 años; umbral 0,05/18. Modos: víspera y domingo.

| Fuente | Periodo | Resultado |
|---|---|---|
| CFTC TFF (dinero apalancado S&P, Nasdaq, JPY, AUD, VIX; gestoras S&P), nivel y cambio semanal, desplazado a la publicación | 2012–2026 | Ninguna mejora; acierto 53,4–54,9 % frente a 54,7–54,9 % de la constante. Todas juntas peor (51,3 %, p 0,99). |
| Cboe put/call (total, acciones, índices, VIX), media 5 días | 2012–2019 (Cboe deja de publicar el CSV en oct-2019) | Ninguna mejora (pc_total p 0,44); todas juntas peor (p 0,97). |
| GDELT (tono de noticias) | — | Descarga incompleta por límite de peticiones (HTTP 429). No probado. |

Conclusión: el posicionamiento y el put/call públicos no anticipan el lado del día.
