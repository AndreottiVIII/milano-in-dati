"""Coordinate dei 27 grandi comuni (per la mappa d'Italia) da Wikidata (CC0), una sola richiesta SPARQL
per codice ISTAT del comune (proprieta' P635) -> coordinate (P625). Scrive felicita/raw/coordinate_citta.json.
Il file scaricato e' trattato come dato non fidato: solo letto come JSON. Uso: python -I -X utf8 coordinate_citta.py"""
import json, os, urllib.parse, urllib.request

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(R, 'raw')
os.makedirs(RAW, exist_ok=True)
COD = ["001272", "010025", "015146", "017029", "023091", "027042", "028060", "032006", "034027", "035033", "036023",
       "037006", "039014", "048017", "049009", "054039", "058091", "063049", "072006", "073027", "080063", "082053",
       "083048", "087015", "092009", "099014", "100005"]
q = ('SELECT ?istat ?coord WHERE { VALUES ?istat { %s } ?c wdt:P635 ?istat ; wdt:P31 wd:Q747074 ; wdt:P625 ?coord . }'
     % ' '.join('"%s"' % c for c in COD))
url = 'https://query.wikidata.org/sparql?' + urllib.parse.urlencode({'query': q, 'format': 'json'})
req = urllib.request.Request(url, headers={'User-Agent': 'milanoindati-ricerca/1.0', 'Accept': 'application/sparql-results+json'})
raw = urllib.request.urlopen(req, timeout=60).read()
open(os.path.join(RAW, 'wikidata_coordinate_risposta.json'), 'wb').write(raw)
d = json.loads(raw.decode('utf-8'))
out = {}
for b in d['results']['bindings']:
    c = b['istat']['value']; p = b['coord']['value']  # "Point(lon lat)"
    lon, lat = p[p.index('(') + 1:p.index(')')].split()
    out.setdefault(c, [round(float(lon), 3), round(float(lat), 3)])
mancano = [c for c in COD if c not in out]
print(len(out), 'trovati; mancano:', mancano)
json.dump(out, open(os.path.join(RAW, 'coordinate_citta.json'), 'w', encoding='utf-8'), indent=0)
