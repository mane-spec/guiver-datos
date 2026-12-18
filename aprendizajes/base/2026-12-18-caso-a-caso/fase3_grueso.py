#!/usr/bin/env python3
"""Fase 3a-bis: versión gruesa de las fichas tras fallar la prueba de fuga (98 % fechadas ±1 año).
Quita números, días a la reunión, BCE y magnitudes; deja solo categorías. Uso: python3 fase3_grueso.py <dir_entrada> <dir_salida>"""
import os, re, sys
ent, sal = sys.argv[1], sys.argv[2]; os.makedirs(sal, exist_ok=True)
def cat_pct(m):
    p = int(m.group(1)); return "alto" if p > 70 else "bajo" if p < 30 else "normal"
for fn in os.listdir(ent):
    t = open(os.path.join(ent, fn)).read()
    t = re.sub(r"\s*\([^)]*\)", "", t)                        # cifras entre paréntesis
    t = re.sub(r"percentil (\d+)", cat_pct, t)
    t = re.sub(r"\b(muy alto)\b", "alto", t); t = re.sub(r"\b(muy bajo)\b", "bajo", t)
    t = re.sub(r"; próxima reunión en [^\n]*", "", t)
    t = re.sub(r"- BCE 6 meses: [^;]*; ", "- ", t)
    t = re.sub(r" \(p\d+\)", "", t)
    open(os.path.join(sal, fn), "w").write(t)
print("ok", len(os.listdir(sal)))
