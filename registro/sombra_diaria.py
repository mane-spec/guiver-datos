#!/usr/bin/env python3
"""Sombra diaria de la tensión de funding (protocolo del 21-dic-2026; ensayo en seco del 22-dic-2026 al 2-ene-2027).

Cada día hábil, a las 14:10 de Madrid (el SOFR de D sale a las 8:00 de Nueva York de D+1):
  --registrar  apunta en sombra/diario.csv el día D con lo que se sabe: SOFR, TGCR, cola p99, IORB, uso del SRF, ON RRP,
               tensión prevista por calendario, si es primer día de episodio (SOFR ≥ IORB tras un día sin ello), causa
               (10 años +3 pb = balance) y la probabilidad de lado off de la hipótesis H1 del régimen actual.
  --cerrar     rellena el resultado cuando ya hay etiqueta de la cesta (v2.1, registro.etiquetas) para D+1, D+2 y D+3:
               clases y «lado off» = 2 de 3 días off o lateral bajista. Aparte, la clase de D+1 y NZDJPY de D a D+1, D+2 y D+3.
No publica nada: es solo registro. Un dato que falta se deja vacío, nunca 0.
Fuentes: NY Fed (API pública de tipos y operaciones) y FRED (API oficial con FRED_API_KEY), con User-Agent de bot.
"""
import csv, json, os, sys, time, urllib.request
from datetime import date, datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import registro as R

NY = "https://markets.newyorkfed.org/api"
UA = "GuiverResearch-datos/1.0 (+github actions; sombra diaria de funding)"
DIARIO = os.path.join(AQUI, "sombra", "diario.csv")
# Hipótesis del protocolo (knowledge/claude/protocolo-sombra-2027.md). Si la Fed cambia la red (tope del SRF, compras de
# reservas, SLR), se cambia REGIMEN a mano con fecha y motivo, y H1 se suspende.
REGIMEN = "SRF sin tope (desde 11-dic-2025)"
H1 = {"primer_dia": 0.30, "normal": 0.13}
H1B = {"primer_dia": 0.35, "normal": 0.18}   # añadido 22-dic-2026: regla del motor (P-065 con SOFR ≥ IORB)
# Reuniones del FOMC (día de la decisión). 2027 copiado el 23-dic-2026 de federalreserve.gov/monetarypolicy/fomccalendars.htm;
# son fechas provisionales (la Fed confirma cada una en la reunión anterior): repasar la lista si cambia alguna.
# La reunión del 26-27 de octubre de 2027 NO está en la lista: es solo de estrategia y no anuncia decisión de tipos
# (nota de la Fed del 12-nov-2026). Para 2028 la página solo da el 25-26 de enero.
FOMC = {"2026-12-09",
        "2027-01-27", "2027-03-17", "2027-04-28", "2027-06-09", "2027-07-28", "2027-09-15", "2027-11-17"}
CAMPOS = ["fecha", "registrado_utc", "regimen", "sofr", "tgcr", "sofr_p99", "iorb", "sofr_iorb_pb", "tgcr_iorb_pb", "p99_iorb_pb",
          "cambio_pb", "tension", "primer_dia", "r1", "r2_tenso", "r2b", "control", "srf_bn", "on_rrp_bn", "tga_bn", "tga_fecha", "prevista", "motivo_prevista", "dgs10_cambio_pb", "causa", "fomc",
          "p_lado_off", "p_lado_off_h1b", "h1c_cancelacion", "clases_D1_D3", "lado_off", "off_fuerte", "on_fuerte", "cerrado_utc",
          # añadido 22-dic-2026 (estudio 2026-12-22-tension-a-on): el día siguiente aparte y NZDJPY. Solo se anotan.
          "clase_D1", "lado_D1", "nzdjpy_D1_pct", "nzdjpy_D2_pct", "nzdjpy_D3_pct"]

def _get(url, t=90):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=t).read().decode()

def _fred(serie):
    k = os.environ.get("FRED_API_KEY", "").strip(); out = {}
    if not k: return out
    for i in range(3):
        try:
            js = json.loads(_get(f"https://api.stlouisfed.org/fred/series/observations?series_id={serie}&api_key={k}&file_type=json"
                                 f"&observation_start={(date.today() - timedelta(days=60)).isoformat()}"))
            for o in js["observations"]:
                if o["value"] != ".": out[o["date"]] = float(o["value"])
            return out
        except Exception as e:
            print("reintento FRED", serie, str(e).replace(k, "***")); time.sleep(5 * (i + 1))
    return out

def _nyfed():
    a = (date.today() - timedelta(days=21)).isoformat(); b = date.today().isoformat()
    tipos, ops = {}, {}
    js = json.loads(_get(f"{NY}/rates/all/search.json?startDate={a}&endDate={b}"))
    for r in js.get("refRates", []):
        if r.get("type") in ("SOFR", "TGCR"): tipos.setdefault(r["effectiveDate"], {})[r["type"]] = (r.get("percentRate"), r.get("percentPercentile99"))
    ayer = (date.today() - timedelta(days=1)).isoformat(); lista = []
    for u in (f"{NY}/rp/all/all/results/lastTwoWeeks.json", f"{NY}/rp/all/all/results/search.json?startDate={a}&endDate={ayer}",
              f"{NY}/rp/results/search.json?startDate={a}&endDate={ayer}"):
        try:
            lista = (json.loads(_get(u, 180)).get("repo") or {}).get("operations", [])
            if lista: break
        except Exception as e:
            print("operaciones NY Fed:", u.split("/api")[1][:60], e)
    if not lista: print("sin operaciones de la NY Fed: SRF y ON RRP quedan vacíos")
    for o in lista:
        d = o.get("operationDate"); t = o.get("operationType"); acc = o.get("totalAmtAccepted")
        if d and t in ("Repo", "Reverse Repo") and acc is not None:
            ops.setdefault(d, {"Repo": 0.0, "Reverse Repo": 0.0})[t] += float(acc) / 1e9
    return tipos, ops

def _tga():
    """Saldo de cierre de la TGA (fiscaldata, Daily Treasury Statement), en miles de millones. El de D sale por la tarde de D+1."""
    a = (date.today() - timedelta(days=21)).isoformat(); out = {}
    u = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance"
         f"?filter=record_date:gte:{a}&page[size]=200")
    try:
        for r in json.loads(_get(u)).get("data", []):
            if "Closing Balance" in (r.get("account_type") or "") and r.get("open_today_bal") not in (None, "", "null"):
                out[r["record_date"]] = round(float(r["open_today_bal"]) / 1000, 1)
    except Exception as e:
        print("TGA no disponible:", e)
    return out

def _prevista(d):
    """Calendario de tensión prevista que se conoce de antemano (sin cupones: la API antigua de fiscaldata está congelada)."""
    f = date.fromisoformat(d); motivos = []
    sig = f + timedelta(days=1)
    while sig.weekday() >= 5 or sig.isoformat() in R.FESTIVOS: sig += timedelta(days=1)
    if sig.month != f.month: motivos.append("fin de mes" + (" y trimestre" if f.month in (3, 6, 9, 12) else ""))
    ant = f - timedelta(days=1)
    while ant.weekday() >= 5 or ant.isoformat() in R.FESTIVOS: ant -= timedelta(days=1)
    if ant.month != f.month: motivos.append("inicio de mes")
    if f.month in (3, 4, 6, 9, 12) and f.day >= 15 and (ant.month != f.month or ant.day < 15): motivos.append("impuestos")
    return ("sí" if motivos else "no"), ", ".join(motivos)

def leer():
    if not os.path.exists(DIARIO): return []
    return list(csv.DictReader(open(DIARIO)))

def escribir(filas):
    os.makedirs(os.path.dirname(DIARIO), exist_ok=True)
    with open(DIARIO, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS); w.writeheader(); w.writerows(sorted(filas, key=lambda r: r["fecha"]))

def _pb(x, y): return "" if x in (None, "") or y in (None, "") else round((float(x) - float(y)) * 100, 1)

def registrar():
    filas = leer(); hechas = {r["fecha"] for r in filas}
    tipos, ops = _nyfed(); iorb = _fred("IORB"); d10 = _fred("DGS10"); tga = _tga()
    ahora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    previo = {r["fecha"]: r for r in filas}
    for d in sorted(tipos):
        if d in hechas or "SOFR" not in tipos[d]: continue
        sofr, p99 = tipos[d]["SOFR"]; tg = tipos[d].get("TGCR", (None, None))[0]
        io = iorb.get(d) or (iorb[max(k for k in iorb if k <= d)] if any(k <= d for k in iorb) else None)
        sp = _pb(sofr, io); tension = "" if sp == "" else ("sí" if sp >= 0 else "no")
        ant = [r for r in sorted(previo.values(), key=lambda r: r["fecha"]) if r["fecha"] < d]
        primer = "" if tension == "" or not ant else ("sí" if tension == "sí" and ant[-1]["tension"] == "no" else "no")
        sp_ant = ant[-1]["sofr_iorb_pb"] if ant else ""
        cambio = "" if sp == "" or sp_ant in ("", None) else round(sp - float(sp_ant), 1)
        r2 = "" if sp == "" or cambio == "" else ("sí" if sp >= 5 or cambio >= 2 else "no")   # P-065
        # R2b como en el estudio del 22-dic (regla.py): condición = SOFR ≥ IORB y P-065; bandera = primer día de la condición
        c_hoy = "" if r2 == "" else (r2 == "sí" and sp >= 0)
        c_ant = "" if not ant or ant[-1].get("r2_tenso", "") == "" else (ant[-1]["r2_tenso"] == "sí" and float(ant[-1]["sofr_iorb_pb"]) >= 0)
        r2b = "" if c_hoy == "" or c_ant == "" else ("sí" if c_hoy and not c_ant else "no")
        dd = sorted(k for k in d10 if k <= d); c10 = round((d10[dd[-1]] - d10[dd[-2]]) * 100, 1) if len(dd) >= 2 and dd[-1] == d else ""
        fomc = "sí" if d in FOMC or (ant and ant[-1]["fecha"] in FOMC) else "no"
        prev, motivo = _prevista(d)
        p = "" if primer == "" else (H1["primer_dia"] if primer == "sí" and fomc == "no" else H1["normal"])
        o = ops.get(d, {}); srf = round(o["Repo"], 3) if o else ""
        tgp = _pb(tg, io)
        r1 = "" if tension == "" else ("sí" if tension == "sí" and ((tgp != "" and tgp >= 0) or (srf != "" and srf >= 1)) else "no")
        # control común: día sin ninguna de las tres condiciones (T0, R1, R2b como condición, no solo su primer día)
        control = "" if tension == "" or c_hoy == "" else ("sí" if tension == "no" and r1 == "no" and not c_hoy else "no")
        p2 = "" if r2b == "" else (H1B["primer_dia"] if r2b == "sí" and fomc == "no" else H1B["normal"])
        h1c = "" if srf == "" else ("sí" if srf >= 1 and (primer == "sí" or r2b == "sí") else "no")
        tf = sorted(k for k in tga if k <= d)
        fila = {"fecha": d, "registrado_utc": ahora, "regimen": REGIMEN, "sofr": sofr, "tgcr": tg, "sofr_p99": p99, "iorb": io,
                "sofr_iorb_pb": sp, "tgcr_iorb_pb": tgp, "p99_iorb_pb": _pb(p99, io), "cambio_pb": cambio, "tension": tension, "primer_dia": primer,
                "r1": r1, "r2_tenso": r2, "r2b": r2b, "control": control,
                "srf_bn": srf, "on_rrp_bn": round(o["Reverse Repo"], 1) if o else "",
                "tga_bn": tga[tf[-1]] if tf else "", "tga_fecha": tf[-1] if tf else "",
                "prevista": prev, "motivo_prevista": motivo, "dgs10_cambio_pb": c10,
                "causa": "" if c10 == "" else ("balance" if c10 >= 3 else "cantidad"), "fomc": fomc, "p_lado_off": p,
                "p_lado_off_h1b": p2, "h1c_cancelacion": h1c}
        filas.append({k: fila.get(k, "") for k in CAMPOS}); previo[d] = fila; print("registrado", d, tension, primer, p)
    escribir(filas)

def anotar_siguiente(filas, et, nzdjpy):
    """Rellena, en todos los días (con y sin tensión, para poder comparar), la clase de D+1 y el cambio de NZDJPY desde D.
    NZDJPY sale del H.10 (mediodía de Nueva York), así que D+1 incluye horas anteriores a la publicación del SOFR."""
    dias, dn = sorted(et), sorted(nzdjpy)
    for r in filas:
        d = r["fecha"]; sig = [x for x in dias if x > d][:1]
        if sig and not r.get("clase_D1"):
            c = et[sig[0]]; r["clase_D1"] = c
            r["lado_D1"] = "on" if c in ("on", "lateral alcista") else "off" if c in ("off", "lateral bajista") else "plano"
        if d in nzdjpy:
            for k, x in enumerate([x for x in dn if x > d][:3], 1):
                if r.get(f"nzdjpy_D{k}_pct") in (None, ""): r[f"nzdjpy_D{k}_pct"] = round((nzdjpy[x] / nzdjpy[d] - 1) * 100, 3)

def cerrar():
    R.descargar(date.today().isoformat())
    et = {e["fecha"]: e["clase"] for e in R.etiquetas()}; dias = sorted(et)
    filas = leer(); ahora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    for r in filas:
        if r["cerrado_utc"]: continue
        sig = [d for d in dias if d > r["fecha"]][:3]
        if len(sig) < 3: continue
        c = [et[d] for d in sig]
        r["clases_D1_D3"] = " / ".join(c)
        r["lado_off"] = "sí" if sum(x in ("off", "lateral bajista") for x in c) >= 2 else "no"
        r["off_fuerte"] = "sí" if "off" in c else "no"; r["on_fuerte"] = "sí" if "on" in c else "no"
        r["cerrado_utc"] = ahora; print("cerrado", r["fecha"], r["clases_D1_D3"])
    nz, jp = R.leer_fred("DEXUSNZ"), R.leer_fred("DEXJPUS")
    anotar_siguiente(filas, et, {d: nz[d] * jp[d] for d in nz if d in jp})
    escribir(filas)

def selftest():
    assert _prevista("2026-12-31")[0] == "sí" and "fin de mes" in _prevista("2026-12-31")[1]
    assert "inicio de mes" in _prevista("2027-01-04")[1]
    assert _prevista("2026-12-22")[0] == "no"
    assert "impuestos" in _prevista("2026-12-15")[1]
    assert _pb(3.92, 3.90) == 2.0 and _pb(None, 3.9) == ""
    f = [{"fecha": "2026-12-17"}, {"fecha": "2026-12-18"}]
    anotar_siguiente(f, {"2026-12-17": "on", "2026-12-18": "lateral bajista"}, {"2026-12-17": 100.0, "2026-12-18": 99.0})
    assert f[0]["lado_D1"] == "off" and f[0]["nzdjpy_D1_pct"] == -1.0 and "nzdjpy_D2_pct" not in f[0] and "clase_D1" not in f[1]
    print("selftest OK")

if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "--selftest"
    {"--registrar": registrar, "--cerrar": cerrar, "--selftest": selftest}[a]()
