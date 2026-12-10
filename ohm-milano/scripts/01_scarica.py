"""Scarica da OpenHistoricalMap (CC0) i dati di Milano che servono: cinema, teatri, binari del tram e del metrò, stazioni, linee del tram.
Fonte: Overpass di OpenHistoricalMap, https://overpass-api.openhistoricalmap.org/api/interpreter (servizio ufficiale del progetto).
Metodo: UNA sola interrogazione mirata (solo questi oggetti, con la geometria) sul rettangolo del comune: è il modo più leggero;
l'estratto planetario di OHM è di vari GB e servirebbe solo per lo 0,1%. Se il file esiste già non scarica di nuovo (riprende da dove era).
Uso: python -I -X utf8 ohm-milano/scripts/01_scarica.py"""
import os, urllib.request, urllib.parse, json, time
QUI = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(QUI, '..', 'raw'); os.makedirs(RAW, exist_ok=True)
OUT = os.path.join(RAW, 'ohm_milano.json')
URL = 'https://overpass-api.openhistoricalmap.org/api/interpreter'
BB = '45.380,9.030,45.545,9.285'   # rettangolo che contiene tutto il comune di Milano
Q = """[out:json][timeout:300];
(
  nwr["amenity"="cinema"](%(bb)s);
  nwr["amenity"="theatre"](%(bb)s);
  way["railway"~"^(tram|subway|construction)$"](%(bb)s);
  nwr["railway"~"^(station|halt)$"](%(bb)s);
  nwr["public_transport"="station"](%(bb)s);
  relation["route"~"^(tram|subway)$"](%(bb)s);
);
out tags geom;""" % {'bb': BB}
if os.path.exists(OUT) and os.path.getsize(OUT) > 1000:
    print('già scaricato:', OUT, os.path.getsize(OUT)); raise SystemExit
req = urllib.request.Request(URL, data=urllib.parse.urlencode({'data': Q}).encode(), headers={'User-Agent': 'milanoindati-ohm/1.0 (dati aperti, una richiesta)'})
t = time.time()
raw = urllib.request.urlopen(req, timeout=400).read()
d = json.loads(raw)
open(OUT + '.tmp', 'wb').write(raw); os.replace(OUT + '.tmp', OUT)
open(os.path.join(RAW, 'query.overpassql'), 'w', encoding='utf-8').write(Q)
print('scritto', OUT, len(raw), 'byte,', len(d['elements']), 'elementi, base', d['osm3s'].get('timestamp_osm_base'), round(time.time() - t), 's')
