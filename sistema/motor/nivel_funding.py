#!/usr/bin/env python3
"""Nivel previsto de SOFR − IORB por día y probabilidad de que la financiación se tense (añadido del 22-dic-2026).

Va AL LADO de la señal del informe (P-065) y de la línea on/off: no cambia ninguna marca, tabla ni probabilidad.
Qué hace: parte del último SOFR − IORB publicado y lo lleva día a día con lo que ya se sabe del calendario: cupones y letras netos que
liquidan (por separado, porque los cupones empujan más), fin e inicio de mes e impuestos. Lo que sobra tiende a volver a la mediana reciente.
La probabilidad sale de repetir el camino muchas veces con los errores pasados. Día tenso = definición única del motor (es_tenso).
Con el SOFR del jueves da la previsión del domingo; con el de ayer, el aviso de la mañana.
Estudio y límites: estudio-base, aprendizajes/base/2026-12-22-sorpresas-funding."""
import csv, json, os, random, statistics, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PROBABLE, VIGILAR = 50, 30      # umbrales fijados antes de medir

def _coef():
    return json.load(open(os.path.join(AQUI, "nivel_funding_coef.json"), encoding="utf-8"))

def tenso(pb, delta):           # misma definición que motor.es_tenso
    return pb >= 0 and (pb >= 5 or delta >= 2)

def serie_paquete(ruta, hasta):
    """[(fecha, pb)] de SOFR − IORB hasta `hasta`, del series.csv del paquete semanal (unas 57 sesiones). Vacío si no está."""
    if not os.path.exists(ruta): return []
    v = {"SOFR": {}, "IORB": {}}
    for x in csv.DictReader(open(ruta, encoding="utf-8")):
        if x["serie"] in v and x["valor"] not in ("", None): v[x["serie"]][x["fecha"]] = float(x["valor"])
    out = []
    for f in sorted(v["SOFR"]):
        io = [k for k in v["IORB"] if k <= f]
        if f <= hasta and io: out.append((f, round((v["SOFR"][f] - v["IORB"][max(io)]) * 100, 1)))
    return out

def prever(serie_pb, dias, coef=None, caminos=4000, semilla=22):
    """serie_pb: SOFR − IORB (pb) de las últimas sesiones publicadas, en orden (usa las 20 últimas para la mediana; mínimo 5).
    dias: sesiones siguientes, en orden y sin saltos: [{fecha, cupones_bn, letras_bn, fin_mes, inicio_mes, impuestos}].
    Devuelve [{fecha, pb, p, aviso}] con pb = nivel medio previsto y p en %."""
    serie = [float(x) for x in serie_pb if x is not None][-20:]
    if len(serie) < 5: return []
    j = coef or _coef(); c, e = j["coef"], j["residuos_pb"]; m = statistics.median(serie)
    rng = random.Random(semilla); xs = [serie[-1]] * caminos; out = []
    for d in dias:
        empuje = (c["cupones_10bn"] * (d.get("cupones_bn") or 0) + c["letras_10bn"] * (d.get("letras_bn") or 0)) / 10 \
            + c["fin_mes"] * bool(d.get("fin_mes")) + c["inicio_mes"] * bool(d.get("inicio_mes")) + c["impuestos"] * bool(d.get("impuestos"))
        nx = [m + c["constante"] + c["inercia"] * (x - m) + empuje + rng.choice(e) for x in xs]
        p = round(100 * sum(tenso(round(b), round(b) - round(a)) for a, b in zip(xs, nx)) / caminos)
        out.append({"fecha": d["fecha"], "pb": round(sum(nx) / caminos, 1), "p": p,
                    "aviso": "probable" if p >= PROBABLE else "vigilar" if p >= VIGILAR else "normal"})
        xs = nx
    return out

def selftest():
    base = {"cupones_bn": 0, "letras_bn": 0}; s = [0, 1, 0, 1, 0, 0, 1, 0]
    f = lambda **k: prever(s, [dict(base, fecha="a", **k)])[0]["p"]
    nada, cup, let = f(), prever(s, [{"fecha": "a", "cupones_bn": 80}])[0]["p"], prever(s, [{"fecha": "a", "letras_bn": 80}])[0]["p"]
    assert cup >= 50 > nada and cup > let > nada, (nada, let, cup)
    assert prever([-12] * 8, [{"fecha": "a", "cupones_bn": 40}])[0]["p"] < 10          # lejos del IORB no hay aviso
    dos = prever(s, [{"fecha": "a", "cupones_bn": 80}, {"fecha": "b"}]); assert dos[1]["p"] > nada   # el día siguiente arrastra
    assert prever([1, 2], [{"fecha": "a"}]) == [] and prever(s, [{"fecha": "a"}]) == prever(s, [{"fecha": "a"}])
    print("nivel_funding selftest OK")

if __name__ == "__main__":
    selftest()
