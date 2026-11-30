"""Scarica dal portale open data dei Vigili del fuoco i file annuali (zip/csv) dei tipi di intervento usati.
Rispetta robots.txt (Crawl-Delay 10 s; /api/ non usato): una richiesta ogni 10 secondi.
Riprende da dove si e' fermato: salta i file gia' scaricati.
Uso: python -I -X utf8 scarica.py"""
import os, re, sys, time, urllib.request
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw')
UA = {'User-Agent': 'milano-in-dati/1.0'}
BASE = 'https://opendata.vigilfuoco.it'
SLUG = [
 'interventi-di-soccorso-tecnico-urgente-distribuiti-per-categorie-di-macrofamiglia',
 'interventi-effettuati-per-il-tipo-ascensori-bloccati',
 'interventi-effettuati-del-tipo-incendi-ed-esplosioni',
 'interventi-effettuati-del-tipo-aperture-porte-e-finestre',
 'interventi-effettuati-del-tipo-alberi-pericolanti',
 'interventi-effettuati-per-il-tipo-salvataggio-animali',
 'interventi-effettuati-del-tipo-acqua',
 'interventi-effettuati-del-tipo-fuga-di-gas',
 'interventi-effettuati-del-tipo-incidenti-stradali',
 'interventi-effettuati-del-tipo-falso-allarme',
 'interventi-effettuati-per-il-tipo-bonifica-da-insetti',
 'interventi-effettuati-del-tipo-soccorsi-e-salvataggi',
 'interventi-effettuati-del-tipo-statica',
]
ultimo = [0.0]
def prendi(url):
    attesa = 10.5 - (time.time() - ultimo[0])
    if attesa > 0: time.sleep(attesa)
    ultimo[0] = time.time()
    rq = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(rq, timeout=120) as r:
        return r.read()
for s in SLUG:
    cart = os.path.join(R, s); os.makedirs(cart, exist_ok=True)
    pag = os.path.join(cart, '_pagina.html')
    if not os.path.exists(pag):
        open(pag, 'wb').write(prendi('%s/dataset/%s' % (BASE, s)))
    h = open(pag, encoding='utf-8').read()
    link = sorted(set(re.findall(r'href="(https://opendata\.vigilfuoco\.it/dataset/[^"]+/download/[^"]+)"', h)))
    print(s, len(link), 'file', flush=True)
    for u in link:
        nome = u.rsplit('/', 1)[1]
        dest = os.path.join(cart, nome)
        if os.path.exists(dest) and os.path.getsize(dest) > 0: continue
        try:
            d = prendi(u)
        except Exception as e:
            print('  ERRORE', nome, e, flush=True); continue
        open(dest, 'wb').write(d)
        print('  ok', nome, len(d), flush=True)
print('FINITO')
