#!/usr/bin/env python3
"""P-040: comprueba el sistema copiado al repo.
1. Huellas SHA-256 de sistema/manifiesto.json.  2. motor.py selftest.  3. la web no lleva motor propio (fase 4: un solo motor).
4. Repetición de semanas publicadas (probabilidades idénticas).  5. Todos los JSON de sistema/ válidos.
6. Los archivos que el orquestador descarga existen con esos nombres."""
import glob, hashlib, json, os, re, subprocess, sys
fallos = []
m = json.load(open("sistema/manifiesto.json", encoding="utf-8"))
for f, h in m["sha256"].items():
    if not os.path.exists(f) or hashlib.sha256(open(f, "rb").read()).hexdigest() != h: fallos.append("huella distinta: " + f)
def corre(nombre, args, debe):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True)
    print(f"[{nombre}]", (r.stdout.strip().splitlines() or [""])[-1])
    if r.returncode != 0 or debe not in r.stdout: fallos.append(f"{nombre}: {r.stdout[-400:]}{r.stderr[-400:]}")
corre("motor", ["sistema/motor/motor.py", "selftest"], "selftest OK")
corre("motor7", ["sistema/motor/motor7.py", "selftest"], "motor7 selftest OK")
corre("nivel funding", ["sistema/motor/nivel_funding.py"], "nivel_funding selftest OK")
pl = open("sistema/simulador/plantilla.html", encoding="utf-8").read()   # fase 4: un solo motor (motor.py)
if "MOTOR-INICIO" in pl or "function prob(" in pl: fallos.append("la plantilla vuelve a llevar una réplica del motor: las probabilidades solo las calcula motor.py")
else: print("[un solo motor] la web no calcula probabilidades: OK")
corre("repetición", ["sistema/tests/repetir_semana.py"], "repetición OK")
for f in glob.glob("sistema/**/*.json", recursive=True):
    try: json.load(open(f, encoding="utf-8"))
    except Exception as e: fallos.append(f"JSON no válido: {f} ({e})")
orq = open("sistema/orquestador.md", encoding="utf-8").read()
fase0 = orq[orq.index("FASE 0"):orq.index("FASE 1A")]
for nombre in set(re.findall(r"(?:sistema/[\w/.-]+|parte\d(?:-v[\d.]+)?\.md|final(?:-v\d)?\.md)", fase0)):
    ruta = nombre if nombre.startswith("sistema/") else "sistema/prompts/" + nombre
    ruta = ruta.rstrip(".,")
    if not os.path.exists(ruta): fallos.append("el orquestador pide un archivo que no está: " + ruta)
# fase 3: todo lo que el arranque copia a T existe, y nadie pide ya nombres con versión
v = json.load(open("sistema/versiones.json", encoding="utf-8"))
for ruta in v["copiar_a_T"]:
    if not os.path.exists(ruta): fallos.append("versiones.json copia un archivo que no está: " + ruta)
for f in ("sistema/orquestador.md", "sistema/arranque.md"):
    txt = open(f, encoding="utf-8").read()
    for viejo in re.findall(r"T/(?:parte\d-v[\d.]+|final-v\d)\.md", txt): fallos.append(f"{f} usa un nombre con versión: {viejo}")
# fase 7: el catálogo de aprendizajes es válido y el buscador encuentra los precedentes de la semana 16-nov (actas y oferta de acciones)
try:
    sys.path.insert(0, "sistema"); import precedentes
    idx = json.load(open("aprendizajes/indice.json", encoding="utf-8"))
    for e in idx["estudios"]:
        if not os.path.exists(e["ruta"] + "README.md"): fallos.append("aprendizajes: falta la ficha de " + e["id"])
    pr = precedentes.buscar(json.load(open("sistema/tests/casos/semana-2026-11-16.json", encoding="utf-8")), idx)
    ids = {(f, x["id"]) for f, v in pr["dias"].items() for x in v}
    if not {("2026-11-18", "actas-repricing-2y-2026-11-15"), ("2026-11-19", "ofertas-10bn-2026-11-15")} <= ids:
        fallos.append(f"precedentes: no encuentra actas (18-nov) u oferta de acciones (19-nov): {sorted(ids)}")
    else: print(f"[precedentes] {pr['total']} en la semana 16-nov: OK")
except Exception as e: fallos.append(f"precedentes: {e}")
for x in fallos: print("FALLO:", x)
print("comprobación OK" if not fallos else "comprobación CON FALLOS")
sys.exit(1 if fallos else 0)
