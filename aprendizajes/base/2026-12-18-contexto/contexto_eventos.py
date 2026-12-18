#!/usr/bin/env python3
"""Prueba A del PREREGISTRO_contexto.md. Uso: python3 contexto_eventos.py --bajar (Actions) ; python3 contexto_eventos.py"""
import csv, json, os, sys, time, math, bisect, urllib.request, statistics as st
from collections import Counter, defaultdict
AQUI = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(AQUI, "..", "2026-12-18-etiqueta-v2", "dias_v21.csv")
CAL = os.path.join(AQUI, "..", "2026-12-18-datos-opciones-calendario", "calendario_eventos.json")
UA = "GuiverResearch-datos/1.0 (+github actions; estudio contexto)"
SERIES = ["DGS2", "DGS10", "SP500", "WALCL", "RRPONTSYD", "WTREGEN"]

def bajar():
    os.makedirs(os.path.join(AQUI, "datos"), exist_ok=True)
    for s in SERIES:
        u = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2006-01-01&coed=2026-12-17"
        for i in range(3):
            try: open(os.path.join(AQUI, "datos", f"{s}.csv"), "w").write(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=90).read().decode()); print("ok", s); break
            except Exception as e: print("reintento", s, e); time.sleep(5 * (i + 1))

def leer(s):
    out = {}
    for r in list(csv.reader(open(os.path.join(AQUI, "datos", f"{s}.csv"))))[1:]:
        try: out[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    return out

def ultimo(serie, fs, f, inclusivo=False):
    i = (bisect.bisect_right if inclusivo else bisect.bisect_left)(fs, f) - 1
    return (fs[i], serie[fs[i]]) if i >= 0 else (None, None)

def binom_p(k, n, p):  # P(X >= k)
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))

def main():
    d = {s: leer(s) for s in SERIES}; f = {s: sorted(v) for s, v in d.items()}
    cal = json.load(open(CAL)); tipos = {"cpi": set(cal["cpi"]), "nfp": set(cal["nfp"]), "fomc": set(cal["fomc"])}
    dias = {r["fecha"]: r["clase"] for r in csv.DictReader(open(EV))}
    # FRED solo da el S&P 500 desde 2016: se usa el Nasdaq (cesta-fx/datos), que cubre 2006-2026 (corrección de datos, 18-dic)
    nq = {}
    for r in list(csv.reader(open(os.path.join(AQUI, "..", "2026-12-18-cesta-fx", "datos", "NASDAQCOM.csv"))))[1:]:
        try: nq[r[0]] = float(r[1])
        except (ValueError, IndexError): pass
    sp, y10 = nq, d["DGS10"]; fsp = sorted(nq)
    def regimen_inflacion(fecha):
        i = bisect.bisect_left(fsp, fecha) - 1
        if i < 64: return None
        xs, ys = [], []
        for k in range(i - 62, i + 1):
            a, b = fsp[k - 1], fsp[k]
            if a in y10 and b in y10: xs.append(sp[b] / sp[a] - 1); ys.append(y10[b] - y10[a])
        if len(xs) < 40: return None
        mx, my = st.mean(xs), st.mean(ys); c = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        return c < 0
    def liquidez_sube(fecha):
        vals = []
        for lag in (0, 28):
            fe = (__import__("datetime").date.fromisoformat(fecha) - __import__("datetime").timedelta(days=1 + lag)).isoformat()
            w = ultimo(d["WALCL"], f["WALCL"], fe, True)[1]; r = ultimo(d["RRPONTSYD"], f["RRPONTSYD"], fe, True)[1]; t = ultimo(d["WTREGEN"], f["WTREGEN"], fe, True)[1]
            if None in (w, t): return None
            vals.append(w - (r or 0) * 1000 - t)   # WALCL y WTREGEN en millones; RRPONTSYD en miles de millones
        return vals[0] > vals[1]
    def sorpresa(fecha):
        a = ultimo(d["DGS2"], f["DGS2"], fecha)[1]; b = d["DGS2"].get(fecha)
        return None if a is None or b is None or b == a else b > a
    out = {}
    for tipo, fechas in tipos.items():
        filas = []
        for fe in sorted(fechas):
            c = dias.get(fe)
            if c is None or c == "plano" or fe < "2007-03-01": continue
            ri, li, so = regimen_inflacion(fe), liquidez_sube(fe), sorpresa(fe)
            if None in (ri, li, so): continue
            filas.append({"fecha": fe, "alcista": c in ("on", "lateral alcista"), "casilla": (ri, li, so), "ri": ri, "so": so})
        tr = [x for x in filas if x["fecha"] < "2018"]; te = [x for x in filas if x["fecha"] >= "2018"]
        mapa = {}
        for cas in {x["casilla"] for x in tr}:
            v = [x["alcista"] for x in tr if x["casilla"] == cas]; mapa[cas] = sum(v) >= len(v) / 2
        base_tr = sum(x["alcista"] for x in tr) >= len(tr) / 2
        aciertos = [(mapa.get(x["casilla"], base_tr) == x["alcista"]) for x in te]
        p_base = sum(x["alcista"] for x in te) / len(te); k, n = sum(aciertos), len(aciertos)
        teo = [((not x["so"]) if x["ri"] else x["so"]) == x["alcista"] for x in te]
        out[tipo] = {"n_entreno": len(tr), "n_prueba": n, "acierto_%": round(100 * k / n, 1), "siempre_alcista_%": round(100 * p_base, 1),
                     "p_valor": round(binom_p(k, n, p_base), 4), "PASA": bool(k / n >= 0.62 and binom_p(k, n, p_base) < 0.05),
                     "mapa_teorico_acierto_%": round(100 * sum(teo) / len(teo), 1),
                     "casillas_prueba": {str(c): {"n": sum(1 for x in te if x["casilla"] == c), "alcista_%": round(100 * sum(x["alcista"] for x in te if x["casilla"] == c) / max(1, sum(1 for x in te if x["casilla"] == c)), 1)} for c in sorted({x["casilla"] for x in te})}}
    out["VEREDICTO"] = "PASA" if sum(v["PASA"] for k, v in out.items() if isinstance(v, dict)) >= 2 else "NO PASA: sin lado en días de evento"
    json.dump(out, open(os.path.join(AQUI, "contexto_eventos_resultados.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    if "--bajar" in sys.argv: bajar()
    else: main()
