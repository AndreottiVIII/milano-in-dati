"""Estrae dall'estratto OpenStreetMap della Lombardia (Geofabrik, ODbL, gia' sul disco) le strade che servono
a disegnare il tracciato della Cerchia dei Navigli (mura medievali) e le mura segnate come tali, nel riquadro di Milano.
Il programma 02_prepara.py usa solo le strade della Cerchia vicine al Duomo.

Uso: python -I -X utf8 01_osm_cerchia.py <lombardia-latest.osm.pbf> <uscita.json>
     (di solito: bici-auto-mezzi/raw/osm_lombardia/lombardia-latest.osm.pbf -> eta-palazzi/pulito/osm_cerchia.json)
Tempo: un paio di minuti (legge tutto l'estratto)."""
import sys, json, osmium
BB = (9.04, 45.38, 9.29, 45.54)
NAV = ['Via Fatebenefratelli', 'Via Senato', 'Via San Damiano', 'Via Visconti di Modrone', 'Via Francesco Sforza', 'Via Santa Sofia',
       'Via Molino delle Armi', 'Via Edmondo De Amicis', 'Via Giosuè Carducci', 'Via Pontaccio', 'Via San Marco', 'Via Giovanni Lanza',
       'Via Tivoli', 'Via della Moscova', 'Via Mercato', 'Via Fiori Chiari', 'Via Arena', 'Via Ruffini']
out = {'mura': [], 'strade': []}


class H(osmium.SimpleHandler):
    def way(self, w):
        t = w.tags
        hist = t.get('historic', ''); bar = t.get('barrier', '')
        nm = t.get('name', '')
        iswall = hist in ('citywalls', 'city_wall') or bar == 'city_wall' or 'mura' in nm.lower() or 'bastion' in nm.lower()
        isroad = 'highway' in t and (nm in NAV or nm.startswith('Bastioni') or nm.startswith('Viale'))
        if not (iswall or isroad):
            return
        try:
            c = [(n.lon, n.lat) for n in w.nodes]
        except Exception:
            return
        if not c:
            return
        x = sum(p[0] for p in c) / len(c); y = sum(p[1] for p in c) / len(c)
        if not (BB[0] < x < BB[2] and BB[1] < y < BB[3]):
            return
        d = {'id': w.id, 'tags': dict(t), 'c': [[round(a, 6), round(b, 6)] for a, b in c]}
        (out['mura'] if iswall else out['strade']).append(d)


H().apply_file(sys.argv[1], locations=True, idx='flex_mem')
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
print(len(out['mura']), len(out['strade']))
