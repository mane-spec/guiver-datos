#!/usr/bin/env python3
"""Fase 2b (método M1, mecánico): P(sorpresa) con lo conocido antes × P(lado | sorpresa, contexto) = P(lado del día).
Desarrollo: walk-forward por años 2012-2021 (entrena con todo lo anterior). La reserva 2022-2026 NO se evalúa salvo con
--reserva, que solo se ejecuta una vez con el método congelado (ver PREREGISTRO_caso_a_caso.md).
Uso: python3 fase2_modelos.py [--reserva]"""
import csv, json, os, sys, math, random
import numpy as np
from sklearn.linear_model import LogisticRegression
AQUI = os.path.dirname(os.path.abspath(__file__))
RESERVA = "--reserva" in sys.argv
F = [r for r in csv.DictReader(open(os.path.join(AQUI, "fichas.csv")))]
def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None
ALC = ("on", "lateral alcista"); BAJ = ("off", "lateral bajista")
# rasgos previos (todos conocidos la víspera) para la sorpresa, fijados antes de mirar
RASGOS_SORPRESA = {
    "cpi": ["ipc_sub_mm_ult", "ipc_sub_3m_anual", "breakeven10_cambio_1m", "petroleo_1m_%", "dolar_1m_%", "salarios_ia"],
    "nfp": ["nominas_ult", "nominas_3m", "peticiones_4s_vs_13s_%", "encuesta_filadelfia_cambio_3m", "encuesta_empire_cambio_3m", "paro_cambio_3m"],
}
# contexto para la reacción (pocos ejes, como Mario: quién manda, ciclo de tipos, descuento, liquidez)
def ctx(r):
    infl = num(r.get("ipc_sub_ia")) or 0
    ciclo = r.get("ciclo_tipos") or "pausa"
    return [1.0 if infl >= 3 else 0.0, 1.0 if ciclo == "subida" else 0.0, 1.0 if ciclo == "bajada" else 0.0,
            max(-1.5, min(1.5, num(r.get("descuento_2a_menos_fed")) or 0)), 1.0 if (num(r.get("liquidez_neta_4s_%")) or 0) > 0 else 0.0]
def lado(r):
    c = r.get("_clase")
    return 1 if c in ALC else 0 if c in BAJ else None
def brier(p, y): return sum((a - b) ** 2 for a, b in zip(p, y)) / len(y)
def logit(X, y):
    if len(set(y)) < 2: return None
    return LogisticRegression(C=0.5, max_iter=2000).fit(np.array(X), np.array(y))
def matriz(filas, cols):
    med = {c: float(np.nanmedian([num(r.get(c)) if num(r.get(c)) is not None else np.nan for r in filas] or [0])) for c in cols}
    return lambda r: [num(r.get(c)) if num(r.get(c)) is not None else (med[c] if not math.isnan(med[c]) else 0.0) for c in cols]

def evaluar(tipo, años):
    filas = sorted([r for r in F if r["tipo"] == tipo and lado(r) is not None], key=lambda r: r["fecha"])
    res = {"p_comb": [], "p_base": [], "p_ctx_conocida": [], "y": [], "p_sorpresa": [], "y_sorpresa": [], "fechas": []}
    for a in años:
        tr = [r for r in filas if r["fecha"][:4] < str(a)]; te = [r for r in filas if r["fecha"][:4] == str(a)]
        if len(tr) < 30 or not te: continue
        base = sum(lado(r) for r in tr) / len(tr)
        # reacción: lado ~ sorpresa × contexto (sorpresa = signo real; en entreno se conoce)
        def xr(r, s): c = ctx(r); return [s] + c + [s * v for v in c]
        trs = [r for r in tr if num(r.get("_sorpresa")) is not None] if tipo != "fomc" else tr
        if tipo == "fomc":
            m_r = logit([ctx(r) for r in tr], [lado(r) for r in tr])
        else:
            m_r = logit([xr(r, 1 if num(r["_sorpresa"]) > 0 else -1) for r in trs], [lado(r) for r in trs])
        # sorpresa ~ rasgos previos
        m_s = None
        if tipo in RASGOS_SORPRESA:
            fx = matriz(trs, RASGOS_SORPRESA[tipo])
            m_s = logit([fx(r) for r in trs], [1 if num(r["_sorpresa"]) > 0 else 0 for r in trs])
        for r in te:
            y = lado(r)
            if tipo == "fomc":
                p = m_r.predict_proba([ctx(r)])[0][1] if m_r else base; pk = p; ps = None
            else:
                ps = m_s.predict_proba([fx(r)])[0][1] if m_s else 0.5
                pu = m_r.predict_proba([xr(r, 1)])[0][1] if m_r else base; pd_ = m_r.predict_proba([xr(r, -1)])[0][1] if m_r else base
                p = ps * pu + (1 - ps) * pd_
                s = num(r.get("_sorpresa")); pk = (pu if s > 0 else pd_) if s is not None else p
                if s is not None: res["p_sorpresa"].append(ps); res["y_sorpresa"].append(1 if s > 0 else 0)
            res["p_comb"].append(p); res["p_base"].append(base); res["p_ctx_conocida"].append(pk); res["y"].append(y); res["fechas"].append(r["fecha"])
    return res

def resumen(res, n_boot=2000):
    y = res["y"]; n = len(y)
    if n == 0: return {}
    out = {"n": n, "brier_base": round(brier(res["p_base"], y), 4), "brier_dia": round(brier(res["p_comb"], y), 4),
           "brier_si_se_conociera_la_sorpresa": round(brier(res["p_ctx_conocida"], y), 4),
           "acierto_lado_dia_%": round(100 * sum((p >= 0.5) == bool(v) for p, v in zip(res["p_comb"], y)) / n, 1),
           "acierto_siempre_mayoritario_%": round(100 * max(sum(y), n - sum(y)) / n, 1),
           "acierto_con_sorpresa_conocida_%": round(100 * sum((p >= 0.5) == bool(v) for p, v in zip(res["p_ctx_conocida"], y)) / n, 1)}
    if res["y_sorpresa"]:
        ys = res["y_sorpresa"]; out["sorpresa_n"] = len(ys)
        out["sorpresa_brier_modelo"] = round(brier(res["p_sorpresa"], ys), 4)
        out["sorpresa_brier_50"] = round(brier([0.5] * len(ys), ys), 4)
        out["sorpresa_acierto_%"] = round(100 * sum((p >= 0.5) == bool(v) for p, v in zip(res["p_sorpresa"], ys)) / len(ys), 1)
    # bootstrap por meses de la mejora del Brier del día frente a la base
    meses = sorted({f[:7] for f in res["fechas"]}); idx = {m: [i for i, f in enumerate(res["fechas"]) if f[:7] == m] for m in meses}
    rnd = random.Random(1); difs = []
    for _ in range(n_boot):
        ii = [i for m in (rnd.choice(meses) for _ in meses) for i in idx[m]]
        difs.append(sum((res["p_comb"][i] - y[i]) ** 2 - (res["p_base"][i] - y[i]) ** 2 for i in ii) / len(ii))
    difs.sort(); out["mejora_brier_IC95"] = [round(difs[int(0.025 * n_boot)], 4), round(difs[int(0.975 * n_boot)], 4)]
    out["p_mejora"] = round(sum(d >= 0 for d in difs) / n_boot, 4)
    return out

def main():
    años = range(2022, 2027) if RESERVA else range(2012, 2022)
    out = {"tramo": "reserva 2022-2026" if RESERVA else "desarrollo 2012-2021 (walk-forward)"}
    for t in ("cpi", "nfp", "fomc"): out[t] = resumen(evaluar(t, años))
    nombre = "fase2_resultados_reserva.json" if RESERVA else "fase2_resultados_desarrollo.json"
    json.dump(out, open(os.path.join(AQUI, nombre), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__": main()
