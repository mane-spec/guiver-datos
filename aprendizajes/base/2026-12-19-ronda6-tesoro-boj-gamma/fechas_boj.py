"""Saca de las páginas del BoJ el día de decisión (último día de cada reunión). Uso: python3 -I fechas_boj.py <carpeta datos> <salida.csv>"""
import re, html, sys, datetime as dt
D = sys.argv[1].rstrip('/') + '/'; MES = {m: i + 1 for i, m in enumerate(('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'))}
out = set()
for f in ('boj_pasadas.htm', 'boj_calendario.htm'):
    t = open(D + f, encoding='utf-8', errors='ignore').read()
    for tab in re.findall(r'<table.*?</table>', t, flags=re.S):
        m = re.search(r'Table\s*:\s*(\d{4})', html.unescape(re.sub(r'<[^>]+>', ' ', tab)))
        if not m: continue
        anio = int(m.group(1))
        for tr in re.findall(r'<tr.*?</tr>', tab, flags=re.S):
            c = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, flags=re.S)
            if not c: continue
            x = html.unescape(re.sub(r'<[^>]+>', ' ', c[0]))
            x = re.sub(r'\[.*?\]', '', x)
            ds = re.findall(r'(?:(Jan|Feb|Mar|Apr|May|June?|July?|Aug|Sept?|Oct|Nov|Dec)[a-z]*\.?\s*)?(\d{1,2})\s*\(', x)
            if not ds: continue
            mes = None; ult = None
            for mm, dd in ds:
                if mm: mes = MES[mm[:3]]
                if mes: ult = (mes, int(dd))
            if ult:
                try: out.add(dt.date(anio, ult[0], ult[1]))
                except ValueError: pass
with open(sys.argv[2], 'w') as f:
    f.write('fecha\n'); [f.write(str(d) + '\n') for d in sorted(out)]
import collections; print(sorted(collections.Counter(d.year for d in out).items()))
