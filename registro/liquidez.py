#!/usr/bin/env python3
"""Contexto de liquidez (GLI) y registro en sombra de las pistas del lado (19-dic-2026, «pruébalo» de Mario).

GLI de sustitución = liquidez neta de la Fed (WALCL − TGA − RRP) + activos del BCE × EURUSD + activos del BoJ / USDJPY,
en millones de USD (sin PBoC ni BoE). Es el mismo cálculo que estudio-base, 2026-12-19-gli-ciclo. NO es una señal
demostrada: en 2012–2026 ninguna variante pasó el umbral (el giro al alza a 2 meses se quedó en p 0,07). Va al informe
como contexto declarado y las pistas se apuntan cada semana, antes de que pase, para validarlas con datos nuevos.
Solo biblioteca estándar.
"""
import bisect, datetime as dt
from registro import leer_fred, etiquetas, CACHE

def _asof(serie, fechas_ord, f):
    i = bisect.bisect_right(fechas_ord, f) - 1
    return serie[fechas_ord[i]] if i >= 0 else None

def gli(carpeta=CACHE):
    s = {k: leer_fred(k, carpeta) for k in ("WALCL", "WTREGEN", "RRPONTSYD", "ECBASSETSW", "JPNASSETS", "DEXUSEU", "DEXJPUS")}
    if not s["WALCL"] or not s["ECBASSETSW"] or not s["JPNASSETS"]: return []
    orden = {k: sorted(v) for k, v in s.items()}
    out = []
    for w in orden["WALCL"]:
        if w < "2007-01-01": continue
        v = {k: _asof(s[k], orden[k], w) for k in s if k != "WALCL"}
        if None in (v["WTREGEN"], v["ECBASSETSW"], v["JPNASSETS"], v["DEXUSEU"], v["DEXJPUS"]): continue
        g = s["WALCL"][w] - v["WTREGEN"] - (v["RRPONTSYD"] or 0) * 1000 + v["ECBASSETSW"] * v["DEXUSEU"] + v["JPNASSETS"] * 100 / v["DEXJPUS"]
        out.append((w, g))
    return out

def contexto(viernes, carpeta=CACHE):
    import math
    serie = gli(carpeta)
    lim = (dt.date.fromisoformat(viernes) - dt.timedelta(days=9)).isoformat()   # balances con una semana de retraso
    serie = [x for x in serie if x[0] <= lim]
    if len(serie) < 31:
        return {"ok": False, "error": "faltan balances de la Fed, el BCE o el BoJ en la caché (FRED)"}
    lg = [math.log(g) for _, g in serie]
    s1 = [lg[i] - lg[i - 13] if i >= 13 else None for i in range(len(lg))]
    s2 = [s1[i] - s1[i - 13] if i >= 26 else None for i in range(len(lg))]
    i = len(lg) - 1
    imp, ace = s1[i], s2[i]
    giro = ace > 0 and min(s2[i - 4:i]) < 0
    fase = ("expansión acelerando" if imp > 0 and ace > 0 else "expansión frenando" if imp > 0 else
            "contracción frenando" if ace > 0 else "contracción acelerando")
    acompana = "acompaña al on" if imp > 0 and ace > 0 else "no acompaña" if imp <= 0 and ace <= 0 else "mixta"
    et = etiquetas(carpeta)
    hasta = [r for r in et if r["fecha"] <= viernes][-65:]
    tend = round(sum(r["nota"] for r in hasta), 2) if len(hasta) >= 60 else None
    texto = f"Liquidez (GLI Fed + BCE + BoJ, semana del {serie[i][0]}): {fase}, {acompana}; impulso a 13 semanas {imp * 100:+.1f} %"
    if giro: texto += "; giro al alza reciente"
    if tend is not None: texto += f"; tendencia de la cesta a 13 semanas {'on' if tend > 0 else 'off'} ({tend:+.1f})"
    nota_hist = ("Histórico 2012–26 con la cesta en tendencia off: con el GLI en expansión acelerando se pasó a on en 1–3 meses "
                 "el 72–77 % de las veces, sin ella el 62–72 %. Contexto, no señal demostrada (el giro al alza a 2 meses dio p 0,07).")
    return {"ok": True, "semana_balance": serie[i][0], "impulso_13s": round(imp, 4), "aceleracion": round(ace, 4),
            "giro_al_alza": bool(giro), "fase": fase, "acompana": acompana, "tendencia_cesta_13s": tend,
            "texto": texto, "historico": nota_hist}

def _tercer_viernes(a, m):
    d = dt.date(a, m, 1); d += dt.timedelta(days=(4 - d.weekday()) % 7); return d + dt.timedelta(days=14)

def pistas(viernes, dias, fomc, carpeta=CACHE):
    """Lo que diría cada pista, apuntado antes de la semana. Ninguna aprobó: se registran para validarlas en vivo."""
    import math
    c = contexto(viernes, carpeta); out = {}
    if c.get("ok"):
        out["gli_giro_al_alza_2m"] = {"dice": "on" if c["giro_al_alza"] else "sin señal", "p_estudio": 0.07}
        out["gli_expansion_acelerando_1_3m"] = {"dice": "on" if c["fase"] == "expansión acelerando" else "sin señal"}
    g2 = leer_fred("DGS2", carpeta); nq = leer_fred("NASDAQCOM", carpeta)
    f2 = [f for f in sorted(g2) if f <= viernes]; fq = [f for f in sorted(nq) if f <= viernes]
    if len(f2) > 64 and len(fq) > 64:
        d2 = g2[f2[-1]] - g2[f2[-64]]; rq = math.log(nq[fq[-1]] / nq[fq[-64]])
        dice = "on" if d2 < -0.25 and rq > 0 else "sin señal"
        out["ciclo_2y_con_bolsa"] = {"cambio_2y_3m_pb": round(d2 * 100), "nasdaq_3m_pct": round(rq * 100, 1), "dice": dice,
                                     "nota": "1986–2011: 2Y bajando con bolsa subiendo 59–62 % on a 2–3 semanas; con bolsa cayendo 52 %"}
    post = []
    for f in fomc:
        k = [d for d in dias if d > f][:2]
        post += k
    if post: out["dias_tras_fomc"] = {"dias": post, "dice": "inclinación off", "nota": "2018–26: 41 % on en los dos días tras un FOMC sin sorpresa (p 0,02 sin corregir)"}
    for d in dias:
        x = dt.date.fromisoformat(d)
        if x == _tercer_viernes(x.year, x.month):
            out["viernes_vencimiento_opciones"] = {"dia": d, "dice": "inclinación off", "nota": "2012–26: 44 % on frente al 55 %"}
    return out
