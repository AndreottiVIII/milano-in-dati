# -*- coding: utf-8 -*-
"""verifica_osm.py - le grandi strutture di vendita «autorizzate» della citta' metropolitana di Milano esistono davvero?
Per ognuna cerco, attorno al punto dato dalla Regione, negozi e centri commerciali mappati in OpenStreetMap.

Fonti:
 - Regione Lombardia, «Grandi Strutture di Vendita», https://www.dati.lombardia.it/d/haxp-4dkd , CC0 (ottobre 2026),
   gia' scaricato in _idee/fonti_2026-12-22/raw/lombardia_gsv/haxp-4dkd_0000.csv
 - OpenStreetMap (ODbL, (c) i contributori di OpenStreetMap): estratto della Lombardia gia' sul PC,
   bici-auto-mezzi/raw/osm_lombardia/lombardia-latest.osm.pbf (scaricato il 29/10/2026 per un altro lavoro; nessun nuovo scarico).
Metodo:
 - dall'estratto prendo, dentro un rettangolo attorno alla citta' metropolitana, i punti e le aree con shop=* e le aree
   landuse=retail o building=retail; delle aree tengo il centro e la superficie;
 - per ogni struttura regionale cerco gli oggetti entro 300 m: «grande» se e' un centro commerciale (shop=mall),
   un grande magazzino, un supermercato/ipermercato, un negozio di mobili, bricolage, elettronica, giardinaggio, sport o abbigliamento
   con nome, oppure un'area commerciale (landuse/building=retail) di almeno 3.000 m2;
 - esito: «trovata» se c'e' almeno un oggetto grande entro 300 m; altrimenti «da controllare» (si guarda a mano).
Il primo passaggio (lettura dell'estratto) salva ../raw/osm_negozi.json: se c'e' gia', non rilegge l'estratto.
Scrive ../raw/verifica_osm.csv."""
import os, sys, csv, json, math
sys.stdout.reconfigure(encoding="utf-8")
QUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(QUI); REPO = os.path.dirname(BASE)
PBF = os.path.join(REPO, "bici-auto-mezzi", "raw", "osm_lombardia", "lombardia-latest.osm.pbf")
CACHE = os.path.join(BASE, "raw", "osm_negozi.json")
LON0, LON1, LAT0, LAT1 = 8.68, 9.58, 45.15, 45.66
GRANDI = {"mall", "department_store", "supermarket", "doityourself", "furniture", "electronics", "hardware",
          "garden_centre", "sports", "clothes", "wholesale", "hypermarket", "general", "variety_store", "shoes", "toys"}
def area_m2(ring):
    if len(ring) < 3: return 0.0
    lat = sum(p[1] for p in ring) / len(ring); kx = 111320 * math.cos(math.radians(lat)); ky = 110540
    s = 0.0
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]): s += (x1 * kx) * (y2 * ky) - (x2 * kx) * (y1 * ky)
    return abs(s) / 2
def leggi_estratto():
    import osmium
    out = []
    fp = (osmium.FileProcessor(PBF).with_locations().with_areas()
          .with_filter(osmium.filter.EntityFilter(osmium.osm.NODE | osmium.osm.AREA)))
    for o in fp:
        t = o.tags
        shop = t.get("shop"); lu = t.get("landuse"); bu = t.get("building")
        if not (shop or lu == "retail" or bu == "retail"): continue
        if o.is_node():
            if not o.location.valid(): continue
            x, y, a = o.location.lon, o.location.lat, 0.0
        elif o.is_area():
            ring = None; best = 0
            for outer in o.outer_rings():
                r = [(n.lon, n.lat) for n in outer if n.location.valid()]
                aa = area_m2(r)
                if aa > best: best, ring = aa, r
            if not ring: continue
            x = sum(p[0] for p in ring) / len(ring); y = sum(p[1] for p in ring) / len(ring); a = best
        else: continue
        if not (LON0 <= x <= LON1 and LAT0 <= y <= LAT1): continue
        out.append({"x": round(x, 6), "y": round(y, 6), "a": round(a), "shop": shop or "", "lu": lu or "", "bu": bu or "",
                    "name": t.get("name", ""), "brand": t.get("brand", "")})
    return out
if os.path.exists(CACHE):
    O = json.load(open(CACHE, encoding="utf-8"))
else:
    O = leggi_estratto(); os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(O, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
print("oggetti OSM nel rettangolo:", len(O), "| centri commerciali shop=mall:", sum(1 for o in O if o["shop"] == "mall"))
def grande(o):
    if o["shop"] in GRANDI and (o["name"] or o["brand"] or o["a"] >= 3000): return True
    if (o["lu"] == "retail" or o["bu"] == "retail") and o["a"] >= 3000: return True
    if o["shop"] and o["a"] >= 3000: return True
    return False
G = [o for o in O if grande(o)]
print("oggetti grandi:", len(G))
def dist(x1, y1, x2, y2):
    kx = 111320 * math.cos(math.radians((y1 + y2) / 2))
    return math.hypot((x1 - x2) * kx, (y1 - y2) * 110540)
R = [r for r in csv.DictReader(open(os.path.join(BASE, "raw", "gsv_elenco_haxp-4dkd.csv"), encoding="utf-8", newline=""))
     if r["provincia"].strip().upper() == "MILANO"]
righe = []
for r in R:
    try: x, y = float(r["long"]), float(r["lat"])
    except ValueError: x = y = None
    vic = sorted(((dist(x, y, o["x"], o["y"]), o) for o in G), key=lambda t: t[0]) if x else []
    vic = [(d, o) for d, o in vic if d <= 300]
    mall = [o for d, o in vic if o["shop"] == "mall"]
    nomi = "; ".join(dict.fromkeys((o["name"] or o["brand"] or o["shop"] or o["lu"]) + " (" + (o["shop"] or o["lu"] or o["bu"]) + ")" for d, o in vic[:4]))
    righe.append({"id_pdv": r["id_pdv"], "comune": r["comune"], "insegna": r["insegna"], "titolare": r["titolare"],
                  "indirizzo": r["indirizzo"], "c_c": r["c_c"], "sup_totale": int(float(r["sup_totale"] or 0)),
                  "lat": r["lat"], "long": r["long"], "osm_esito": "trovata" if vic else "da controllare",
                  "osm_mall_300m": len(mall), "osm_vicini": nomi, "osm_dist_m": round(vic[0][0]) if vic else ""})
righe.sort(key=lambda r: -r["sup_totale"])
os.makedirs(os.path.join(BASE, "raw"), exist_ok=True)
with open(os.path.join(BASE, "raw", "verifica_osm.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(righe[0])); w.writeheader(); w.writerows(righe)
tr = [r for r in righe if r["osm_esito"] == "trovata"]
print("strutture:", len(righe), "| trovate in OSM:", len(tr), "m2", sum(r["sup_totale"] for r in tr), "| da controllare:", len(righe) - len(tr), "m2", sum(r["sup_totale"] for r in righe if r not in tr))
for r in righe[:40]:
    print("%-20s %-28s %7d %-14s %s" % (r["comune"][:20], (r["insegna"] or r["titolare"])[:28], r["sup_totale"], r["osm_esito"], r["osm_vicini"][:90]))
print("\nda controllare (tutte):")
for r in righe:
    if r["osm_esito"] != "trovata": print("  %-20s %-30s %-30s %7d %s" % (r["comune"][:20], r["insegna"][:30], r["titolare"][:30], r["sup_totale"], r["indirizzo"][:40]))
