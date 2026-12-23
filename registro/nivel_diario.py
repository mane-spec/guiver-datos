#!/usr/bin/env python3
"""Aviso de la mañana y previsión del domingo de la tensión de funding (en prueba, no publica).

Tras sombra_diaria.py --registrar (14:10 de Madrid) prevé las sesiones que quedan de la semana con sistema/motor/nivel_funding.py:
  modo «mañana»: con el último SOFR publicado (el de la sesión anterior).
  modo «domingo»: con lo que se sabía el domingo (SOFR hasta el jueves). Se hace el lunes o, si se ejecuta en sábado o domingo, ya para la
                  semana que empieza (23-dic-2026: el usuario elige pares el domingo). Hecha una vez, no se rehace.
Lo guarda en sombra/nivel.csv antes de conocer el resultado y lo cierra cuando sale el SOFR. Una previsión hecha no se reescribe.
Neto de cada día = importes anunciados − vencimientos en manos privadas (TreasuryDirect, campo privateHoldings) del paquete semanal."""
import csv, glob, os, sys
from datetime import date, datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, "..", "sistema", "motor")]
import motor as M, nivel_funding as NF
SALIDA = os.path.join(AQUI, "sombra", "nivel.csv")
CAMPOS = ["fecha", "modo", "hecho_utc", "ultimo_sofr", "cupones_bn", "letras_bn", "sin_importe", "pb_previsto", "p", "aviso", "sofr_iorb_pb", "tenso"]

def netos(carpetas):
    """{fecha: {cupones_bn, letras_bn, sin_importe}} con el anuncio más reciente de cada emisión."""
    em = {}
    for c in carpetas:
        for n in ("subastas_td.csv", "anunciadas_td.csv", "proximas_td.csv"):
            r = os.path.join(c, n)
            if not os.path.exists(r): continue
            for x in csv.DictReader(open(r, encoding="utf-8")):
                k = (x["cusip"], x["issueDate"][:10])
                if x.get("offeringAmount") or k not in em: em[k] = x
    ref = {}                                    # sin importe anunciado: el último del mismo plazo («estimado»)
    for (_, f), x in sorted(em.items(), key=lambda z: z[0][1]):
        if x.get("offeringAmount"): ref[x["securityTerm"]] = x["offeringAmount"]
    out, ven, falta = {}, {}, set()
    for (_, f), x in em.items():
        fam = "letras_bn" if x.get("type") in ("Bill", "CMB") or x.get("securityType") == "Bill" else "cupones_bn"
        o = out.setdefault(f, {"cupones_bn": 0.0, "letras_bn": 0.0, "sin_importe": ""})
        imp = x.get("offeringAmount")
        if not imp: o["sin_importe"] = "estimado"; imp = ref.get(x["securityTerm"]); falta.add((f, fam))
        if imp: o[fam] += float(imp) / 1e9
        if x.get("privateHoldings"): ven[(f, fam)] = max(ven.get((f, fam), 0), float(x["privateHoldings"]) / 1e9)
    for (f, fam), v in ven.items(): out[f][fam] -= v
    for f, fam in falta:                        # sin importe ni vencimientos publicados no hay neto: 0, no el bruto
        if (f, fam) not in ven: out[f][fam] = 0.0
    return {f: {k: round(v, 1) if isinstance(v, float) else v for k, v in o.items()} for f, o in out.items()}

def sesiones(desde, hasta):
    d, out = desde + timedelta(days=1), []
    while d <= hasta:
        if M.habil(d): out.append(d)
        d += timedelta(days=1)
    return out

def leer(r): return list(csv.DictReader(open(r, encoding="utf-8"))) if os.path.exists(r) else []

def correr(hoy=None):
    hoy = hoy or date.today(); D = [r for r in leer(os.path.join(AQUI, "sombra", "diario.csv")) if r["sofr_iorb_pb"] != ""]
    obs = M._tension_observada([{"fecha": r["fecha"], "pb": float(r["sofr_iorb_pb"])} for r in D])
    PAQ = sorted(glob.glob(os.path.join(AQUI, "..", "paquete", "20*"))); N = netos(PAQ); filas = leer(SALIDA); hechas = {(r["fecha"], r["modo"]) for r in filas}
    lunes = hoy - timedelta(days=hoy.weekday()) + timedelta(days=7 if hoy.weekday() >= 5 else 0); viernes = lunes + timedelta(days=4); ahora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    for modo, tope in (("mañana", hoy.isoformat()), ("domingo", (lunes - timedelta(days=3)).isoformat())):
        if modo == "domingo" and 0 < hoy.weekday() < 5: continue
        if modo == "mañana" and hoy.weekday() >= 5: continue
        s = dict(NF.serie_paquete(PAQ[-1] + "/series.csv", tope) if PAQ else []); s.update({r["fecha"]: float(r["sofr_iorb_pb"]) for r in D})
        s = sorted((f, v) for f, v in s.items() if f < tope)
        if not s: continue
        dias = []
        for d in sesiones(date.fromisoformat(s[-1][0]), viernes):
            f = d.isoformat(); c = M.calendario_dia(f); dias.append({"fecha": f, **N.get(f, {}), "fin_mes": c["fin_mes"], "inicio_mes": c["inicio_mes"], "impuestos": c["tax_date"]})
        for p, d in zip(NF.prever([x[1] for x in s], dias), dias):
            f = p["fecha"]
            if f < hoy.isoformat() or (modo == "mañana" and f != hoy.isoformat()) or f in obs or (f, modo) in hechas: continue
            filas.append({"fecha": f, "modo": modo, "hecho_utc": ahora, "ultimo_sofr": s[-1][0], "cupones_bn": d.get("cupones_bn", 0), "letras_bn": d.get("letras_bn", 0),
                          "sin_importe": d.get("sin_importe", ""), "pb_previsto": p["pb"], "p": p["p"], "aviso": p["aviso"], "sofr_iorb_pb": "", "tenso": ""}); print(modo, f, p)
    for r in filas:
        o = obs.get(r["fecha"])
        if r["tenso"] == "" and o: r["sofr_iorb_pb"], r["tenso"] = o["sofr_iorb_pb"], "sí" if o["tenso"] else "no"
    with open(SALIDA, "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=CAMPOS); w.writeheader(); w.writerows(sorted(filas, key=lambda r: (r["fecha"], r["modo"])))

if __name__ == "__main__":
    correr(date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else None)
