#!/usr/bin/env python3
"""Prueba por horizonte (revisión del método, 18-dic-2026).

PROTOCOLO FIJADO ANTES DE MIRAR RESULTADOS (consejo del 18-dic; no se cambia después):
1. Situación real del informe: se escribe el domingo con lo publicado hasta entonces y predice los días hábiles de la
   semana siguiente. h = posición del día en esa semana (1 = primer día hábil, normalmente el lunes, que se informa aparte).
2. Retrasos de publicación respetados: el HY (OAS y rentabilidad) y el SOFR del viernes no están publicados el domingo →
   se usa el último dato hasta el jueves; dólar amplio de la Fed con 7 días; NFCI 5; STLFSI 6; TGA semanal 1.
   Cierres de mercado del viernes (VIX, VIX 3M, S&P, Treasuries, WTI, ON RRP) sí se conocen.
3. Calendario del día objetivo (día de la semana, inicio/fin de mes, FOMC, CPI, empleo, subasta larga) y h como variables.
4. Modelos comparados (definidos aquí, sin elegir después):
   - base: frecuencia pasada de on/neu/off (y de sube/baja)
   - referencia «VIX + calendario»: logística en dos pasos solo con VIX (nivel, percentil 1 año, VIX/VIX3M) + calendario + h
   - logística en dos pasos con VIX + crédito + calendario + eventos + h
   - boosting en dos pasos con todas las variables + h
   - combinado = media de las dos anteriores
5. Validación hacia delante por mes del día objetivo desde ene-2025 (solo se entrena con días objetivo anteriores al mes).
6. Incertidumbre: bootstrap por semanas (2 000 remuestreos), intervalo del 90 % de la diferencia de RPS y de Brier con laterales
   frente a la referencia, y de la dirección con laterales frente a «siempre sube».
7. Reglas de decisión: un modelo aporta en el horizonte h si su RPS es menor que el de la referencia y el intervalo de la
   diferencia queda por debajo de 0. El lado aporta si la dirección supera a «siempre sube» con el intervalo por encima de 0.
Uso: python3 modelo4.py
"""
import json, math, os, sys, datetime as dt
from collections import Counter, defaultdict
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import modelo2 as m2
import modelo3 as m3

dias = [r for r in m2.dias]
idx = {r["fecha"]: i for i, r in enumerate(dias)}
def semana(f): d = dt.date.fromisoformat(f); return (d - dt.timedelta(days=d.weekday())).isoformat()
por_semana = defaultdict(list)
for r in dias: por_semana[semana(r["fecha"])].append(r)
semanas = sorted(por_semana)

def previo_habil(f):
    i = idx.get(f); return dias[i - 1]["fecha"] if i else None

def variables_corte(c):
    """Variables conocidas el domingo tras el último día hábil c de la semana."""
    v, cj = c, previo_habil(c) or c          # cj: último día con HY/SOFR publicados el domingo
    vix, v3m = m2.valor("VIXCLS", v), m2.valor("VXVCLS", v)
    if vix is None: return None
    hist = [m2.S["VIXCLS"][k] for k in m2.K["VIXCLS"] if k <= v][-252:]
    caso, do = m2.caso_hy(cj)
    so, io = m2.valor("SOFR", cj), m2.valor("IORB", cj)
    tga, tga4 = m2.valor("WTREGEN", v, 0, 1), m2.valor("WTREGEN", v, 4, 1)
    rrp = m2.valor("RRPONTSYD", v)
    j = m2.bisect.bisect_right(m2.spx_k, v) - 1
    rets = [(m2.S["SP500"][m2.spx_k[k]] / m2.S["SP500"][m2.spx_k[k - 1]] - 1) for k in range(max(1, j - 9), j + 1)]
    rv10 = float(np.std(rets, ddof=1) * math.sqrt(252) * 100) if len(rets) >= 5 else None
    usd_a, usd_b = m2.valor("DTWEXBGS", v, 5, 7), m2.valor("DTWEXBGS", v, 0, 7)
    ultimo = dias[idx[c]]
    x = {"vix_log": math.log(vix), "vix_pctl_1a": sum(1 for h in hist if h <= vix) / len(hist), "vix_5d": m2.cambio("VIXCLS", v, 5, True),
         "vix_term": vix / v3m if v3m else None, "rv10": rv10, "vrp": vix - rv10 if rv10 is not None else None,
         "hy_oas_5d": do, "hy_amp_mala": caso == "amp_mala", "hy_amp_benigna": caso == "amp_benigna",
         "hy_est_bueno": caso == "est_bueno", "hy_est_malo": caso == "est_malo",
         "sofr_iorb_pb": (so - io) * 100 if so is not None and io is not None else None,
         "rrp_log": math.log(1 + rrp) if rrp is not None else None,
         "tga_4s_bn": (tga - tga4) / 1000 if tga is not None and tga4 is not None else None,
         "d2y_5d": m2.cambio("DGS2", v), "d10y_5d": m2.cambio("DGS10", v), "curva": m2.valor("T10Y2Y", v),
         "wti_5d": m2.cambio("DCOILWTICO", v, 5, True), "usd_5d": (usd_b / usd_a - 1) * 100 if usd_a and usd_b else None,
         "spx_ult": m2.num(ultimo["spx_pct"]), "spx_ult_abs": abs(m2.num(ultimo["spx_pct"]) or 0), "spx_5d": m2.cambio("SP500", v, 5, True),
         "nfci": m2.valor("NFCI", v, 0, 5), "stlfsi": m2.valor("STLFSI4", v, 0, 6)}
    return {k: (float(val) if val is not None else None) for k, val in x.items()}

filas = []
for w0, w1 in zip(semanas, semanas[1:]):
    c = por_semana[w0][-1]["fecha"]
    xc = variables_corte(c)
    if xc is None: continue
    obj = por_semana[w1]
    for h, r in enumerate(obj, start=1):
        if r["resultado"] == "nc": continue
        f = r["fecha"]; d = dt.date.fromisoformat(f); i = idx[f]
        x = dict(xc)
        x.update({f"h{k}": float(h == k) for k in range(1, 6)})
        x.update({"lunes": float(d.weekday() == 0), "viernes": float(d.weekday() == 4),
                  "inicio_mes": float(i > 0 and dias[i - 1]["fecha"][:7] != f[:7]),
                  "fin_mes": float(i + 1 < len(dias) and dias[i + 1]["fecha"][:7] != f[:7]),
                  "fomc": float(f in m3.FOMC), "cpi": float(f in m3.CPI), "nfp": float(f in m3.NFP), "subasta_larga": float(f in m3.LARGAS)})
        ld = 1 if (r["resultado"] == "on" or r["tramo"] == "lateral alcista") else 0 if (r["resultado"] == "off" or r["tramo"] == "lateral bajista") else None
        filas.append({"fecha": f, "semana": w1, "h": h, "res": r["resultado"], "tramo": r["tramo"], "lado": ld, "x": x})

H = [f"h{k}" for k in range(1, 6)]
CAL = ["lunes", "viernes", "inicio_mes", "fin_mes", "fomc", "cpi", "nfp", "subasta_larga"] + H
REF = ["vix_log", "vix_pctl_1a", "vix_term"] + CAL
VCC = ["vix_log", "vix_pctl_1a", "vix_5d", "vix_term", "rv10", "vrp", "hy_oas_5d", "hy_amp_mala", "hy_est_bueno", "hy_est_malo",
       "d2y_5d", "spx_ult", "spx_ult_abs"] + CAL
TODO = list(filas[0]["x"].keys())

m2.filas = filas   # las utilidades de modelo2 (matriz, dos_pasos, métricas) trabajan sobre esta lista
def base(train, test):
    c = Counter(r["res"] for r in train); n = len(train)
    return np.tile([c["on"] / n, c["neu"] / n, c["off"] / n], (len(test), 1)), None
def combinado(fa, fb):
    def f(train, test):
        a, _ = fa(train, test); b, _ = fb(train, test); return (a + b) / 2, None
    return f
MODELOS = {"base": base, "referencia VIX + calendario": m2.dos_pasos("log", REF),
           "logística VIX + crédito + calendario": m2.dos_pasos("log", VCC), "boosting con todo": m2.dos_pasos("gbm", TODO)}
MODELOS["combinado"] = combinado(MODELOS["logística VIX + crédito + calendario"], MODELOS["boosting con todo"])

def hacia_delante(fn, desde="2025-01"):
    meses = sorted({r["fecha"][:7] for r in filas if r["fecha"][:7] >= desde})
    fs, P = [], []
    for mth in meses:
        train = [r for r in filas if r["fecha"][:7] < mth]; test = [r for r in filas if r["fecha"][:7] == mth]
        if len(train) < 200 or not test: continue
        p, _ = fn(train, test); fs += test; P += list(p)
    return fs, np.array(P)

def por_dia(fs, P):
    """RPS, Brier con laterales y acierto de dirección día a día (para el bootstrap)."""
    out = []
    for r, p in zip(fs, P):
        t = m2.objetivo(r)
        bl = sum((p[i] - t[i]) ** 2 for i in range(3)); c1 = p[0] - t[0]; c2 = p[0] + p[1] - t[0] - t[1]
        d = None
        if r["lado"] is not None and abs(p[0] - p[2]) > 1e-9: d = float((p[0] > p[2]) == (r["lado"] == 1))
        out.append({"rps": (c1 * c1 + c2 * c2) / 2, "bl": bl, "dir": d, "sube": None if r["lado"] is None else float(r["lado"] == 1)})
    return out

def bootstrap(fs, a, b=None, campo="rps", n=2000, semilla=7):
    """Diferencia media a − b (o a − 'siempre sube' si campo='dir') con remuestreo de semanas. Devuelve media e IC 90 %."""
    rng = np.random.default_rng(semilla)
    sem = sorted({r["semana"] for r in fs}); k = {s_: j for j, s_ in enumerate(sem)}
    num, den = np.zeros(len(sem)), np.zeros(len(sem))
    for i, r in enumerate(fs):
        j = k[r["semana"]]
        if campo == "dir":
            if a[i]["dir"] is None: continue
            num[j] += a[i]["dir"] - a[i]["sube"]; den[j] += 1
        else:
            num[j] += a[i][campo] - b[i][campo]; den[j] += 1
    tot = num.sum() / max(den.sum(), 1)
    ss = rng.integers(0, len(sem), size=(n, len(sem)))
    reps = num[ss].sum(1) / np.maximum(den[ss].sum(1), 1)
    return round(float(tot), 4), [round(float(np.percentile(reps, 5)), 4), round(float(np.percentile(reps, 95)), 4)]

def main():
    res = {"protocolo": __doc__.split("PROTOCOLO")[1].split("Uso:")[0].strip(), "filas": len(filas), "modelos": {}, "por_h": {}, "bootstrap": {}}
    preds = {}
    for nom, fn in MODELOS.items():
        fs, P = hacia_delante(fn); preds[nom] = (fs, P)
        res["modelos"][nom] = m2.metricas(fs, P)
        res["por_h"][nom] = {h: m2.metricas([r for r in fs if r["h"] == h], P[[r["h"] == h for r in fs]]) for h in range(1, 6)
                             if any(r["h"] == h for r in fs)}
        print(nom, res["modelos"][nom])
    fs = preds["base"][0]
    dd = {nom: por_dia(*preds[nom]) for nom in MODELOS}
    for nom in MODELOS:
        if nom == "referencia VIX + calendario": continue
        res["bootstrap"][nom] = {"RPS − referencia": bootstrap(fs, dd[nom], dd["referencia VIX + calendario"], "rps"),
                                 "Brier lat − referencia": bootstrap(fs, dd[nom], dd["referencia VIX + calendario"], "bl")}
        res["bootstrap"][nom]["por_h (RPS − referencia)"] = {}
        for h in range(1, 6):
            ix = [i for i, r in enumerate(fs) if r["h"] == h]
            if ix:
                sub = [fs[i] for i in ix]
                res["bootstrap"][nom]["por_h (RPS − referencia)"][h] = bootstrap(sub, [dd[nom][i] for i in ix], [dd["referencia VIX + calendario"][i] for i in ix], "rps")
    res["bootstrap_direccion_vs_siempre_sube"] = {nom: bootstrap(fs, dd[nom], campo="dir") for nom in MODELOS if nom != "base"}
    res["bootstrap_direccion_por_h"] = {nom: {h: bootstrap([fs[i] for i in range(len(fs)) if fs[i]["h"] == h],
                                                         [dd[nom][i] for i in range(len(fs)) if fs[i]["h"] == h], campo="dir") for h in range(1, 6)}
                                        for nom in ("referencia VIX + calendario", "combinado")}
    # decisiones según el protocolo
    dec = {}
    for nom, b in res["bootstrap"].items():
        dec[nom] = {"global": b["RPS − referencia"][1][1] < 0,
                    "por_h": {h: v[1][1] < 0 for h, v in b["por_h (RPS − referencia)"].items()}}
    res["decision_aporta_frente_a_referencia"] = dec
    res["decision_lado_aporta"] = {nom: v[1][0] > 0 for nom, v in res["bootstrap_direccion_vs_siempre_sube"].items()}
    json.dump(res, open(os.path.join(AQUI, "modelo4_resultados.json"), "w"), indent=1, ensure_ascii=False)
    L = ["# Prueba por horizonte (protocolo fijado antes; datos del domingo)", "",
         f'{res["filas"]} pares (domingo → día objetivo). Validación hacia delante por mes desde ene-2025.', "",
         "## Global", "", "| Modelo | Brier con laterales | RPS | Dirección con laterales | Dirección días fuertes |", "|---|---|---|---|---|"]
    for k, v in res["modelos"].items():
        L.append(f'| {k} | {v["brier_lat"]} | {v["rps"]} | {v["dir_lat"]} ({v["dir_lat_pct"]} %) | {v["dir_fuertes"]} ({v["dir_fuertes_pct"]} %) |')
    L += ["", "## Por horizonte (RPS · dirección con laterales)", "", "| Modelo | h1 (lunes) | h2 | h3 | h4 | h5 |", "|---|---|---|---|---|---|"]
    for k, v in res["por_h"].items():
        L.append(f"| {k} | " + " | ".join(f'{v[h]["rps"]} · {v[h]["dir_lat_pct"]} %' if h in v else "—" for h in range(1, 6)) + " |")
    L += ["", "## Bootstrap por semanas (diferencia media e IC 90 %; negativo = mejor que la referencia VIX + calendario)", "",
          "| Modelo | RPS − ref | Brier lat − ref | aporta (global) | aporta por h (1–5) |", "|---|---|---|---|---|"]
    for k, v in res["bootstrap"].items():
        L.append(f'| {k} | {v["RPS − referencia"][0]} {v["RPS − referencia"][1]} | {v["Brier lat − referencia"][0]} {v["Brier lat − referencia"][1]} | '
                 f'{"sí" if dec[k]["global"] else "no"} | {" ".join("sí" if dec[k]["por_h"].get(h) else "no" for h in range(1, 6))} |')
    L += ["", "## Lado: dirección − «siempre sube» (IC 90 %, por semanas)", "", "| Modelo | diferencia | ¿aporta? |", "|---|---|---|"]
    for k, v in res["bootstrap_direccion_vs_siempre_sube"].items():
        L.append(f'| {k} | {v[0]} {v[1]} | {"sí" if res["decision_lado_aporta"][k] else "no"} |')
    L += ["", "| Lado por h (combinado) | h1 | h2 | h3 | h4 | h5 |", "|---|---|---|---|---|---|",
          "| diferencia [IC] | " + " | ".join(f'{v[0]} {v[1]}' for v in res["bootstrap_direccion_por_h"]["combinado"].values()) + " |",
          "| referencia [IC] | " + " | ".join(f'{v[0]} {v[1]}' for v in res["bootstrap_direccion_por_h"]["referencia VIX + calendario"].values()) + " |"]
    open(os.path.join(AQUI, "modelo4_resultados.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

if __name__ == "__main__":
    main()
