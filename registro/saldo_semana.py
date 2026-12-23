#!/usr/bin/env python3
"""Saldo de sorpresas de funding de la semana que acaba (en prueba, no publica ni cambia ninguna probabilidad).

Idea (22-dic-2026): la liquidez no da la dirección, da sesgo y amplificación. En vez de «¿hay tensión o no?», se apunta si la financiación
salió MEJOR o PEOR de lo previsto: sorpresa del día = SOFR − IORB publicado menos el previsto esa mañana (sombra/nivel.csv, modo «mañana»).
El saldo de la semana W es la suma de las sorpresas, en desviaciones, de las sesiones que se conocían el domingo anterior
(del viernes de dos semanas antes al jueves anterior). Saldo negativo = mejor de lo previsto = a favor de los pares de riesgo.
Se escribe una fila por semana en sombra/saldo.csv y no se reescribe. El resultado (pares de riesgo de lunes a viernes) se mide aparte.
Estudio y límites: estudio-base, aprendizajes/base/2026-12-22-transmision-sorpresa (no aprobó el listón; va como registro)."""
import csv, os, statistics, sys
from datetime import date, datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
NIVEL, SALIDA = os.path.join(AQUI, "sombra", "nivel.csv"), os.path.join(AQUI, "sombra", "saldo.csv")
CAMPOS = ["semana", "hecho_utc", "sesiones", "saldo_pb", "sigma_pb", "saldo", "lectura", "tension_prevista_max"]
SIGMA_PB = 2.1                  # desviación de la sorpresa diaria en el último año (mediana de ventanas de 60 sesiones, dic-2025 a dic-2026)
MIN_VIVO = 60                   # con 60 sorpresas propias, la desviación sale del registro, con SIGMA_PB como mínimo
A_FAVOR, EN_CONTRA = -1.0, 0.8  # tercios de 2024-2026, fijados el 22-dic-2026

def leer(r): return list(csv.DictReader(open(r, encoding="utf-8"))) if os.path.exists(r) else []

def sorpresas(filas):
    """{fecha: sorpresa en pb} de las previsiones de la mañana ya cerradas."""
    return {r["fecha"]: float(r["sofr_iorb_pb"]) - float(r["pb_previsto"]) for r in filas
            if r["modo"] == "mañana" and r["sofr_iorb_pb"] != "" and r["pb_previsto"] != ""}

def lectura(z):
    """Cuatro estados y ninguno neutral (22-dic-2026, petición del usuario): entre los cortes, el signo del saldo da el lado."""
    return "a favor" if z <= A_FAVOR else "algo a favor" if z < 0 else "algo en contra" if z < EN_CONTRA else "en contra"

def saldo(lunes, filas):
    """Fila de la semana que empieza en `lunes`, o None si no hay ninguna sorpresa conocida el domingo."""
    s = sorpresas(filas); a, b = (lunes - timedelta(days=10)).isoformat(), (lunes - timedelta(days=4)).isoformat()
    v = [x for f, x in s.items() if a <= f <= b]
    if not v: return None
    ant = [x for f, x in sorted(s.items()) if f < a][-MIN_VIVO:]
    # la desviación nunca baja de SIGMA_PB: con el SOFR pegado al suelo (2022-23, sorpresas de 0,9 pb) dividir por la suya inflaba ruido (consejo 43)
    sg = max(round(statistics.stdev(ant), 2), SIGMA_PB) if len(ant) >= MIN_VIVO else SIGMA_PB
    z = round(sum(v) / sg, 2); fin = (lunes + timedelta(days=4)).isoformat()
    p = [int(r["p"]) for r in filas if r["modo"] == "domingo" and lunes.isoformat() <= r["fecha"] <= fin and r["p"] != ""]
    return {"semana": lunes.isoformat(), "sesiones": len(v), "saldo_pb": round(sum(v), 1), "sigma_pb": sg, "saldo": z, "lectura": lectura(z),
            "tension_prevista_max": max(p) if p else ""}

def correr(hoy=None):
    hoy = hoy or date.today(); lunes = hoy - timedelta(days=hoy.weekday()) + timedelta(days=7 if hoy.weekday() >= 5 else 0); hechas = leer(SALIDA)   # en sábado o domingo, la semana que empieza
    if any(r["semana"] == lunes.isoformat() for r in hechas): return
    f = saldo(lunes, leer(NIVEL))
    if not f: print("saldo: sin sorpresas conocidas para la semana del", lunes); return
    f["hecho_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"); hechas.append(f); print("saldo", f)
    with open(SALIDA, "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=CAMPOS); w.writeheader(); w.writerows(sorted(hechas, key=lambda r: r["semana"]))

def selftest():
    L = date(2027, 1, 11); fila = lambda f, modo, prev, real, p="": {"fecha": f, "modo": modo, "pb_previsto": prev, "sofr_iorb_pb": real, "p": p}
    F = [fila("2027-01-01", "mañana", "1.0", "3.1"), fila("2027-01-04", "mañana", "2.0", "1.0"), fila("2027-01-07", "mañana", "0.0", "2.1"),
         fila("2027-01-08", "mañana", "0.0", "9.0"),            # viernes: no se conoce el domingo
         fila("2027-01-05", "mañana", "0.0", ""),               # sin cerrar: vacío, no cero
         fila("2027-01-12", "domingo", "4.0", "", "62"), fila("2027-01-13", "domingo", "1.0", "", "20")]
    r = saldo(L, F); assert r["sesiones"] == 3 and r["saldo_pb"] == 3.2 and r["saldo"] == round(3.2 / SIGMA_PB, 2) and r["lectura"] == "en contra", r
    G = [fila(f"2026-{m:02d}-{d:02d}", "mañana", "0.0", str(0.1 * (d % 3))) for m in (9, 10, 11) for d in range(1, 29)]
    assert saldo(L, G + F)["sigma_pb"] == SIGMA_PB          # sorpresas diminutas: manda el mínimo
    assert r["tension_prevista_max"] == 62 and saldo(date(2027, 2, 1), F) is None
    assert [lectura(z) for z in (-1.0, -0.99, 0.0, 0.79, 0.8)] == ["a favor", "algo a favor", "algo en contra", "algo en contra", "en contra"]
    print("saldo_semana selftest OK")

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest()
    else: correr(date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else None)
