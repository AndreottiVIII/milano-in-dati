"""Funzioni comuni: chiamate all'API pubblica di GBIF (nessun account), con pausa e cache su disco.
Le risposte stanno in raw/cache/<hash>.json: se il programma riparte, non rifà le richieste già fatte."""
import json, os, time, hashlib, urllib.request, urllib.parse
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(R, 'raw'); CACHE = os.path.join(RAW, 'cache')
os.makedirs(CACHE, exist_ok=True)
UA = 'milano-in-dati-ricerca/1.0 (dati aperti, conteggi aggregati)'
BASE = 'https://api.gbif.org/v1/'
PAUSA = 1.1

def get(path, params=None, rit=4):
    q = urllib.parse.urlencode(params or {}, doseq=True)
    url = BASE + path + ('?' + q if q else '')
    h = hashlib.sha1(url.encode()).hexdigest()
    fp = os.path.join(CACHE, h + '.json')
    if os.path.exists(fp):
        return json.load(open(fp, encoding='utf-8'))
    for t in range(rit):
        try:
            time.sleep(PAUSA)
            rq = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(rq, timeout=90) as r:
                d = json.load(r)
            json.dump({'_url': url, 'd': d} if False else d, open(fp, 'w', encoding='utf-8'))
            return d
        except Exception as e:
            print('errore', e, url[:150]); time.sleep(5 * (t + 1))
    raise RuntimeError('troppi errori ' + url[:200])

def wkt_poligono(anelli):
    return 'POLYGON(' + ','.join('(' + ','.join('%.5f %.5f' % (x, y) for x, y in a) + ')' for a in anelli) + ')'
