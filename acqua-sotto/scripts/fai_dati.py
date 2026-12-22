# -*- coding: utf-8 -*-
"""Dati per la pagina «L'acqua sotto Milano» (slug acqua-sotto).

Uso:  python -I -X utf8 acqua-sotto/scripts/fai_dati.py
Esce: bozze-grafici/acqua-sotto-v2/data/acqua.json   (non scarica nulla, si può rilanciare)

Fonti (file già scaricati; li cerca in acqua-sotto/raw/, poi in _idee/fonti_2026-12-22b/raw/):
- Città metropolitana di Milano, «Dati Pozzi, Piezometri e Punti di presa», marzo 2026,
  dati.lombardia.it/d/8fi9-ur23, CC0  (cartella lombardia_pozzi_2026/)
- ARPA Lombardia, «Dati analitici acque sotterranee» 2018-2021, provincia di Milano,
  dati.lombardia.it/d/46wy-4ydd, CC0  (cartella lombardia_acque_sott/)
- Comune di Milano, confini dei quartieri (docs/altezze/data/nil.geojson), CC BY
- Città metropolitana di Milano, profondità della falda a marzo 2022 (docs/fogne/data/falda_quartieri.csv), CC0
- Limiti di legge per le falde: DM 6 luglio 2016 (Gazzetta Ufficiale n. 165 del 16/7/2016),
  tabella 2 (pesticidi) e tabella 3 (valori soglia). Scritti qui sotto in LIMITI.
"""
import collections, csv, glob, io, json, math, os, statistics, sys

from pyproj import Transformer
from shapely.affinity import scale, translate
from shapely.geometry import Point, shape
from shapely.ops import unary_union
from shapely.prepared import prep

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(R, 'bozze-grafici', 'acqua-sotto-v2', 'data', 'acqua.json')


def raw(nome):
    for base in (os.path.join(R, 'acqua-sotto', 'raw'), os.path.join(R, '_idee', 'fonti_2026-12-22b', 'raw')):
        p = os.path.join(base, nome)
        if os.path.isdir(p):
            return sorted(glob.glob(os.path.join(p, '*.csv')))
    sys.exit('Mancano i file grezzi: ' + nome)


def leggi(files):
    out = []
    for f in files:
        out += list(csv.DictReader(io.open(f, encoding='utf-8')))
    return out


def num(s):
    try:
        return float(str(s).replace(',', '.'))
    except ValueError:
        return None


# ---------------------------------------------------------------- quartieri
geo = json.load(io.open(os.path.join(R, 'docs', 'altezze', 'data', 'nil.geojson'), encoding='utf-8'))
NIL = []
for f in geo['features']:
    g = shape(f['geometry'])
    NIL.append({'i': f['properties']['i'], 'n': f['properties']['n'], 'g': g, 'p': prep(g)})
citta = unary_union([q['g'] for q in NIL])
LAT0 = 45.465
LATM, LONM = 111320.0, 111320.0 * math.cos(math.radians(LAT0))


def km2(g, lon0=9.19, lat0=LAT0):
    return scale(translate(g, -lon0, -lat0), xfact=LONM, yfact=LATM, origin=(0, 0)).area / 1e6


def quale(lon, lat):
    pt = Point(lon, lat)
    for q in NIL:
        if q['p'].contains(pt):
            return q
    return None


def anelli(g):
    g = g.simplify(0.00025, preserve_topology=True)
    ps = [g] if g.geom_type == 'Polygon' else list(g.geoms)
    return [[[round(x, 5), round(y, 5)] for x, y in p.exterior.coords] for p in ps]


# ---------------------------------------------------------------- pozzi
righe = leggi(raw('lombardia_pozzi_2026'))
mi = [r for r in righe if r['comune'].strip().upper() == 'MILANO']
poz = [r for r in mi if r['tipo_punto'] == 'POZ']


def classe(u):
    u = u.lower()
    if 'pompe di calore' in u:
        return 'pdc'
    if 'potabile' in u:
        return 'acq'
    if 'abbassamento' in u:
        return 'abb'
    return 'altri'


DUOMO = (45.46416, 9.19199)
punti, cont, prof, per_nil = [], collections.Counter(), collections.defaultdict(list), collections.defaultdict(collections.Counter)
pratiche, senza, fuori, km1, pdc_coord = set(), 0, 0, 0, 0
for r in poz:
    c = classe(r['uso'])
    cont[c] += 1
    if c == 'pdc' and r['id_pratica'] not in ('', 'n/a'):
        pratiche.add(r['id_pratica'])
    p = num(r['profondita'])
    if p and 0 < p < 500:
        prof[c].append(p)
    lat, lon = num(r['lat']), num(r['lng'])
    if not lat or lat < 40:
        senza += 1
        continue
    q = quale(lon, lat)
    if q:
        per_nil[q['i']][c] += 1
    if c == 'pdc':
        pdc_coord += 1
        if math.hypot((lat - DUOMO[0]) * LATM, (lon - DUOMO[1]) * LONM) <= 1000:
            km1 += 1
    # qualche pozzo «di Milano» ha coordinate fuori dal comune (oltre 50 m dal confine): non va sulla mappa
    if q is None and citta.distance(Point(lon, lat)) * LONM > 50:
        fuori += 1
        continue
    punti.append([round(lon, 5), round(lat, 5), ['pdc', 'acq', 'abb', 'altri'].index(c)])

sogg = {int(r['id']): num(r['soggiacenza_2022_m']) for r in csv.DictReader(
    io.open(os.path.join(R, 'docs', 'fogne', 'data', 'falda_quartieri.csv'), encoding='utf-8'))}
nil_out = []
for q in NIL:
    c, a = per_nil[q['i']], km2(q['g'])
    nil_out.append({'i': q['i'], 'n': q['n'], 'pdc': c['pdc'], 'acq': c['acq'], 'abb': c['abb'], 'altri': c['altri'],
                    'km2': round(a, 2), 'dens': round(c['pdc'] / a, 1), 'falda': sogg.get(q['i'])})

# profondità: classi di 10 m da 0 a 140, più «oltre»
prof_out = {}
for c in ('pdc', 'abb', 'acq'):
    v = prof[c]
    prof_out[c] = {'n': len(v), 'mediana': statistics.median(v), 'isto': [sum(1 for x in v if b <= x < b + 10) for b in range(0, 140, 10)],
                   'oltre': sum(1 for x in v if x >= 140)}

# altri comuni
comuni = collections.Counter(r['comune'].strip().title() for r in righe if r['tipo_punto'] == 'POZ' and 'pompe di calore' in r['uso'].lower())

# ---------------------------------------------------------------- analisi ARPA
arpa = [r for r in leggi(raw('lombardia_acque_sott')) if r['comune'] == 'MILANO']
for r in arpa:
    r['p'] = r['parametro'].strip().lower()      # «Somma ...» e «somma ...» sono la stessa voce

# parametro nel file -> (sigla, limite in µg/l, gruppo). DM 6/7/2016.
# Il limite di 10 µg/l è della SOMMA dei due solventi: le due voci singole non hanno un limite proprio e non si contano.
LIMITI = {
    'triclorometano': ('chcl3', 0.15),
    'somma tricloroetilene + tetracloroetilene': ('trielina', 10.0),
    'cromo vi': ('cromo', 5.0),
    'nichel': ('nichel', 20.0),
    'ione ammonio (nh4+)': ('ammonio', 500.0),
    'pfos (perfluoro octane sulfonate)': ('pfos', 0.03),
    'atrazina': ('atrazina', 0.1),
    'atrazina-desetil': ('desetil', 0.1),
    'diclorobenzammide 2,6': ('bam', 0.1),
    'sommatoria fitofarmaci': ('fito', 0.5),
}
NON_SOGLIE = {'tetracloroetilene', 'tricloroetilene', 'sommatoria organoalogenati'}
# Controllo: ogni altro valore sopra il limite scritto nel file (presente solo nelle righe 2018) deve essere noto.
STD = {}
for r in arpa:
    s = num(r['standard_di_qualit_valore'] or '')
    if s:
        STD[r['p']] = s


def trovato(r):
    v = num(r['valore_numerico'])
    return v is not None and v > 0 and r['segno'].strip() != '<'


for r in arpa:
    k = r['p']
    if k in LIMITI:
        assert r['unita_di_misura'] == 'µg/l', (k, r['unita_di_misura'])
        assert k not in STD or abs(STD[k] - LIMITI[k][1]) < 1e-9, ('limite diverso nel file', k, STD[k])
    elif k in STD and trovato(r) and num(r['valore_numerico']) > STD[k] and k not in NON_SOGLIE:
        sys.exit('Voce sopra il limite non prevista: ' + k)


def sopra(r):
    return r['p'] in LIMITI and trovato(r) and num(r['valore_numerico']) > LIMITI[r['p']][1]


sost = []
for nome, (sigla, lim) in LIMITI.items():
    s = [r for r in arpa if r['p'] == nome]
    sost.append({'id': sigla, 'lim': lim, 'n': len(s), 'tr': sum(map(trovato, s)), 'so': sum(map(sopra, s)),
                 'pt': len({r['codice_pp'] for r in s}), 'pso': len({r['codice_pp'] for r in s if sopra(r)})})

tr = Transformer.from_crs('EPSG:32632', 'EPSG:4326', always_xy=True)
# I punti di ARPA hanno le stesse ultime quattro cifre del codice dei pozzi: si ritrovano nell'elenco (entro 50 m).
PER_CODICE = {r['cod_pozzo']: r for r in mi}
spie = []
for cod in sorted({r['codice_pp'] for r in arpa}):
    s = [r for r in arpa if r['codice_pp'] == cod]
    lon, lat = tr.transform(float(s[0]['coord_est']), float(s[0]['coord_nord']))
    q = quale(lon, lat)
    serie = sorted([r['data_di_campionamento'][:10], num(r['valore_numerico']), 0 if trovato(r) else 1]
                   for r in s if r['p'] == 'triclorometano' and num(r['valore_numerico']) is not None)
    z = PER_CODICE['015146' + cod[-4:]]
    assert math.hypot((float(z['lat']) - lat) * LATM, (float(z['lng']) - lon) * LONM) < 50, ('codice senza riscontro', cod)
    tipo = 'piezometro' if z['tipo_punto'] == 'PIE' else classe(z['uso'])
    spie.append({'cod': cod, 'tipo': tipo, 'uso': z['uso'].replace('(prev)', ''), 'prof': num(z['profondita']), 'i': q['i'] if q else None, 'lon': round(lon, 5), 'lat': round(lat, 5),
                 'prelievi': len({r['data_di_campionamento'][:10] for r in s}),
                 'sopra': sorted({LIMITI[r['p']][0] for r in s if sopra(r)}), 'chcl3': serie})

tipi_spie = collections.Counter(s['tipo'] for s in spie)
tric = [s for s in sost if s['id'] == 'chcl3'][0]
out = {
    'num': {'pozzi': len(poz), 'piezometri': sum(1 for r in mi if r['tipo_punto'] == 'PIE'), 'pdc': cont['pdc'], 'acq': cont['acq'],
            'abb': cont['abb'], 'altri': cont['altri'], 'senza_coord': senza, 'fuori': fuori, 'pratiche': len(pratiche), 'km1': km1,
            'pdc_coord': pdc_coord, 'area_citta': round(km2(citta), 1), 'dens_km1': round(km1 / math.pi), 'dens_citta': round(pdc_coord / km2(citta)),
            'pdc_cm': sum(comuni.values()), 'analisi': len(arpa), 'spie': len(spie),
            'spie_chcl3': tric['pso'], 'spie_acq': tipi_spie['acq'], 'spie_pie': tipi_spie['piezometro'], 'falda_duomo': sogg[1], 'duomo_m': 108.5,
            'anni': [min(r['anno'] for r in arpa), max(r['anno'] for r in arpa)]},
    'duomo': [DUOMO[1], DUOMO[0]],
    'contorni': [{'i': q['i'], 'p': anelli(q['g'])} for q in NIL],
    'nil': nil_out,
    'punti': punti,
    'prof': prof_out,
    'comuni': comuni.most_common(8),
    'sost': sost,
    'spie': spie,
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(out, io.open(OUT, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
print('scritto', OUT, os.path.getsize(OUT), 'byte')
print(out['num'])
print('comuni', out['comuni'][:4])
print('profondità', prof_out)
d = sorted(x['dens'] for x in nil_out)
print('densità per quartiere', d)
print('top', [(x['n'], x['pdc'], x['dens']) for x in sorted(nil_out, key=lambda x: -x['pdc'])[:10]])
for s in sost:
    print(s)
for s in spie:
    print(s['cod'], s['i'], s['tipo'], s['uso'], s['prof'], s['prelievi'], s['sopra'], len(s['chcl3']))
