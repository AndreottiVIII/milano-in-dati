"""Scarica le fonti della pagina "Il rumore di Milano" in rumore/raw/.
Riprende da dove si e' fermato: salta i file gia' presenti.
Uso: python -I -X utf8 01_scarica.py
Fonti:
 - Regione Lombardia, Piano d'azione 2024 Milano-Monza: il PDF e' gia' in _esplorazione (si copia in raw/regione/).
 - EEA, "Map-package" della figura sul rumore stradale nelle citta' europee (2022): file Excel con 437 agglomerati.
 - Comune di Milano, classificazione acustica approvata il 14/04/2025 (CC BY 4.0), servizio ArcGIS del gisportal.
 - Comune di Milano, controlli sul rumore per sorgente 2012-2024 (CKAN ds1678, CC BY).
"""
import json, os, shutil, sys, time, urllib.parse, urllib.request, zipfile

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # .../rumore
ROOT = os.path.dirname(R)
UA = {'User-Agent': 'milano-in-dati/1.0'}


def get(url, dest, binary=True):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        print('gia presente', dest)
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    for tentativo in (1, 2):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r, open(dest, 'wb') as f:
                shutil.copyfileobj(r, f)
            print('scaricato', dest, os.path.getsize(dest))
            return
        except Exception as e:
            print('errore', tentativo, url, e)
            time.sleep(3)
    print('NON SCARICATO', url)


# 1. PDF del piano d'azione (copia dall'esplorazione)
pdf = os.path.join(R, 'raw', 'regione', 'piano_azione_00045.pdf')
if not os.path.exists(pdf):
    os.makedirs(os.path.dirname(pdf), exist_ok=True)
    shutil.copy(os.path.join(ROOT, '_esplorazione', 'dati_nuovi', 'rumore_agglomerato_milano_monza', 'piano_azione_00045.pdf'), pdf)

# 2. EEA: figura "stimated percentage of inhabitants ... road traffic noise ... 2022", con i dati per agglomerato
zipf = os.path.join(R, 'raw', 'eea', 'mappa_ue', 'Map-package.zip')
get('https://www.eea.europa.eu/en/analysis/indicators/exposure-of-europe-population-to-noise/'
    'estimated-percentage-of-inhabitants-within/@@download/file', zipf)
if os.path.exists(zipf):
    zipfile.ZipFile(zipf).extractall(os.path.join(R, 'raw', 'eea', 'mappa_ue', 'estratto'))

# 3. Comune: controlli sul rumore
get('https://dati.comune.milano.it/dataset/5173d01f-a82b-49b2-a31c-8e5523562807/resource/'
    '7437ba42-c527-4419-a24e-e0a6a07974c7/download/ds1678_inquinamento_acustico_2012-2024.csv',
    os.path.join(R, 'raw', 'comune', 'ds1678.csv'))

# 4. Comune: classificazione acustica 2025, a pagine di 2000 poligoni, in gradi (EPSG:4326)
B = ('https://gisportal.comune.milano.it/server/rest/services/D_Verde_ambiente/'
     'Classificazione_Acustica_2025_Tavola/MapServer/5/query')
TOT = 8828
for off in range(0, TOT, 2000):
    dest = os.path.join(R, 'raw', 'comune', 'classif_%05d.geojson' % off)
    q = urllib.parse.urlencode({'where': '1=1', 'outFields': 'OBJECTID,CLASSE_ACU', 'outSR': 4326,
                                'resultOffset': off, 'resultRecordCount': 2000, 'orderByFields': 'OBJECTID',
                                'f': 'geojson'})
    get(B + '?' + q, dest)
    time.sleep(1)
