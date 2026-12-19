#!/usr/bin/env python3
"""Registro en vivo del motor nuevo (paso 8b del plan, aprobado por el consejo el 18-dic-2026).

Juez final del motor: previsiones congeladas y con fecha, hechas el domingo con datos hasta el viernes, que no se tocan
después, y evaluadas cuando el forex de FRED (H.10, publicado con ~1 semana de retraso) permite cerrar cada día.

  python3 registro.py --prever [AAAA-MM-DD]   previsión de la semana siguiente al viernes indicado (por defecto, el último)
  python3 registro.py --cerrar                cierra los días previstos que ya tienen bolsa y forex; sin forex quedan PENDING
  python3 registro.py --selftest              la etiqueta recalculada debe coincidir al 100 % con referencia_dias_v21.csv
                                              en los días comunes de los últimos 60 (prueba de equivalencia)

Motor: motor 7 v2.1 + VIX9D/VIX (motor_final_coef.json, congelado). P(día fuerte) logística + Platt; lado y neutrales por
reparto histórico (no hay señal del lado demostrada: «siempre on» es la referencia del lado).
Etiqueta v2.1: forex 50 % (AUDJPY, NZDJPY, EURJPY, CADJPY, EURCHF, USDJPY, AUDUSD) + bolsa 50 % (Nasdaq, S&P), cada bloque
reescalado por su σ de 60 sesiones; crédito Baa−10Y solo como veto; día fuerte si |nota| ≥ 0,99.
Referencias de la evaluación (fijadas antes): frecuencia de días fuertes de los 5 años anteriores (móvil) para P(día fuerte);
proporción de on de los 5 años anteriores para el lado.
Criterios de parada (fijados antes): 30-jun-2027 revisión de funcionamiento (≥ 95 % de días cerrados, ninguna previsión
escrita después del lunes 14:30 UTC); 17-dic-2027 revisión de P(día fuerte) frente a la frecuencia de 5 años (se retira si es
peor con IC por meses que excluye 0); el lado solo se juzga con ≥ 280 días fuertes registrados.
Lado del régimen EN SOMBRA (19-dic-2026, petición de Mario): P(on) de las 2 semanas siguientes según el ciclo de tipos
(cambio del 2Y en 63 sesiones; lado_regimen_coef.json, congelado). Hipótesis NO aprobada (p 0,013 frente a 0,0018 del
preregistro); se registra para validarla con semanas nuevas y no cambia las probabilidades oficiales. Se cierra en
cierre_lado.csv y evaluacion_lado.json frente a 50/50 y a la frecuencia de on del entrenamiento.
Fuentes: FRED y Cboe (CSV de índices de volatilidad), con User-Agent de bot.
"""
import csv, json, math, os, sys, time, statistics as st, datetime as dt, urllib.request, bisect, hashlib, random
from collections import defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(AQUI, "cache")
UA = "GuiverResearch-datos/1.0 (+github actions; registro en vivo del motor)"
FRED = ["DEXUSAL", "DEXUSNZ", "DEXJPUS", "DEXSZUS", "DEXUSEU", "DEXCAUS", "NASDAQCOM", "SP500", "BAA10Y", "VIXCLS", "VXVCLS",
        "DGS2", "SOFR", "IORB"]   # DGS2: lado del régimen en sombra; SOFR/IORB: funding, solo se apunta (19-dic-2026)
CBOE = {"VIX9D": "VIX9D", "VIX": "VIX", "VIX3M": "VIX3M"}
CBOE_URLS = ["https://cdn.cboe.com/api/global/us_indices/daily_prices/{s}_History.csv",
             "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/{s}_History.csv"]
CLASES = ["on", "lateral alcista", "plano", "lateral bajista", "off"]
U = 0.99
PARES = ("AUDJPY", "NZDJPY", "EURJPY", "CADJPY", "EURCHF", "USDJPY", "AUDUSD")   # signo de riesgo +1 en todos (2007–2015)
# Festivos de la bolsa de EE. UU. (NYSE) para saber qué días tendrá la semana prevista
FESTIVOS = {"2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05",
            "2027-09-06", "2027-11-25", "2027-12-24", "2028-01-17"}

# ------------------------------------------------------------------ datos
def _get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90).read().decode()

def descargar(hasta):
    os.makedirs(CACHE, exist_ok=True)
    clave = os.environ.get("FRED_API_KEY", "").strip()   # secreto de GitHub; API oficial de FRED (fredgraph da 403 desde Actions)
    for s in FRED:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}"  # con cosd/coed FRED da 403 (19-dic-2026)
        k = clave
        for i in range(3):
            try:
                if k:
                    js = json.loads(_get("https://api.stlouisfed.org/fred/series/observations?series_id=" + s + "&api_key=" + k + "&file_type=json"))
                    texto = "observation_date," + s + "\n" + "".join(f"{o['date']},{o['value']}\n" for o in js["observations"])
                else:
                    texto = _get(url)
                open(os.path.join(CACHE, f"{s}.csv"), "w").write(texto); break
            except Exception as e:
                print("reintento", s, str(e).replace(clave, "***") if clave else e); time.sleep(5 * (i + 1))
                if k and i == 1: k = ""   # último intento por fredgraph
    for k, s in CBOE.items():
        for u in CBOE_URLS:
            try: open(os.path.join(CACHE, f"cboe_{k}.csv"), "w").write(_get(u.format(s=s))); break
            except Exception as e: print("fallo", u, e)

def leer_fred(s, carpeta=CACHE):
    p = os.path.join(carpeta, f"{s}.csv"); out = {}
    if not os.path.exists(p): return out
    for r in list(csv.reader(open(p)))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    return out

def leer_cboe(k):
    p = os.path.join(CACHE, f"cboe_{k}.csv"); out = {}
    if not os.path.exists(p): return out
    filas = list(csv.reader(open(p))); cab = [c.strip().upper() for c in filas[0]]
    ic = cab.index("CLOSE") if "CLOSE" in cab else (cab.index(k) if k in cab else len(cab) - 1)
    for r in filas[1:]:
        try:
            m, d, a = r[0].split("/"); out[f"{a}-{int(m):02d}-{int(d):02d}"] = float(r[ic])
        except (ValueError, IndexError): pass
    return out

# ------------------------------------------------------------------ etiqueta v2.1 (copia congelada de etiqueta_v21.py)
def _ret(s, f0, f1, pct=True):
    a, b = s.get(f0), s.get(f1)
    if a is None or b is None: return None
    return (b / a - 1) * 100 if pct else (b - a) * 100

class _Z:
    def __init__(self): self.h = defaultdict(list)
    def __call__(self, nombre, x, signo=1):
        h = self.h[nombre]
        if x is None: return None
        out = None
        if len(h) >= 20:
            sd = st.pstdev(h[-60:]) or None
            if sd: out = max(-3.0, min(3.0, signo * x / sd))
        h.append(x); return out

def _cruce(fn, *ss):
    out = {}
    for f in set.intersection(*[set(x) for x in ss]):
        try: out[f] = fn(*[x[f] for x in ss])
        except ZeroDivisionError: pass
    return out

def etiquetas(carpeta=CACHE):
    d = {s: leer_fred(s, carpeta) for s in ("DEXUSAL", "DEXUSNZ", "DEXJPUS", "DEXSZUS", "DEXUSEU", "DEXCAUS", "NASDAQCOM", "SP500", "BAA10Y")}
    jpy, chf, cad = d["DEXJPUS"], d["DEXSZUS"], d["DEXCAUS"]
    fx = {"AUDJPY": _cruce(lambda a, j: a * j, d["DEXUSAL"], jpy), "NZDJPY": _cruce(lambda n, j: n * j, d["DEXUSNZ"], jpy),
          "EURJPY": _cruce(lambda e, j: e * j, d["DEXUSEU"], jpy), "CADJPY": _cruce(lambda c, j: j / c, cad, jpy),
          "EURCHF": _cruce(lambda e, c: e * c, d["DEXUSEU"], chf), "USDJPY": jpy, "AUDUSD": d["DEXUSAL"]}
    dias = sorted(set(d["NASDAQCOM"]) & set(d["DEXUSEU"]))
    z, zb = _Z(), _Z(); out = []
    for i in range(1, len(dias)):
        f0, f1 = dias[i - 1], dias[i]
        zfx = [v for v in (z(k, _ret(fx[k], f0, f1)) for k in PARES) if v is not None]
        rvz = [v for v in (z("NQ", _ret(d["NASDAQCOM"], f0, f1)), z("SP", _ret(d["SP500"], f0, f1))) if v is not None]
        cr = z("BAA", _ret(d["BAA10Y"], f0, f1, pct=False), -1)
        fxm = sum(zfx) / len(zfx) if len(zfx) >= 3 else None
        rvm = sum(rvz) / len(rvz) if rvz else None
        fxs = zb("FXB", fxm) if fxm is not None else None
        rvs = zb("RVB", rvm) if rvm is not None else None
        if fxs is None or rvs is None: continue
        cr = cr if cr is not None else 0.0
        nota = 0.5 * fxs + 0.5 * rvs; L = 0.25 * U / 0.75
        on = nota >= U and fxs >= 0.25 and rvs >= 0.25 and cr > -0.5
        off = nota <= -U and fxs <= -0.25 and rvs <= -0.25 and cr < 0.5
        c = "on" if on else "off" if off else "lateral alcista" if nota >= L else "lateral bajista" if nota <= -L else "plano"
        out.append({"fecha": f1, "clase": c, "nota": round(nota, 3), "forex": round(fxs, 3), "rv": round(rvs, 3), "credito": round(cr, 3)})
    return out

# ------------------------------------------------------------------ previsión
def _empleo(anio, mes):
    am, mm = (anio, mes - 1) if mes > 1 else (anio - 1, 12)
    d12 = dt.date(am, mm, 12); sab = d12 + dt.timedelta(days=(5 - d12.weekday()) % 7)
    return sab + dt.timedelta(days=20)

def _habiles(desde, n):
    out, d = [], desde
    while len(out) < n:
        if d.weekday() < 5 and d.isoformat() not in FESTIVOS: out.append(d)
        d += dt.timedelta(days=1)
    return out

def _asof(serie, fecha, max_dias=7):
    fs = sorted(serie); i = bisect.bisect_right(fs, fecha) - 1
    if i < 0: return None, None
    f = fs[i]
    if (dt.date.fromisoformat(fecha) - dt.date.fromisoformat(f)).days > max_dias: return None, f
    return serie[f], f

def prever(viernes):
    coef = json.load(open(os.path.join(AQUI, "motor_final_coef.json")))
    vix = leer_cboe("VIX") or leer_fred("VIXCLS"); v3 = leer_fred("VXVCLS") or leer_cboe("VIX3M"); v9 = leer_cboe("VIX9D")
    v, fv = _asof(vix, viernes); t3, f3 = _asof(v3, viernes); n9, f9 = _asof(v9, viernes)
    fv_all = sorted(f for f in vix if f <= viernes); ventana = [vix[f] for f in fv_all[-252:]]
    base = {"vix_log": math.log(v) if v else None, "vix_pctl": (sum(x <= v for x in ventana) / len(ventana)) if v else None,
            "vix_term": (v / t3) if v and t3 else None, "vix9d_vix": (n9 / v) if v and n9 else None}
    lunes = dt.date.fromisoformat(viernes) + dt.timedelta(days=3)
    sem = [d for d in _habiles(lunes, 10) if d < lunes + dt.timedelta(days=7)]
    previo = _habiles(lunes - dt.timedelta(days=10), 10); previo = [d for d in previo if d < lunes]
    siguiente = _habiles(lunes + dt.timedelta(days=7), 1)[0]
    empleos = {_empleo(a, m).isoformat() for a in range(2025, 2029) for m in range(1, 13)}
    dias = []
    for h, d in enumerate(sem, start=1):
        ant = sem[h - 2] if h > 1 else previo[-1]; sig = sem[h] if h < len(sem) else siguiente
        x = dict(base, lunes=float(d.weekday() == 0), viernes=float(d.weekday() == 4), inicio_mes=float(ant.month != d.month),
                 fin_mes=float(sig.month != d.month), empleo=float(d.isoformat() in empleos), **{f"h{k}": float(h == k) for k in range(1, 6)})
        zs = 0.0
        for i, nombre in enumerate(coef["vars"]):
            val = x.get(nombre); val = coef["mediana"][i] if val is None else val
            zs += coef["coef"][i] * (val - coef["media"][i]) / coef["desv"][i]
        p = 1 / (1 + math.exp(-(zs + coef["intercepto"])))
        lg = math.log(p / (1 - p)); pf = 1 / (1 + math.exp(-(coef["platt"]["a"] * lg + coef["platt"]["b"])))
        q = coef["on_si_fuerte"]; rep = coef["neutral_reparto"]
        probs = {"on": pf * q, "lateral alcista": (1 - pf) * rep["lateral alcista"], "plano": (1 - pf) * rep["plano"],
                 "lateral bajista": (1 - pf) * rep["lateral bajista"], "off": pf * (1 - q)}
        dias.append({"fecha": d.isoformat(), "h": h, "p_dia_fuerte": round(pf, 4), "probabilidades": {k: round(v_, 4) for k, v_ in probs.items()},
                     "variables": {k: (round(v_, 4) if isinstance(v_, float) else v_) for k, v_ in x.items()}})
    reg = {"corte_viernes": viernes, "escrito_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "motor": coef["version"],
           "coef_sha256": hashlib.sha256(open(os.path.join(AQUI, "motor_final_coef.json"), "rb").read()).hexdigest()[:16],
           "datos": {"vix": [v, fv], "vix3m": [t3, f3], "vix9d": [n9, f9]},
           "referencias": {"frecuencia_fuerte_5_anios": coef["frecuencia_fuerte_5_anios"], "on_si_fuerte": q},
           "aviso": "El lado no tiene señal demostrada: on/off salen de P(día fuerte) × reparto histórico.", "dias": dias}
    reg["lado_regimen_sombra"] = lado_regimen(viernes, dias)
    os.makedirs(os.path.join(AQUI, "prevision"), exist_ok=True)
    p = os.path.join(AQUI, "prevision", f"{lunes.isoformat()}.json")
    if os.path.exists(p):
        print("ya existe, no se reescribe:", p); return
    json.dump(reg, open(p, "w"), indent=1, ensure_ascii=False); print("escrita", p)

def lado_regimen(viernes, dias):
    """Sombra: P(on) del régimen de 2 semanas por el ciclo de tipos. No toca las probabilidades oficiales."""
    c = json.load(open(os.path.join(AQUI, "lado_regimen_coef.json")))
    g2 = leer_fred("DGS2"); fs = [f for f in sorted(g2) if f <= viernes]
    out = {"version": c["version"], "coef_sha256": hashlib.sha256(open(os.path.join(AQUI, "lado_regimen_coef.json"), "rb").read()).hexdigest()[:16],
           "aviso": "Hipótesis en sombra, no aprobada: no se usa en el informe."}
    if len(fs) < 64 or (dt.date.fromisoformat(viernes) - dt.date.fromisoformat(fs[-1])).days > 7:
        out["p_on_2_semanas"] = None; out["error"] = "sin DGS2 suficiente o atrasado"; return out
    d2y = g2[fs[-1]] - g2[fs[-64]]
    p = 1 / (1 + math.exp(-(c["coef"] * (d2y - c["media"]) / c["desv"] + c["intercepto"])))
    sofr, fsofr = _asof(leer_fred("SOFR"), viernes); iorb, _ = _asof(leer_fred("IORB"), viernes)
    out.update({"dgs2": [g2[fs[-1]], fs[-1]], "cambio_2y_63_sesiones": round(d2y, 3), "p_on_2_semanas": round(p, 4),
                "lado": "on" if p >= 0.5 else "off", "referencia_on": round(c["frecuencia_on_entrenamiento"], 4),
                "funding_sofr_menos_iorb": round(sofr - iorb, 3) if sofr is not None and iorb is not None else None,
                "dias": [{"fecha": d["fecha"], "p_on_fuerte": round(d["p_dia_fuerte"] * p, 4), "p_off_fuerte": round(d["p_dia_fuerte"] * (1 - p), 4),
                          "lado": "on" if p >= 0.5 else "off"} for d in dias]})
    return out

# ------------------------------------------------------------------ cierre y evaluación
CAMPOS = ["fecha", "corte_viernes", "h", "clase", "nota", "forex", "rv", "credito", "p_dia_fuerte", "p_on", "p_lat_alc", "p_plano",
          "p_lat_baj", "p_off", "frec_fuerte_5a", "cerrado_utc"]

def cerrar():
    if not selftest(silencio=True):
        print("ERROR: la etiqueta recalculada no coincide con la referencia; no se cierra nada"); sys.exit(1)
    et = {r["fecha"]: r for r in etiquetas()}; ultimo = max(et) if et else ""
    pc = os.path.join(AQUI, "cierre.csv"); hechos = set()
    if os.path.exists(pc): hechos = {r["fecha"] for r in csv.DictReader(open(pc))}
    nuevas, pendientes = [], []
    carpeta = os.path.join(AQUI, "prevision"); os.makedirs(carpeta, exist_ok=True)
    for fn in sorted(os.listdir(carpeta)):
        reg = json.load(open(os.path.join(AQUI, "prevision", fn)))
        for d in reg["dias"]:
            f = d["fecha"]
            if f in hechos: continue
            if f in et:
                r = et[f]; p = d["probabilidades"]
                nuevas.append({"fecha": f, "corte_viernes": reg["corte_viernes"], "h": d["h"], "clase": r["clase"], "nota": r["nota"],
                               "forex": r["forex"], "rv": r["rv"], "credito": r["credito"], "p_dia_fuerte": d["p_dia_fuerte"],
                               "p_on": p["on"], "p_lat_alc": p["lateral alcista"], "p_plano": p["plano"], "p_lat_baj": p["lateral bajista"],
                               "p_off": p["off"], "frec_fuerte_5a": reg["referencias"]["frecuencia_fuerte_5_anios"],
                               "cerrado_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
            elif f <= ultimo:
                nuevas.append({"fecha": f, "corte_viernes": reg["corte_viernes"], "h": d["h"], "clase": "sin_etiqueta",
                               **{k: "" for k in CAMPOS[4:-1]}, "cerrado_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
            else: pendientes.append(f)
    nuevo = not os.path.exists(pc)
    with open(pc, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS)
        if nuevo: w.writeheader()
        w.writerows(nuevas)
    print(f"cerrados {len(nuevas)}; PENDING (sin forex de FRED todavía) {len(pendientes)}: {pendientes}")
    evaluar()
    cerrar_lado(et)

CAMPOS_LADO = ["lunes", "corte_viernes", "p_on_2_semanas", "referencia_on", "dias_etiquetados", "nota_2_semanas", "on_real", "cerrado_utc"]

def cerrar_lado(et):
    """Sombra del lado del régimen: se cierra cuando están etiquetados los 10 días hábiles desde el lunes previsto."""
    pc = os.path.join(AQUI, "cierre_lado.csv"); hechos = set()
    if os.path.exists(pc): hechos = {r["lunes"] for r in csv.DictReader(open(pc))}
    nuevas = []
    carpeta = os.path.join(AQUI, "prevision")
    for fn in sorted(os.listdir(carpeta)):
        reg = json.load(open(os.path.join(carpeta, fn))); lunes = fn[:10]
        lr = reg.get("lado_regimen_sombra") or {}
        if lunes in hechos or lr.get("p_on_2_semanas") is None: continue
        dias = [d.isoformat() for d in _habiles(dt.date.fromisoformat(lunes), 10)]
        if not et or dias[-1] > max(et): continue
        notas = [et[f]["nota"] for f in dias if f in et]
        if not notas: continue
        tot = round(sum(notas), 3)
        nuevas.append({"lunes": lunes, "corte_viernes": reg["corte_viernes"], "p_on_2_semanas": lr["p_on_2_semanas"],
                       "referencia_on": lr["referencia_on"], "dias_etiquetados": len(notas), "nota_2_semanas": tot,
                       "on_real": "" if tot == 0 else int(tot > 0), "cerrado_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
    if nuevas:
        nuevo = not os.path.exists(pc)
        with open(pc, "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=CAMPOS_LADO)
            if nuevo: w.writeheader()
            w.writerows(nuevas)
    if not os.path.exists(pc): return
    rows = [r for r in csv.DictReader(open(pc)) if r["on_real"] != ""]
    out = {"semanas_cerradas": len(rows), "nota": "Sombra del lado del régimen; referencias fijadas antes: 50/50 y frecuencia de on del entrenamiento."}
    if rows:
        y = [int(r["on_real"]) for r in rows]
        bm = [(float(r["p_on_2_semanas"]) - a) ** 2 for r, a in zip(rows, y)]
        br = [(float(r["referencia_on"]) - a) ** 2 for r, a in zip(rows, y)]
        out.update({"brier_regimen": round(sum(bm) / len(bm), 4), "brier_frecuencia": round(sum(br) / len(br), 4),
                    "brier_50_50": 0.25, "acierto_regimen_%": round(100 * sum((float(r["p_on_2_semanas"]) >= .5) == a for r, a in zip(rows, y)) / len(y), 1)})
    json.dump(out, open(os.path.join(AQUI, "evaluacion_lado.json"), "w"), indent=1, ensure_ascii=False); print("lado en sombra:", out)

def evaluar():
    pc = os.path.join(AQUI, "cierre.csv")
    if not os.path.exists(pc): return
    rows = [r for r in csv.DictReader(open(pc)) if r["clase"] in CLASES]
    out = {"dias_cerrados": len(rows), "dias_fuertes": sum(r["clase"] in ("on", "off") for r in rows)}
    if rows:
        y = [r["clase"] in ("on", "off") for r in rows]
        bm = [(float(r["p_dia_fuerte"]) - a) ** 2 for r, a in zip(rows, y)]
        bf = [(float(r["frec_fuerte_5a"]) - a) ** 2 for r, a in zip(rows, y)]
        out.update({"brier_dia_fuerte_motor": round(sum(bm) / len(bm), 4), "brier_frecuencia_5a": round(sum(bf) / len(bf), 4)})
        fu = [r for r in rows if r["clase"] in ("on", "off")]
        if fu: out["on_entre_fuertes_%"] = round(100 * sum(r["clase"] == "on" for r in fu) / len(fu), 1)
    json.dump(out, open(os.path.join(AQUI, "evaluacion.json"), "w"), indent=1, ensure_ascii=False); print(out)

def selftest(silencio=False):
    ref = {r["fecha"]: r["clase"] for r in csv.DictReader(open(os.path.join(AQUI, "referencia_dias_v21.csv")))}
    carpeta = CACHE if os.path.exists(os.path.join(CACHE, "DEXUSEU.csv")) else os.environ.get("REGISTRO_DATOS", CACHE)
    et = {r["fecha"]: r["clase"] for r in etiquetas(carpeta)}
    comunes = sorted(set(ref) & set(et))[-60:]
    malos = [f for f in comunes if ref[f] != et[f]]
    ok = len(comunes) >= 50 and not malos
    if not silencio or not ok: print(f"selftest {'OK' if ok else 'FALLO'}: {len(comunes)} días comunes, {len(malos)} distintos {malos[:5]}")
    return ok

def ultimo_viernes(hoy=None):
    hoy = hoy or dt.date.today()
    return (hoy - dt.timedelta(days=(hoy.weekday() - 4) % 7)).isoformat()

if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a: sys.exit(0 if selftest() else 1)
    if "--descargar" in a: descargar(dt.date.today().isoformat())
    if "--prever" in a:
        i = a.index("--prever"); vie = a[i + 1] if len(a) > i + 1 and not a[i + 1].startswith("--") else ultimo_viernes()
        prever(vie)
    if "--cerrar" in a: cerrar()
