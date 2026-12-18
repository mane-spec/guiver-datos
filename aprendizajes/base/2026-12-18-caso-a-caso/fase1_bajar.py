#!/usr/bin/env python3
"""Fase 1: datos tal como se conocían. Para cada evento (IPC, empleo, FOMC 2006-2026) baja de FRED la vintage de la víspera
(D-1) y la del día (D) de las series macro revisables, más las series diarias/semanales completas y el GPR.
Reanudable: guarda cada vintage en datos/vint/AAAA-MM-DD.csv y salta las que ya existen; corta a los 38 minutos."""
import csv, json, os, time, datetime as dt, urllib.request, urllib.parse
AQUI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(AQUI, "datos"); V = os.path.join(D, "vint")
os.makedirs(V, exist_ok=True)
UA = "GuiverResearch-datos/1.0 (+github actions; estudio caso a caso)"
CAL = os.path.join(AQUI, "..", "2026-12-18-datos-opciones-calendario", "calendario_eventos.json")
# revisables (mensuales/semanales) -> vintage por fecha
REVISABLES = ["CPIAUCSL", "CPILFESL", "PCEPILFE", "PAYEMS", "UNRATE", "CES0500000003", "INDPRO", "RSAFS", "UMCSENT",
              "CFNAI", "HOUST", "ICSA", "PCEC96", "DGORDER"]
# diarias/semanales casi sin revisión -> serie actual completa
ACTUALES = ["DGS2", "DGS10", "DGS3MO", "DTB3", "DFF", "DFEDTAR", "DFEDTARU", "DFEDTARL", "VIXCLS", "T10YIE", "T5YIFR",
            "WALCL", "WTREGEN", "RRPONTSYD", "NFCI", "ANFCI", "STLFSI4", "USEPUINDXD", "DTWEXBGS", "DTWEXB", "DCOILWTICO",
            "ECBDFR", "BAA10Y", "T10Y2Y", "NASDAQCOM", "GACDFSA066MSFRBPHI", "GACDISA066MSFRBNY", "IR3TIB01DEM156N",
            "IRLTLT01DEM156M", "TOTCI", "M2SL", "SAHMREALTIME"]
INICIO = time.time(); LIMITE = 32 * 60
def get(u, intentos=4):
    for i in range(intentos):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=90).read()
        except Exception as e:
            if "404" in str(e): return None
            print("reintento", u[:110], e); time.sleep(4 * (i + 1))
    return None
def fredgraph(ids, **kw):
    q = {"id": ",".join(ids), **kw}
    return get("https://fred.stlouisfed.org/graph/fredgraph.csv?" + urllib.parse.urlencode(q, safe=","))
def main():
    # 1) series actuales completas
    for s in ([] if "--series" in __import__("sys").argv else ACTUALES + ["GPR"]):
        p = os.path.join(D, f"{s}.csv" if s != "GPR" else "gpr_daily.xls")
        if os.path.exists(p): continue
        b = get("https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls") if s == "GPR" else fredgraph([s], cosd="1995-01-01")
        if b: open(p, "wb").write(b); print("ok", s)
        else: print("FALLO", s)
    # 2) vintages por serie, en lotes de fechas (ALFRED: id=X,X,...&vintage_date=d1,d2,...)
    cal = json.load(open(CAL))
    ev = sorted({f for k in ("cpi", "nfp", "fomc") for f in cal[k] if "2006-01-01" <= f <= "2026-12-17"})
    visperas = sorted({(dt.date.fromisoformat(f) - dt.timedelta(days=1)).isoformat() for f in ev})
    DIA = {"CPIAUCSL": "cpi", "CPILFESL": "cpi", "PAYEMS": "nfp", "UNRATE": "nfp", "CES0500000003": "nfp"}
    def fechas_de(s):   # víspera de todos los eventos + el propio día solo para la serie que se publica ese día
        extra = {f for f in cal[DIA[s]] if "2006-01-01" <= f <= "2026-12-17"} if s in DIA else set()
        todas = sorted(set(visperas) | extra)
        return [f for f in todas if f >= "2010-03-01"] if s == "CES0500000003" else todas   # sin vintages antes de 2010
    fechas = visperas
    A = os.path.join(D, "alfred"); os.makedirs(A, exist_ok=True)
    estado = {}
    def lote(s, fs):
        if time.time() - INICIO > LIMITE: return []
        u = ("https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=" + ",".join([s] * len(fs)) +
             "&vintage_date=" + ",".join(fs) + "&cosd=2000-01-01")
        b = get(u, intentos=2)
        if b and b.startswith(b"observation_date"): return [b]
        if len(fs) == 1: print("FALLO", s, fs[0]); return []
        m = len(fs) // 2; return lote(s, fs[:m]) + lote(s, fs[m:])
    import sys
    elegidas = sys.argv[sys.argv.index("--series") + 1].split(",") if "--series" in sys.argv else REVISABLES
    for s in elegidas:
        fechas = fechas_de(s)
        p = os.path.join(A, f"{s}.csv")
        if os.path.exists(p): estado[s] = "ya"; continue
        if time.time() - INICIO > LIMITE: estado[s] = "pendiente"; continue
        cols = {}; filas = {}
        for k in range(0, len(fechas), 12):   # ALFRED dibuja como mucho 12 líneas por gráfico
            for b in lote(s, fechas[k:k + 12]):
                rr = list(csv.reader(b.decode().splitlines())); cab = rr[0]
                for r in rr[1:]:
                    for c, v in zip(cab[1:], r[1:]):
                        if v not in ("", "."): filas.setdefault(r[0], {})[c] = v
                for c in cab[1:]: cols[c] = 1
            time.sleep(0.2)
        if time.time() - INICIO > LIMITE: estado[s] = "pendiente (cortada)"; continue
        cab = sorted(cols)
        with open(p, "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["observation_date"] + cab)
            for f in sorted(filas): w.writerow([f] + [filas[f].get(c, "") for c in cab])
        estado[s] = len(cab); print("ok", s, len(cab), "vintages")
    nombre = "fase1_estado_" + "_".join(elegidas)[:40] + ".json" if "--series" in sys.argv else "fase1_estado.json"
    json.dump({"eventos": len(ev), "series": estado}, open(os.path.join(AQUI, nombre), "w"), indent=1)

if __name__ == "__main__": main()
