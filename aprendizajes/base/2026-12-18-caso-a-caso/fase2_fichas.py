#!/usr/bin/env python3
"""Fase 2a: ficha de contexto por evento con SOLO lo conocido la víspera (vintage D-1 y cierres de D-1).
Salida: fichas.csv (una fila por evento: rasgos numéricos, sorpresa real, resultado del día) y fichas.json.
Uso: python3 fase2_fichas.py  (necesita datos/ de fase1_bajar.py)"""
import csv, json, os, math, bisect, statistics as st, datetime as dt
AQUI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(AQUI, "datos"); V = os.path.join(D, "vint")
B = os.path.join(AQUI, "..")
CAL = json.load(open(os.path.join(B, "2026-12-18-datos-opciones-calendario", "calendario_eventos.json")))
DIAS = {r["fecha"]: r for r in csv.DictReader(open(os.path.join(B, "2026-12-18-etiqueta-v2", "dias_v21.csv")))}

def leer_csv(p):
    filas = list(csv.reader(open(p)))
    cab = filas[0]; out = {c: {} for c in cab[1:]}
    for r in filas[1:]:
        for c, v in zip(cab[1:], r[1:]):
            try: out[c][r[0]] = float(v)
            except ValueError: pass
    return out

ALF = {}
A = os.path.join(D, "alfred")
if os.path.isdir(A):
    for fn in os.listdir(A):
        if fn.endswith(".csv"): ALF[fn[:-4]] = leer_csv(os.path.join(A, fn))
VFECHAS = {s: sorted((c.rsplit("_", 1)[1], c) for c in cols if "_" in c) for s, cols in ALF.items()}
_cache = {}
def vint(fecha):
    """{serie: {observación: valor}} tal como se conocía en 'fecha': la última vintage de ALFRED con fecha <= 'fecha'."""
    if fecha not in _cache:
        tag = fecha.replace("-", ""); v = {}
        for s, lst in VFECHAS.items():
            i = bisect.bisect_right([x[0] for x in lst], tag) - 1
            if i >= 0: v[s] = ALF[s][lst[i][1]]
        _cache[fecha] = v or None
    return _cache[fecha]

ACT = {}
for f in os.listdir(D):
    if f.endswith(".csv") and os.path.isfile(os.path.join(D, f)):
        s = leer_csv(os.path.join(D, f)); ACT.update(s)
FS = {k: sorted(v) for k, v in ACT.items()}

def ultimo(s, fecha, atras=0):
    """valor de la serie diaria s en la última fecha < fecha, retrocediendo 'atras' observaciones."""
    if s not in FS: return None
    i = bisect.bisect_left(FS[s], fecha) - 1 - atras
    return ACT[s][FS[s][i]] if i >= 0 else None

def ultimo_dias(s, fecha, dias):
    f = (dt.date.fromisoformat(fecha) - dt.timedelta(days=dias)).isoformat()
    return ultimo(s, f)

def pctl(s, fecha, años=10, media_dias=1):
    """percentil del valor de la víspera dentro de los 'años' anteriores."""
    if s not in FS: return None
    i = bisect.bisect_left(FS[s], fecha) - 1
    if i < 0: return None
    ini = (dt.date.fromisoformat(fecha) - dt.timedelta(days=365 * años)).isoformat()
    j = bisect.bisect_left(FS[s], ini)
    hist = [ACT[s][FS[s][k]] for k in range(j, i + 1)]
    if len(hist) < 50: return None
    x = st.mean(hist[-media_dias:])
    return round(sum(h <= x for h in hist) / len(hist), 3)

def serie_mensual(v, s):
    if v is None or s not in v: return []
    return [v[s][k] for k in sorted(v[s])]

def cambios(xs, pct=True):
    return [((b / a - 1) * 100 if pct else b - a) for a, b in zip(xs, xs[1:]) if a]

def r(x, n=3): return None if x is None else round(x, n)

def objetivo_fed(fecha):
    for s in ("DFEDTARU", "DFEDTAR"):
        v = ultimo(s, fecha)
        if v is not None and (s == "DFEDTAR" or fecha >= "2008-12-17"): return v
    return ultimo("DFF", fecha)

def ficha(fecha, tipo):
    vis = (dt.date.fromisoformat(fecha) - dt.timedelta(days=1)).isoformat()
    va, vd = vint(vis), vint(fecha)
    if va is None: return None
    f = {"fecha": fecha, "tipo": tipo}
    # inflación
    core = serie_mensual(va, "CPILFESL"); head = serie_mensual(va, "CPIAUCSL")
    cc = cambios(core)
    if len(cc) >= 12:
        f["ipc_sub_mm_ult"] = r(cc[-1]); f["ipc_sub_3m_anual"] = r(((1 + st.mean(cc[-3:]) / 100) ** 12 - 1) * 100)
        f["ipc_sub_ia"] = r((core[-1] / core[-13] - 1) * 100)
        f["ipc_sub_ia_hace6m"] = r((core[-7] / core[-19] - 1) * 100) if len(core) >= 19 else None
    if len(head) >= 13: f["ipc_ia"] = r((head[-1] / head[-13] - 1) * 100)
    pce = serie_mensual(va, "PCEPILFE")
    if len(pce) >= 13: f["pce_sub_ia"] = r((pce[-1] / pce[-13] - 1) * 100)
    f["breakeven10_cambio_1m"] = r((ultimo("T10YIE", fecha) or 0) - (ultimo_dias("T10YIE", fecha, 30) or 0)) if ultimo("T10YIE", fecha) else None
    # empleo
    pay = serie_mensual(va, "PAYEMS"); dp = cambios(pay, pct=False)
    if len(dp) >= 6: f["nominas_ult"] = r(dp[-1], 0); f["nominas_3m"] = r(st.mean(dp[-3:]), 0); f["nominas_12m"] = r(st.mean(dp[-12:]), 0) if len(dp) >= 12 else None
    un = serie_mensual(va, "UNRATE")
    if len(un) >= 13: f["paro"] = un[-1]; f["paro_cambio_3m"] = r(un[-1] - un[-4]); f["paro_min12_dif"] = r(un[-1] - min(un[-13:]))
    ah = serie_mensual(va, "CES0500000003")
    if len(ah) >= 13: f["salarios_ia"] = r((ah[-1] / ah[-13] - 1) * 100)
    ic = serie_mensual(va, "ICSA")
    if len(ic) >= 17: f["peticiones_4s_vs_13s_%"] = r((st.mean(ic[-4:]) / st.mean(ic[-17:-4]) - 1) * 100)
    # actividad y consumo
    for s, n in (("INDPRO", "produccion_ind_3m_%"), ("RSAFS", "ventas_minoristas_3m_%"), ("PCEC96", "consumo_real_3m_%"), ("DGORDER", "pedidos_duraderos_3m_%"), ("HOUST", "viviendas_3m_%")):
        x = serie_mensual(va, s)
        if len(x) >= 4 and x[-4]: f[n] = r((x[-1] / x[-4] - 1) * 100)
    cf = serie_mensual(va, "CFNAI")
    if len(cf) >= 3: f["cfnai_3m"] = r(st.mean(cf[-3:]))
    um = serie_mensual(va, "UMCSENT")
    if len(um) >= 4: f["confianza_consumidor"] = um[-1]; f["confianza_cambio_3m"] = r(um[-1] - um[-4])
    for s, n in (("GACDFSA066MSFRBPHI", "encuesta_filadelfia"), ("GACDISA066MSFRBNY", "encuesta_empire")):   # sin vintages: fuga leve declarada
        x = [ACT[s][k] for k in FS.get(s, []) if k < fecha[:8] + "01" or (k[:7] < fecha[:7])]
        if len(x) >= 4: f[n] = x[-1]; f[n + "_cambio_3m"] = r(x[-1] - x[-4])
    # tipos y lo descontado
    obj = objetivo_fed(fecha); obj6 = objetivo_fed((dt.date.fromisoformat(fecha) - dt.timedelta(days=182)).isoformat())
    if obj is not None and obj6 is not None:
        f["fed_objetivo"] = obj; f["fed_cambio_6m"] = r(obj - obj6)
        f["ciclo_tipos"] = "subida" if obj - obj6 > 0.1 else "bajada" if obj - obj6 < -0.1 else "pausa"
    y2 = ultimo("DGS2", fecha)
    if y2 is not None and obj is not None: f["descuento_2a_menos_fed"] = r(y2 - obj)
    tb = ultimo("DTB3", fecha)
    if tb is not None and obj is not None: f["descuento_3m_menos_fed"] = r(tb - obj)
    y2_20 = ultimo("DGS2", fecha, 20)
    if y2 is not None and y2_20 is not None: f["2a_cambio_20s"] = r(y2 - y2_20)
    f["curva_10a_2a"] = r(ultimo("T10Y2Y", fecha))
    prox = [x for x in sorted(CAL["fomc"]) if x >= fecha]
    f["dias_a_fomc"] = (dt.date.fromisoformat(prox[0]) - dt.date.fromisoformat(fecha)).days if prox else None
    # global
    e, e6 = ultimo("ECBDFR", fecha), ultimo_dias("ECBDFR", fecha, 182)
    if e is not None and e6 is not None: f["bce_cambio_6m"] = r(e - e6)
    for s, n, dd in (("DTWEXBGS", "dolar_1m_%", 30), ("DCOILWTICO", "petroleo_1m_%", 30), ("NASDAQCOM", "nasdaq_1m_%", 30)):
        a, b = ultimo_dias(s, fecha, dd), ultimo(s, fecha)
        if a and b: f[n] = r((b / a - 1) * 100)
    # liquidez y estrés
    def neta(fe):
        w, t, rr = ultimo("WALCL", fe), ultimo("WTREGEN", fe), ultimo("RRPONTSYD", fe)
        return None if w is None or t is None else w - t - (rr or 0) * 1000
    n0, n4 = neta(fecha), neta((dt.date.fromisoformat(fecha) - dt.timedelta(days=28)).isoformat())
    if n0 and n4: f["liquidez_neta_4s_%"] = r((n0 / n4 - 1) * 100)
    f["nfci"] = r(ultimo("NFCI", fecha)); f["nfci_cambio_4s"] = r((ultimo("NFCI", fecha) or 0) - (ultimo("NFCI", fecha, 4) or 0)) if ultimo("NFCI", fecha) is not None else None
    # incertidumbre y geopolítica
    f["vix_pctl_10a"] = pctl("VIXCLS", fecha); f["epu_pctl_10a"] = pctl("USEPUINDXD", fecha, media_dias=7)
    f["gpr_pctl_10a"] = pctl("GPRD", fecha, media_dias=7)
    # sorpresa real (vintage del día D frente a lo esperado con D-1). Se guarda para puntuar; NO entra en la ficha previa.
    if vd is not None:
        if tipo == "cpi":
            cd = cambios(serie_mensual(vd, "CPILFESL"))
            if cd and cc and len(cd) > len(cc) - 2:
                f["_dato_sub_mm"] = r(cd[-1]); f["_esperado_sub_mm"] = r(st.mean(cc[-3:])); f["_sorpresa"] = r(cd[-1] - st.mean(cc[-3:]))
        if tipo == "nfp":
            dd_ = cambios(serie_mensual(vd, "PAYEMS"), pct=False)
            if dd_ and dp:
                f["_dato_nominas"] = r(dd_[-1], 0); f["_esperado_nominas"] = r(st.mean(dp[-3:]), 0); f["_sorpresa"] = r(dd_[-1] - st.mean(dp[-3:]), 0)
    if tipo == "fomc":
        o1 = None
        for s in ("DFEDTARU", "DFEDTAR"):
            if s in ACT and fecha in ACT[s]: o1 = ACT[s][fecha]; break
        if o1 is not None and obj is not None: f["_decision"] = r(o1 - obj)
    d = DIAS.get(fecha)
    if d: f["_clase"] = d["clase"]; f["_nota"] = d["nota"]
    return f

def main():
    filas = []
    for tipo in ("cpi", "nfp", "fomc"):
        for fe in sorted(CAL[tipo]):
            if "2006-06-01" <= fe <= "2026-12-17":
                x = ficha(fe, tipo)
                if x: filas.append(x)
    claves = sorted({k for x in filas for k in x}, key=lambda k: (k.startswith("_"), k))
    with open(os.path.join(AQUI, "fichas.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=claves); w.writeheader(); w.writerows(filas)
    json.dump(filas, open(os.path.join(AQUI, "fichas.json"), "w"), indent=0, ensure_ascii=False)
    cobertura = {k: round(sum(x.get(k) is not None for x in filas) / len(filas), 2) for k in claves}
    json.dump({"eventos": len(filas), "cobertura": cobertura}, open(os.path.join(AQUI, "fichas_cobertura.json"), "w"), indent=1)
    print(len(filas), "fichas"); print(json.dumps(cobertura, indent=0))

if __name__ == "__main__": main()
