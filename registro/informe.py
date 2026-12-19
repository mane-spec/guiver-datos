#!/usr/bin/env python3
"""Informe semanal con lo que funciona (19-dic-2026, elección de Mario «las dos cosas»).

Lee prevision/<lunes>.json (motor 7, congelado) y escribe prevision/<lunes>_informe.md y _informe.json, que es la base
del HTML. No calcula probabilidades nuevas: ordena la intensidad del motor 7 por día, marca los catalizadores y añade el
plan de reacción por dato (escenarios_dato.json). El lado antes del dato se declara «sin lado demostrado», porque
ninguna prueba preregistrada lo ha dado (estudio-base, 2026-12-19-lado-variables).

  python3 informe.py [AAAA-MM-DD del lunes]     por defecto, la última previsión escrita
"""
import json, os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import liquidez
AQUI = os.path.dirname(os.path.abspath(__file__))
CAL = os.path.join(AQUI, "..", "sistema", "motor", "calendario_eventos.json")
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes"]

def nivel(p, base):
    r = p / base if base else 1
    return "alta" if r >= 1.25 else "baja" if r <= 0.8 else "normal"

def construir(lunes):
    reg = json.load(open(os.path.join(AQUI, "prevision", f"{lunes}.json")))
    esc = json.load(open(os.path.join(AQUI, "escenarios_dato.json"))); cal = json.load(open(CAL))
    base = reg["referencias"]["frecuencia_fuerte_5_anios"]; q = reg["referencias"]["on_si_fuerte"]
    filas = []
    for d in reg["dias"]:
        f = d["fecha"]; v = d.get("variables", {}); que = []; reaccion = []
        for k in ("nfp", "cpi", "fomc"):
            if f in cal.get(k, []):
                e = esc[k]; que.append(e["nombre"])
                if k == "fomc": reaccion.append(f"FOMC: {e['general']['texto']}")
                else: reaccion.append(f"{e['nombre'].split(' (')[0]}: si sale caliente, {e['caliente']['texto']}; si sale frío, {e['frio']['texto']}")
        if v.get("fin_mes"): que.append("fin de mes"); reaccion.append("Fin de mes: " + esc["fin_mes"]["texto"])
        if v.get("inicio_mes"): que.append("inicio de mes"); reaccion.append("Inicio de mes: " + esc["inicio_mes"]["texto"])
        p = d["p_dia_fuerte"]
        filas.append({"fecha": f, "dia": DIAS[dt.date.fromisoformat(f).weekday()], "que_hay": que or ["sin catalizador"],
                      "p_dia_fuerte": p, "base_5_anios": base, "intensidad": nivel(p, base),
                      "lado_antes_del_dato": "sin lado demostrado (histórico: si hay día fuerte, " + f"{round(100*q)} % on)",
                      "si_sale_el_dato": reaccion})
    out = {"lunes": lunes, "corte_viernes": reg["corte_viernes"], "motor": reg["motor"],
           "aviso": "La intensidad (P de día fuerte) es lo único que gana a la base. El lado antes del dato no tiene señal demostrada; los escenarios son un plan de reacción con la sorpresa ya conocida.",
           "dias": filas}
    liq = liquidez.contexto(reg["corte_viernes"]); out["liquidez"] = liq
    pp = os.path.join(AQUI, "prevision", f"{lunes}_pistas.json")
    if not os.path.exists(pp):   # se escribe una vez, antes de la semana, para validarlas en vivo
        pis = liquidez.pistas(reg["corte_viernes"], [d["fecha"] for d in reg["dias"]], [d["fecha"] for d in reg["dias"] if d["fecha"] in cal.get("fomc", [])])
        json.dump({"lunes": lunes, "corte_viernes": reg["corte_viernes"], "escrito_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "aviso": "Pistas sin aprobar, apuntadas antes de la semana para validarlas con datos nuevos. No son previsión.", "pistas": pis},
                  open(pp, "w"), indent=1, ensure_ascii=False)
    lr = reg.get("lado_regimen_sombra")
    if lr: out["sombra"] = {"lado_regimen_2_semanas": lr.get("p_on_2_semanas"), "aviso": lr.get("aviso")}
    json.dump(out, open(os.path.join(AQUI, "prevision", f"{lunes}_informe.json"), "w"), indent=1, ensure_ascii=False)
    md = [f"# Semana del {lunes} (datos hasta el viernes {reg['corte_viernes']})", "", out["aviso"], "",
          (liq["texto"] + ". " + liq["historico"]) if liq.get("ok") else "Liquidez: " + liq.get("error", "sin datos"), "",
          "| Día | Qué hay | Movimiento (P día fuerte) | Antes del dato | Si sale el dato |", "|---|---|---|---|---|"]
    for r in filas:
        md.append(f"| {r['dia']} {r['fecha'][8:]}/{r['fecha'][5:7]} | {', '.join(r['que_hay'])} | {round(100*r['p_dia_fuerte'])} % ({r['intensidad']}; base {round(100*base)} %) | sin lado demostrado | {' / '.join(r['si_sale_el_dato']) or '—'} |")
    open(os.path.join(AQUI, "prevision", f"{lunes}_informe.md"), "w").write("\n".join(md) + "\n")
    print("escrito", f"prevision/{lunes}_informe.md")

if __name__ == "__main__":
    carpeta = os.path.join(AQUI, "prevision")
    lunes = sys.argv[1] if len(sys.argv) > 1 else max(f[:10] for f in os.listdir(carpeta) if f.endswith(".json") and len(f) == 15)
    construir(lunes)
