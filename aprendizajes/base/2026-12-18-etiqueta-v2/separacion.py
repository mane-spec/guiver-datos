#!/usr/bin/env python3
"""¿El motor final separa los días? (pregunta del usuario, 18-dic-2026). Validación hacia delante 2016–2026 del motor final
(motor 7 v2.1 + VIX9D/VIX). Mide: rango de P(on) y P(off) por día; días por tramos de P(off)/P(on) y lo que pasó de verdad;
los 5 estados (laterales incluidos) por quintiles de P(día fuerte); y frente a la frecuencia."""
import json, os, numpy as np
from collections import Counter
import motor7_v21 as M, paso7_bloques as P
AQUI = os.path.dirname(os.path.abspath(__file__))
VARS = ['vix_log','vix_pctl','vix_term','lunes','viernes','inicio_mes','fin_mes','empleo','h1','h2','h3','h4','h5','vix9d_vix']
dias, vix, v3 = M.cargar(); fs = P.ampliar([r for r in M.pares(dias, vix, v3) if r["fecha"][:4] >= "2007"])
fs = [r for r in fs if r["fecha"] >= "2011-01-10" and r["x"]["vix9d_vix"] is not None]
T, Pm, pf = P.hacia_delante(fs, VARS)
cl = np.array([r["clase"] for r in T]); out = {"dias": len(T)}
def reparto(m): 
    c = Counter(cl[m]); n = int(m.sum()); return {"n": n, **{k: round(100 * c[k] / max(1, n), 1) for k in M.CLASES}}
out["P_off_rango_%"] = [round(100 * float(np.percentile(Pm[:, 4], q)), 1) for q in (0, 10, 50, 90, 100)]
out["P_on_rango_%"] = [round(100 * float(np.percentile(Pm[:, 0], q)), 1) for q in (0, 10, 50, 90, 100)]
out["todos"] = reparto(np.ones(len(T), bool))
ix = np.argsort(pf); q = len(ix) // 5
out["por_quintil_P_fuerte"] = []
for i in range(5):
    sel = np.zeros(len(T), bool); sel[ix[i*q:(i+1)*q if i < 4 else None]] = True
    out["por_quintil_P_fuerte"].append({"P_fuerte_media_%": round(100 * float(pf[sel].mean()), 1), "P_off_media_%": round(100 * float(Pm[sel, 4].mean()), 1),
                                        "P_on_media_%": round(100 * float(Pm[sel, 0].mean()), 1), "real": reparto(sel)})
d = len(ix) // 10; sel = np.zeros(len(T), bool); sel[ix[-d:]] = True
out["decil_alto"] = {"P_off_%": round(100 * float(Pm[sel, 4].mean()), 1), "P_on_%": round(100 * float(Pm[sel, 0].mean()), 1), "real": reparto(sel)}
sel = np.zeros(len(T), bool); sel[ix[:d]] = True
out["decil_bajo"] = {"P_off_%": round(100 * float(Pm[sel, 4].mean()), 1), "P_on_%": round(100 * float(Pm[sel, 0].mean()), 1), "real": reparto(sel)}
# dirección con laterales: lado alcista = on + lateral alcista; bajista = off + lateral bajista
alc = np.isin(cl, ["on", "lateral alcista"]); baj = np.isin(cl, ["off", "lateral bajista"])
pa, pb = Pm[:, 0] + Pm[:, 1], Pm[:, 4] + Pm[:, 3]
m = alc | baj; acierto = np.mean((pa > pb)[m] == alc[m])
out["direccion_con_laterales"] = {"dias_con_direccion": int(m.sum()), "acierto_%": round(100 * float(acierto), 1), "siempre_alcista_%": round(100 * float(alc[m].mean()), 1)}
json.dump(out, open(os.path.join(AQUI, "separacion.json"), "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
