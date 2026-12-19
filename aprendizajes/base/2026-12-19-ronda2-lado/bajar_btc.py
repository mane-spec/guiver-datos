"""Velas diarias BTC-USD (00:00 UTC) de la API pública de Coinbase Exchange, 2015-08 a 2026-12-18."""
import json, time, os, urllib.request, datetime as dt
UA = {'User-Agent': 'GuiverResearch-datos/estudio (bot)'}
os.makedirs('datos', exist_ok=True)
ini = dt.datetime(2015, 8, 1); fin = dt.datetime(2026, 12, 19); filas = {}
while ini < fin:
    f2 = min(ini + dt.timedelta(days=299), fin)
    u = f'https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=86400&start={ini:%Y-%m-%dT00:00:00Z}&end={f2:%Y-%m-%dT00:00:00Z}'
    for k in range(4):
        try:
            v = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30)); break
        except Exception as e:
            print('reintento', k, e); time.sleep(3 * (k + 1))
    else:
        raise SystemExit('fallo ' + u)
    for t, lo, hi, op, cl, vol in v: filas[t] = (op, hi, lo, cl, vol)
    ini = f2 + dt.timedelta(days=1); time.sleep(0.6)
with open('datos/btc_diario.csv', 'w') as f:
    f.write('fecha,apertura,maximo,minimo,cierre,volumen\n')
    for t in sorted(filas):
        f.write(dt.datetime.utcfromtimestamp(t).strftime('%Y-%m-%d') + ',' + ','.join(str(x) for x in filas[t]) + '\n')
print(len(filas), 'días')
