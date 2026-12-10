"""Scarica i dati interi delle bonifiche da dati.lombardia.it (Socrata, CSV).
Riparte da dove si e' fermato: salta i file gia' presenti. Pausa di 1,5 secondi tra richieste (Crawl-delay: 1 nel robots.txt).
Uso: python -I -X utf8 bonifiche/scripts/01_scarica.py   (dalla radice del progetto)"""
import os, time, urllib.request, json
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'bonifiche', 'raw')
SET = {
 'cm_bonifiche_citta_metropolitana': 'rqwe-fk9d',
 'cm_bonifiche_comune_milano': 'c6at-33q9',
 'regione_contaminati_lombardia_2024': 'npku-858g',
 'regione_bonificati_lombardia_2024': 'macq-ggfu',
 'regione_contaminati_milano_2019': 'v4w9-qceq',
 'regione_bonificati_milano_2019': 'arzy-wy4n',
}
os.makedirs(RAW, exist_ok=True)
for nome, id_ in SET.items():
    for kind, url in (('csv', 'https://www.dati.lombardia.it/resource/%s.csv?$limit=100000' % id_),
                      ('meta.json', 'https://www.dati.lombardia.it/api/views/%s.json' % id_)):
        f = os.path.join(RAW, '%s.%s' % (nome, kind))
        if os.path.exists(f) and os.path.getsize(f) > 0:
            continue
        req = urllib.request.Request(url, headers={'User-Agent': 'milano-in-dati (dati aperti, ricerca civica)'})
        with urllib.request.urlopen(req, timeout=60) as r:
            b = r.read()
        open(f, 'wb').write(b)
        print(nome, kind, len(b))
        time.sleep(1.5)
