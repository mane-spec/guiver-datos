#!/usr/bin/env python3
"""Mapa condicional por dato (consejo 16): se escribe ANTES del dato y se congela con commit; tras el dato se puntúa.
No toca el motor. Uso:
  python3 mapa.py --nuevo mapas/AAAA-MM-DD_tipo.json   (crea la ficha con análogos de la biblioteca a partir del contexto rellenado)
  python3 mapa.py --puntuar                              (puntúa las fichas cuyo día ya tiene etiqueta)
Ficha (campos que rellena Claude el domingo con el contexto real y el consenso buscado en la web):
  fecha, tipo, consenso, umbral, que_manda, descontado, geopolitica, macro_global, liquidez, riesgo_de_fondo, importancia,
  p_caliente (lectura caso por caso: probabilidad de que salga por encima del consenso; se valida en vivo),
  si_caliente {lado, divisas}, si_frio {lado, divisas}, escrito_utc
Tras el dato se añade: real, sorpresa, rama, lado_previsto; al puntuar: clase_dia, acierto."""
import csv, json, os, sys, glob
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, "..")
CAMPOS = ["que_manda", "descontado", "geopolitica", "macro_global", "liquidez", "riesgo_de_fondo"]
ALC = ("on", "lateral alcista")
def analogos(ficha, k=3):
    R = [r for r in csv.DictReader(open(os.path.join(AQUI, "biblioteca.csv"))) if r["tipo"] == ficha["tipo"] and r["clase"]]
    def sim(r): return sum(r[c] == ficha.get(c) for c in CAMPOS)
    out = {}
    for s in ("caliente", "frio"):
        g = sorted([r for r in R if r["sorpresa"] == s], key=lambda r: (-sim(r), r["fecha"]), reverse=False)
        g = sorted(g, key=lambda r: -sim(r))[:k]
        out[s] = [{"fecha": r["fecha"], "parecido": f"{sim(r)}/{len(CAMPOS)}", "clase": r["clase"], "nota": r["nota"],
                   "USD": r["fx_USD"], "JPY": r["fx_JPY"], "AUD": r["fx_AUD"], "EUR": r["fx_EUR"]} for r in g]
    return out
def nuevo(p):
    f = json.load(open(p)); f["analogos"] = analogos(f); json.dump(f, open(p, "w"), indent=1, ensure_ascii=False); print("ok", p)
def puntuar():
    dias = {r["fecha"]: r["clase"] for r in csv.DictReader(open(os.path.join(B, "2026-12-18-etiqueta-v2", "dias_v21.csv")))}
    filas = []
    for p in sorted(glob.glob(os.path.join(AQUI, "mapas", "*.json"))):
        f = json.load(open(p)); c = dias.get(f["fecha"])
        if not c or f.get("lado_previsto") not in ("on", "off"): continue
        filas.append({"fecha": f["fecha"], "tipo": f["tipo"], "rama": f.get("rama"), "previsto": f["lado_previsto"], "clase": c,
                      "acierto": None if c == "plano" else (f["lado_previsto"] == "on") == (c in ALC)})
    v = [x["acierto"] for x in filas if x["acierto"] is not None]
    json.dump({"fichas": filas, "acierto": f"{sum(v)}/{len(v)}" if v else "sin datos",
               "criterio_produccion": "n>=40, acierto > 54 % con p<0,05 y Brier mejor que la base, IPC y empleo por separado"},
              open(os.path.join(AQUI, "mapas_puntuacion.json"), "w"), indent=1, ensure_ascii=False)
    print(len(filas), "fichas puntuadas")
if __name__ == "__main__":
    if "--nuevo" in sys.argv: nuevo(sys.argv[sys.argv.index("--nuevo") + 1])
    elif "--puntuar" in sys.argv: puntuar()
