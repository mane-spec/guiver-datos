#!/usr/bin/env python3
"""Motor 7 — probabilidades diarias de la semana siguiente (propuesta de la revisión del 18-dic-2026).

Qué hace (y qué no):
- Predice la probabilidad de DÍA FUERTE (risk-on u off según la cesta de 9.0) para cada día hábil de la semana OBJ,
  con lo que se sabe el domingo: VIX al cierre del viernes (log, percentil de 1 año, VIX/VIX3M) + calendario del
  día (lunes, viernes, inicio/fin de mes, FOMC, CPI, empleo, subasta 10Y/20Y/30Y) + posición del día en la semana.
- El LADO no tiene señal demostrada desde el domingo (prueba por horizonte, protocolo fijado antes; ningún modelo
  superó a «siempre sube»). Por eso el reparto entre on y off, y el de los neutrales entre lateral alcista, plano y
  lateral bajista, es la frecuencia histórica. El informe debe decirlo así.
- Validación (aprendizajes/base/2026-12-18-base-historica/, rama estudio-base): hacia delante mes a mes desde
  ene-2025, ~490 días y ~100 semanas. Frente a la base: RPS −0,0034 [−0,006; −0,001] y Brier con laterales −0,021
  [−0,037; −0,007] (IC 90 % por semanas). Frente a la referencia VIX + calendario con lado logístico: empate.

Uso:
  python3 motor7.py prob <series.csv> <CORTE AAAA-MM-DD> [datos3.json] [salida.json]
      datos3.json (opcional): días OBJ de la Parte 3; de ahí salen las fechas, los festivos (bonos_abierto) y las
      subastas largas (dispersión sub_10y_30y / sub_20y). Sin él: lunes a viernes siguientes al corte.
  python3 motor7.py metricas <prob.json> <resultados.json>   # RPS, Brier con laterales y dirección de una semana
  python3 motor7.py selftest
"""
import csv, json, math, os, sys, datetime as dt

AQUI = os.path.dirname(os.path.abspath(__file__))
VERSION = "motor7 v2.1+VIX9D (18-dic-2026; etiqueta v2.1, coeficientes congelados = registro/motor_final_coef.json)"
SUBASTAS_LARGAS = ("sub_10y_30y", "sub_20y")

def cargar(nombre):
    return json.load(open(os.path.join(AQUI, nombre)))

def serie(series_csv, nombre, hasta):
    out = []
    for r in csv.DictReader(open(series_csv)):
        if r["serie"] == nombre and r["fecha"] <= hasta and r["valor"] not in ("", None):
            try: out.append((r["fecha"], float(r["valor"])))
            except ValueError: pass
    return sorted(out)

def dias_obj(corte, datos3=None):
    if datos3 and datos3.get("dias"):
        return list(datos3["dias"])
    c = dt.date.fromisoformat(corte)
    lunes = c + dt.timedelta(days=(7 - c.weekday()) % 7 or 7)
    return [{"fecha": (lunes + dt.timedelta(days=i)).isoformat()} for i in range(5)]

def variables_vix(series_csv, corte, coef):
    avisos = []
    vix = serie(series_csv, "VIXCLS", corte); v3 = serie(series_csv, "VXVCLS", corte)
    # Respaldo de Cboe (mismo índice; FRED lo copia de Cboe) si FRED falla o va por detrás.
    vc = serie(series_csv, "VIX_CBOE", corte); v3c = serie(series_csv, "VIX3M_CBOE", corte)
    if vc and (not vix or vc[-1][0] > vix[-1][0]):
        avisos.append("VIX de Cboe (VIX_CBOE) en lugar de VIXCLS de FRED"); vix = vc
    if v3c and (not v3 or v3c[-1][0] > v3[-1][0]):
        avisos.append("VIX 3M de Cboe (VIX3M_CBOE) en lugar de VXVCLS de FRED"); v3 = v3c
    if not vix:
        avisos.append("sin VIX en el paquete: se usa la mediana del entrenamiento (el motor queda en la base)")
        return None, None, None, avisos
    fecha, v = vix[-1]
    hist = [x for _, x in vix[-252:]]
    if len(hist) < 200: avisos.append(f"VIX con solo {len(hist)} cierres para el percentil de 1 año (se esperaban ≥ 200)")
    pct = sum(1 for x in hist if x <= v) / len(hist)
    term = None
    if v3 and v3[-1][0] == fecha: term = v / v3[-1][1]
    elif v3: avisos.append(f"VIX 3M con fecha {v3[-1][0]} ≠ VIX {fecha}: estructura con la mediana del entrenamiento")
    else: avisos.append("sin VIX 3M: estructura con la mediana del entrenamiento")
    if fecha < corte: avisos.append(f"último VIX del {fecha}, anterior al corte {corte}")
    v9 = serie(series_csv, "VIX9D", corte); r9 = None
    if v9 and v9[-1][0] == fecha: r9 = v9[-1][1] / v
    elif v9: avisos.append(f"VIX9D con fecha {v9[-1][0]} ≠ VIX {fecha}: VIX9D/VIX con la mediana del entrenamiento")
    else: avisos.append("sin VIX9D en el paquete: VIX9D/VIX con la mediana del entrenamiento")
    return {"fecha": fecha, "vix": v, "vix_log": math.log(v), "vix_pctl_1a": pct, "vix_pctl": pct, "vix_term": term, "vix9d_vix": r9}, pct, term, avisos

def es_habil(d, festivos): return d.weekday() < 5 and d.isoformat() not in festivos

def prob(series_csv, corte, datos3=None):
    coef = cargar("motor7_coef.json"); cal = cargar("calendario_eventos.json")
    vx, _, _, avisos = variables_vix(series_csv, corte, coef)
    dias = dias_obj(corte, datos3)
    festivos = {d["fecha"] for d in dias if d.get("bonos_abierto") is False}
    habiles = [d for d in dias if d["fecha"] not in festivos]
    med = dict(zip(coef["vars"], coef["mediana"])); mu = dict(zip(coef["vars"], coef["media"])); sd = dict(zip(coef["vars"], coef["desv"]))
    w = dict(zip(coef["vars"], coef["coef"]))
    q = coef["on_si_fuerte"]; rep = coef["neutral_reparto"]
    out = []
    for h, d in enumerate(habiles, start=1):
        f = d["fecha"]; fd = dt.date.fromisoformat(f)
        if h == 1:   # último día hábil antes de la semana OBJ: el del último cierre del VIX (cubre fines de semana y festivos)
            prev = dt.date.fromisoformat(vx["fecha"]) if vx else dt.date.fromisoformat(corte)
            while prev.weekday() >= 5: prev -= dt.timedelta(days=1)
        else:
            prev = dt.date.fromisoformat(habiles[h - 2]["fecha"])
        nxt = fd + dt.timedelta(days=1)
        while not es_habil(nxt, festivos): nxt += dt.timedelta(days=1)
        ids = {(e["id"] if isinstance(e, dict) else e) for e in d.get("dispersion", [])}
        ev = {"fomc": f in cal["fomc"], "cpi": f in cal["cpi"], "nfp": f in cal["nfp"], "subasta_larga": bool(ids & set(SUBASTAS_LARGAS))}
        x = {"vix_log": vx["vix_log"] if vx else None, "vix_pctl_1a": vx["vix_pctl_1a"] if vx else None,
             "vix_pctl": vx["vix_pctl"] if vx else None, "vix_term": vx["vix_term"] if vx else None,
             "vix9d_vix": vx["vix9d_vix"] if vx else None, "empleo": ev["nfp"],
             "lunes": fd.weekday() == 0, "viernes": fd.weekday() == 4,
             "inicio_mes": prev.month != fd.month, "fin_mes": nxt.month != fd.month, **ev}
        x.update({f"h{k}": h == k for k in range(1, 6)})
        z = coef["intercepto"]
        for k in coef["vars"]:
            val = x.get(k); val = med[k] if val is None else float(val)
            z += w[k] * (val - mu[k]) / sd[k]
        pf = 1 / (1 + math.exp(-z))
        if "platt" in coef:   # calibración de Platt del motor final (v2.1)
            lg = math.log(pf / (1 - pf)); pf = 1 / (1 + math.exp(-(coef["platt"]["a"] * lg + coef["platt"]["b"])))
        on, off = round(100 * pf * q), round(100 * pf * (1 - q)); neu = 100 - on - off
        la, lb = round(neu * rep["lateral alcista"]), round(neu * rep["lateral bajista"])
        out.append({"fecha": f, "h": h, "p_fuerte": round(100 * pf, 1), "prob": {"on": on, "neu": neu, "off": off},
                    "neutral": {"lateral alcista": la, "plano": neu - la - lb, "lateral bajista": lb},
                    "eventos": [k for k, v in ev.items() if v] + (["inicio de mes"] if x["inicio_mes"] else []) + (["fin de mes"] if x["fin_mes"] else [])})
    for f in sorted(festivos): out.append({"fecha": f, "festivo": True, "nota": "mercado de bonos cerrado: sin previsión"})
    out.sort(key=lambda r: r["fecha"])
    return {"version": VERSION, "corte": corte, "vix": vx, "avisos": avisos,
            "lado": "sin señal demostrada desde el domingo: reparto histórico (on {:.0f} % de los días fuertes)".format(100 * q),
            "entrenamiento": {k: coef[k] for k in ("dias_entrenamiento", "pares_entrenamiento", "desde", "hasta", "frecuencia_fuerte_5_anios") if k in coef}, "dias": out}

# ------------------------------------------------------------------ evaluación (métricas acordadas el 18-dic)
O = {"on": (1, 0, 0), "neu": (0, 1, 0), "off": (0, 0, 1)}
SUAVE = {"lateral bajista": (0, .75, .25), "lateral alcista": (.25, .75, 0)}
def objetivo(res, tramo=None): return (SUAVE.get(tramo) if res == "neu" else None) or O[res]
def rps(p, t):
    c1 = p[0] - t[0]; c2 = p[0] + p[1] - t[0] - t[1]; return (c1 * c1 + c2 * c2) / 2
def brier(p, t): return sum((p[i] - t[i]) ** 2 for i in range(3))

def metricas(pr, resultados):
    """pr = salida de prob; resultados = {fecha: {"resultado": on|neu|off|nc, "tramo": ...}} → RPS y Brier con laterales."""
    filas = []
    for d in pr["dias"]:
        r = resultados.get(d["fecha"])
        if d.get("festivo") or not r or r.get("resultado") in (None, "nc"): continue
        p = (d["prob"]["on"] / 100, d["prob"]["neu"] / 100, d["prob"]["off"] / 100); t = objetivo(r["resultado"], r.get("tramo"))
        filas.append({"fecha": d["fecha"], "rps": round(rps(p, t), 4), "brier_lat": round(brier(p, t), 4)})
    n = len(filas) or 1
    return {"dias": filas, "rps": round(sum(f["rps"] for f in filas) / n, 4), "brier_lat": round(sum(f["brier_lat"] for f in filas) / n, 4)}

# ------------------------------------------------------------------ autotest
def selftest():
    import tempfile
    tmp = tempfile.mkdtemp(); p = os.path.join(tmp, "series.csv")
    def escribir(nivel_final):
        with open(p, "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["serie", "fecha", "valor", "unidad", "fuente", "estado", "retraso_dias", "nota"])
            d = dt.date(2025, 12, 1); i = 0
            while d <= dt.date(2026, 12, 18):
                if d.weekday() < 5:
                    v = 15 + 3 * math.sin(i / 20); i += 1
                    if d == dt.date(2026, 12, 18): v = nivel_final
                    w.writerow(["VIXCLS", d.isoformat(), round(v, 2), "índice", "FRED", "", 0, ""])
                    w.writerow(["VXVCLS", d.isoformat(), round(v * 1.08, 2), "índice", "FRED", "", 0, ""])
                d += dt.timedelta(days=1)
    escribir(14.0); calma = prob(p, "2026-12-18")
    escribir(32.0); tension = prob(p, "2026-12-18")
    for r in (calma, tension):
        assert len(r["dias"]) == 5 and r["dias"][0]["fecha"] == "2026-12-21", r["dias"]
        for d in r["dias"]:
            assert d["prob"]["on"] + d["prob"]["neu"] + d["prob"]["off"] == 100
            assert sum(d["neutral"].values()) == d["prob"]["neu"]
    assert any(t["p_fuerte"] != c["p_fuerte"] for t, c in zip(tension["dias"], calma["dias"])), "el VIX debe mover P(día fuerte)"
    # equivalencia con la fórmula del registro en vivo (registro/registro.py, motor_final_coef.json)
    coef = cargar("motor7_coef.json"); x = dict(zip(coef["vars"], [None] * len(coef["vars"])))
    vix = [v for _, v in serie(p, "VIXCLS", "2026-12-18")]; v = vix[-1]
    x.update(vix_log=math.log(v), vix_pctl=sum(1 for y in vix[-252:] if y <= v) / len(vix[-252:]),
             vix_term=v / serie(p, "VXVCLS", "2026-12-18")[-1][1], vix9d_vix=None,
             lunes=0.0, viernes=0.0, inicio_mes=0.0, fin_mes=0.0, empleo=0.0, h1=0.0, h2=1.0, h3=0.0, h4=0.0, h5=0.0)
    zs = sum(coef["coef"][i] * ((coef["mediana"][i] if x[n] is None else x[n]) - coef["media"][i]) / coef["desv"][i] for i, n in enumerate(coef["vars"]))
    pp = 1 / (1 + math.exp(-(zs + coef["intercepto"]))); lg = math.log(pp / (1 - pp))
    ref = 100 / (1 + math.exp(-(coef["platt"]["a"] * lg + coef["platt"]["b"])))
    assert abs(tension["dias"][1]["p_fuerte"] - round(ref, 1)) < 0.11, (tension["dias"][1]["p_fuerte"], ref)
    # empleo: el 8-ene-2027 debe tener más movimiento que un viernes sin evento con el mismo VIX
    escribir(18.0)
    d3 = {"dias": [{"fecha": "2027-01-04"}, {"fecha": "2027-01-05"}, {"fecha": "2027-01-06"}, {"fecha": "2027-01-07"}, {"fecha": "2027-01-08"}]}
    r = prob(p, "2026-12-18", d3)
    assert "nfp" in r["dias"][4]["eventos"]
    d3b = {"dias": [{"fecha": "2026-12-21"}, {"fecha": "2026-12-22"}, {"fecha": "2026-12-23"}, {"fecha": "2026-12-24"}, {"fecha": "2026-12-25", "bonos_abierto": False}]}
    r2 = prob(p, "2026-12-18", d3b)
    assert r2["dias"][4].get("festivo") and len([d for d in r2["dias"] if not d.get("festivo")]) == 4
    d3c = {"dias": [{"fecha": "2027-01-11"}, {"fecha": "2027-01-12"}, {"fecha": "2027-01-13"}, {"fecha": "2027-01-14"}, {"fecha": "2027-01-15"}]}
    r4 = prob(p, "2026-12-18", d3c)
    assert r["dias"][4]["p_fuerte"] > r4["dias"][4]["p_fuerte"], "el viernes de empleo debe tener más movimiento que otro viernes"
    r5 = prob(p, "2027-01-03", {"dias": [{"fecha": "2027-01-04"}]})
    assert "inicio de mes" in r5["dias"][0]["eventos"], "con corte en domingo, el lunes 4-ene es inicio de mes"
    # sin VIX: queda en la base y avisa
    open(p, "w").write("serie,fecha,valor,unidad,fuente,estado,retraso_dias,nota\n")
    r3 = prob(p, "2026-12-18"); assert r3["avisos"] and r3["dias"][0]["prob"]["on"] + r3["dias"][0]["prob"]["neu"] + r3["dias"][0]["prob"]["off"] == 100
    m = metricas(calma, {"2026-12-21": {"resultado": "neu", "tramo": "lateral bajista"}, "2026-12-22": {"resultado": "off"}})
    assert len(m["dias"]) == 2 and 0 <= m["rps"] <= 1
    print("motor7 selftest OK")

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "selftest": selftest()
    elif a[0] == "prob":
        d3 = json.load(open(a[3])) if len(a) > 3 and a[3] != "-" else None
        r = prob(a[1], a[2], d3); txt = json.dumps(r, indent=1, ensure_ascii=False)
        if len(a) > 4: open(a[4], "w").write(txt)
        print(txt)
    elif a[0] == "metricas":
        print(json.dumps(metricas(json.load(open(a[1])), json.load(open(a[2]))), indent=1, ensure_ascii=False))
    else: print(__doc__)
