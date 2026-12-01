#!/usr/bin/env python3
"""Fase 7: busca en aprendizajes/indice.json los estudios que se parecen a los eventos de la semana objetivo.

Uso: python3 precedentes.py <datos3.json> <indice.json> <salida.json>

Solo contexto: no toca probabilidades. Para cada día de OBJ junta los eventos de datos3.dias
(dispersión y dirección: id + texto) y de datos3.macro_obj (texto), y marca un estudio cuando
coincide un id de sus disparadores o una de sus expresiones de texto. Si el estudio pide
"vispera", marca también el día hábil anterior. Evalúa la condición del estudio con lo que hay
en datos3 (ciclo de subidas = FedWatch hawkish; crédito estable = sin hy_ge_15 ni ccc_ge_40)."""
import json, re, sys

def condicion(c, d3):
    if not c: return None
    fondo = {x.get("id") for x in d3.get("fondo", [])} | set(d3.get("fondo_ids", []))
    if c["tipo"] == "ciclo_subidas":
        ok = d3.get("fedwatch_sesgo") == "hawkish" or "fedwatch_hawkish" in fondo
    elif c["tipo"] == "credito_estable":
        ok = not ({"hy_ge_15", "ccc_ge_40"} & fondo)
    else:
        ok = None
    return {"texto": c["texto"], "se_cumple": ok}

def buscar(d3, indice):
    dias = [x.get("fecha") for x in d3.get("dias", [])]
    eventos = {f: [] for f in dias}
    for x in d3.get("dias", []):
        for tipo in ("dispersion", "direccion"):
            for e in x.get(tipo, []) or []:
                eventos[x["fecha"]].append({"id": e.get("id"), "texto": e.get("evento") or ""})
    for m in d3.get("macro_obj", []) or []:
        if m.get("fecha") in eventos: eventos[m["fecha"]].append({"id": None, "texto": m.get("evento") or ""})
    out = {f: [] for f in dias}
    for est in indice.get("estudios", []):
        disp = est.get("disparadores") or {}
        ids, pats = set(disp.get("ids") or []), [re.compile(p, re.I) for p in disp.get("texto") or []]
        for i, f in enumerate(dias):
            motivo = None
            for ev in eventos[f]:
                if ev["id"] in ids: motivo = f'evento del catálogo «{ev["id"]}»'; break
                t = next((p.pattern for p in pats if ev["texto"] and p.search(ev["texto"])), None)
                if t: motivo = f'«{ev["texto"]}»'; break
            if not motivo: continue
            fila = {"id": est["id"], "titulo": est["titulo"], "por_que": motivo, "hallazgo": est["hallazgo"],
                    "cifras": est.get("cifras", []), "activos": est.get("activos", []), "fiabilidad": est.get("fiabilidad"),
                    "condicion": condicion(est.get("condicion"), d3), "en_motor": bool(est.get("en_motor")), "ruta": est.get("ruta")}
            if fila not in out[f]: out[f].append(fila)
            if disp.get("vispera") and i > 0:
                v = dict(fila, por_que=f"víspera de {motivo}", vispera=True)
                if not any(x["id"] == est["id"] for x in out[dias[i - 1]]): out[dias[i - 1]].append(v)
    total = sum(len(v) for v in out.values())
    return {"nota": "Precedentes del catálogo de aprendizajes (fase 7). Solo contexto: no cambian las probabilidades.",
            "total": total, "dias": out}

if __name__ == "__main__":
    if len(sys.argv) != 4: sys.exit(__doc__)
    d3 = json.load(open(sys.argv[1], encoding="utf-8"))
    idx = json.load(open(sys.argv[2], encoding="utf-8"))
    r = buscar(d3, idx)
    json.dump(r, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for f, v in r["dias"].items():
        for x in v: print(f, x["id"], "·", x["por_que"])
    print(f'precedentes: {r["total"]}')
