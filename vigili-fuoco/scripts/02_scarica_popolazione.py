"""Scarica da ISTAT (demo.istat.it, popolazione residente per eta' e sesso al 1 gennaio, per provincia) i file POSAS 2019-2026.
Licenza ISTAT: CC BY 4.0. Scrive raw/istat/POSAS_<anno>_Province.zip. Riprende: salta i file presenti.
Uso: python -I -X utf8 scripts/02_scarica_popolazione.py"""
import os, time, urllib.request
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', 'istat')
os.makedirs(R, exist_ok=True)
for a in range(2019, 2027):
    fn = os.path.join(R, 'POSAS_%d_Province.zip' % a)
    if os.path.exists(fn) and os.path.getsize(fn) > 10000:
        print('gia presente', fn); continue
    rq = urllib.request.Request('https://demo.istat.it/data/posas/POSAS_%d_it_Province.zip' % a, headers={'User-Agent': 'milano-in-dati/1.0'})
    b = urllib.request.urlopen(rq, timeout=120).read()
    open(fn, 'wb').write(b); print('scaricato', fn, len(b)); time.sleep(3)
