#!/usr/bin/env python3
"""Motor en dos pasos (movimiento y lado) sobre los días de estudio.py (revisión del método, 18-dic-2026).

1) HY en cuatro casos (petición del usuario): no basta con «el OAS sube / baja». Se cruza el cambio del OAS
   con el de la rentabilidad total del HY (BAMLH0A0HYM2EY), en 5 sesiones hasta la víspera:
   - ampliación mala:   OAS sube y la rentabilidad del HY sube  → el crédito se vende de verdad
   - ampliación benigna: OAS sube pero la rentabilidad no sube   → los Treasuries suben más (huida a calidad)
   - estrechamiento bueno: OAS baja y la rentabilidad baja        → financiarse es más barato
   - estrechamiento malo:  OAS baja pero la rentabilidad sube     → los Treasuries caen más (P-037)
2) Paso 1 «¿habrá movimiento?» (día fuerte on u off) y paso 2 «¿hacia qué lado?» (sube/baja, contando laterales),
   dos regresiones logísticas con datos de la víspera. P(on)=P(mov)·P(sube), P(off)=P(mov)·P(baja), P(neu)=1−P(mov).
   Entrena con 2024–2025 y mide en 2026 (fuera de muestra).
Uso: python3 modelo.py --bajar (series extra) ; python3 modelo.py
"""
import csv, json, math, os, sys, time, urllib.request, datetime as dt, importlib.util
from collections import Counter
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
spec = importlib.util.spec_from_file_location("motor", os.path.join(RAIZ, "sistema", "motor", "motor.py"))
motor = importlib.util.module_from_spec(spec); spec.loader.exec_module(motor)
EXTRA = {"BAMLH0A0HYM2EY": "Rentabilidad efectiva HY (%)", "DGS5": "Treasury 5Y (%)"}
UA = "GuiverResearch-datos/1.0 (+github actions; estudio base historica, modelo)"

def bajar():
    for s in EXTRA:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2016-01-01&coed=2026-12-17"
        for i in range(3):
            try:
                txt = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read().decode()
                open(os.path.join(AQUI, "datos", f"{s}.csv"), "w").write(txt); print("ok", s); break
            except Exception as e:
                print("reintento", s, e); time.sleep(5 * (i + 1))

if __name__ == "__main__" and "--bajar" in sys.argv:   # descargar antes de construir los datos del módulo
    bajar(); sys.exit(0)

def leer(s):
    p = os.path.join(AQUI, "datos", f"{s}.csv"); out = {}
    if not os.path.exists(p): return out
    for r in list(csv.reader(open(p)))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    return out

def ultimo_le(serie, f, k=0):
    ks = sorted(x for x in serie if x <= f)
    return serie[ks[-1 - k]] if len(ks) > k else None

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

# ------------------------------------------------------------------ datos
dias = list(csv.DictReader(open(os.path.join(AQUI, "dias.csv"))))
S = {s: leer(s) for s in ("BAMLH0A0HYM2", "BAMLH0A0HYM2EY", "VIXCLS", "SOFR", "IORB", "DGS2", "SP500")}
UMB_AMP, UMB_EST = 15.0, -10.0   # pb en 5 sesiones (mismos umbrales que el motor: hy_ge_15 / hy_le_m10)

def caso_hy(f):
    o1, o0 = ultimo_le(S["BAMLH0A0HYM2"], f), ultimo_le(S["BAMLH0A0HYM2"], f, 5)
    y1, y0 = ultimo_le(S["BAMLH0A0HYM2EY"], f), ultimo_le(S["BAMLH0A0HYM2EY"], f, 5)
    if None in (o1, o0, y1, y0): return None, None, None
    doas, dy = (o1 - o0) * 100, (y1 - y0) * 100
    if doas >= UMB_AMP: c = "ampliación mala" if dy > 0 else "ampliación benigna"
    elif doas <= UMB_EST: c = "estrechamiento bueno" if dy < 0 else "estrechamiento malo"
    else: c = "sin cambio claro"
    return c, doas, dy

def lado(r):
    if r["resultado"] == "on" or r["tramo"] == "lateral alcista": return 1
    if r["resultado"] == "off" or r["tramo"] == "lateral bajista": return 0
    return None

filas = []
for i, r in enumerate(dias):
    if r["resultado"] == "nc": continue
    v = r["previo"]
    c, doas, dy = caso_hy(v)
    vix, vix5 = ultimo_le(S["VIXCLS"], v), ultimo_le(S["VIXCLS"], v, 5)
    so, io = ultimo_le(S["SOFR"], v), ultimo_le(S["IORB"], v)
    y2, y25 = ultimo_le(S["DGS2"], v), ultimo_le(S["DGS2"], v, 5)
    prev = dias[i - 1] if i > 0 else None
    if None in (vix, vix5, so, io, y2, y25) or c is None or prev is None: continue
    f = r["fecha"]; d = dt.date.fromisoformat(f)
    x = {
        "vix_log": math.log(vix), "vix_5d": (vix / vix5 - 1) * 100,
        "hy_amp_mala": c == "ampliación mala", "hy_amp_benigna": c == "ampliación benigna",
        "hy_est_bueno": c == "estrechamiento bueno", "hy_est_malo": c == "estrechamiento malo",
        "sofr_iorb_pb": (so - io) * 100, "d2y_5d_pb": (y2 - y25) * 100,
        "spx_previo": num(prev["spx_pct"]) or 0.0, "spx_previo_abs": abs(num(prev["spx_pct"]) or 0.0),
        "previo_on": prev["resultado"] == "on", "previo_off": prev["resultado"] == "off",
        "viernes": d.weekday() == 4, "lunes": d.weekday() == 0,
        "inicio_mes": f[:7] != v[:7],
        "fin_mes": i + 1 < len(dias) and dias[i + 1]["fecha"][:7] != f[:7],
    }
    x = {k: float(val) for k, val in x.items()}
    filas.append({"fecha": f, "res": r["resultado"], "tramo": r["tramo"], "lado": lado(r), "caso_hy": c, "x": x})

def rec(fs):
    c = Counter(r["res"] for r in fs); n = len(fs) or 1
    s = Counter(r["lado"] for r in fs)
    return {"n": len(fs), "on": round(100 * c["on"] / n, 1), "neu": round(100 * c["neu"] / n, 1), "off": round(100 * c["off"] / n, 1),
            "sube": s[1], "baja": s[0], "plano": s[None]}

# ------------------------------------------------------------------ logística (L2), sin dependencias
CLAVES = list(filas[0]["x"].keys())
def estandarizar(train):
    mu = {k: sum(r["x"][k] for r in train) / len(train) for k in CLAVES}
    sd = {k: (sum((r["x"][k] - mu[k]) ** 2 for r in train) / len(train)) ** 0.5 or 1.0 for k in CLAVES}
    return lambda r: [1.0] + [(r["x"][k] - mu[k]) / sd[k] for k in CLAVES]

def sig(z): return 1 / (1 + math.exp(-max(-30, min(30, z))))
def ajustar(X, y, l2=1.0, it=3000, lr=0.1):
    w = [0.0] * len(X[0]); n = len(X)
    for _ in range(it):
        g = [0.0] * len(w)
        for xi, yi in zip(X, y):
            e = sig(sum(a * b for a, b in zip(w, xi))) - yi
            for j, a in enumerate(xi): g[j] += e * a
        for j in range(len(w)): w[j] -= lr * (g[j] / n + (l2 * w[j] / n if j else 0))
    return w

O = {"on": (1, 0, 0), "neu": (0, 1, 0), "off": (0, 0, 1)}
SUAVE = {"lateral bajista": (0, .75, .25), "lateral alcista": (.25, .75, 0)}
def objetivo(r): return (SUAVE.get(r["tramo"]) if r["res"] == "neu" else None) or O[r["res"]]
def metricas(fs, P):
    bl = rps = 0; ok = n = okf = nf = 0
    for r, p in zip(fs, P):
        t = objetivo(r)
        bl += sum((p[i] - t[i]) ** 2 for i in range(3))
        c1 = p[0] - t[0]; c2 = p[0] + p[1] - t[0] - t[1]; rps += (c1 * c1 + c2 * c2) / 2
        if p[0] != p[2] and r["lado"] is not None:
            n += 1; ok += (p[0] > p[2]) == (r["lado"] == 1)
            if r["res"] in ("on", "off"): nf += 1; okf += (p[0] > p[2]) == (r["res"] == "on")
    k = len(fs)
    return {"brier_lat": round(bl / k, 4), "rps": round(rps / k, 4), "dir_lat": f"{ok}/{n}", "dir_lat_pct": round(100 * ok / n, 1) if n else None,
            "dir_fuertes": f"{okf}/{nf}", "dir_fuertes_pct": round(100 * okf / nf, 1) if nf else None}

def main():
    train = [r for r in filas if r["fecha"] < "2026-01-01"]
    test = [r for r in filas if r["fecha"] >= "2026-01-01"]
    z = estandarizar(train)
    Xm = [z(r) for r in train]; ym = [1.0 if r["res"] in ("on", "off") else 0.0 for r in train]
    tl = [r for r in train if r["lado"] is not None]
    Xl = [z(r) for r in tl]; yl = [float(r["lado"]) for r in tl]
    wm, wl = ajustar(Xm, ym), ajustar(Xl, yl)
    def prob(r):
        pm, pu = sig(sum(a * b for a, b in zip(wm, z(r)))), sig(sum(a * b for a, b in zip(wl, z(r))))
        return (pm * pu, 1 - pm, pm * (1 - pu))
    # referencias
    ct = Counter(r["res"] for r in train); nt = len(train)
    base = (ct["on"] / nt, ct["neu"] / nt, ct["off"] / nt)
    # aproximación del motor actual con los factores que se pueden reproducir (estrés → puntos off)
    def motor_aprox(r):
        x = r["x"]; off = 0.0
        if x["sofr_iorb_pb"] >= 0: off += 1
        if x["hy_amp_mala"] or x["hy_amp_benigna"]: off += 1
        on = 1.0 if (x["hy_est_bueno"] or x["hy_est_malo"]) else 0.0   # el motor puntúa hy_le_m10 como on (antes de P-037)
        b = tuple(round(100 * v) for v in base)
        p = motor.probabilidades(off, on, False, "alta", (b[0], 100 - b[0] - b[2], b[2]))
        return (p["on"] / 100, p["neu"] / 100, p["off"] / 100)
    res = {"periodo_train": [train[0]["fecha"], train[-1]["fecha"]], "periodo_test": [test[0]["fecha"], test[-1]["fecha"]],
           "n_train": len(train), "n_test": len(test), "base_train": [round(100 * v, 1) for v in base],
           "hy_casos_todos": {c: rec([r for r in filas if r["caso_hy"] == c]) for c in
                              ("ampliación mala", "ampliación benigna", "estrechamiento bueno", "estrechamiento malo", "sin cambio claro")},
           "test": {"dos_pasos": metricas(test, [prob(r) for r in test]),
                    "base_fija_train": metricas(test, [base] * len(test)),
                    "motor_aprox": metricas(test, [motor_aprox(r) for r in test]),
                    "uniforme": metricas(test, [(1/3, 1/3, 1/3)] * len(test))},
           "train_dentro_muestra": {"dos_pasos": metricas(train, [prob(r) for r in train])},
           "coef_movimiento": dict(zip(["const"] + CLAVES, [round(v, 3) for v in wm])),
           "coef_lado_sube": dict(zip(["const"] + CLAVES, [round(v, 3) for v in wl]))}
    # ¿el modelo distingue? reparto real por tramos de P(mov) en test
    pm_test = sorted(((prob(r)[0] + prob(r)[2]), r) for r in test)
    q = len(pm_test) // 3
    res["test_por_tercil_de_movimiento"] = {nom: rec([r for _, r in pm_test[a:b]]) for nom, a, b in
                                            (("bajo", 0, q), ("medio", q, 2 * q), ("alto", 2 * q, len(pm_test)))}
    pu_test = sorted((sig(sum(a * b for a, b in zip(wl, z(r)))), r) for r in test)
    res["test_por_tercil_de_lado"] = {nom: rec([r for _, r in pu_test[a:b]]) for nom, a, b in
                                      (("más bajista", 0, q), ("medio", q, 2 * q), ("más alcista", 2 * q, len(pu_test)))}
    json.dump(res, open(os.path.join(AQUI, "modelo_resultados.json"), "w"), indent=1, ensure_ascii=False)
    L = ["# Motor en dos pasos y HY en cuatro casos", "",
         f'Entrena {res["periodo_train"][0]}→{res["periodo_train"][1]} ({res["n_train"]} días); mide {res["periodo_test"][0]}→{res["periodo_test"][1]} ({res["n_test"]} días, fuera de muestra). Base del entrenamiento {res["base_train"]}.', "",
         "## HY en cuatro casos (5 sesiones hasta la víspera; todo el periodo)", "", "| Caso | n | on % | neu % | off % | días que suben | bajan | planos |", "|---|---|---|---|---|---|---|---|"]
    for c, v in res["hy_casos_todos"].items(): L.append(f'| {c} | {v["n"]} | {v["on"]} | {v["neu"]} | {v["off"]} | {v["sube"]} | {v["baja"]} | {v["plano"]} |')
    L += ["", "## 2026 fuera de muestra (más bajo = mejor en Brier y RPS)", "", "| Modelo | Brier con laterales | RPS | Dirección con laterales | Dirección días fuertes |", "|---|---|---|---|---|"]
    for k, v in res["test"].items(): L.append(f'| {k} | {v["brier_lat"]} | {v["rps"]} | {v["dir_lat"]} ({v["dir_lat_pct"]} %) | {v["dir_fuertes"]} ({v["dir_fuertes_pct"]} %) |')
    L += ["", "## ¿Distingue? 2026 por terciles", "", "| Tercil de P(movimiento) | n | on % | neu % | off % |", "|---|---|---|---|---|"]
    for k, v in res["test_por_tercil_de_movimiento"].items(): L.append(f'| {k} | {v["n"]} | {v["on"]} | {v["neu"]} | {v["off"]} |')
    L += ["", "| Tercil de P(sube) | n | días que suben | bajan | planos |", "|---|---|---|---|---|"]
    for k, v in res["test_por_tercil_de_lado"].items(): L.append(f'| {k} | {v["n"]} | {v["sube"]} | {v["baja"]} | {v["plano"]} |')
    L += ["", "## Coeficientes (variables estandarizadas)", "", "| Variable | movimiento | lado (sube) |", "|---|---|---|"]
    for k in ["const"] + CLAVES: L.append(f'| {k} | {res["coef_movimiento"][k]} | {res["coef_lado_sube"][k]} |')
    open(os.path.join(AQUI, "modelo_resultados.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

if __name__ == "__main__":
    if "--bajar" in sys.argv: bajar()
    else: main()
