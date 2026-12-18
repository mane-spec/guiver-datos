#!/usr/bin/env python3
"""Paso 9 del plan (18-dic-2026): señal propia del dólar para EURUSD y GBPUSD, separada del risk-on/off.

Pregunta: con los datos del domingo, ¿los tipos a 2 años (EE. UU. frente al Bund y al Gilt) y los bancos centrales dan
mejores probabilidades del día de EURUSD/GBPUSD que la frecuencia histórica? Sin opciones (consejo 4).

Etiqueta propia de cada par (no usa el dólar amplio ni la cesta risk-on/off):
  z = cambio del día (H.10, mediodía de NY, de un día hábil al siguiente) / σ de las 60 sesiones anteriores.
  Cinco clases ordenadas del lado del dólar: «USD fuerte» (el par cae, z ≤ −U), «lateral USD» (−U < z ≤ −0,25), «plano»,
  «lateral contra USD» (0,25 ≤ z < U), «USD débil» (z ≥ U). U se fija con 2007–2015 para que el 20 % de los días sean fuertes.
Protocolo del domingo (como el motor 7): para cada semana, día base = último día H.10 de la semana anterior; objetivo = cada
  día H.10 de la semana (h = día de la semana, 1 = lunes). Tipos y bancos centrales al cierre del JUEVES (principal y prudente:
  el cierre del viernes de EE. UU. es posterior al mediodía del viernes, donde empieza el lunes de la etiqueta). Contrastes:
  cierre del viernes, y curva AAA del BCE en lugar del Bund (nunca como sustituto silencioso).
Hipótesis económica (escrita antes): nivel del diferencial = carry (el par tiende a subir si EE. UU. paga menos: sesgo
  diminuto a diario); cambios de 20–60 sesiones = posible infrarreacción (diferencial a favor de EE. UU. → par baja). Se espera
  poco a diario; algo, si acaso, a la semana.
Variables (fijadas antes de mirar la prueba):
  A «tipos»: diferencial 2Y (EE. UU. − Alemania / Reino Unido): nivel (z de 1 año), cambio 5, 20 y 60 sesiones.
  B «tipos + bancos centrales» (PRINCIPAL): A + diferencial de tipo oficial (Fed techo − facilidad de depósito BCE / Bank
    Rate), ciclo relativo (signo del último cambio en 183 días, EE. UU. − otro) y camino esperado relativo
    ((2Y − oficial) EE. UU. − (2Y − oficial) del otro).
  C «B + inercia del par» (5 y 20 sesiones, en σ). Referencia ingenua extra: «solo inercia».
  Todas con h1…h5. Logística multinomial (5 clases), estandarizada, C = 0,1.
Validación (consejo del 18-dic): reentreno ANUAL hacia delante (cada año 2016…2026 con 2007…año−1), porque en 2009–2015 los
  tipos oficiales apenas se movieron y un modelo congelado no aprende de ellos. El congelado 2007–2015 queda como contraste.
Referencias: frecuencia histórica de cada clase POR DÍA DE LA SEMANA (el lunes incluye el fin de semana); semana: 50 %,
  inercia de la semana previa y carry.
Criterio de éxito (fijado antes, dos pruebas principales con los dos pares juntos, porque comparten el dólar; IC 95 % por
  bootstrap de bloques de 13 semanas, Bonferroni para dos pruebas):
  1) Día: Δ RPS de B frente a la frecuencia por h. 2) Semana (viernes→viernes): acierto del signo de B frente al 50 %.
  Mínimo útil: −0,5 % del RPS en el día; +3 puntos de acierto en la semana.
  Salidas: VALE (IC entero mejor que 0 y mejora ≥ mínimo) · NO VALE (ni el extremo favorable del IC llega al mínimo útil) ·
  NO CONCLUYENTE (el resto). Lo demás (variantes, por par, tramos, días fuertes, calibración) es diagnóstico, no decide.
Límites conocidos: H.10 es el mediodía de NY (no la vela de las 17:00) y se publica los lunes (en vivo haría falta otra
  fuente del viernes); DGS2 es rendimiento a la par y Bund/Gilt cupón cero; 2016–2026 no se había usado para el dólar.
Datos: FRED (DGS2, DEXUSEU, DEXUSUK, DFEDTARU, DFEDTAR, ECBDFR), Bundesbank (2Y de deuda federal, BBSIS), BCE (curva AAA
  2Y, contraste del Bund), Banco de Inglaterra (curva nominal de gilts 2Y y Bank Rate). Bot identificado.
Uso: python3 senal_dolar.py --bajar (GitHub Actions; falla si falta una serie clave) ; python3 senal_dolar.py
"""
import csv, io, json, os, re, sys, math, random, time, zipfile, datetime as dt, urllib.request
from collections import Counter, defaultdict
AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(AQUI, "datos")
UA = "GuiverResearch-datos/1.0 (+github actions; estudio senal del dolar)"
HASTA = "2026-12-17"
FRED = ["DGS2", "DEXUSEU", "DEXUSUK", "DFEDTARU", "DFEDTAR", "ECBDFR"]
BUBA = "BBSIS/D.I.ZST.ZI.EUR.S1311.B.A604.R02XX.R.A.A._Z._Z.A"
BOE_MANUAL = [("2005-08-04", 4.5), ("2006-08-03", 4.75), ("2006-11-09", 5.0), ("2007-01-11", 5.25), ("2007-05-10", 5.5),
              ("2007-07-05", 5.75), ("2007-12-06", 5.5), ("2008-02-07", 5.25), ("2008-04-10", 5.0), ("2008-10-08", 4.5),
              ("2008-11-06", 3.0), ("2008-12-04", 2.0), ("2009-01-08", 1.5), ("2009-02-05", 1.0), ("2009-03-05", 0.5),
              ("2016-08-04", 0.25), ("2017-11-02", 0.5), ("2018-08-02", 0.75), ("2020-03-11", 0.25), ("2020-03-19", 0.1),
              ("2021-12-16", 0.25), ("2022-02-03", 0.5), ("2022-03-17", 0.75), ("2022-05-05", 1.0), ("2022-06-16", 1.25),
              ("2022-08-04", 1.75), ("2022-09-22", 2.25), ("2022-11-03", 3.0), ("2022-12-15", 3.5), ("2023-02-02", 4.0),
              ("2023-03-23", 4.25), ("2023-05-11", 4.5), ("2023-06-22", 5.0), ("2023-08-03", 5.25), ("2024-08-01", 5.0),
              ("2024-11-07", 4.75), ("2025-02-06", 4.5), ("2025-05-08", 4.25), ("2025-08-07", 4.0)]
CLASES = ["USD fuerte", "lateral USD", "plano", "lateral contra USD", "USD débil"]

# ---------------------------------------------------------------- descarga
def get(url, t=120):
    for i in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=t).read()
        except Exception as e:
            print("  reintento", url[:90], e); time.sleep(5 * (i + 1))
    return None

def guardar(nombre, filas, fuente):
    filas = sorted(filas)
    with open(os.path.join(DATOS, nombre + ".csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["fecha", "valor"]); w.writerows(filas)
    print(f"ok {nombre}: {len(filas)} filas {filas[0][0] if filas else '-'} → {filas[-1][0] if filas else '-'} ({fuente})")

def fechas_valores(txt):
    """Busca en cualquier CSV pares (fecha ISO, número)."""
    out = {}
    for linea in txt.splitlines():
        m = re.match(r'^"?(\d{4}-\d{2}-\d{2})"?[;,]"?(-?\d+[.,]?\d*)"?', linea.strip())
        if m: out[m.group(1)] = float(m.group(2).replace(",", "."))
    return sorted(out.items())

def bajar():
    os.makedirs(DATOS, exist_ok=True)
    estado = {}
    for s in FRED:
        b = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2005-01-01&coed={HASTA}")
        filas = fechas_valores(b.decode()) if b else []
        estado[s] = len(filas)
        if filas: guardar(s, filas, "FRED")
    # Bundesbank: 2Y de deuda federal (estructura temporal estimada, diaria)
    filas = []
    for url in [f"https://api.statistiken.bundesbank.de/rest/download/{BUBA}?format=csv&lang=en",
                f"https://api.statistiken.bundesbank.de/rest/data/{BUBA}?format=csv&lang=en&startPeriod=2005-01-01"]:
        b = get(url)
        if b:
            filas = [x for x in fechas_valores(b.decode("utf-8", "replace")) if x[0] >= "2005"]
            if len(filas) > 1000: break
            print("  Bundesbank sin datos útiles en", url, b[:300])
    estado["DE2Y_bundesbank"] = len(filas)
    if filas: guardar("DE2Y", filas, "Bundesbank")
    # BCE: curva AAA de la zona euro, tipo al contado 2 años (contraste y respaldo del Bund)
    b = get("https://data-api.ecb.europa.eu/service/data/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_2Y?format=csvdata&startPeriod=2005-01-01")
    filas = []
    if b:
        r = list(csv.DictReader(io.StringIO(b.decode())))
        filas = [(x["TIME_PERIOD"], float(x["OBS_VALUE"])) for x in r if x.get("OBS_VALUE")]
    estado["EA2Y_bce"] = len(filas)
    if filas: guardar("EA2Y_AAA", filas, "BCE")
    # Banco de Inglaterra: Bank Rate (base de datos IADB)
    b = get("https://www.bankofengland.co.uk/boeapps/database/_iadb-fromshowcolumns.asp?csv.x=yes&Datefrom=01/Jan/2005"
            "&Dateto=now&SeriesCodes=IUDBEDR&CSVF=TN&UsingCodes=Y&VPD=Y&VFD=N")
    filas = []
    if b:
        for linea in b.decode("utf-8", "replace").splitlines()[1:]:
            p = [x.strip().strip('"') for x in linea.split(",")]
            try: filas.append((dt.datetime.strptime(p[0], "%d %b %Y").date().isoformat(), float(p[1])))
            except (ValueError, IndexError): pass
        if not filas: print("  BoE IADB sin datos:", b[:300])
    estado["BOE_bank_rate"] = len(filas)
    if filas: guardar("BOE_RATE", filas, "Banco de Inglaterra IADB")
    # Banco de Inglaterra: curva nominal de gilts (zip con xlsx), columna de 2 años del contado
    filas = {}
    for url in ["https://www.bankofengland.co.uk/-/media/boe/files/statistics/yield-curves/glcnominalddata.zip",
                "https://www.bankofengland.co.uk/-/media/boe/files/statistics/yield-curves/latest-yield-curve-data.zip"]:
        b = get(url, 300)
        if not b: continue
        try: filas.update(gilt_2y(b))
        except Exception as e: print("  zip BoE no se pudo leer:", url, e)
    estado["UK2Y_boe"] = len(filas)
    if filas: guardar("UK2Y", list(filas.items()), "Banco de Inglaterra, curva nominal")
    if not estado["BOE_bank_rate"]:
        # Respaldo: cambios de Bank Rate fijados a mano (anuncios del Banco de Inglaterra). Verificados hasta ago-2025;
        # lo posterior queda sin verificar y se avisa en los resultados.
        filas = [(f, v) for f, v in BOE_MANUAL]
        guardar("BOE_RATE", filas, "tabla manual de cambios de Bank Rate (respaldo)")
        estado["BOE_bank_rate_respaldo_manual"] = True
    estado["descargado_utc"] = dt.datetime.utcnow().isoformat(timespec="seconds")
    json.dump(estado, open(os.path.join(DATOS, "descarga.json"), "w"), indent=1)
    faltan = [k for k in ("DGS2", "DEXUSEU", "DEXUSUK", "DFEDTARU", "ECBDFR", "DE2Y_bundesbank", "UK2Y_boe") if estado.get(k, 0) < 200]
    if faltan:
        print("FALTAN SERIES:", faltan); sys.exit(1)

def gilt_2y(zbytes):
    import openpyxl
    out = {}
    z = zipfile.ZipFile(io.BytesIO(zbytes))
    for n in z.namelist():
        if not n.lower().endswith((".xlsx", ".xlsm")) or "nominal" not in n.lower():
            continue  # solo la curva nominal de gilts (el zip «latest» trae también OIS y real)
        wb = openpyxl.load_workbook(io.BytesIO(z.read(n)), read_only=True, data_only=True)
        hoja = next((wb[s] for s in wb.sheetnames if "spot curve" in s.lower() and "short" not in s.lower()), None)
        if hoja is None: print("  sin hoja spot en", n, wb.sheetnames); continue
        col = None; k = 0
        for fila in hoja.iter_rows(values_only=True):
            if col is None:
                for j, v in enumerate(fila):
                    if isinstance(v, (int, float)) and abs(v - 2.0) < 1e-9 and j > 0 and any(
                            isinstance(x, (int, float)) and abs(x - 2.5) < 1e-9 for x in fila[j:j + 3]):
                        col = j; break
                continue
            f, v = fila[0], fila[col] if col < len(fila) else None
            if isinstance(f, dt.datetime) and isinstance(v, (int, float)):
                out[f.date().isoformat()] = float(v); k += 1
        print("  gilt 2Y", n, k)
    return out

# ---------------------------------------------------------------- utilidades
def leer(nombre):
    p = os.path.join(DATOS, nombre + ".csv"); out = {}
    if not os.path.exists(p): return out
    for r in list(csv.reader(open(p)))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    return out

class Serie:
    """Último valor conocido en o antes de una fecha."""
    def __init__(self, d):
        self.f = sorted(d); self.d = d
    def en(self, fecha, retraso=0):
        import bisect
        i = bisect.bisect_right(self.f, fecha) - 1 - retraso
        return self.d[self.f[i]] if i >= 0 else None
    def idx(self, fecha):
        import bisect
        return bisect.bisect_right(self.f, fecha) - 1

def semana(f):
    d = dt.date.fromisoformat(f); return (d - dt.timedelta(days=d.weekday())).isoformat()

# ---------------------------------------------------------------- construcción
def cargar():
    d = {n: leer(n) for n in FRED + ["DE2Y", "EA2Y_AAA", "UK2Y", "BOE_RATE"]}
    fed = dict(d["DFEDTAR"]); fed.update(d["DFEDTARU"])
    return d, fed

def etiquetas(par):
    """z del día (cambio log de un día H.10 al siguiente / σ de las 60 sesiones anteriores) y rendimientos."""
    f = sorted(par); r = {}
    for i in range(1, len(f)): r[f[i]] = math.log(par[f[i]] / par[f[i - 1]]) * 100
    fr = sorted(r); out = {}
    for i in range(60, len(fr)):
        prev = [r[x] for x in fr[i - 60:i]]; m = sum(prev) / 60
        s = math.sqrt(sum((x - m) ** 2 for x in prev) / 59)
        if s > 0: out[fr[i]] = r[fr[i]] / s
    return out, r

def clase(z, U):
    if z <= -U: return 0
    if z <= -0.25: return 1
    if z < 0.25: return 2
    if z < U: return 3
    return 4

def ciclo(serie):
    """Signo del último cambio del tipo oficial en los 183 días anteriores (+1 subida, −1 bajada, 0 ninguno)."""
    f = serie.f; cambios = [(f[k], serie.d[f[k]] - serie.d[f[k - 1]]) for k in range(1, len(f))
                            if abs(serie.d[f[k]] - serie.d[f[k - 1]]) > 1e-9]
    def g(fc):
        lim = (dt.date.fromisoformat(fc) - dt.timedelta(days=183)).isoformat(); s = 0
        for fe, c in cambios:
            if lim < fe <= fc: s = 1 if c > 0 else -1
        return s
    return g

def variables(fc, us2, x2, fed, cb, cic_us, cic_x):
    """Variables al cierre de fc (fecha de corte de tipos). None si falta algo."""
    i = us2.idx(fc)
    if i < 260 or x2.idx(fc) < 260: return None
    def spread(k):
        fu = us2.f[i - k]; b = x2.en(fu)
        return None if b is None else us2.d[fu] - b
    hist = [spread(k) for k in range(0, 252, 5)]
    s5, s20, s60 = spread(5), spread(20), spread(60)
    if any(h is None for h in hist + [s5, s20, s60]): return None
    s0 = hist[0]; mu = sum(hist) / len(hist); sd = math.sqrt(sum((h - mu) ** 2 for h in hist) / (len(hist) - 1)) or 1
    f_, c_ = fed.en(fc), cb.en(fc)
    if f_ is None or c_ is None: return None
    return {"spread": s0, "spread_z1a": (s0 - mu) / sd, "d5": s0 - s5, "d20": s0 - s20, "d60": s0 - s60,
            "oficial_dif": f_ - c_, "ciclo_rel": cic_us(fc) - cic_x(fc),
            "camino_rel": (us2.d[us2.f[i]] - f_) - (x2.en(fc) - c_)}

def construir(corte="jueves", aleman="DE2Y"):
    d, fed_d = cargar()
    us2 = Serie(d["DGS2"]); fed = Serie(fed_d); ecb = Serie(d["ECBDFR"]); boe = Serie(d["BOE_RATE"])
    pares_ = {"EURUSD": (Serie(d[aleman]), ecb, d["DEXUSEU"]), "GBPUSD": (Serie(d["UK2Y"]), boe, d["DEXUSUK"])}
    cic_us = ciclo(fed); cic = {"EURUSD": ciclo(ecb), "GBPUSD": ciclo(boe)}
    out = {}
    for par, (x2, cb, px) in pares_.items():
        if not x2.f or not cb.f: print("sin datos para", par); continue
        z, r = etiquetas(px); fpx = sorted(px); pos = {f: k for k, f in enumerate(fpx)}
        porsem = defaultdict(list)
        for f in sorted(z): porsem[semana(f)].append(f)
        filas = []
        for sem in sorted(porsem):
            lun = dt.date.fromisoformat(sem)
            previa = porsem.get((lun - dt.timedelta(days=7)).isoformat())
            if not previa: continue  # la semana anterior no tiene datos: no hay base
            base = max(previa)  # último día H.10 de la semana anterior (mediodía NY)
            fc = (lun - dt.timedelta(days=4 if corte == "jueves" else 3)).isoformat()
            v = variables(fc, us2, x2, fed, cb, cic_us, cic[par])
            if v is None: continue
            ib = pos[base]
            if ib < 61: continue
            sb = math.sqrt(sum(r[fpx[t]] ** 2 for t in range(ib - 59, ib + 1)) / 60) or 1
            v["inercia5"] = math.log(px[base] / px[fpx[ib - 5]]) * 100 / (sb * math.sqrt(5))
            v["inercia20"] = math.log(px[base] / px[fpx[ib - 20]]) * 100 / (sb * math.sqrt(20))
            v["sem_prev"] = math.log(px[base] / px[fpx[pos[min(previa)] - 1]]) * 100 if pos[min(previa)] > 0 else 0.0
            obj = porsem[sem]; sem_ret = math.log(px[max(obj)] / px[base]) * 100
            for f in obj:
                filas.append(dict(par=par, fecha=f, semana=sem, h=dt.date.fromisoformat(f).weekday() + 1, z=z[f],
                                  sem_ret=sem_ret, **v))
        out[par] = filas
    return out, d

# ---------------------------------------------------------------- modelo y métricas
A = ["spread_z1a", "d5", "d20", "d60"]
B = A + ["oficial_dif", "ciclo_rel", "camino_rel"]
C = B + ["inercia5", "inercia20"]
INER = ["inercia5", "inercia20"]
BLOQUE = 13  # semanas por bloque en el bootstrap (las variables son persistentes)

def X(filas, vs):
    import numpy as np
    return np.array([[r[v] for v in vs] + [1.0 if r["h"] == k + 1 else 0.0 for k in range(5)] for r in filas])

def ajustar(train, vs):
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    Xt = X(train, vs); sc = StandardScaler().fit(Xt)
    m = LogisticRegression(C=0.1, max_iter=3000).fit(sc.transform(Xt), [r["y"] for r in train])
    def pred(filas):
        P = np.zeros((len(filas), 5)); p = m.predict_proba(sc.transform(X(filas, vs)))
        for j, c in enumerate(m.classes_): P[:, c] = p[:, j]
        return P
    return pred, m

def frec_h(train, test):
    """Referencia: frecuencia histórica de cada clase POR DÍA DE LA SEMANA (h), con el entrenamiento."""
    import numpy as np
    f = {}
    for h in range(1, 6):
        ys = [r["y"] for r in train if r["h"] == h]
        f[h] = np.bincount(ys, minlength=5) / max(1, len(ys))
    return np.array([f[r["h"]] for r in test])

def rps(P, y):
    import numpy as np
    O = np.zeros_like(P); O[np.arange(len(y)), y] = 1
    return ((np.cumsum(P, 1) - np.cumsum(O, 1)) ** 2)[:, :4].sum(1) / 4

def brier_fuerte(P, y):
    pf = P[:, 0] + P[:, 4]; o = ((y == 0) | (y == 4)).astype(float)
    return (pf - o) ** 2

def boot(filas, d, n=2000, seed=1, nivel=0.90):
    """Media y IC por bootstrap de bloques de BLOQUE semanas (comunes a los dos pares)."""
    import numpy as np
    sems = sorted({r["semana"] for r in filas}); blo = {s: i // BLOQUE for i, s in enumerate(sems)}
    g = defaultdict(list)
    for i, r in enumerate(filas): g[blo[r["semana"]]].append(i)
    ks = list(g); rnd = random.Random(seed); res = []
    for _ in range(n):
        idx = [i for k in (rnd.choice(ks) for _ in ks) for i in g[k]]
        res.append(float(np.mean(d[idx])))
    res.sort(); a = (1 - nivel) / 2
    return [round(float(np.mean(d)), 5), round(res[int(a * n)], 5), round(res[int((1 - a) * n) - 1], 5)]

def medir_dia(test, P, Pf):
    import numpy as np
    y = np.array([r["y"] for r in test]); z = np.array([r["z"] for r in test])
    rm, rf = rps(P, y), rps(Pf, y)
    out = {"RPS": round(float(rm.mean()), 5), "RPS_ref": round(float(rf.mean()), 5),
           "dRPS_IC90": boot(test, rm - rf), "dRPS_%": round(100 * float((rm - rf).mean() / rf.mean()), 2),
           "dBrier_dia_fuerte_IC90": boot(test, brier_fuerte(P, y) - brier_fuerte(Pf, y))}
    lado = (P[:, 3] + P[:, 4]) - (P[:, 0] + P[:, 1])
    mov = z != 0
    out["signo_diario_acierto_%"] = round(100 * float(((lado > 0) == (z > 0))[mov].mean()), 1)
    fuerte = (y == 0) | (y == 4)
    ac = ((P[:, 4] >= P[:, 0]) == (y == 4))[fuerte].astype(float)
    tf = [r for r, f in zip(test, fuerte) if f]
    out["lado_dias_fuertes"] = {"n": int(fuerte.sum()), "acierto_%": round(100 * float(ac.mean()), 1),
                                "menos_50_pts_IC90": [round(100 * x, 1) for x in boot(tf, ac - 0.5)]}
    for k, nom in ((0, "USD_fuerte"), (4, "USD_debil")):
        ix = np.argsort(P[:, k]); q = len(ix) // 5
        out[f"calibracion_{nom}"] = [[round(100 * float(P[ix[a*q:(a+1)*q if a < 4 else None], k].mean()), 1),
                                      round(100 * float((y[ix[a*q:(a+1)*q if a < 4 else None]] == k).mean()), 1)] for a in range(5)]
    return out

def semanas(filas):
    vis = {}
    for r in filas: vis.setdefault((r["par"], r["semana"]), r)
    return [r for r in vis.values() if r["sem_ret"] != 0]

def pred_semana(train, test, vs):
    """P(el par sube en la semana viernes→viernes): logística binaria, una fila por par y semana."""
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    tr, te = semanas(train), semanas(test)
    Xt = np.array([[r[v] for v in vs] for r in tr]); sc = StandardScaler().fit(Xt)
    m = LogisticRegression(C=0.1, max_iter=3000).fit(sc.transform(Xt), [r["sem_ret"] > 0 for r in tr])
    return te, m.predict_proba(sc.transform(np.array([[r[v] for v in vs] for r in te])))[:, 1], m

def medir_semana(te, p):
    import numpy as np
    y = np.array([r["sem_ret"] > 0 for r in te])
    ac = ((p >= 0.5) == y).astype(float)
    inercia = np.array([r["sem_prev"] > 0 for r in te]) == y
    carry = np.array([r["spread"] < 0 for r in te]) == y  # tipo de EE. UU. más bajo → el par sube (paga la otra divisa)
    return {"semanas": len(te), "acierto_%": round(100 * float(ac.mean()), 1),
            "acierto_menos_50_pts_IC90": [round(100 * x, 1) for x in boot(te, ac - 0.5)],
            "ref_inercia_semana_previa_%": round(100 * float(inercia.mean()), 1),
            "ref_carry_%": round(100 * float(carry.mean()), 1),
            "Brier_menos_0.25_IC90": boot(te, (p - y) ** 2 - 0.25)}

def hacia_delante(filas, vs, semanal=False):
    """Reentreno anual: cada año de 2016 a 2026 se predice con un modelo entrenado con 2007…año−1."""
    import numpy as np
    Ps, Fs, ts = [], [], []; ps, tes = [], []
    for anio in range(2016, 2027):
        tr = [r for r in filas if "2007" <= r["fecha"][:4] < str(anio)]; te = [r for r in filas if r["fecha"][:4] == str(anio)]
        if not te: continue
        if semanal:
            t, p, _ = pred_semana(tr, te, vs); tes += t; ps.append(p)
        else:
            pred, _ = ajustar(tr, vs); Ps.append(pred(te)); Fs.append(frec_h(tr, te)); ts += te
    if semanal: return tes, np.concatenate(ps)
    return ts, np.vstack(Ps), np.vstack(Fs)

def veredicto(ic, umbral, mejor_si_negativo=True):
    """Tres salidas fijadas antes: vale / no vale / no concluyente."""
    m, lo, hi = ic if mejor_si_negativo else [-ic[0], -ic[2], -ic[1]]
    if hi < 0 and m <= -umbral: return "VALE"
    if lo > -umbral: return "NO VALE (la mejora plausible es menor que el mínimo útil)"
    return "NO CONCLUYENTE"

def analizar():
    import numpy as np
    res = {"protocolo": __doc__.split("Datos:")[0].strip(),
           "descarga": json.load(open(os.path.join(DATOS, "descarga.json"))) if os.path.exists(os.path.join(DATOS, "descarga.json")) else {}}
    for corte, aleman in (("jueves", "DE2Y"), ("viernes", "DE2Y"), ("jueves", "EA2Y_AAA")):
        datos, d = construir(corte, aleman)
        nombre = f"corte {corte}" + (" · BCE AAA en vez del Bund" if aleman != "DE2Y" else "")
        if not datos: res[nombre] = "sin datos"; continue
        todas = []; bloque = {"pares": {}}
        for par, filas in datos.items():
            filas = [r for r in filas if "2007-01-01" <= r["fecha"] <= HASTA]
            tz = [abs(r["z"]) for r in filas if r["fecha"][:4] <= "2015"]
            U = sorted(tz)[int(0.8 * len(tz))]
            for r in filas: r["y"] = clase(r["z"], U)
            todas += filas
            bloque["pares"][par] = {"U": round(U, 3), "dias": len(filas), "desde": filas[0]["fecha"], "hasta": filas[-1]["fecha"],
                                    "reparto_2007_2015_%": [round(100 * float(x), 1) for x in np.bincount([r["y"] for r in filas if r["fecha"][:4] <= "2015"], minlength=5) / max(1, len(tz))]}
        todas.sort(key=lambda r: (r["fecha"], r["par"]))
        # PRINCIPAL 1: día, B con reentreno anual, los dos pares juntos, frente a la frecuencia por día de la semana
        t, P, F = hacia_delante(todas, B)
        y = np.array([r["y"] for r in t])
        ic95 = boot(t, rps(P, y) - rps(F, y), nivel=0.95)
        bloque["PRINCIPAL_dia"] = dict(medir_dia(t, P, F), dRPS_IC95=ic95,
                                       veredicto=veredicto(ic95, 0.005 * float(rps(F, y).mean())))
        # PRINCIPAL 2: semana, B con reentreno anual, los dos pares juntos, frente al 50 %
        te, p = hacia_delante(todas, B, semanal=True)
        ys = np.array([r["sem_ret"] > 0 for r in te]); ac = ((p >= 0.5) == ys).astype(float)
        ic95s = boot(te, ac - 0.5, nivel=0.95)
        bloque["PRINCIPAL_semana"] = dict(medir_semana(te, p), acierto_menos_50_IC95=[round(100 * x, 1) for x in ic95s],
                                          veredicto=veredicto([-ic95s[0], -ic95s[2], -ic95s[1]], 0.03))
        # SECUNDARIO: variantes con reentreno anual (misma muestra), por par y por tramos
        sec = {}
        for nomv, vs in (("A_tipos", A), ("B_tipos_bancos", B), ("C_B_inercia", C), ("solo_inercia", INER)):
            t2, P2, F2 = hacia_delante(todas, vs); y2 = np.array([r["y"] for r in t2])
            te2, p2 = hacia_delante(todas, vs, semanal=True)
            o = {"dia": medir_dia(t2, P2, F2), "semana": medir_semana(te2, p2), "por_par": {}, "por_tramo": {}}
            for par in datos:
                ix = [i for i, r in enumerate(t2) if r["par"] == par]
                o["por_par"][par] = boot([t2[i] for i in ix], (rps(P2, y2) - rps(F2, y2))[ix])
                ixs = [i for i, r in enumerate(te2) if r["par"] == par]
                yy = np.array([te2[i]["sem_ret"] > 0 for i in ixs])
                o["por_par"][par + "_semana_acierto_%"] = round(100 * float(((p2[ixs] >= 0.5) == yy).mean()), 1)
            for lo, hi in (("2016", "2019"), ("2020", "2022"), ("2023", "2026")):
                ix = [i for i, r in enumerate(t2) if lo <= r["fecha"][:4] <= hi]
                o["por_tramo"][f"{lo}-{hi}"] = boot([t2[i] for i in ix], (rps(P2, y2) - rps(F2, y2))[ix])
            # sin días extremos (|z| > 4: Brexit, LDI…)
            ix = [i for i, r in enumerate(t2) if abs(r["z"]) <= 4]
            o["sin_dias_extremos"] = boot([t2[i] for i in ix], (rps(P2, y2) - rps(F2, y2))[ix])
            sec[nomv] = o
        bloque["variantes_reentreno_anual"] = sec
        # contraste: B congelado (2007–2015 → 2016–2026) y coeficientes
        tr = [r for r in todas if r["fecha"][:4] <= "2015"]; tt = [r for r in todas if r["fecha"][:4] >= "2016"]
        pred, m = ajustar(tr, B); Pc = pred(tt); yc = np.array([r["y"] for r in tt])
        bloque["B_congelado_2007_2015"] = {"dRPS_IC90": boot(tt, rps(Pc, yc) - rps(frec_h(tr, tt), yc)),
                                           "coef_USD_debil_menos_USD_fuerte": {v: round(float(m.coef_[list(m.classes_).index(4)][k] - m.coef_[list(m.classes_).index(0)][k]), 3) for k, v in enumerate(B)}}
        _, _, ms = pred_semana(todas, [r for r in todas if r["fecha"][:4] == "2026"], B)
        bloque["coef_semana_todo_el_periodo"] = {v: round(float(c), 3) for v, c in zip(B, ms.coef_[0])}
        # descriptivo: clases por quintil del cambio del diferencial en 20 sesiones
        desc = {}
        for per, lo, hi in (("2007-2015", "2007", "2015"), ("2016-2026", "2016", "2026")):
            fs = [r for r in todas if lo <= r["fecha"][:4] <= hi]
            xs = sorted(r["d20"] for r in fs); cortes = [xs[int(len(xs) * q / 5)] for q in range(1, 5)]
            g = defaultdict(Counter)
            for r in fs: g[sum(r["d20"] > c for c in cortes)][r["y"]] += 1
            desc[per] = {f"q{q+1}": [round(100 * g[q][k] / sum(g[q].values()), 1) for k in range(5)] for q in sorted(g)}
        bloque["clases_por_quintil_d20"] = desc
        res[nombre] = bloque
    json.dump(res, open(os.path.join(AQUI, "resultados_dolar.json"), "w"), indent=1, ensure_ascii=False)
    informe(res)

def informe(res):
    L = ["# Señal propia del dólar (paso 9) — resultados", "",
         "Generado por senal_dolar.py (protocolo y criterio en su docstring). Clases: " + " / ".join(CLASES) + ".",
         f"Descarga: {json.dumps(res.get('descarga', {}), ensure_ascii=False)}", ""]
    for k, b in res.items():
        if not isinstance(b, dict) or "pares" not in b: continue
        L += [f"## {k}", ""]
        for par, o in b["pares"].items(): L.append(f"- {par}: U = {o['U']}, {o['dias']} días ({o['desde']} → {o['hasta']}), reparto 2007–2015 {o['reparto_2007_2015_%']}")
        p1, p2 = b["PRINCIPAL_dia"], b["PRINCIPAL_semana"]
        L += ["", f"**Principal 1 (día, B, reentreno anual, dos pares, frente a la frecuencia por día de la semana):** "
                  f"RPS {p1['RPS']} frente a {p1['RPS_ref']} ({p1['dRPS_%']} %), Δ IC 95 % {p1['dRPS_IC95']} → **{p1['veredicto']}**",
              f"**Principal 2 (semana viernes→viernes, B, reentreno anual, dos pares):** acierto {p2['acierto_%']} % en {p2['semanas']} semanas, "
              f"Δ frente al 50 % IC 95 % {p2['acierto_menos_50_IC95']} pts → **{p2['veredicto']}** (inercia de la semana previa {p2['ref_inercia_semana_previa_%']} %, carry {p2['ref_carry_%']} %)", "",
              "| variante (reentreno anual) | Δ RPS [IC 90 %] | Δ % | Δ Brier día fuerte | signo diario | lado días fuertes − 50 | semana acierto | semana − 50 [IC 90] | EURUSD Δ RPS | GBPUSD Δ RPS | sin extremos |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for v, o in b["variantes_reentreno_anual"].items():
            dd, s = o["dia"], o["semana"]
            L.append(f"| {v} | {dd['dRPS_IC90']} | {dd['dRPS_%']} | {dd['dBrier_dia_fuerte_IC90']} | {dd['signo_diario_acierto_%']} | "
                     f"{dd['lado_dias_fuertes']['acierto_%']} → {dd['lado_dias_fuertes']['menos_50_pts_IC90']} | {s['acierto_%']} | {s['acierto_menos_50_pts_IC90']} | "
                     f"{o['por_par'].get('EURUSD')} | {o['por_par'].get('GBPUSD')} | {o['sin_dias_extremos']} |")
        bb = b["variantes_reentreno_anual"]["B_tipos_bancos"]
        L += ["", f"B por tramos (Δ RPS): {bb['por_tramo']}",
              f"B calibración P(USD fuerte) prevista→real por quintiles: {bb['dia']['calibracion_USD_fuerte']}",
              f"B calibración P(USD débil): {bb['dia']['calibracion_USD_debil']}",
              f"B congelado 2007–2015 → 2016–2026: {b['B_congelado_2007_2015']}",
              f"Coeficientes semanales (P(par sube), estandarizados): {b['coef_semana_todo_el_periodo']}",
              f"Clases por quintil de d20 (q1 = el diferencial a favor de EE. UU. cae más): {b['clases_por_quintil_d20']}", ""]
    open(os.path.join(AQUI, "resultados_dolar.md"), "w").write("\n".join(L))
    print("\n".join(L))

if __name__ == "__main__":
    if "--bajar" in sys.argv: bajar()
    else: analizar()
