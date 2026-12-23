#!/usr/bin/env python3
"""Un Brier por capa, cada una contra lo que de verdad prevé (en prueba; no publica ni cambia ninguna probabilidad).

Prueba 213 (23-dic-2026): el Brier mejora cuando la capa se mide contra su propio objetivo (financiación → día de tensión; opciones → día fuerte)
y no mejora cuando todo se junta en un solo Brier de lado. Aquí se lleva la cuenta en vivo, con lo ya apuntado en el registro:
  financiación (domingo y mañana): sombra/nivel.csv, p frente a «tenso»; referencia = frecuencia de días tensos hasta la víspera.
  día fuerte (motor 7 con opciones): cierre.csv, p_dia_fuerte frente a clase on/off; referencia = frec_fuerte_5a.
  lado (lectura del domingo): sombra/lectura.csv, dias_on_pct frente al lado del día en cierre.csv (los laterales cuentan como su lado; los
  planos no cuentan); referencia = 57 % (días en lado on en 2024-26).
Escribe sombra/brier_capas.csv entero cada vez (es un resumen, no un registro). Menor es mejor; mejora_pct > 0 = la capa gana a su referencia."""
import csv, os, sys
from datetime import date, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "sombra", "brier_capas.csv")
CAMPOS = ["capa", "objetivo", "casos", "brier", "brier_referencia", "mejora_pct"]
FREC_TENSO, PESO, LADO_ON = 0.15, 20, 0.57       # frecuencia de partida de días tensos (último año) y su peso en días; lado on general 2024-26
ON, OFF = ("on", "lateral alcista"), ("off", "lateral bajista")

def leer(r): return list(csv.DictReader(open(r, encoding="utf-8"))) if os.path.exists(r) else []

def linea(capa, objetivo, pares):
    """pares = [(probabilidad, referencia, resultado 0/1)]"""
    if not pares: return {"capa": capa, "objetivo": objetivo, "casos": 0, "brier": "", "brier_referencia": "", "mejora_pct": ""}
    b = sum((p - y) ** 2 for p, _, y in pares) / len(pares); r = sum((q - y) ** 2 for _, q, y in pares) / len(pares)
    return {"capa": capa, "objetivo": objetivo, "casos": len(pares), "brier": round(b, 4), "brier_referencia": round(r, 4), "mejora_pct": round(100 * (1 - b / r), 1) if r > 0 else ""}

def tension(nivel, modo):
    filas = sorted((r for r in nivel if r["modo"] == modo and r["tenso"] in ("sí", "no") and r["p"] != ""), key=lambda r: r["fecha"])
    cerr = sorted({(r["fecha"], r["tenso"] == "sí") for r in nivel if r["tenso"] in ("sí", "no")}); out = []
    for r in filas:
        ant = [t for f, t in cerr if f < r["fecha"]]; out.append((int(r["p"]) / 100, (sum(ant) + PESO * FREC_TENSO) / (len(ant) + PESO), 1.0 if r["tenso"] == "sí" else 0.0))
    return out

def fuerte(cierre):
    return [(float(r["p_dia_fuerte"]), float(r["frec_fuerte_5a"]), 1.0 if r["clase"] in ("on", "off") else 0.0) for r in cierre
            if r["clase"] in ON + OFF + ("plano",) and r["p_dia_fuerte"] != "" and r["frec_fuerte_5a"] != ""]

def lado(lectura, cierre):
    sem = {r["semana"]: int(r["dias_on_pct"]) / 100 for r in lectura if r["dias_on_pct"] != ""}; out = []
    for r in cierre:
        if r["clase"] not in ON + OFF: continue
        d = date.fromisoformat(r["fecha"]); p = sem.get((d - timedelta(days=d.weekday())).isoformat())
        if p is not None: out.append((p, LADO_ON, 1.0 if r["clase"] in ON else 0.0))
    return out

def resumen(nivel, cierre, lectura):
    return [linea("financiación (previsión del domingo)", "día de tensión", tension(nivel, "domingo")), linea("financiación (aviso de la mañana)", "día de tensión", tension(nivel, "mañana")),
            linea("opciones (motor 7)", "día fuerte", fuerte(cierre)), linea("lectura del domingo (Fed + saldo + tensión)", "lado del día", lado(lectura, cierre))]

def correr():
    filas = resumen(leer(os.path.join(AQUI, "sombra", "nivel.csv")), leer(os.path.join(AQUI, "cierre.csv")), leer(os.path.join(AQUI, "sombra", "lectura.csv")))
    with open(SALIDA, "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=CAMPOS); w.writeheader(); w.writerows(filas)
    for f in filas: print("brier", f)

def selftest():
    n = lambda f, modo, p, t: {"fecha": f, "modo": modo, "p": p, "tenso": t}
    N = [n("2027-01-04", "domingo", "80", "sí"), n("2027-01-05", "domingo", "10", "no"), n("2027-01-06", "domingo", "50", ""), n("2027-01-05", "mañana", "", "no")]
    t = tension(N, "domingo"); assert len(t) == 2 and t[0] == (0.8, FREC_TENSO, 1.0) and abs(t[1][1] - (1 + PESO * FREC_TENSO) / (1 + PESO)) < 1e-9 and tension(N, "mañana") == []
    l = linea("x", "y", t); assert l["casos"] == 2 and l["brier"] == round((0.04 + 0.01) / 2, 4) and l["mejora_pct"] > 0 and linea("x", "y", [])["brier"] == ""
    C = [{"fecha": "2027-01-04", "clase": "lateral alcista", "p_dia_fuerte": "0.2", "frec_fuerte_5a": "0.17"}, {"fecha": "2027-01-05", "clase": "off", "p_dia_fuerte": "0.4", "frec_fuerte_5a": "0.17"},
         {"fecha": "2027-01-06", "clase": "plano", "p_dia_fuerte": "0.1", "frec_fuerte_5a": "0.17"}, {"fecha": "2027-01-07", "clase": "sin_etiqueta", "p_dia_fuerte": "0.1", "frec_fuerte_5a": "0.17"}]
    assert fuerte(C) == [(0.2, 0.17, 0.0), (0.4, 0.17, 1.0), (0.1, 0.17, 0.0)]
    assert lado([{"semana": "2027-01-04", "dias_on_pct": "64"}], C) == [(0.64, LADO_ON, 1.0), (0.64, LADO_ON, 0.0)] and lado([], C) == []
    assert [x["casos"] for x in resumen(N, C, [])] == [2, 0, 3, 0]
    print("brier_capas selftest OK")

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest()
    else: correr()
