#!/usr/bin/env python3
"""Fase 3a: fichas anónimas para la lectura caso por caso con agentes (sin fecha, sin niveles que delaten la época).
Se convierten los niveles a percentiles dentro del conjunto de eventos de los 10 años anteriores y se redondean los cambios.
Salida: /tmp/caso_a_caso/fichas/<id>.txt (fuera del repo para que los agentes no vean el mapa) y mapa_ids.json en el repo.
Uso: python3 fase3_dossier.py [--tipos cpi,nfp] [--desde 2007] [--hasta 2021]"""
import csv, json, os, sys, random, bisect
AQUI = os.path.dirname(os.path.abspath(__file__))
SAL = "/tmp/caso_a_caso/fichas"; os.makedirs(SAL, exist_ok=True)
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
TIPOS = arg("--tipos", "cpi,nfp,fomc").split(","); DESDE, HASTA = arg("--desde", "2007"), arg("--hasta", "2021")
F = sorted(csv.DictReader(open(os.path.join(AQUI, "fichas.csv"))), key=lambda r: r["fecha"])
def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None
# niveles que delatan la época -> percentil frente a los eventos de los 10 años anteriores
NIVELES = ["ipc_sub_ia", "ipc_ia", "pce_sub_ia", "salarios_ia", "paro", "nominas_3m", "nominas_12m", "confianza_consumidor",
           "descuento_2a_menos_fed", "descuento_3m_menos_fed", "curva_10a_2a", "nfci", "encuesta_filadelfia", "encuesta_empire",
           "ipc_sub_3m_anual", "ipc_sub_mm_ult", "nominas_ult"]
def pct_hist(k, r):
    x = num(r.get(k))
    if x is None: return None
    f = r["fecha"]; ini = str(int(f[:4]) - 10) + f[4:]
    h = [num(o.get(k)) for o in F if ini <= o["fecha"] < f and num(o.get(k)) is not None]
    if len(h) < 20: return None
    return round(100 * sum(v <= x for v in h) / len(h))
def nivel(p):
    if p is None: return "sin dato"
    return "muy bajo" if p < 10 else "bajo" if p < 30 else "normal" if p <= 70 else "alto" if p <= 90 else "muy alto"
def cambio(x, u, umbral):
    x = num(x)
    if x is None: return "sin dato"
    return ("sube" if x > umbral else "baja" if x < -umbral else "estable") + f" ({x:+.{1 if abs(x) < 10 else 0}f}{u})"
def texto(r):
    P = {k: pct_hist(k, r) for k in NIVELES}
    t = {"cpi": "dato de inflación (IPC) de EE. UU.", "nfp": "informe de empleo de EE. UU.", "fomc": "decisión de tipos de la Fed"}[r["tipo"]]
    L = [f"EVENTO DE HOY: {t}.", "", "Todo lo que sigue se conocía la víspera. Niveles = percentil frente a los 10 años anteriores.", "",
         "INFLACIÓN",
         f"- Subyacente interanual: {nivel(P['ipc_sub_ia'])} (p{P['ipc_sub_ia']}); hace 6 meses → ahora: {cambio(num(r.get('ipc_sub_ia') or 0) - num(r.get('ipc_sub_ia_hace6m') or 0) if r.get('ipc_sub_ia_hace6m') else None, ' pp', 0.2)}",
         f"- Subyacente últimos 3 meses anualizada: {nivel(P['ipc_sub_3m_anual'])} (p{P['ipc_sub_3m_anual']}); último mes: {nivel(P['ipc_sub_mm_ult'])}",
         f"- Salarios interanual: {nivel(P['salarios_ia'])}; expectativas de inflación de mercado (1 mes): {cambio(r.get('breakeven10_cambio_1m'), ' pp', 0.05)}",
         f"- Petróleo 1 mes: {cambio(r.get('petroleo_1m_%'), ' %', 3)}",
         "EMPLEO",
         f"- Nóminas: último {nivel(P['nominas_ult'])}, media 3 meses {nivel(P['nominas_3m'])}; paro {nivel(P['paro'])}, cambio 3 meses {cambio(r.get('paro_cambio_3m'), ' pp', 0.1)}; distancia al mínimo de 12 meses {cambio(r.get('paro_min12_dif'), ' pp', 0.2)}",
         f"- Peticiones de paro 4 semanas frente a las 13 anteriores: {cambio(r.get('peticiones_4s_vs_13s_%'), ' %', 3)}",
         "ACTIVIDAD Y CONSUMO",
         f"- Encuestas manufactureras regionales: Filadelfia {nivel(P['encuesta_filadelfia'])} ({cambio(r.get('encuesta_filadelfia_cambio_3m'), ' pts 3m', 3)}), Nueva York {nivel(P['encuesta_empire'])} ({cambio(r.get('encuesta_empire_cambio_3m'), ' pts 3m', 3)})",
         f"- Producción industrial 3m {cambio(r.get('produccion_ind_3m_%'), ' %', 0.3)}; pedidos duraderos 3m {cambio(r.get('pedidos_duraderos_3m_%'), ' %', 1)}; índice de actividad de Chicago (3m) {cambio(r.get('cfnai_3m'), '', 0.2)}",
         f"- Ventas minoristas 3m {cambio(r.get('ventas_minoristas_3m_%'), ' %', 0.5)}; consumo real 3m {cambio(r.get('consumo_real_3m_%'), ' %', 0.3)}; confianza del consumidor {nivel(P['confianza_consumidor'])} ({cambio(r.get('confianza_cambio_3m'), ' pts 3m', 3)})",
         "TIPOS Y LO QUE DESCUENTA EL MERCADO",
         f"- Ciclo de la Fed (6 meses): {r.get('ciclo_tipos') or 'sin dato'}; próxima reunión en {r.get('dias_a_fomc') or '?'} días",
         f"- 2 años menos tipo oficial: {nivel(P['descuento_2a_menos_fed'])} (positivo = se descuentan subidas); letras 3 meses menos tipo oficial: {nivel(P['descuento_3m_menos_fed'])}",
         f"- 2 años en 20 sesiones: {cambio(r.get('2a_cambio_20s'), ' pp', 0.1)}; pendiente 10a−2a: {nivel(P['curva_10a_2a'])}",
         "GLOBAL",
         f"- BCE 6 meses: {cambio(r.get('bce_cambio_6m'), ' pp', 0.1)}; dólar amplio 1 mes {cambio(r.get('dolar_1m_%'), ' %', 1)}; Nasdaq 1 mes {cambio(r.get('nasdaq_1m_%'), ' %', 3)}",
         "LIQUIDEZ, ESTRÉS, INCERTIDUMBRE Y GEOPOLÍTICA",
         f"- Liquidez neta de la Fed 4 semanas: {cambio(r.get('liquidez_neta_4s_%'), ' %', 1)}; condiciones financieras (NFCI): {nivel(P['nfci'])}, {cambio(r.get('nfci_cambio_4s'), '', 0.05)}",
         f"- VIX: percentil {round(100 * num(r['vix_pctl_10a'])) if num(r.get('vix_pctl_10a')) is not None else '?'}; incertidumbre de política económica (7 días): percentil {round(100 * num(r['epu_pctl_10a'])) if num(r.get('epu_pctl_10a')) is not None else '?'}; riesgo geopolítico (7 días): percentil {round(100 * num(r['gpr_pctl_10a'])) if num(r.get('gpr_pctl_10a')) is not None else '?'}"]
    return "\n".join(L)
def main():
    sel = [r for r in F if r["tipo"] in TIPOS and DESDE <= r["fecha"][:4] <= HASTA and r.get("_clase")]
    rnd = random.Random(20261218); ids = rnd.sample(range(10000, 99999), len(sel)); mapa = {}
    for i, r in zip(ids, sel):
        open(os.path.join(SAL, f"E{i}.txt"), "w").write(texto(r)); mapa[f"E{i}"] = {"fecha": r["fecha"], "tipo": r["tipo"]}
    json.dump(mapa, open(os.path.join(AQUI, "mapa_ids.json"), "w"), indent=0)
    print(len(sel), "fichas en", SAL)
if __name__ == "__main__": main()
