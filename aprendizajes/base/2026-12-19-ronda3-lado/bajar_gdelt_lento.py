"""Tono de noticias GDELT (timelinetone) 2017–2026, despacio para no pasar el límite de peticiones.
Completa datos/gdelt_timelinetone.csv (ya tiene los semestres que bajaron en fuentes-nuevas). Corta a los 40 minutos."""
import json, time, urllib.request
UA = {'User-Agent': 'GuiverResearch-datos/estudio (bot)'}
q = urllib.request.quote('(war OR crisis OR recession OR tariffs OR selloff) sourcelang:english')
val = {}
for l in open('datos/gdelt_timelinetone.csv').read().split('\n')[1:]:
    if l: d, v = l.split(','); val[d] = v
t0 = time.time(); log = {}
for a in range(2017, 2027):
    for h in (('0101', '0630'), ('0701', '1231')):
        if any(k.startswith(f'{a}{h[0][:2]}') for k in val) and any(k.startswith(f'{a}{h[1][:2]}') for k in val):
            log[f'{a}{h[0]}'] = 'ya estaba'; continue
        u = (f'https://api.gdeltproject.org/api/v2/doc/doc?query={q}&mode=timelinetone&format=json&timelinesmooth=0'
             f'&startdatetime={a}{h[0]}000000&enddatetime={a}{h[1]}235959')
        for k in range(5):
            if time.time() - t0 > 2400: break
            try:
                js = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read())
                for p in js.get('timeline', [{}])[0].get('data', []): val[p['date'][:8]] = str(p['value'])
                log[f'{a}{h[0]}'] = 'ok'; break
            except Exception as e:
                log[f'{a}{h[0]}'] = str(e)[:80]; time.sleep(60 * (k + 1))
        time.sleep(20)
with open('datos/gdelt_timelinetone.csv', 'w') as f:
    f.write('fecha,valor\n')
    for d in sorted(val): f.write(f'{d},{val[d]}\n')
json.dump(log, open('datos/descarga_gdelt_lento.json', 'w'), indent=1); print(json.dumps(log, indent=1), len(val))
