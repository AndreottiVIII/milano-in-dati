"""Scarica da ISTAT la popolazione residente al 1° gennaio per età singola e sesso, per Milano (città metropolitana),
Lombardia e Italia: anni 2019-2025 dal flusso 22_289_DF_DCIS_POPRES1_1 e anni 2002-2019 dal flusso della popolazione
ricostruita 164_164_DF_DCIS_RICPOPRES2011_1 (CC BY 4.0). Serve per calcolare i tassi per classe di età.
Riprende da dove si è fermato. Uso: python -I -X utf8 scripts/02_scarica_popolazione.py"""
import os, time, urllib.request

R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw')
os.makedirs(R, exist_ok=True)
URL = {
    'POP': 'https://esploradati.istat.it/SDMXWS/rest/data/IT1,22_289_DF_DCIS_POPRES1_1,1.0/A.%s.JAN...99?startPeriod=2002&endPeriod=2024',
    'RIC': 'https://esploradati.istat.it/SDMXWS/rest/data/IT1,164_164_DF_DCIS_RICPOPRES2011_1,1.0/A.%s.JAN...TOTAL?startPeriod=2002&endPeriod=2019',
}
for pref in ('POP', 'RIC'):
    for a in ['ITC45', 'ITC4', 'IT']:
        fn = os.path.join(R, 'istat_%s_%s.csv' % (pref, a))
        if os.path.exists(fn) and os.path.getsize(fn) > 1000:
            print('già presente', fn)
            continue
        for prova in range(3):
            try:
                rq = urllib.request.Request(URL[pref] % a, headers={'User-Agent': 'milano-in-dati/1.0',
                                            'Accept': 'application/vnd.sdmx.data+csv;version=1.0.0'})
                b = urllib.request.urlopen(rq, timeout=900).read()
                open(fn, 'wb').write(b)
                print('scaricato', fn, len(b))
                break
            except Exception as e:
                print('errore', fn, e)
                time.sleep(5)
