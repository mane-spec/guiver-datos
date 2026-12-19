# Datos de repo y fails de REPORTES POR PARTES

Todo sale de los archivos semanales del proyecto. No se ha descargado nada nuevo.

## Archivos
- `1_repo_diario.csv`: SOFR (con p99 y volumen), EFFR, TGCR, BGCR, IORB, ON RRP y SRF por sesión, del 9-nov al 11-dic de 2026. Diferenciales en pb frente al IORB vigente (3,90 hasta el 9-dic, 4,15 desde el 10-dic).
- `2_fails_semanal.csv`: fails de primary dealers (OFR, FR 2004), semanales del 14-oct al 2-dic. Treasuries y total, a entregar (FTD) y a recibir (FTR), en millones de USD.
- `3_reservas_semanal.csv`: reservas (WRESBAL), del 28-oct al 9-dic.

## Regla de día tenso (la del informe)
`tenso_regla_informe` = SOFR ≥ IORB **y** TGCR ≥ IORB. Si falta TGCR (27-nov), cuenta el SRF ≥ 1 bn.
Resultado: 10 sesiones tensas de 22, que son el 16 y 17-nov y del 23-nov al 3-dic. Coincide con lo que dicen los informes.

## Límites
- La muestra es corta: 22 sesiones de repo y 8 semanas de fails. Las tasas base (13,6 % un día cualquiera, 49 % con liquidación de cupones y 41 % en fin o inicio de mes) necesitan un histórico largo que no está en el proyecto. Para eso hay que bajar las series completas del NY Fed (API rates y rp) y de la OFR.
- Los fails son semanales (miércoles). Para medir la transmisión día a día, la capa de fails solo puede usarse con retardo de una semana.
- 27-nov: no hay TGCR/BGCR en el proyecto. 11-dic: los tipos estaban PENDING (T+1). Del 14 al 18-dic no hay datos (falta el informe de este fin de semana).
- Fails del 28-oct: CONFLICT entre la OFR y el NY Fed. Manda la OFR.
- Agosto y septiembre: hay fails sueltos en `semanas/2026-12-07/notas/parte3/p3.A.csv`, pero no están incluidos aquí.
