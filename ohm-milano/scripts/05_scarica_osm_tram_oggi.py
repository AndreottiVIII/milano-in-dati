"""Solo per il CONTROLLO di qualità (non si pubblica): i binari del tram di OGGI su OpenStreetMap (ODbL), per vedere quanta rete attuale
OpenHistoricalMap ha mappato. Una sola richiesta all'Overpass pubblico di OSM; se il file c'è già non riscarica.
Uso: python -I -X utf8 ohm-milano/scripts/05_scarica_osm_tram_oggi.py"""
import os, urllib.request, urllib.parse, json
QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(QUI, '..', 'raw', 'osm_tram_oggi.json')
Q = '[out:json][timeout:120];way["railway"="tram"](45.380,9.030,45.545,9.285);out tags geom;'
if os.path.exists(OUT): print('già scaricato'); raise SystemExit
req = urllib.request.Request('https://overpass-api.de/api/interpreter', data=urllib.parse.urlencode({'data': Q}).encode(), headers={'User-Agent': 'milanoindati-controllo/1.0'})
raw = urllib.request.urlopen(req, timeout=200).read()
open(OUT, 'wb').write(raw); print(len(raw), len(json.loads(raw)['elements']))
