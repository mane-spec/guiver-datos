#!/usr/bin/env python3
"""Aviso si el viento cambia a mitad de semana (solo informa: el sesgo del domingo NO se toca).

Petición del usuario (23-dic-2026): la lectura del domingo es fija, pero «igualmente, si cambia estaría bien que avisase».
Cada mañana de lunes a jueves, tras nivel_diario.py, se recalcula el saldo con las 5 últimas sorpresas de financiación conocidas
(mismos cortes y mismo suelo de 2,1 pb que saldo_semana.py) y se compara con el lado que salió el domingo (sombra/lectura.csv).
Regla (la D del estudio, la que menos molesta): se avisa cuando el estado recalculado es el FUERTE del lado contrario dos mañanas
seguidas, una sola vez por semana y nunca en viernes. Si el domingo mandaba el ciclo de la Fed («aprieta»), no se avisa: el saldo no cuenta.
La graduación por tensión prevista no se recalcula: el aviso de tensión de cada mañana ya existe y va aparte.

OJO, medido hacia atrás (2024-26, 155 semanas; proyecto, claude/estudio-2026-12-23-aviso-entre-semana): unos 12 avisos al año y solo el
8 % se deshace antes del viernes, pero después del aviso los pares NO hicieron nada distinto (con el signo del aviso 0,00 %, 17 de 36).
Es información sobre la financiación, no una señal para cambiar de lado. El texto del aviso lo dice.
Salidas: sombra/entre_semana.csv (una fila por mañana) y sombra/aviso_entre_semana.md (solo el día que hay aviso)."""
import csv, os, statistics, sys
from datetime import date, datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import saldo_semana as SS
NIVEL, LECTURA = os.path.join(AQUI, "sombra", "nivel.csv"), os.path.join(AQUI, "sombra", "lectura.csv")
SALIDA, AVISO = os.path.join(AQUI, "sombra", "entre_semana.csv"), os.path.join(AQUI, "sombra", "aviso_entre_semana.md")
CAMPOS = ["fecha", "semana", "hecho_utc", "estado_domingo", "lado_domingo", "sesiones", "saldo", "estado_hoy", "contrario_fuerte", "aviso"]
SESIONES = 5
FRASES = {"a favor": "viento a favor de comprar riesgo", "algo a favor": "viento flojo a favor", "algo en contra": "viento flojo en contra", "en contra": "viento en contra"}
LADO = {"a favor": "on", "algo a favor": "on", "algo en contra": "off", "en contra": "off"}
MEDIDO = "Hacia atrás (2024-26) hubo unos 12 avisos así al año y casi ninguno se deshizo antes del viernes, pero los pares no hicieron después nada distinto de una semana normal (17 de 36). Tómalo como información sobre la financiación, no como señal para cambiar de lado."

def recalcular(hoy, filas):
    """Saldo y estado con las últimas 5 sorpresas cerradas antes de `hoy`, o None si no hay 5 de los últimos 10 días."""
    s = sorted((f, x) for f, x in SS.sorpresas(filas).items() if f < hoy.isoformat()); v = s[-SESIONES:]
    if len(v) < SESIONES or v[0][0] < (hoy - timedelta(days=10)).isoformat(): return None
    ant = [x for _, x in s[:-SESIONES]][-SS.MIN_VIVO:]
    sg = max(round(statistics.stdev(ant), 2), SS.SIGMA_PB) if len(ant) >= SS.MIN_VIVO else SS.SIGMA_PB
    z = round(sum(x for _, x in v) / sg, 2); return {"sesiones": len(v), "saldo": z, "estado": SS.lectura(z), "desde": v[0][0], "hasta": v[-1][0]}

def fila(hoy, filas_nivel, lecturas, hechas):
    """La fila de esta mañana, o None si no toca (fin de semana, sin lectura del domingo o sin sorpresas)."""
    if hoy.weekday() >= 5: return None
    lunes = (hoy - timedelta(days=hoy.weekday())).isoformat(); dom = next((r for r in lecturas if r["semana"] == lunes), None); r = recalcular(hoy, filas_nivel)
    if not dom or not r: return None
    base = dom.get("lectura_saldo") or dom["estado"]; ciclo = dom.get("fed_aprieta") == "sí"
    fuerte = (not ciclo) and LADO[r["estado"]] != dom["lado"] and r["estado"] in ("a favor", "en contra")
    ayer = next((x for x in reversed(hechas) if x["semana"] == lunes and x["fecha"] < hoy.isoformat()), None)
    ya = any(x["semana"] == lunes and x["aviso"] == "sí" for x in hechas)
    avisa = fuerte and bool(ayer) and ayer["contrario_fuerte"] == "sí" and not ya and hoy.weekday() <= 3
    return {"fecha": hoy.isoformat(), "semana": lunes, "estado_domingo": dom["estado"], "lado_domingo": dom["lado"], "sesiones": r["sesiones"], "saldo": r["saldo"],
            "estado_hoy": r["estado"], "contrario_fuerte": "sí" if fuerte else "no", "aviso": "sí" if avisa else "no", "_base": base, "_r": r}

def mensaje(f):
    r = f["_r"]; mejor = LADO[f["estado_hoy"]] == "on"
    return "\n".join([f"# El viento ha cambiado a mitad de semana · {f['fecha']}", "",
        f"- **El domingo salió:** {FRASES[f['estado_domingo']]}. Ese sesgo sigue fijo y no lo cambio.",
        f"- **Con los datos de hoy saldría:** {FRASES[f['estado_hoy']]}, y ya van dos mañanas seguidas.",
        f"- **Por qué:** la financiación de las últimas {r['sesiones']} sesiones ({r['desde']} a {r['hasta']}) ha salido {'mejor' if mejor else 'peor'} de lo previsto (saldo {r['saldo']:+.2f}; el corte es {'−1,0' if mejor else '+0,8'}).",
        f"- **Cuánto fiarse:** {MEDIDO}", ""])

def correr(hoy=None):
    hoy = hoy or date.today(); hechas = SS.leer(SALIDA)
    if any(x["fecha"] == hoy.isoformat() for x in hechas): print("entre semana: el", hoy, "ya está apuntado"); return
    f = fila(hoy, SS.leer(NIVEL), SS.leer(LECTURA), hechas)
    if not f: print("entre semana: sin lectura del domingo o sin 5 sorpresas recientes"); return
    if f["aviso"] == "sí": open(AVISO, "w", encoding="utf-8").write(mensaje(f))
    f["hecho_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"); hechas.append({k: f[k] for k in CAMPOS}); print("entre semana", {k: f[k] for k in CAMPOS})
    with open(SALIDA, "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=CAMPOS); w.writeheader(); w.writerows(hechas)

def selftest():
    n = lambda f, real: {"fecha": f, "modo": "mañana", "pb_previsto": "0.0", "sofr_iorb_pb": str(real), "p": ""}
    N = [n(f"2027-01-{d:02d}", -1.0) for d in (4, 5, 6, 7, 8, 11, 12, 13)]          # ocho sesiones mejor de lo previsto
    L = [{"semana": "2027-01-11", "estado": "en contra", "lado": "off", "lectura_saldo": "en contra", "fed_aprieta": "no"}]
    r = recalcular(date(2027, 1, 12), N); assert r["sesiones"] == 5 and r["saldo"] == round(-5 / SS.SIGMA_PB, 2) and r["estado"] == "a favor" and r["hasta"] == "2027-01-11", r
    f1 = fila(date(2027, 1, 12), N, L, []); assert (f1["contrario_fuerte"], f1["aviso"]) == ("sí", "no"), f1                 # primera mañana: aún no
    h = [{k: f1[k] for k in CAMPOS if k != "hecho_utc"}]
    f2 = fila(date(2027, 1, 13), N, L, h); assert f2["aviso"] == "sí" and "sigue fijo" in mensaje(f2) and "no como señal" in mensaje(f2), f2   # segunda seguida: aviso
    h.append({k: f2[k] for k in CAMPOS if k != "hecho_utc"})
    assert fila(date(2027, 1, 14), N, L, h)["aviso"] == "no"                                                              # una vez por semana
    assert fila(date(2027, 1, 15), N, L, h[:1] + [{**h[1], "aviso": "no", "fecha": "2027-01-14"}])["aviso"] == "no"        # el viernes no se avisa
    assert fila(date(2027, 1, 13), N, [{**L[0], "fed_aprieta": "sí"}], h[:1])["contrario_fuerte"] == "no"                  # manda el ciclo: no se avisa
    assert fila(date(2027, 1, 13), N, [{**L[0], "estado": "a favor", "lado": "on"}], h[:1])["contrario_fuerte"] == "no"     # mismo lado: nada
    assert fila(date(2027, 1, 16), N, L, h) is None and fila(date(2027, 1, 13), N, [], h) is None and recalcular(date(2027, 1, 12), N[:3]) is None
    assert recalcular(date(2027, 2, 15), N) is None                                                                       # sorpresas viejas no valen
    print("aviso_entre_semana selftest OK")

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest()
    else: correr(date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else None)
