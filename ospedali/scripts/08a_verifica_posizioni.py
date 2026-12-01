"""Controlla le coordinate delle strutture di Milano nel file delle apparecchiature (Ministero della Salute, 30/11/2026).
Nel file alcune posizioni sono sbagliate (una a Roma, una a 68 km). Per ogni sede senza posizione già verificata
nella pagina (ospedali del 2023) chiede la posizione a Nominatim (OpenStreetMap, 1 richiesta al secondo,
User-Agent milano-in-dati/1.0; si mandano solo indirizzi di strutture sanitarie) e la confronta con il file.
Scrive pulito/macchine_posizioni.json (copia locale delle risposte, così non si richiede due volte).
Uso: python -I -X utf8 08a_verifica_posizioni.py"""
import json, math, pathlib, re, time, urllib.parse, urllib.request
import pandas as pd
B = pathlib.Path(__file__).resolve().parent.parent
R = B.parent
OUT = B / 'pulito' / 'macchine_posizioni.json'
UA = 'milano-in-dati/1.0'

d = pd.read_csv(B/'dati_grezzi'/'salute_apparecchiature_20261130.csv', sep=';', dtype=str, encoding='utf-8')
d.columns = [c.strip() for c in d.columns]
d['com'] = d.indirizzo_struttura.str.extract(r'-\s*([^-()]+?)\s*\(([A-Z]{2})\)\s*$')[0].str.strip()
m = d[d.com.str.upper() == 'MILANO'].copy()
m['lat'] = pd.to_numeric(m.latitudine, errors='coerce'); m['lon'] = pd.to_numeric(m.longitudine, errors='coerce')
riep = json.load(open(R/'docs'/'ospedali'/'data'/'riepilogo.json', encoding='utf-8'))
NOTI = {o['id'].split('-')[0]: o for o in riep['ospedali']}   # 30913 -> ospedale della pagina (posizione già controllata)
cache = json.load(open(OUT, encoding='utf-8')) if OUT.exists() else {}

def km(a, b, c, e): return math.hypot((a-c)*111.2, (b-e)*111.2*math.cos(math.radians(45.46)))
def via(s):
    s = s.split(' - ')[0]
    s = re.sub(r'\s+', ' ', s.replace('Â¿', "'")).strip(' ,')
    return s
def cerca(q):
    u = 'https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&countrycodes=it&q=' + urllib.parse.quote(q)
    time.sleep(1.1)
    r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=30)
    j = json.load(r)
    return (float(j[0]['lat']), float(j[0]['lon']), j[0]['display_name']) if j else None

esito = {}
for (cod, ind), x in m.groupby(['codice_struttura', 'indirizzo_struttura']):
    if cod.startswith('030') and cod[1:6] in NOTI:
        continue   # posizione già verificata nella pagina
    q = via(ind) + ', Milano'
    if q not in cache or cache[q] is None:
        try:
            cache[q] = cerca(q)
            if cache[q] is None:   # se l'indirizzo con il civico non si trova, si prova la sola via (poi si controlla a mano il risultato)
                cache[q] = cerca(re.sub(r'[\s,]*\d+[/a-zA-Z]*\s*$', '', via(ind)) + ', Milano')
                if cache[q]: cache[q].append('senza civico')
        except Exception as e: cache[q] = None; print('errore', q, e)
        json.dump(cache, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    g = cache[q]; la, lo = x.lat.iloc[0], x.lon.iloc[0]
    dk = km(la, lo, g[0], g[1]) if g and not math.isnan(la) else None
    esito[cod] = dk
    print('%-10s %-45s file %s,%s | OSM %s | scarto %s km' % (cod, via(ind)[:45], la, lo, (round(g[0], 4), round(g[1], 4)) if g else None, None if dk is None else round(dk, 2)))
