#!/usr/bin/env python3
"""Coeficientes congelados del motor final del paso 7 (motor 7 v2.1 + VIX9D/VIX) entrenado con todos los pares desde 2011,
recalibración de Platt con los 5 últimos años, lado y neutrales por reparto histórico de los 5 últimos años (referencia móvil).
Uso: python3 motor_final_coef.py"""
import json, os, numpy as np
import motor7_v21 as M, paso7_bloques as P
AQUI = os.path.dirname(os.path.abspath(__file__))
VARS = ['vix_log', 'vix_pctl', 'vix_term', 'lunes', 'viernes', 'inicio_mes', 'fin_mes', 'empleo', 'h1', 'h2', 'h3', 'h4', 'h5', 'vix9d_vix']
def main():
    dias, vix, v3 = M.cargar(); fs = P.ampliar([r for r in M.pares(dias, vix, v3) if r["fecha"][:4] >= "2007"])
    fs = [r for r in fs if r["fecha"] >= "2011-01-10" and r["x"]["vix9d_vix"] is not None]
    M.VARS = VARS
    _, _, mod, cal = M.motor(fs, fs[:1], recal=True, anios_cal=5)
    ult = sorted({r["fecha"][:4] for r in fs})[-5:]; rec = [r for r in fs if r["fecha"][:4] in ult]
    q, rep = M.reparto(rec)
    coef = {"version": "motor7-v2.1+vix9d (paso 7, 18-dic-2026)", "vars": VARS, "mediana": mod["med"].tolist(), "media": mod["mu"].tolist(),
            "desv": mod["sd"].tolist(), "intercepto": float(mod["m"].intercept_[0]), "coef": mod["m"].coef_[0].tolist(),
            "platt": {"a": float(cal.coef_[0][0]), "b": float(cal.intercept_[0])}, "on_si_fuerte": q,
            "neutral_reparto": dict(zip(["lateral alcista", "plano", "lateral bajista"], rep.tolist())),
            "frecuencia_fuerte_5_anios": float(np.mean([r["clase"] in ("on", "off") for r in rec])),
            "pares_entrenamiento": len(fs), "desde": fs[0]["fecha"], "hasta": fs[-1]["fecha"]}
    json.dump(coef, open(os.path.join(AQUI, "motor_final_coef.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in coef.items() if k not in ("mediana", "media", "desv")}, indent=1))
if __name__ == "__main__": main()
