#!/usr/bin/env python3
"""Paso siguiente de modelo2.py: calendario de eventos y combinación de los dos mejores modelos.

Eventos (conocidos de antemano, así que valen como dato ex ante):
  - FOMC: día de la decisión (federalreserve.gov/monetarypolicy/fomccalendars.htm, consultado el 18-dic-2026)
  - CPI y Employment Situation: fechas de publicación (bls.gov/bls/news-release/cpi.htm y empsit.htm, consultadas el 18-dic-2026)
  - Subastas largas (10Y, 20Y, 30Y, incluidas reaperturas): fiscaldata auctions_query, por original_security_term
Modelos nuevos: «VIX + crédito + calendario + eventos» (logística 2 pasos), boosting 2 pasos con todo + eventos,
y la media de los dos («combinado»). Misma validación hacia delante mes a mes que modelo2.py.
Uso: python3 modelo3.py --bajar ; python3 modelo3.py
"""
import csv, json, os, sys, time, urllib.request
from collections import Counter
AQUI = os.path.dirname(os.path.abspath(__file__))
UA = "GuiverResearch-datos/1.0 (+github actions; estudio base historica, modelo3)"

def bajar():
    url = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"
           "?fields=auction_date,security_type,security_term,original_security_term&filter=auction_date:gte:2023-12-01,"
           "security_type:in:(Note,Bond)&page[size]=1000&sort=auction_date")
    for i in range(3):
        try:
            txt = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read().decode()
            open(os.path.join(AQUI, "datos", "subastas_cupones.json"), "w").write(txt); print("ok subastas"); return
        except Exception as e:
            print("reintento subastas", e); time.sleep(5 * (i + 1))

if __name__ == "__main__" and "--bajar" in sys.argv:
    bajar(); sys.exit(0)

sys.path.insert(0, AQUI)
import modelo2 as m2
import numpy as np

FOMC = {"2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
        "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
        "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09"}
CPI = {"2024-02-13", "2024-03-12", "2024-04-10", "2024-05-15", "2024-06-12", "2024-07-11", "2024-08-14", "2024-09-11", "2024-10-10",
       "2024-11-13", "2024-12-11", "2025-01-15", "2025-02-12", "2025-03-12", "2025-04-10", "2025-05-13", "2025-06-11", "2025-07-15",
       "2025-08-12", "2025-09-11", "2025-10-24", "2025-12-18", "2026-01-13", "2026-02-13", "2026-03-11", "2026-04-10", "2026-05-12",
       "2026-06-10", "2026-07-14", "2026-08-12", "2026-09-11", "2026-10-14", "2026-11-10"}
NFP = {"2024-02-02", "2024-03-08", "2024-04-05", "2024-05-03", "2024-06-07", "2024-07-05", "2024-08-02", "2024-09-06", "2024-10-04",
       "2024-11-01", "2024-12-06", "2025-01-10", "2025-02-07", "2025-03-07", "2025-04-04", "2025-05-02", "2025-06-06", "2025-07-03",
       "2025-08-01", "2025-09-05", "2025-11-20", "2025-12-16", "2026-01-09", "2026-02-11", "2026-03-06", "2026-04-03", "2026-05-08",
       "2026-06-05", "2026-07-02", "2026-08-07", "2026-09-04", "2026-10-02", "2026-11-06", "2026-12-04"}

def subastas_largas():
    p = os.path.join(AQUI, "datos", "subastas_cupones.json")
    if not os.path.exists(p): return set(), "sin datos de subastas"
    d = json.load(open(p)).get("data", [])
    out = {r["auction_date"] for r in d if (r.get("original_security_term") or r.get("security_term") or "") in ("10-Year", "20-Year", "30-Year")}
    return out, f"{len(out)} días con subasta de 10Y/20Y/30Y"
LARGAS, NOTA_SUB = subastas_largas()

for r in m2.filas:
    f = r["fecha"]
    r["x"].update({"fomc": float(f in FOMC), "cpi": float(f in CPI), "nfp": float(f in NFP), "subasta_larga": float(f in LARGAS),
                   "evento_macro": float(f in FOMC or f in CPI or f in NFP)})
EVENTOS = ["fomc", "cpi", "nfp", "subasta_larga", "evento_macro"]
VCC = m2.CONJUNTOS["vix_credito_calendario"]
TODO = list(m2.filas[0]["x"].keys())

def combinado(fa, fb):
    def ajustar_predecir(train, test):
        a, _ = fa(train, test); b, _ = fb(train, test); return (a + b) / 2, None
    return ajustar_predecir

MODELOS = {
    "base (frecuencia pasada)": m2.base_train,
    "VIX + crédito + calendario (modelo2)": m2.dos_pasos("log", VCC),
    "boosting con todo (modelo2)": m2.dos_pasos("gbm", [k for k in TODO if k not in EVENTOS]),
    "VIX + crédito + calendario + eventos": m2.dos_pasos("log", VCC + EVENTOS),
    "boosting con todo + eventos": m2.dos_pasos("gbm", TODO),
    "combinado (media de los dos sin eventos)": combinado(m2.dos_pasos("log", VCC), m2.dos_pasos("gbm", [k for k in TODO if k not in EVENTOS])),
    "combinado + eventos": combinado(m2.dos_pasos("log", VCC + EVENTOS), m2.dos_pasos("gbm", TODO)),
}

def rec(fs):
    c = Counter(r["res"] for r in fs); l = Counter(r["lado"] for r in fs); n = len(fs) or 1
    return {"n": len(fs), "on": round(100 * c["on"] / n, 1), "neu": round(100 * c["neu"] / n, 1), "off": round(100 * c["off"] / n, 1),
            "sube": l[1], "baja": l[0], "plano": l[None]}

def main():
    res = {"nota_subastas": NOTA_SUB, "eventos": {
        "FOMC": rec([r for r in m2.filas if r["x"]["fomc"]]), "CPI": rec([r for r in m2.filas if r["x"]["cpi"]]),
        "Empleo (NFP)": rec([r for r in m2.filas if r["x"]["nfp"]]), "Subasta 10Y/20Y/30Y": rec([r for r in m2.filas if r["x"]["subasta_larga"]]),
        "Sin evento": rec([r for r in m2.filas if not (r["x"]["evento_macro"] or r["x"]["subasta_larga"])]),
        "Todos": rec(m2.filas)}, "test": {}, "por_ano": {}}
    for nom, fn in MODELOS.items():
        fs, P = m2.hacia_delante(fn)
        res["test"][nom] = m2.metricas(fs, P)
        res["por_ano"][nom] = {a: m2.metricas([r for r in fs if r["fecha"][:4] == a], P[[r["fecha"][:4] == a for r in fs]]) for a in ("2025", "2026")}
        res.setdefault("_P", {})[nom] = (fs, P)
        print(nom, res["test"][nom])
    mejor = min(res["test"], key=lambda k: (res["test"][k]["brier_lat"] + res["test"][k]["rps"] * 3) - res["test"][k]["dir_lat_pct"] / 1000)
    fs, P = res.pop("_P")[mejor]
    res["mejor"] = mejor; res["mejor_terciles_movimiento"] = m2.terciles(fs, P, "mov"); res["mejor_terciles_lado"] = m2.terciles(fs, P, "lado")
    # calibración del mejor: P(movimiento) prevista frente a la frecuencia real por quintiles
    pm = P[:, 0] + P[:, 2]; idx = np.argsort(pm); q = len(idx) // 5
    res["mejor_calibracion_movimiento"] = [{"prevista": round(float(pm[idx[a:b]].mean()) * 100, 1),
                                            "real": round(100 * sum(fs[i]["res"] in ("on", "off") for i in idx[a:b]) / (b - a), 1)}
                                           for a, b in ((k * q, (k + 1) * q if k < 4 else len(idx)) for k in range(5))]
    json.dump(res, open(os.path.join(AQUI, "modelo3_resultados.json"), "w"), indent=1, ensure_ascii=False)
    L = ["# Calendario de eventos y modelo combinado (validación hacia delante, mes a mes desde ene-2025)", "", NOTA_SUB, "",
         "## Días con evento (todo el periodo)", "", "| Evento | n | on % | neu % | off % | suben | bajan | planos |", "|---|---|---|---|---|---|---|---|"]
    for k, v in res["eventos"].items(): L.append(f'| {k} | {v["n"]} | {v["on"]} | {v["neu"]} | {v["off"]} | {v["sube"]} | {v["baja"]} | {v["plano"]} |')
    L += ["", "## Modelos", "", "| Modelo | Brier con laterales | Brier | RPS | Dirección con laterales | Dirección días fuertes |", "|---|---|---|---|---|---|"]
    for k, v in res["test"].items():
        L.append(f'| {k} | {v["brier_lat"]} | {v["brier"]} | {v["rps"]} | {v["dir_lat"]} ({v["dir_lat_pct"]} %) | {v["dir_fuertes"]} ({v["dir_fuertes_pct"]} %) |')
    L += ["", "## Por año (Brier con laterales · RPS · dirección con laterales)", "", "| Modelo | 2025 | 2026 |", "|---|---|---|"]
    for k, v in res["por_ano"].items():
        L.append(f'| {k} | {v["2025"]["brier_lat"]} · {v["2025"]["rps"]} · {v["2025"]["dir_lat_pct"]} % | {v["2026"]["brier_lat"]} · {v["2026"]["rps"]} · {v["2026"]["dir_lat_pct"]} % |')
    L += ["", f'## Mejor en conjunto: {mejor}', "", "| Tercil de P(movimiento) | n | on % | neu % | off % |", "|---|---|---|---|---|"]
    for k, v in res["mejor_terciles_movimiento"].items(): L.append(f'| {k} | {v["n"]} | {v["on"]} | {v["neu"]} | {v["off"]} |')
    L += ["", "| Tercil de inclinación alcista | n | suben | bajan | planos |", "|---|---|---|---|---|"]
    for k, v in res["mejor_terciles_lado"].items(): L.append(f'| {k} | {v["n"]} | {v["sube"]} | {v["baja"]} | {v["plano"]} |')
    L += ["", "Calibración de P(movimiento) por quintiles (prevista → real, %): " + "; ".join(f'{c["prevista"]} → {c["real"]}' for c in res["mejor_calibracion_movimiento"])]
    open(os.path.join(AQUI, "modelo3_resultados.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

if __name__ == "__main__":
    main()
