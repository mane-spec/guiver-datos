#!/usr/bin/env python3
"""Vigía de contexto: cada domingo mira si ha cambiado el contexto que sostiene cada pieza de la lectura y, si cambia, avisa y pregunta.

Petición del usuario (23-dic-2026): «que el sistema se vaya adaptando a estas cosas, preguntándome e informándome, ya que se sabe por qué
van cambiando». Esto NO ajusta solo ningún peso, estado ni probabilidad, y no toca el sesgo de la semana (que es fijo desde el domingo):
solo compara el contexto de hoy con el último apuntado y, cuando un cambio se mantiene K domingos, escribe qué ha cambiado, por qué importa,
qué pieza queda afectada y una pregunta. Lo que el usuario conteste se apunta en contexto/decisiones.csv y manda desde entonces.

Entradas: series diarias o semanales de FRED (DGS2, IORB/IOER, RRPONTSYD, SOFR, WALCL, WSHOBL, TOTBKCR), los anuncios de la Fed de HECHOS
y, para el rendimiento, sombra/lectura.csv con el resultado de los pares. Solo usa lo conocido el viernes anterior.
Salidas: sombra/contexto.csv (una fila por domingo con el estado de cada contexto) y sombra/aviso_contexto.md (el mensaje de la semana).
Umbrales: todos vienen de estudios ya hechos (pruebas 199-203, 252, 254); ver CATALOGO. Comprobación hacia atrás 2018-26:
proyecto, claude/estudio-2026-12-23-vigia-contexto/."""
import bisect, csv, math, os, statistics, sys
from datetime import date, datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA, AVISO, DECISIONES = (os.path.join(AQUI, "sombra", "contexto.csv"), os.path.join(AQUI, "sombra", "aviso_contexto.md"),
                             os.path.join(AQUI, "contexto", "decisiones.csv"))
K = 3                                   # domingos seguidos que tiene que durar un estado nuevo para avisar
FALSA_SEMANAS = 13                      # un aviso que se deshace antes cuenta como falsa alarma
SERIES = ["DGS2", "IORB", "IOER", "RRPONTSYD", "SOFR", "WALCL", "WSHOBL", "TOTBKCR"]
DIVISAS = ["DEXUSAL", "DEXJPUS", "DEXUSNZ", "DEXCAUS", "DEXUSUK", "DEXSZUS", "DEXUSEU"]     # forex H.10 de FRED para el resultado de los 11 pares de riesgo
# Cambios de reglas de la Fed: no salen de ningún dato, solo de leer el comunicado. Se añade una línea cuando hay uno (con el sí del usuario).
HECHOS = [("2021-07-28", "C3", "SRF con tope", "La Fed crea la ventanilla de repos permanente (SRF), con tope de 500.000 M."),
          ("2025-12-10", "C3", "SRF sin tope", "La Fed quita el tope del SRF y empieza a comprar letras para mantener las reservas.")]

CATALOGO = {
    "C1": {"nombre": "Ciclo de la Fed", "inicial": "pausa",
           "mira": "el 2 años frente a 50 sesiones antes (±25 pb) y si el tipo oficial ha subido o bajado en ese tiempo",
           "por_que": "El ciclo de tipos es lo primero que manda en la liquidez. Cuando la Fed aprieta, el saldo de sorpresas de financiación deja de separar (2022-23: al revés).",
           "pieza": "Lectura del domingo: quién manda, el ciclo o el saldo",
           "pregunta": {"aprieta": "La lectura ya pasa sola a «algo en contra» por el ciclo. ¿Lo dejo así o quieres revisar los pares con yen (en 2022-23 subieron mientras el resto caía)?",
                        "descuenta subidas": "El mercado ya descuenta subidas aunque la Fed no ha movido el tipo, y la lectura no lo tiene en cuenta hasta que sube el tipo oficial. De dic-2021 a mar-2022, con el colchón del ON RRP lleno, la lectura dijo off 11 semanas y los pares subieron +0,77 % por semana; con el colchón vacío no se ha visto ese fallo (45 semanas). ¿Quieres que la semana lleve una nota de «saldo menos fiable» mientras dure?",
                        "relaja": "Con el 2 años bajando es cuando mejor ha separado el saldo (+0,78 % a favor frente a en contra). ¿Quieres que la lectura lo diga como apoyo?",
                        "pausa": "El ciclo vuelve a pausa: manda el saldo de financiación, sin nota. ¿De acuerdo?"}},
    "C2": {"nombre": "Colchón del ON RRP", "inicial": "vacío",
           "mira": "la mediana de 20 sesiones del ON RRP frente a 500.000 M",
           "por_que": "Con mucho dinero aparcado en el ON RRP, las tensiones de financiación se absorben ahí y el saldo no llega a los pares (con RRP alto +0,06 %; con RRP bajo +0,33 %).",
           "pieza": "Lectura del domingo: condición de uso del saldo",
           "pregunta": {"lleno": "El saldo solo está comprobado con el colchón vacío. ¿Marco la semana de liquidez como «sin validar» mientras siga lleno?",
                        "vacío": "El colchón se ha vaciado: el saldo vuelve a estar dentro de lo comprobado. ¿Quito la marca de «sin validar»?"}},
    "C3": {"nombre": "Red de la Fed (SRF)", "inicial": "sin SRF",
           "mira": "los anuncios de la Fed sobre la ventanilla de repos (no sale de ningún dato)",
           "por_que": "La red corta la transmisión de la tensión: con viento en contra, llegaban antes a −1 % el 29 % de las semanas sin SRF, el 24 % con tope y el 11 % sin tope (18 semanas).",
           "pieza": "Viento en contra y aviso de tensión",
           "pregunta": {"SRF con tope": "Hay red nueva con tope. ¿Rebajo el peso que le das al viento en contra o solo lo apunto y lo medimos?",
                        "SRF sin tope": "La red ya no tiene tope. ¿Trato el viento en contra como «flojo» salvo que el crédito bancario frene, o lo dejo igual y lo medimos 30 semanas?",
                        "sin SRF": "La red desaparece. ¿Vuelvo a tratar el viento en contra como fuerte?"}},
    "C4": {"nombre": "Balance de la Fed", "inicial": "estable",
           "mira": "los activos totales de la Fed frente a 13 semanas antes (±0,5 %)",
           "por_que": "Cuando el balance baja, la tensión prevista resta a los pares en los tres periodos medidos (−0,16 % frente a 0,00 %) y las caídas de 1 % o más pasan del 11 % al 22 %.",
           "pieza": "Aviso de tamaño (balance + tensión prevista)",
           "pregunta": {"drena": "La Fed vuelve a drenar. ¿Activo el aviso de tamaño cuando además se prevea tensión?",
                        "amplía": "La Fed amplía el balance. ¿Apago el aviso de tamaño mientras dure?",
                        "estable": "El balance se ha parado. ¿Dejo el aviso de tamaño apagado?"}},
    "C4b": {"nombre": "Compras de letras de la Fed", "inicial": "no compra",
            "mira": "las letras en cartera de la Fed frente a 4 semanas antes (+20.000 M)",
            "por_que": "Si la Fed compra letras está reponiendo reservas, y eso cambia cómo se cura una tensión. Sin medir: solo ha pasado en 2019-20 y desde dic-2025 (15 semanas de viento en contra), y en 2019-20 no evitó las caídas.",
            "pieza": "Aviso de tensión y su transmisión",
            "pregunta": {"compra": "La Fed está comprando letras. ¿Lo apunto como «tensión con red» en el aviso diario?",
                         "no compra": "La Fed ha dejado de comprar letras. ¿Quito la nota de «tensión con red»?"}},
    "C5": {"nombre": "Crédito bancario (H.8)", "inicial": "acelera",
           "mira": "el ritmo de 13 semanas del crédito bancario frente al de 52 (con 10 días de retraso)",
           "por_que": "El dinero que llega a los mercados lo crean los bancos al prestar. Con viento en contra y el crédito frenando, llegan antes a −1 % el 33 % de las semanas; acelerando, el 18 %.",
           "pieza": "Viento en contra: fuerte o flojo",
           "pregunta": {"frena": "Los bancos frenan el crédito: un viento en contra pasaría a contar como fuerte. Es una pista (p 0,065), no está en la lectura. ¿Lo quieres ver en la línea de viento?",
                        "acelera": "Los bancos vuelven a acelerar el crédito: un viento en contra contaría como flojo. ¿Lo quieres ver en la línea de viento?"}},
    "C7": {"nombre": "Régimen de la financiación", "inicial": "intermedio",
           "mira": "el % de las últimas 60 sesiones con el SOFR en el IORB o por encima (< 10 % holgado, > 50 % escaso)",
           "por_que": "Los umbrales de tensión no valen igual en todos los regímenes: «SOFR ≥ IORB» se dio el 82 % de los días de 2019 y el 0 % en 2022-23.",
           "pieza": "Definición de día tenso y nivel previsto",
           "pregunta": {"escaso": "La financiación pasa a escasa: «SOFR ≥ IORB» será lo normal. ¿Reviso el umbral del día tenso con este régimen?",
                        "holgado": "La financiación pasa a holgada: casi no habrá días tensos y las sorpresas serán diminutas. ¿Marco el saldo como poco informativo?",
                        "intermedio": "La financiación vuelve al régimen intermedio, donde están medidos los umbrales. ¿Quito las marcas?"}},
    "C8": {"nombre": "Rendimiento de la lectura", "inicial": "separa",
           "mira": "las últimas 30 semanas en estado fuerte: lo que hicieron los pares a favor menos en contra",
           "por_que": "Es la regla de retirada que ya tiene la lectura, mirada cada semana. Hacia atrás saltó tres veces (abr-2021, jul-2022 y ene-2026) y después la lectura no fue peor: sirve para pararse a mirar, no para retirar nada sola.",
           "pieza": "Lectura del domingo entera",
           "pregunta": {"no separa": "La lectura no separa en las últimas 30 semanas fuertes. ¿La bajo a «en revisión» en la web y busco qué ha cambiado, o la dejo como está?",
                        "separa": "La lectura vuelve a separar. ¿Le quito el «en revisión»?"}},
}
ORDEN = list(CATALOGO)

# ---------- utilidades sobre series [(fecha ISO, valor)] ordenadas ----------
def hasta(s, f):
    """Los valores de la serie con fecha ≤ f."""
    return s[:bisect.bisect_right(s, (f, float("inf")))]

def _iso(d): return d.isoformat() if isinstance(d, date) else d

def _atras(s, f, dias):
    """Último valor conocido `dias` naturales antes de f, o None."""
    x = hasta(s, _iso(date.fromisoformat(f) - timedelta(days=dias))); return x[-1][1] if x else None

# ---------- un estado por contexto, con lo conocido el viernes ----------
def c1(S, v, sesiones=50, pb=25):
    y = hasta(S["DGS2"], v)
    if len(y) <= sesiones: return None, None
    io = S["IOER"] + S["IORB"] if S.get("IOER") else S["IORB"]; a, b = hasta(io, y[-1][0]), hasta(io, y[-1 - sesiones][0])
    if not a or not b: return None, None
    d = round((y[-1][1] - y[-1 - sesiones][1]) * 100); sube, baja = a[-1][1] > b[-1][1], a[-1][1] < b[-1][1]
    e = "aprieta" if sube and d >= pb else "descuenta subidas" if d >= pb else "relaja" if baja or d <= -pb else "pausa"
    return e, f"2 años {d:+d} pb en {sesiones} sesiones; tipo oficial {'sube' if sube else 'baja' if baja else 'igual'}"

def c2(S, v, umbral=500.0):
    x = [z for _, z in hasta(S["RRPONTSYD"], v)[-20:]]
    if len(x) < 10: return None, None
    m = statistics.median(x); return ("lleno" if m >= umbral else "vacío"), f"ON RRP {m * 1000:,.0f} M de mediana en 20 sesiones".replace(",", ".")

def c3(S, v, hechos=HECHOS):
    e, t = CATALOGO["C3"]["inicial"], "sin anuncios"
    for f, c, est, txt in hechos:
        if c == "C3" and f <= v: e, t = est, f"{f}: {txt}"
    return e, t

def c4(S, v, banda=0.5):
    a, b = hasta(S["WALCL"], _iso(date.fromisoformat(v) - timedelta(days=1))), _atras(S["WALCL"], v, 1 + 91)
    if not a or not b: return None, None
    d = (a[-1][1] / b - 1) * 100; return ("drena" if d <= -banda else "amplía" if d >= banda else "estable"), f"balance {d:+.1f} % en 13 semanas"

def c4b(S, v, umbral=20000.0):
    a, b = hasta(S["WSHOBL"], _iso(date.fromisoformat(v) - timedelta(days=1))), _atras(S["WSHOBL"], v, 1 + 28)
    if not a or b is None: return None, None
    d = a[-1][1] - b; return ("compra" if d >= umbral else "no compra"), f"letras en cartera {d:+,.0f} M en 4 semanas".replace(",", ".")

def c5(S, v, retraso=10):
    import math
    g = lambda dias: (lambda a, b: math.log(a) - math.log(b) if a and b else None)(_atras(S["TOTBKCR"], v, retraso), _atras(S["TOTBKCR"], v, retraso + dias))
    a, b = g(91), g(364)
    if a is None or b is None: return None, None
    return ("frena" if a * 4 - b < 0 else "acelera"), f"crédito bancario {a * 400:+.1f} % anualizado en 13 semanas frente a {b * 100:+.1f} % en un año"

def c7(S, v, n=60):
    so = hasta(S["SOFR"], _iso(date.fromisoformat(v) - timedelta(days=1)))[-n:]   # el SOFR del viernes sale el lunes
    io = S["IOER"] + S["IORB"] if S.get("IOER") else S["IORB"]
    if len(so) < n: return None, None
    k = [x >= hasta(io, f)[-1][1] for f, x in so if hasta(io, f)]; p = 100 * sum(k) / len(k)
    return ("escaso" if p > 50 else "holgado" if p < 10 else "intermedio"), f"SOFR en el IORB o por encima el {p:.0f} % de las últimas {n} sesiones"

def c8(lecturas, lunes, n=30, minimo=8):
    """lecturas: [(lunes ISO, estado, % de los pares)] de semanas ya cerradas. Regla de retirada en ventana móvil."""
    f = [(e, r) for l, e, r in lecturas if l < lunes and e in ("a favor", "en contra") and r is not None][-n:]
    a, b = [r for e, r in f if e == "a favor"], [r for e, r in f if e == "en contra"]
    if len(f) < n or min(len(a), len(b)) < minimo: return None, f"aún no hay {n} semanas fuertes con {minimo} de cada lado ({len(a)} a favor, {len(b)} en contra)"
    d = statistics.mean(a) - statistics.mean(b)
    return ("no separa" if d <= 0 else "separa"), f"a favor {statistics.mean(a):+.2f} % ({len(a)} sem.) frente a en contra {statistics.mean(b):+.2f} % ({len(b)} sem.)"

FUNCIONES = {"C1": c1, "C2": c2, "C3": c3, "C4": c4, "C4b": c4b, "C5": c5, "C7": c7}

def medir(S, lunes, lecturas=()):
    """{contexto: (estado bruto del domingo, dato)} para la semana que empieza en `lunes` (ISO), con lo conocido el viernes."""
    v = _iso(date.fromisoformat(lunes) - timedelta(days=3)); o = {c: f(S, v) for c, f in FUNCIONES.items()}; o["C8"] = c8(list(lecturas), lunes); return o

def avanzar(previo, bruto, k=K):
    """previo: {c: {"estado", "candidato", "racha"}}. Devuelve (nuevo, avisos). Un estado cambia cuando el nuevo dura k domingos seguidos.
    Los anuncios de la Fed (C3) avisan el primer domingo: un anuncio no se deshace solo."""
    nuevo, avisos = {}, []
    for c in ORDEN:
        p = dict(previo.get(c) or {"estado": CATALOGO[c]["inicial"], "candidato": "", "racha": 0}); e, dato = bruto.get(c, (None, None))
        if e is None or e == p["estado"]: p["candidato"], p["racha"] = "", 0
        else:
            p["racha"] = p["racha"] + 1 if e == p["candidato"] else 1; p["candidato"] = e
            if p["racha"] >= (1 if c == "C3" else k):
                avisos.append({"contexto": c, "de": p["estado"], "a": e, "dato": dato}); p.update(estado=e, candidato="", racha=0)
        p["dato"] = dato or ""; nuevo[c] = p
    return nuevo, avisos

def mensaje(lunes, estado, avisos, vigilar=()):
    """El texto que recibe el usuario ese domingo."""
    L = [f"# Revisión de contexto · semana del {lunes}", ""]
    if not avisos: L += ["**Sin cambios de contexto esta semana.** La lectura se apoya en lo mismo que la semana pasada.", ""]
    for i, a in enumerate(avisos, 1):
        c = CATALOGO[a["contexto"]]
        L += [f"## Cambio {i}: {c['nombre']} pasa de «{a['de']}» a «{a['a']}»", f"- **Qué ha cambiado:** {a['dato']}.", f"- **Por qué importa:** {c['por_que']}",
              f"- **Pieza afectada:** {c['pieza']}.", f"- **Pregunta:** {c['pregunta'][a['a']]}", "- Hasta que contestes no cambio nada, y el sesgo de esta semana queda como salió.", ""]
    if vigilar: L += ["## A punto de cambiar (aún no es aviso)"] + [f"- {CATALOGO[c]['nombre']}: lleva {n} de {K} domingos en «{e}» ({d})." for c, e, n, d in vigilar] + [""]
    L += ["## Cómo está cada contexto", "| Contexto | Estado | Dato | Pieza que sostiene |", "|---|---|---|---|"]
    L += [f"| {CATALOGO[c]['nombre']} | {estado[c]['estado']} | {estado[c].get('dato') or 'sin dato'} | {CATALOGO[c]['pieza']} |" for c in ORDEN]
    return "\n".join(L) + "\n"

def por_vigilar(estado): return [(c, p["candidato"], p["racha"], p.get("dato", "")) for c, p in estado.items() if p["racha"]]

def pares_semana(S, lunes):
    """% medio de los 11 pares de riesgo del viernes anterior al viernes de la semana (forex de FRED, mediodía de Nueva York), o None si falta algún dato."""
    import math
    v0, v1 = _iso(date.fromisoformat(lunes) - timedelta(days=3)), _iso(date.fromisoformat(lunes) + timedelta(days=4)); x = {}
    for k in DIVISAS:
        a, b = hasta(S.get(k, []), v0), hasta(S.get(k, []), v1)
        if not a or not b or b[-1][0] < lunes or a[-1][0] < _iso(date.fromisoformat(lunes) - timedelta(days=7)): return None
        x[k] = math.log(b[-1][1] / a[-1][1]) * 100
    au, jp, nz, ca, uk, sz, eu = (x[k] for k in DIVISAS)
    p = [au + jp, nz + jp, jp - ca, uk + jp, au, nz, au + sz, nz + sz, -(eu - au), -(uk - au), -(eu - nz)]   # AUDJPY NZDJPY CADJPY GBPJPY AUDUSD NZDUSD AUDCHF NZDCHF y, al revés, EURAUD GBPAUD EURNZD
    return round(sum(p) / len(p), 2)

# ---------- en vivo ----------
def descargar(carpeta):
    """Baja las series con el mismo código y la misma clave que el registro (API oficial de FRED)."""
    import registro as R
    R.FRED, R.CBOE, R.CACHE = SERIES + DIVISAS, {}, carpeta; R.descargar(None)

def _leer_fred(carpeta):
    S = {}
    for s in SERIES + DIVISAS:
        r = os.path.join(carpeta, s + ".csv"); S[s] = []
        if os.path.exists(r):
            for f in list(csv.reader(open(r, encoding="utf-8")))[1:]:
                try: S[s].append((f[0], float(f[1])))
                except (ValueError, IndexError): pass          # un hueco no es un cero
    return S

def _leer(r): return list(csv.DictReader(open(r, encoding="utf-8"))) if os.path.exists(r) else []

def correr(carpeta, hoy=None):
    hoy = hoy or date.today(); lunes = (hoy - timedelta(days=hoy.weekday()) + timedelta(days=7 if hoy.weekday() >= 5 else 0)).isoformat()
    filas = _leer(SALIDA)
    if any(r["semana"] == lunes for r in filas): print("vigía: la semana del", lunes, "ya está apuntada"); return
    previo = {c: {"estado": filas[-1][c], "candidato": filas[-1][c + "_candidato"], "racha": int(filas[-1][c + "_racha"] or 0)} for c in ORDEN} if filas else {}
    S = _leer_fred(carpeta); lec = [(r["semana"], r["estado"], pares_semana(S, r["semana"])) for r in _leer(os.path.join(AQUI, "sombra", "lectura.csv"))]
    estado, avisos = avanzar(previo, medir(S, lunes, lec))
    if not filas: avisos = []                                  # el primer domingo solo se apunta el punto de partida
    f = {"semana": lunes, "hecho_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), "avisos": "; ".join(f"{a['contexto']}: {a['de']} → {a['a']}" for a in avisos)}
    for c in ORDEN: f.update({c: estado[c]["estado"], c + "_candidato": estado[c]["candidato"], c + "_racha": estado[c]["racha"], c + "_dato": estado[c]["dato"]})
    filas.append(f)
    with open(SALIDA, "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(f)); w.writeheader(); w.writerows(filas)
    open(AVISO, "w", encoding="utf-8").write(mensaje(lunes, estado, avisos, por_vigilar(estado))); print("vigía", f["avisos"] or "sin cambios")

def selftest():
    d0 = date(2026, 1, 5); dias = [(d0 + timedelta(days=i)).isoformat() for i in range(400) if (d0 + timedelta(days=i)).weekday() < 5]
    sem = [(date(2025, 10, 1) + timedelta(days=7 * i)).isoformat() for i in range(72)]
    S = {"DGS2": [(f, 4.0 + (0.4 if i > 215 else 0)) for i, f in enumerate(dias)], "IORB": [(f, 3.9 + (0.25 if i > 240 else 0)) for i, f in enumerate(dias)], "IOER": [],
         "RRPONTSYD": [(f, 600.0 if i > 150 else 5.0) for i, f in enumerate(dias)], "SOFR": [(f, 4.2 if i > 240 else 3.95 if i > 100 else 3.8) for i, f in enumerate(dias)],
         "WALCL": [(f, 6.6e6 * (1 - 0.001 * i)) for i, f in enumerate(sem)], "WSHOBL": [(f, 2e5 + 3e4 * i) for i, f in enumerate(sem)],
         "TOTBKCR": [(f, 18000 * 1.001 ** min(i, 55) * 1.0001 ** max(i - 55, 0)) for i, f in enumerate(sem)]}
    m = medir(S, "2027-01-11")
    assert [m[c][0] for c in ("C1", "C2", "C3", "C4", "C4b", "C5", "C7")] == ["aprieta", "lleno", "SRF sin tope", "drena", "compra", "frena", "escaso"], m
    assert medir(S, "2026-11-16")["C1"][0] == "descuenta subidas" and medir(S, "2026-03-09")["C2"][0] == "vacío" and c3(S, "2021-07-01")[0] == "sin SRF"
    e, a = avanzar({}, m); assert [x["contexto"] for x in a] == ["C3"] and e["C1"]["racha"] == 1 and e["C1"]["estado"] == "pausa"      # solo el anuncio avisa a la primera
    e, a = avanzar(e, m); e, a = avanzar(e, m); assert {x["contexto"] for x in a} == {"C1", "C2", "C4", "C4b", "C5", "C7"} and e["C1"]["estado"] == "aprieta"
    e2, a2 = avanzar(e, m); assert not a2 and not por_vigilar(e2)
    e3, _ = avanzar(e, {**m, "C2": ("vacío", "x")}); e4, a4 = avanzar(e3, m); assert e4["C2"]["estado"] == "lleno" and not a4                 # un domingo suelto no avisa
    L = [("2026-%02d-01" % (i % 12 + 1), "a favor" if i % 2 else "en contra", -0.2 if i % 2 else 0.3) for i in range(40)]; L = [(f"{2020 + i:04d}-01-06", e, r) for i, (_, e, r) in enumerate(L)]
    assert c8(L, "2099-01-01")[0] == "no separa" and c8(L[:20], "2099-01-01")[0] is None and c8([(l, e, -r) for l, e, r in L], "2099-01-01")[0] == "separa"
    t = mensaje("2027-01-11", e, a, por_vigilar(e3)); assert "Pregunta" in t and "no cambio nada" in t and "A punto de cambiar" in t and t.count("| ") > 20
    assert "Sin cambios" in mensaje("2027-01-18", e2, [])
    Sd = {k: [("2026-12-31", 1.0), ("2027-01-08", 1.01)] for k in DIVISAS}; assert pares_semana(Sd, "2027-01-04") == round(100 * math.log(1.01) * 12 / 11, 2), pares_semana(Sd, "2027-01-04")
    assert pares_semana(Sd, "2027-01-11") is None and pares_semana({}, "2027-01-04") is None
    print("vigia_contexto selftest OK")

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest()
    elif "--descargar" in sys.argv: descargar(sys.argv[2])
    else: correr(sys.argv[1], date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else None)
