#!/usr/bin/env python3
"""¿Predice el contexto previo si el dato sale por encima o por debajo del CONSENSO? Y combinado con el árbol de escenarios,
¿da P(lado del día) antes del dato mejor que la base? Construcción 2006-2018, prueba 2019-2025 (una vez)."""
import csv, json, os, math
import numpy as np
from sklearn.linear_model import LogisticRegression
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, "..")
L = {(r["fecha"], r["tipo"]): r for r in csv.DictReader(open(os.path.join(AQUI, "biblioteca.csv")))}
F = {(r["fecha"], r["tipo"]): r for r in csv.DictReader(open(os.path.join(B, "2026-12-18-caso-a-caso", "fichas.csv")))}
ALC = ("on", "lateral alcista")
def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None
RASGOS = {"cpi": ["ipc_sub_mm_ult", "ipc_sub_3m_anual", "breakeven10_cambio_1m", "petroleo_1m_%", "dolar_1m_%", "2a_cambio_20s", "descuento_2a_menos_fed"],
          "nfp": ["nominas_ult", "nominas_3m", "paro_cambio_3m", "encuesta_filadelfia_cambio_3m", "encuesta_empire_cambio_3m", "2a_cambio_20s", "nasdaq_1m_%"]}
CTX = {"que_manda": ["inflacion", "crecimiento"], "descontado": ["subidas", "recortes"], "macro_global": ["recesion", "expansion"], "riesgo_de_fondo": ["miedo"]}
def X(k, t):
    f, l = F.get(k, {}), L[k]
    v = [num(f.get(c)) for c in RASGOS[t]] + [1.0 if l[c] == val else 0.0 for c, vs in CTX.items() for val in vs]
    if t == "cpi" and l.get("consenso") not in (None, ""): v.append(float(l["consenso"]))
    if t == "nfp" and l.get("consenso") not in (None, ""): v.append(float(l["consenso"]) / 100)
    return v
def binom_p(k, n, q): return sum(math.comb(n, j) * q ** j * (1 - q) ** (n - j) for j in range(k, n + 1))
out = {}
for t in ("cpi", "nfp"):
    ks = sorted(k for k in L if k[1] == t and L[k]["sorpresa"] in ("caliente", "frio") and k in F)
    tr = [k for k in ks if k[0] < "2019"]; te = [k for k in ks if "2019" <= k[0] < "2026"]
    def mat(ks_):
        M = np.array([X(k, t) for k in ks_], dtype=float); return M
    Mtr = mat(tr); med = np.nanmedian(Mtr, axis=0); med = np.where(np.isnan(med), 0, med)
    def fill(M): M = M.copy(); i = np.where(np.isnan(M)); M[i] = np.take(med, i[1]); return M
    mu, sd = fill(Mtr).mean(0), fill(Mtr).std(0) + 1e-9
    ytr = np.array([L[k]["sorpresa"] == "caliente" for k in tr]); yte = np.array([L[k]["sorpresa"] == "caliente" for k in te])
    m = LogisticRegression(C=0.3, max_iter=3000).fit((fill(Mtr) - mu) / sd, ytr)
    pte = m.predict_proba((fill(mat(te)) - mu) / sd)[:, 1]; base = ytr.mean()
    acc = int(((pte >= 0.5) == yte).sum()); n = len(yte); maj = int(max(yte.sum(), n - yte.sum()))
    r = {"n_prueba": n, "sorpresa_acierto": f"{acc}/{n}", "mayoritaria": f"{maj}/{n}",
         "brier_modelo": round(float(((pte - yte) ** 2).mean()), 4), "brier_base": round(float(((base - yte) ** 2).mean()), 4),
         "p_vs_mayoritaria": round(binom_p(acc, n, maj / n), 3)}
    # combinación con el árbol de escenarios de cada caso (si_caliente/si_frio): P(alcista) antes del dato
    ys, pc, pb = [], [], []
    base_alc = np.mean([L[k]["clase"] in ALC for k in tr if L[k]["clase"] and L[k]["clase"] != "plano"])
    for k, p in zip(te, pte):
        l = L[k]
        if not l["clase"] or l["clase"] == "plano": continue
        lado = lambda s: 0.7 if s == "on" else 0.3 if s == "off" else base_alc
        pa = p * lado(l["si_caliente"]) + (1 - p) * lado(l["si_frio"])
        ys.append(l["clase"] in ALC); pc.append(pa); pb.append(base_alc)
    ys, pc, pb = map(np.array, (ys, pc, pb))
    r["dia_n"] = int(len(ys)); r["dia_brier_combinado"] = round(float(((pc - ys) ** 2).mean()), 4); r["dia_brier_base"] = round(float(((pb - ys) ** 2).mean()), 4)
    r["dia_rango_p_alcista"] = [round(float(pc.min()), 2), round(float(pc.max()), 2)]
    out[t] = r
json.dump(out, open(os.path.join(AQUI, "prever_sorpresa_resultados.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
