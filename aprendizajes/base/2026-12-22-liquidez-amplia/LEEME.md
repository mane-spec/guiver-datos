# Previsión de la liquidez entera, capa por capa (22-dic-2026)
- **Capas (regla del marcador, 7 semanas):** crédito falla 5 de 7 (la lectura se da la vuelta cada semana); XEURBI, cash/settlements y MOVE no fallan; FedWatch siempre a medias.
- **Conjunto diario (32 días, 10 con estrés, todos por funding):** señal P-065 8/12 avisos y AUC 0,81; línea on/off 7/11 y 0,79; v6.9 8/16 y 0,72; v6.10 0/3 y 0,37 (sus porcentajes ya no llevan la liquidez, por diseño).
- **Historia semanal:** el funding persiste (58 % frente a 23 %); el crédito, el MOVE y el 2 años casi nada.
- **Pista fuera del preregistro (3 cruces mirados):** crédito +15 pb en la semana → algún día tenso de funding la siguiente 13/22 frente a 42/131 (p 0,015 sin corregir). Por años 1/4, 4/9 y 8/9: depende de 2026. `credito_funding.py`.
- El 2 años sustituye a FedWatch a diario. Los datos semanales del informe y el MOVE no están en el repositorio.
