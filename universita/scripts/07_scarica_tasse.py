"""Scarica dal portale dei dati dell'istruzione superiore del MUR (dati-ustat.mur.gov.it) i file «Contribuzione e interventi atenei» di ogni anno disponibile:
contribuzione media, gettito, iscritti in regola con le tasse, classi di contribuzione; per il 2025 anche le note e il tracciato record.
Licenza: Italian Open Data License v2.0 (letta sulla pagina di ogni dataset). Rispetta il robots.txt del portale: pausa di 10 secondi tra una richiesta e l'altra.
Riprende da dove si è fermato (salta i file già scaricati). I file scaricati sono dati non fidati: si leggono, non si eseguono.
Uso: python -I -X utf8 07_scarica_tasse.py"""
import os, re, time, urllib.request, urllib.error
QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(QUI), 'raw', 'mur_contribuzione')
os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0 (Milano in dati, ricerca su dati aperti)'}
def get(url):
    time.sleep(10)
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
VOGLIO = ('contribuzione_media', 'gettito_contribuzione', 'iscritti', 'classi_contribuzione', 'esonero_totale', 'esonero_parziale')
for anno in range(2025, 2016, -1):
    pag = os.path.join(OUT, 'p_%d.html' % anno)
    try:
        if os.path.exists(pag): h = open(pag, encoding='utf-8', errors='replace').read()
        else:
            h = get('https://dati-ustat.mur.gov.it/dataset/%d-contribuzione-e-interventi-atenei' % anno).decode('utf-8', 'replace')
            open(pag, 'w', encoding='utf-8').write(h)
    except urllib.error.HTTPError as e:
        print(anno, 'pagina non trovata', e.code); 
        if os.path.exists(pag): os.remove(pag)
        continue
    urls = sorted(set(re.findall(r'href="(https://dati-ustat\.mur\.gov\.it/dataset/[^"]+/download/([^"/]+))"', h)))
    for url, nome in urls:
        voglio = any(v in nome for v in VOGLIO) or (anno == 2025 and nome.endswith(('.pdf', '.xlsx')))
        if not voglio: continue
        dest = os.path.join(OUT, nome)
        if os.path.exists(dest) and os.path.getsize(dest) > 0: continue
        try:
            open(dest, 'wb').write(get(url)); print(anno, 'scaricato', nome, os.path.getsize(dest))
        except Exception as e:
            print(anno, 'ERRORE', nome, e)
