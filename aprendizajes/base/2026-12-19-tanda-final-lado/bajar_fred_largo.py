"""FRED desde 1985 por la API oficial (secreto FRED_API_KEY). Solo para la réplica 1986–2011 de la tanda final."""
import os, json, time, urllib.request, urllib.parse
UA = {'User-Agent': 'GuiverResearch-datos/estudio (bot)'}
clave = os.environ['FRED_API_KEY'].strip(); os.makedirs('datos', exist_ok=True); log = {}
for s in ('DGS2', 'NASDAQCOM', 'DEXJPUS', 'DEXUSAL', 'DEXUSNZ', 'DEXUSEU', 'DEXCAUS', 'DEXSZUS', 'VIXCLS'):
    u = 'https://api.stlouisfed.org/fred/series/observations?' + urllib.parse.urlencode(
        {'series_id': s, 'api_key': clave, 'file_type': 'json', 'observation_start': '1985-01-01'})
    try:
        js = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        with open(f'datos/{s}.csv', 'w') as f:
            f.write(f'observation_date,{s}\n')
            for o in js['observations']: f.write(f"{o['date']},{'' if o['value'] == '.' else o['value']}\n")
        log[s] = len(js['observations'])
    except Exception as e:
        log[s] = type(e).__name__ + ' ' + str(getattr(e, 'code', ''))
    time.sleep(1)
json.dump(log, open('datos/descarga.json', 'w'), indent=1); print(log)
