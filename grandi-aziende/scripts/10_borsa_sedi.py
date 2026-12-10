"""Le società quotate sul mercato principale della Borsa di Milano e dove hanno la sede legale.
1. ESMA, registro FIRDS (file settimanale delle azioni FULINS_E): azioni negoziate sul segmento MTAA di Piazza Affari, con il codice LEI di chi le emette.
   Licenza: ESMA ammette la riproduzione citando la fonte (https://www.esma.europa.eu/legal-notice); per i file FIRDS non c'è una licenza scritta a parte.
2. GLEIF, API dei codici LEI (CC0): nome e indirizzo della sede legale di ogni emittente. Pausa di 1 secondo tra le richieste, al massimo 100 codici ciascuna.
Scrive in grandi-aziende/raw/borsa/ (dati grezzi) e un file NUOVO in docs/grandi-aziende/data/quotate_sedi.json (solo città e numeri, nomi delle società).
Riprende da dove si è fermato (salta i file già scaricati). Dati non fidati: letti come testo, mai eseguiti.
Uso: python -I -X utf8 10_borsa_sedi.py [AAAAMMGG]   (data del file ESMA; default quella indicata sotto)"""
import os, re, sys, json, time, zipfile, csv, urllib.request, urllib.parse
from collections import Counter
QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
RAW = os.path.join(R, 'grandi-aziende', 'raw', 'borsa')
OUT = os.path.join(R, 'docs', 'grandi-aziende', 'data')
os.makedirs(RAW, exist_ok=True); os.makedirs(OUT, exist_ok=True)
DATA = sys.argv[1] if len(sys.argv) > 1 else '20261205'
UA = {'User-Agent': 'Mozilla/5.0 (Milano in dati, dati aperti)'}
def get(url, pausa=1.0):
    time.sleep(pausa)
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()
# 1. ESMA
titoli = []
for n in ('01of02', '02of02'):
    f = os.path.join(RAW, 'FULINS_E_%s_%s.zip' % (DATA, n))
    if not os.path.exists(f):
        open(f, 'wb').write(get('https://firds.esma.europa.eu/firds/FULINS_E_%s_%s.zip' % (DATA, n), 2)); print('scaricato', f)
    z = zipfile.ZipFile(f)
    txt = z.read(z.namelist()[0]).decode('utf-8')
    for m in re.finditer(r'<RefData>.*?</RefData>', txt, flags=re.S):
        s = m.group(0)
        if '<Id>MTAA</Id>' not in s or '<TermntnDt>' in s: continue
        isin = re.search(r'<Id>([A-Z0-9]{12})</Id>', s).group(1)
        nome = re.search(r'<FullNm>(.*?)</FullNm>', s).group(1).replace('&amp;', '&')
        lei = re.search(r'<Issr>([A-Z0-9]{20})</Issr>', s).group(1)
        titoli.append((isin, nome, lei))
titoli = sorted(set(titoli))
leis = sorted(set(t[2] for t in titoli))
print('titoli MTAA', len(titoli), 'emittenti', len(leis))
with open(os.path.join(RAW, 'mtaa_titoli_%s.csv' % DATA), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['isin', 'nome_titolo', 'lei_emittente']); w.writerows(titoli)
# 2. GLEIF
sedi = {}
cache = os.path.join(RAW, 'gleif_sedi_%s.json' % DATA)
if os.path.exists(cache): sedi = json.load(open(cache, encoding='utf-8'))
mancano = [l for l in leis if l not in sedi]
for i in range(0, len(mancano), 100):
    lotto = mancano[i:i + 100]
    url = 'https://api.gleif.org/api/v1/lei-records?' + urllib.parse.urlencode({'filter[lei]': ','.join(lotto), 'page[size]': 100})
    d = json.loads(get(url).decode('utf-8'))
    for r in d['data']:
        e = r['attributes']['entity']; a = e.get('legalAddress') or {}
        sedi[r['id']] = {'nome': e['legalName']['name'], 'citta': a.get('city'), 'paese': a.get('country'), 'regione': a.get('region'), 'stato': r['attributes']['registration'].get('status')}
    json.dump(sedi, open(cache, 'w', encoding='utf-8'), ensure_ascii=False)
    print('GLEIF', len(sedi), '/', len(leis))
assert all(l in sedi for l in leis), 'mancano codici LEI'
# 3. città normalizzate
def citta(c, paese):
    c = (c or '').strip().upper()
    c = re.sub(r'\s*\(.*\)$', '', c)
    ALIAS = {'MILAN': 'MILANO', 'ROME': 'ROMA', 'TURIN': 'TORINO', 'FLORENCE': 'FIRENZE', 'GENOA': 'GENOVA', 'NAPLES': 'NAPOLI', 'VENICE': 'VENEZIA', 'LUXEMBOURG': 'LUSSEMBURGO',
             'AMSTERDAM': 'AMSTERDAM', 'LONDON': 'LONDRA'}
    return ALIAS.get(c, c) or '?'
rows = []
for l in leis:
    s = sedi[l]; nomi = [t[1] for t in titoli if t[2] == l]
    rows.append({'lei': l, 'nome': s['nome'], 'citta': citta(s['citta'], s['paese']), 'paese': s['paese'], 'regione': s['regione'], 'titoli': len(nomi)})
c = Counter((r['citta'] if r['paese'] == 'IT' else 'ESTERO') for r in rows)
print(c.most_common(20))
estero = Counter(r['paese'] for r in rows if r['paese'] != 'IT'); print('estero', estero)
json.dump({'data_registro': '%s-%s-%s' % (DATA[:4], DATA[4:6], DATA[6:]), 'emittenti': len(rows), 'titoli': len(titoli), 'societa': sorted(rows, key=lambda r: r['nome'])},
          open(os.path.join(RAW, 'quotate_sedi_%s.json' % DATA), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
