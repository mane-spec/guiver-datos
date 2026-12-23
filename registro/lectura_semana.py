#!/usr/bin/env python3
"""Lectura del domingo, fija para toda la semana (en prueba, no publica ni cambia ninguna probabilidad).

El usuario hace swing dentro de la semana (23-dic-2026): el sesgo tiene que salir el domingo y no cambiar a mitad. Aquí se apunta UNA fila por
semana en sombra/lectura.csv con la misma lectura que enseña el motor (sistema/motor/motor.py, lectura_domingo): primero el ciclo de la Fed,
luego el saldo de sorpresas y, si se prevé tensión de financiación, un escalón de grado. Solo usa lo conocido el viernes. La fila NO se
reescribe: los avisos de tensión de cada mañana (sombra/nivel.csv, modo «mañana») van aparte y no la tocan.
Se escribe en la primera ejecución desde el sábado (columna cuando = «domingo») o, si no la hubo, el lunes («lunes») o después («tarde»).
Estudios: claude/estudio-2026-12-23-par-a-par y claude/estudio-2026-12-23-brier-por-capas (proyecto); pruebas 210-213."""
import csv, glob, os, sys
from datetime import date, datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, "..", "sistema", "motor")]
import motor as M, saldo_semana as SS
NIVEL, SALIDA = os.path.join(AQUI, "sombra", "nivel.csv"), os.path.join(AQUI, "sombra", "lectura.csv")
CAMPOS = ["semana", "hecho_utc", "cuando", "saldo", "lectura_saldo", "fed_aprieta", "dos_anios_pb", "tension_prevista_max", "estado", "lado", "grado",
          "dias_on_pct", "semanas_al_alza_pct", "que_pares"]

def lunes_de(hoy):
    """La semana que se lee: en sábado o domingo, la que empieza; de lunes a viernes, la que está en curso."""
    return hoy - timedelta(days=hoy.weekday()) + timedelta(days=7 if hoy.weekday() >= 5 else 0)

def ciclo(lunes, paquetes=None):
    """Ciclo de la Fed con el último paquete semanal y lo conocido el viernes anterior, o None si no alcanza."""
    paq = sorted(paquetes if paquetes is not None else glob.glob(os.path.join(AQUI, "..", "paquete", "20*")))
    return M.ciclo_fed(os.path.join(paq[-1], "series.csv"), (lunes - timedelta(days=3)).isoformat()) if paq else None

def fila(lunes, filas_nivel, cic):
    """La lectura de la semana que empieza en `lunes`, o None si no hay ni ciclo apretando ni saldo."""
    f = SS.saldo(lunes, filas_nivel)
    if cic and cic["aprieta"]: sesgo = {"estado": "algo en contra", "lado": M.LECTURA_CICLO_APRIETA[0], "pares": M.LECTURA_CICLO_APRIETA[1], "manda": "ciclo"}
    elif f: sesgo = {"estado": f["lectura"], "lado": M.LECTURA_TABLA[f["lectura"]][0], "pares": M.LECTURA_TABLA[f["lectura"]][1], "manda": "financiación"}
    else: return None
    fin = (lunes + timedelta(days=4)).isoformat()
    p = [int(r["p"]) for r in filas_nivel if r["modo"] == "domingo" and lunes.isoformat() <= r["fecha"] <= fin and r["p"] != ""]
    sesgo = M.graduar_por_tension(sesgo, [{"tension_p": x} for x in p]); pl = M.LECTURA_PROB_LADO[sesgo["estado"]]
    return {"semana": lunes.isoformat(), "saldo": f["saldo"] if f else "", "lectura_saldo": f["lectura"] if f else "", "fed_aprieta": "" if cic is None else "sí" if cic["aprieta"] else "no",
            "dos_anios_pb": "" if cic is None else cic["dos_anios_pb"], "tension_prevista_max": max(p) if p else "", "estado": sesgo["estado"], "lado": sesgo["lado"],
            "grado": sesgo["grado"] or "", "dias_on_pct": pl["dias_on"], "semanas_al_alza_pct": pl["semanas_al_alza"], "que_pares": M.LECTURA_QUE_PARES[sesgo["estado"]]}

def correr(hoy=None):
    hoy = hoy or date.today(); lunes = lunes_de(hoy); hechas = SS.leer(SALIDA)
    if any(r["semana"] == lunes.isoformat() for r in hechas): print("lectura: la semana del", lunes, "ya está apuntada y no se cambia"); return
    f = fila(lunes, SS.leer(NIVEL), ciclo(lunes))
    if not f: print("lectura: sin saldo ni ciclo para la semana del", lunes); return
    f["hecho_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"); f["cuando"] = "domingo" if hoy < lunes else "lunes" if hoy == lunes else "tarde"
    hechas.append(f); print("lectura", f)
    with open(SALIDA, "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=CAMPOS); w.writeheader(); w.writerows(sorted(hechas, key=lambda r: r["semana"]))

def selftest():
    L = date(2027, 1, 11); n = lambda f, modo, prev, real, p="": {"fecha": f, "modo": modo, "pb_previsto": prev, "sofr_iorb_pb": real, "p": p}
    F = [n("2027-01-04", "mañana", "2.0", "-1.0"), n("2027-01-07", "mañana", "0.0", "-0.5"), n("2027-01-12", "domingo", "4.0", "", "20")]
    r = fila(L, F, {"aprieta": False, "dos_anios_pb": -10}); assert (r["estado"], r["lado"], r["grado"], r["dias_on_pct"], r["fed_aprieta"]) == ("a favor", "on", "", 64, "no"), r
    r = fila(L, F + [n("2027-01-13", "domingo", "6.0", "", "62")], None); assert (r["estado"], r["grado"], r["tension_prevista_max"], r["fed_aprieta"]) == ("algo a favor", "amortiguado", 62, ""), r
    r = fila(L, F, {"aprieta": True, "dos_anios_pb": 40}); assert (r["estado"], r["lado"], r["lectura_saldo"]) == ("algo en contra", "off", "a favor"), r      # manda el ciclo
    r = fila(L, [n("2027-01-12", "domingo", "6.0", "", "70")], {"aprieta": True, "dos_anios_pb": 40}); assert (r["estado"], r["grado"], r["saldo"]) == ("en contra", "reforzado", ""), r
    assert fila(L, [], {"aprieta": False, "dos_anios_pb": 0}) is None and fila(L, [], None) is None
    assert [lunes_de(date(2027, 1, d)) for d in (8, 9, 10, 11, 13)] == [date(2027, 1, 4), L, L, L, L] and ciclo(L, []) is None
    assert set(r) | {"hecho_utc", "cuando"} == set(CAMPOS)
    print("lectura_semana selftest OK")

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest()
    else: correr(date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else None)
