# -*- coding: utf-8 -*-
"""scarica.py - scarica l'elenco degli scioperi dei trasporti dal sito dell'Osservatorio del Ministero dei Trasporti
(https://scioperi.mit.gov.it/scioperi), anno per anno, 100 righe per pagina, con «tutti gli stati».
Robots del sito: «Disallow:» vuoto. 2,5 secondi di pausa tra una pagina e l'altra.
Una pagina = un file in scioperi/raw/pagine/ (riparte da dove si è fermato); «--aggiorna» riscarica l'anno in corso.
Scrive scioperi/raw/scioperi.tsv. I file in raw/ restano sul PC: il sito non dichiara una licenza.
Uso: python -I -X utf8 scioperi/scripts/scarica.py [--aggiorna]"""
import re, os, sys, time, html, datetime, urllib.request, urllib.parse, io
QUI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(QUI, '..', 'raw'); P = os.path.join(D, 'pagine')
os.makedirs(P, exist_ok=True)
UA = "ricerca-dati-pubblici/1.0 (scarico occasionale di open data)"
CAMPI = ['inizio', 'fine', 'sindacato', 'settore', 'categoria', 'modalita', 'rilevanza', 'proclamazione', 'ricezione', 'note', 'stato', 'regione', 'provincia']
ANNO = datetime.date.today().year
if '--aggiorna' in sys.argv:
    for f in os.listdir(P):
        if f.startswith('%d_' % ANNO) or f.startswith('%d_' % (ANNO + 1)):
            os.remove(os.path.join(P, f))


def pagina(anno, n):
    f = os.path.join(P, '%d_%02d.html' % (anno, n))
    if not os.path.exists(f):
        q = {'stato': 'all', 'settore': '', 'rilevanza': '', 'sindacato': '', 'categoria': '', 'dataInizio': '%d-01-01' % anno,
             'dataFine': '%d-12-31' % anno, 'per_page': 100, 'sort': 'dataInizio', 'direction': 'asc', 'page': n}
        req = urllib.request.Request('https://scioperi.mit.gov.it/scioperi?' + urllib.parse.urlencode(q), headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=90) as r:
            d = r.read()
        open(f + '.parte', 'wb').write(d); os.replace(f + '.parte', f); time.sleep(2.5)
    return io.open(f, encoding='utf-8', errors='replace').read()


def righe(t):
    out = []
    for m in re.finditer(r'<tr style="cursor: pointer;"(.*?)>\s*<td>', t, flags=re.S):
        a = dict(re.findall(r'data-([a-z]+)="([^"]*)"', m.group(1)))
        if 'inizio' in a:
            out.append([html.unescape(a.get(c, '')).strip().replace('\t', ' ').replace('\n', ' ') for c in CAMPI])
    return out


tutte = []; vuoti = 0
for anno in range(ANNO, 2004, -1):
    t = pagina(anno, 1); m = re.search(r'of\s*<span[^>]*>(\d+)</span>\s*results|of (\d+) results', re.sub(r'\s+', ' ', t))
    tot = int(next(g for g in m.groups() if g)) if m else len(righe(t))
    r = righe(t); n = 1
    while len(r) < tot and n < 60:
        n += 1; r += righe(pagina(anno, n))
    print(anno, 'dichiarate', tot, 'lette', len(r), flush=True)
    tutte += r
    vuoti = vuoti + 1 if not r else 0
    if vuoti >= 2:
        break
with io.open(os.path.join(D, 'scioperi.tsv'), 'w', encoding='utf-8') as o:
    o.write('\t'.join(CAMPI) + '\n')
    for r in tutte:
        o.write('\t'.join(r) + '\n')
print('totale', len(tutte))
