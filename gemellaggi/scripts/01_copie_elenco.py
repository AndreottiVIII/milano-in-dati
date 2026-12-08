"""Scarica da web.archive.org alcune copie della vecchia pagina «Città gemellate» del Comune di Milano (2008-2013),
per capire quando Guadalajara entra ed esce dall'elenco. Il sito del Comune risponde 403 ai programmi: si usa solo l'archivio.
Fonte: indice CDX di web.archive.org (una copia per ogni contenuto diverso). Poche richieste, 4 secondi tra l'una e l'altra.
Riprende da dove si è fermato: le copie già scaricate non si riscaricano.
Uso: python -I -X utf8 gemellaggi/scripts/01_copie_elenco.py"""
import os, re, time, html, json, gzip, urllib.request
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(R, 'gemellaggi', 'raw', 'copie_elenco')
os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'ricerca-dati-pubblici/0.1 (poche richieste)'}
U1 = 'http://www.comune.milano.it:80/portale/wps/portal/CDM?WCM_GLOBAL_CONTEXT=/wps/wcm/connect/ContentLibrary/In+Comune/In+Comune/Citt+Gemellate'
U2 = 'http://www.comune.milano.it:80/portale/wps/portal/CDM?WCM_GLOBAL_CONTEXT=/wps/wcm/connect/contentlibrary/In+Comune/In+Comune/Citt+Gemellate/'
# copie scelte dall'indice CDX (contenuti diversi), dal 2008 al 2013
COPIE = [('20080530113231', U1), ('20081219222157', U2), ('20090219055617', U2), ('20091123033245', U1), ('20101013203110', U1),
         ('20110116040416', U1), ('20110527053817', U1), ('20111127195556', U1), ('20120922195451', U1),
         ('20130205043948', U1), ('20130715075137', U1)]
def get(u):
    b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
    return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
CITTA = ['Guadalajara', 'San Paolo', 'Toronto', 'Chicago', 'Melbourne', 'Tel Aviv', 'Cracovia', 'San Pietroburgo', 'Osaka',
         'Shanghai', 'Dakar', 'Lione', 'Birmingham', 'Betlemme', 'Francoforte', 'Daegu']
ris = {}
for ts, u in COPIE:
    f = os.path.join(OUT, ts + '.html')
    if not os.path.exists(f):
        try:
            b = get('https://web.archive.org/web/%sid_/%s' % (ts, u))
            open(f, 'wb').write(b)
        except Exception as e:
            print(ts, 'errore', e); continue
        time.sleep(4)
    t = open(f, 'rb').read().decode('utf-8', 'replace')
    t = re.sub(r'(?s)<(script|style).*?</\1>', ' ', t); t = html.unescape(re.sub(r'<[^>]+>', '\n', t))
    m = re.search(r'gemellata con (\d+) citt', t)
    pres = [c for c in CITTA if re.search(r'\n\s*' + c + r'\s*\n\s*Gemellata', t)]
    date = dict(re.findall(r'\n\s*([A-Z][A-Za-zà ]+?)\s*\n\s*Gemellata il ([^\n]+)', t))
    ris[ts] = {'dichiarate': int(m.group(1)) if m else None, 'elencate': len(pres), 'citta': pres,
               'date': {k.strip(): v.strip() for k, v in date.items()}}
    print(ts, ris[ts]['dichiarate'], len(pres), 'Guadalajara' in pres)
json.dump(ris, open(os.path.join(R, 'gemellaggi', 'raw', 'copie_elenco.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
