# NFP en ciclo de subidas: ¿una NFP floja es risk-on?

Fecha: 2026-11-29 · id: `nfp-ciclo-subidas-2026-11-29`

## Hallazgo
En ciclo de subidas, una NFP más baja que la anterior NO suele ser risk-on: el S&P cae de media el día del dato. La víspera (normalmente jueves) es la sesión más floja de la semana.

## Cifras
- NFP < anterior (n=37): S&P −0,34 % de media; 35 % de días ≤ −0,5 %; 2Y −0,6 pb (baja solo el 46 % de las veces)
- NFP ≥ anterior (n=25): S&P +0,37 %; 16 % de días ≤ −0,5 %; 2Y +5,2 pb
- Víspera en ciclo de subidas (n=62): S&P −0,26 % de media, 31 % de días ≤ −0,5 %
- Semana completa (previa + día NFP): −0,49 % con NFP floja, +0,28 % con fuerte; la semana previa no anticipa el dato (corr −0,05)

## Cuándo aplica
- Disparadores: ids —; texto ['Employment Situation', '\\bNFP\\b', 'nóminas no agrícolas', 'Nonfarm']; también la víspera
- Condición: solo aplica en ciclo de subidas (proxy: FedWatch con sesgo hawkish)
- Activos: S&P 500, Treasury 2Y

## Fiabilidad y límites
media: 111 publicaciones 2016–2026 sin covid; datos revisados (no primera lectura); sin consenso histórico; muestra pequeña

## Fuente
Estudio del 29-nov (FRED: PAYEMS, DGS2, SP500, NASDAQ100, DFEDTARU). Estudio completo en estudio_original.md. Scripts (1_dia.py, 2_regimen.py, 3_semana.py) y datos de FRED en esta carpeta, recuperados el 1-dic del parche aprendizajes-2026-11-29.patch; al reejecutarlos dan las mismas cifras.

Uso: solo contexto en el informe (sección «Precedentes»). No cambia probabilidades.
