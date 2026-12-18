#!/usr/bin/env python3
"""Motor 7 (propuesta del 18-dic-2026): la variante que sale de la prueba por horizonte.

- Movimiento: logística P(día fuerte) con VIX (log, percentil de 1 año, VIX/VIX3M) al cierre del viernes
  + calendario del día objetivo (lunes, viernes, inicio/fin de mes, FOMC, CPI, empleo, subasta 10Y/20Y/30Y) + h.
- Lado: sin señal demostrada → reparto histórico (climatología) de los días fuertes entre on y off, y de los neutrales
  entre lateral alcista, plano y lateral bajista, calculado con los días de entrenamiento.
Mide la variante con el mismo protocolo de modelo4.py (hacia delante por mes, bootstrap por semanas) y exporta
los coeficientes entrenados con todos los días para sistema/motor/motor7_coef.json.
Uso: python3 modelo5.py
"""
import json, os, sys, datetime as dt
from collections import Counter
import numpy as np
from sklearn.linear_model import LogisticRegression
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import modelo4 as m4
import modelo2 as m2

VARS = m4.REF   # vix_log, vix_pctl_1a, vix_term + calendario + h1..h5

def ajustar(train):
    X, med = m2.matriz(train, VARS)
    mu, sd = X.mean(0), X.std(0); sd[sd == 0] = 1
    y = np.array([r["res"] in ("on", "off") for r in train], dtype=int)
    m = LogisticRegression(C=0.3, max_iter=3000).fit((X - mu) / sd, y)
    c = Counter(r["res"] for r in train); t = Counter(r["tramo"] for r in train if r["res"] == "neu")
    nf = c["on"] + c["off"]; nn = sum(t.values())
    return {"vars": VARS, "mediana": med.tolist(), "media": mu.tolist(), "desv": sd.tolist(),
            "intercepto": float(m.intercept_[0]), "coef": m.coef_[0].tolist(),
            "on_si_fuerte": c["on"] / nf, "neutral_reparto": {"lateral alcista": t["lateral alcista"] / nn,
                                                               "lateral": t["lateral"] / nn, "lateral bajista": t["lateral bajista"] / nn},
            "dias_entrenamiento": len(train), "desde": train[0]["fecha"], "hasta": train[-1]["fecha"]}

def predecir(mod, fs):
    X, _ = m2.matriz(fs, mod["vars"], np.array(mod["mediana"]))
    z = ((X - np.array(mod["media"])) / np.array(mod["desv"])) @ np.array(mod["coef"]) + mod["intercepto"]
    pm = 1 / (1 + np.exp(-z)); q = mod["on_si_fuerte"]
    return np.column_stack([pm * q, 1 - pm, pm * (1 - q)])

def motor7(train, test): return predecir(ajustar(train), test), None

def main():
    out = {}
    fs, P = m4.hacia_delante(motor7)
    fr, Pr = m4.hacia_delante(m4.MODELOS["referencia VIX + calendario"])
    fb, Pb = m4.hacia_delante(m4.MODELOS["base"])
    out["motor7"] = m2.metricas(fs, P); out["referencia"] = m2.metricas(fr, Pr); out["base"] = m2.metricas(fb, Pb)
    out["por_h"] = {h: m2.metricas([r for r in fs if r["h"] == h], P[[r["h"] == h for r in fs]]) for h in range(1, 6)}
    a, r_, b = m4.por_dia(fs, P), m4.por_dia(fr, Pr), m4.por_dia(fb, Pb)
    out["rps_motor7_menos_base"] = m4.bootstrap(fs, a, b, "rps"); out["brierlat_motor7_menos_base"] = m4.bootstrap(fs, a, b, "bl")
    out["rps_motor7_menos_referencia"] = m4.bootstrap(fs, a, r_, "rps"); out["brierlat_motor7_menos_referencia"] = m4.bootstrap(fs, a, r_, "bl")
    pm = P[:, 0] + P[:, 2]; ix = np.argsort(pm); q = len(ix) // 5
    out["calibracion_movimiento"] = [{"prevista": round(float(pm[ix[i*q:(i+1)*q if i < 4 else len(ix)]].mean()) * 100, 1),
                                      "real": round(100 * np.mean([fs[j]["res"] in ("on", "off") for j in ix[i*q:(i+1)*q if i < 4 else len(ix)]]), 1)} for i in range(5)]
    mod = ajustar(m4.filas)
    json.dump(mod, open(os.path.join(AQUI, "motor7_coef.json"), "w"), indent=1, ensure_ascii=False)
    out["coeficientes"] = dict(zip(mod["vars"], [round(c, 3) for c in mod["coef"]]))
    json.dump(out, open(os.path.join(AQUI, "modelo5_resultados.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
