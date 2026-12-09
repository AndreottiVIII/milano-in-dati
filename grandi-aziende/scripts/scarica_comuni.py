# -*- coding: utf-8 -*-
"""
Scarica da ISTAT (API SDMX, licenza CC BY 4.0) le unita' locali (LU) e gli addetti medi (LUEMPDAA)
per classe di addetti, totale dei settori (ECON 0010), dalla tabella 183_285_DF_DICA_ASIAULP_7 (ASIA, comuni).
  A) tutti i comuni, solo anno 2024  -> raw/ASIAULP_7_tutti_2024.csv   (per la mappa dell'hinterland)
  B) le 6 altre grandi citta', tutti gli anni 2012-2024 -> raw/ASIAULP_7_citta.csv
Una richiesta ogni 95 secondi, se una fallisce si ferma e non riprova. (L'indirizzo, con tanti codici, e' rifiutato: per questo il caso A usa il carattere jolly.)
Uso: python -I -X utf8 grandi-aziende/scripts/scarica_comuni.py
"""
import os, sys, time, csv, datetime, urllib.request, urllib.error
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
RAW = os.path.join(ROOT, 'grandi-aziende', 'raw')
B = 'https://esploradati.istat.it/SDMXWS/rest/data/IT1,183_285_DF_DICA_ASIAULP_7,1.0/'
RICH = [
    ('ASIAULP_7_tutti_2024.csv', B + '...0010.?startPeriod=2024&endPeriod=2024'),
    ('ASIAULP_7_citta.csv', B + '.001272+010025+037006+048017+058091+063049..0010.'),
]
primo = True
for nome, url in RICH:
    out = os.path.join(RAW, nome)
    if os.path.exists(out) and os.path.getsize(out) > 500:
        print('gia presente', nome); continue
    if not primo:
        time.sleep(95)
    primo = False
    req = urllib.request.Request(url, headers={'User-Agent': 'milanoindati-ricerca/1.0', 'Accept': 'application/vnd.sdmx.data+csv;version=1.0.0'})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            b = r.read(); code = r.status
    except Exception as e:
        msg = '%s %s %r' % (nome, e, getattr(e, 'read', lambda: b'')()[:300])
        print('ERRORE', msg)
        open(os.path.join(RAW, '_errore.txt'), 'a', encoding='utf-8').write(msg + '\n'); sys.exit(1)
    open(out, 'wb').write(b)
    with open(os.path.join(RAW, '_registro.csv'), 'a', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow([datetime.datetime.now().isoformat(timespec='seconds'), url, code, len(b), nome])
    print('ok', nome, len(b), flush=True)
