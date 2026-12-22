"""Datos comunes: reusa regimen.py. B = carpeta aprendizajes/base."""
import sys, io, contextlib
B = sys.argv[1].rstrip('/') + '/'
_s = open(B + '2026-12-21-tension-regimen-nuevo/regimen.py').read().split("def fila(d)")[0].replace("B = sys.argv[1].rstrip('/') + '/'", "")
with contextlib.redirect_stdout(io.StringIO()): exec(_s)
T = (sp >= 0).where(sp.notna(), False).astype(bool)
fomc = pd.Series(idx.isin(list(fx)), index=idx)
prev = T.shift(1, fill_value=False)
ep = (T & ~prev).cumsum()                                  # número de episodio
alivio = ~T & prev & sp.notna()                            # primer SOFR < IORB tras tensión
cola = (p99 - sofr) * 100
pico = T & prev & (sp.diff() < 0) & (cola.diff() < 0)      # sigue tensa pero ceden SOFR y cola
pico = pico & ~pico.groupby(ep).cumsum().shift(1).where(prev, 0).fillna(0).astype(bool)  # el primero del episodio
CORTE = pd.Timestamp('2025-12-11')
