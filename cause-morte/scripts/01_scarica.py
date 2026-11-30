"""Scarica da ISTAT (SDMX, senza registrazione, CC BY 4.0) le tavole sulle cause di morte per residenza.
Salva in raw/ un CSV per ogni tavola e territorio. Riprende da dove si è fermato: salta i file già scaricati.
Uso: python -I -X utf8 scripts/01_scarica.py
Tavole (flusso ISTAT 39_494, «Mortalità per territorio di residenza»):
  RES_1  causa, sesso (tutte le età)    RES_2  causa, sesso, classe di età    RES_8  quozienti e tassi standardizzati
Territori: ITC45 Milano (città metropolitana), ITC4 Lombardia, IT Italia."""
import os, sys, time, urllib.request
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw')
os.makedirs(R, exist_ok=True)
BASE = 'https://esploradati.istat.it/SDMXWS/rest/data/IT1,39_494_DF_DCIS_CMORTE1_RES_%d,1.0/%s'
AREE = ['ITC45', 'ITC4', 'IT']
TAV = [1, 2, 8]
for t in TAV:
    for a in AREE:
        fn = os.path.join(R, 'istat_RES_%d_%s.csv' % (t, a))
        if os.path.exists(fn) and os.path.getsize(fn) > 1000:
            print('già presente', fn); continue
        chiave = 'A.%s...........' % a   # 13 dimensioni: frequenza, territorio e 11 vuote
        for prova in range(3):
            try:
                rq = urllib.request.Request(BASE % (t, chiave), headers={'User-Agent': 'milano-in-dati/1.0', 'Accept': 'application/vnd.sdmx.data+csv;version=1.0.0'})
                b = urllib.request.urlopen(rq, timeout=600).read()
                open(fn, 'wb').write(b)
                print('scaricato', fn, len(b)); break
            except Exception as e:
                print('errore', fn, e); time.sleep(5)
