"""Scrive i file dati del capitolo "Chi ha disegnato Milano" della pagina palazzi (docs/palazzi/data/).

Uso (percorsi assoluti, si puo' rilanciare):
  python -I -X utf8 architetti.py <progetto_milano_in_dati_dir>

Legge (tutto gia' sul disco, nessuna richiesta a Wikidata):
  _esplorazione/dati_nuovi/wikidata_architetti/edifici_milano_architetto_piatto.csv   una riga per opera (Wikidata, CC0, 1/12/2026)
  _esplorazione/dati_nuovi/wikidata_architetti/conti_edifici_milano.json              edifici con coordinate entro 7 km dal Duomo e quanti hanno l'architetto
  docs/palazzi/data/nil.geojson                                                       confini dei 88 quartieri (per assegnare ogni opera a un quartiere)
Scrive in docs/palazzi/data/ (file NUOVI, quelli usati dalla pagina pubblicata non si toccano):
  architetti.json          opere + architetti + numeri di riepilogo (per la pagina)
  architetti_opere.csv     una riga per opera (per chi scarica)
Dati: nome dell'opera, architetti, anno, stile, tipo, coordinate, quartiere. Nessun dato personale: sono edifici e persone pubbliche (fonte Wikidata).
"""
import sys, os, re, json, csv, collections, statistics
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

P = sys.argv[1]
BASE = os.path.join(P, '_esplorazione', 'dati_nuovi', 'wikidata_architetti')
OUT = os.path.join(P, 'docs', 'palazzi', 'data')

# periodi di costruzione usati dalla pagina (limite alto incluso)
PERIODI = [('prima del 1800', None, 1799), ('1800–1918', 1800, 1918), ('1919–1945', 1919, 1945),
           ('1946–1970', 1946, 1970), ('1971–2000', 1971, 2000), ('dopo il 2000', 2001, None)]

def periodo(y):
    if y is None:
        return None
    for i, (_, a, b) in enumerate(PERIODI):
        if (a is None or y >= a) and (b is None or y <= b):
            return i

def qid(u):
    return u.split('/')[-1]

# la risposta grezza di Wikidata: una riga per (opera, architetto, anno, stile, tipo, coordinate)
B = json.load(open(os.path.join(BASE, 'edifici_milano_con_architetto.json'), encoding='utf-8'))['results']['bindings']
items = {}
for b in B:
    i = qid(b['item']['value'])
    o = items.setdefault(i, {'qid': i, 'nome': b.get('itemLabel', {}).get('value', ''), 'arch': {}, 'anni': set(), 'inaug': set(), 'coord': set(), 'stile': set(), 'tipo': set()})
    o['arch'][qid(b['arch']['value'])] = b.get('archLabel', {}).get('value', '')
    if 'inizio' in b: o['anni'].add(b['inizio']['value'][:4])
    if 'inaug' in b: o['inaug'].add(b['inaug']['value'][:4])
    if 'coord' in b: o['coord'].add(b['coord']['value'])
    if 'stileLabel' in b: o['stile'].add(b['stileLabel']['value'])
    if 'tipoLabel' in b: o['tipo'].add(b['tipoLabel']['value'])
def yr(x):
    try:
        return int(x)
    except ValueError:
        return None
rows = []
for o in items.values():
    ys = [yr(x) for x in (o['anni'] or o['inaug']) if yr(x)]
    c = sorted(o['coord'])[0] if o['coord'] else ''
    m = re.match(r'Point\(([-\d.]+) ([-\d.]+)\)', c)
    rows.append({'qid': o['qid'], 'nome': o['nome'], 'arch': o['arch'], 'anno': min(ys) if ys else None,
                 'lon': float(m.group(1)) if m else None, 'lat': float(m.group(2)) if m else None,
                 'stile': ' | '.join(sorted(o['stile'])), 'tipo': ' | '.join(sorted(o['tipo']))})
# controllo incrociato con il CSV piatto gia' fatto (stesse opere, stessi anni)
piatto = {r['qid']: r for r in csv.DictReader(open(os.path.join(BASE, 'edifici_milano_architetto_piatto.csv'), encoding='utf-8'), delimiter=';')}
assert set(piatto) == {r['qid'] for r in rows}
for r in rows:
    assert (str(r['anno']) if r['anno'] else '') == piatto[r['qid']]['anno'], r['qid']
conti = json.load(open(os.path.join(BASE, 'conti_edifici_milano.json'), encoding='utf-8'))['results']['bindings'][0]
edifici7 = int(conti['edifici_vicino_al_duomo']['value'])
arch7 = int(conti['con_architetto']['value'])

geo = json.load(open(os.path.join(OUT, 'nil.geojson'), encoding='utf-8'))
polys = [shape(f['geometry']) for f in geo['features']]
nilnome = [f['properties']['n'] for f in geo['features']]
tree = STRtree(polys)
def nil_di(lon, lat):
    p = Point(lon, lat)
    for i in tree.query(p):
        if polys[i].contains(p):
            return nilnome[i]
    # punti appena fuori dal confine semplificato: il quartiere piu' vicino entro 150 m (circa 0,0015 gradi)
    j = tree.nearest(p)
    return nilnome[j] if polys[j].distance(p) < 0.0015 else None

# architetti: ogni voce di Wikidata e' un architetto (290); due nomi compaiono due volte (omonimi, voci diverse), due voci non hanno il nome
SENZA = 'Autore senza nome su Wikidata'
nome_arch = {}
for r in rows:
    for k, v in r['arch'].items():
        nome_arch[k] = SENZA if re.fullmatch(r'Q\d+', v) else v
conta = collections.Counter()
for r in rows:
    for k in r['arch']:
        conta[k] += 1
qids = sorted(conta, key=lambda k: (-conta[k], nome_arch[k], k))
idx = {k: i for i, k in enumerate(qids)}
nomi = [nome_arch[k] for k in qids]

opere = []
for r in sorted(rows, key=lambda r: (r['nome'].lower(), r['qid'])):
    nil = nil_di(r['lon'], r['lat']) if r['lon'] is not None else None
    opere.append({'q': r['qid'], 'n': r['nome'], 'a': sorted(idx[k] for k in r['arch']), 'y': r['anno'],
                  'lon': r['lon'], 'lat': r['lat'], 'nil': nil, 'st': r['stile'], 'tp': r['tipo']})

# conti
n = len(opere)
n_arch = len(qids)
piu_di_uno = sum(1 for o in opere if len(o['a']) > 1)
con_coord = [o for o in opere if o['lon'] is not None]
con_anno = [o for o in opere if o['y'] is not None]
con_stile = sum(1 for o in opere if o['st'])
fuori_nil = sum(1 for o in con_coord if o['nil'] is None)
per_periodo = [sum(1 for o in con_anno if periodo(o['y']) == i) for i in range(len(PERIODI))]
per_periodo_coord = [sum(1 for o in con_coord if periodo(o['y']) == i) for i in range(len(PERIODI))]
senza_anno_coord = sum(1 for o in con_coord if o['y'] is None)
dec = collections.Counter(o['y'] // 10 * 10 for o in con_anno)
nilc = collections.Counter(o['nil'] for o in con_coord if o['nil'])
top3 = nilc.most_common(3)
tipi = collections.Counter(t for o in opere for t in set(o['tp'].split(' | ')) if t)
grattacieli = sum(1 for o in opere if 'grattacielo' in o['tp'].lower())
anni = [o['y'] for o in con_anno]
top = []
for i in range(15):
    a = nomi[i]
    mie = [o for o in opere if i in o['a']]
    ya = [o['y'] for o in mie if o['y'] is not None]
    top.append({'n': a, 'k': conta[qids[i]], 'con_anno': len(ya), 'da': min(ya) if ya else None, 'a': max(ya) if ya else None,
                'per_periodo': [sum(1 for y in ya if periodo(y) == p) for p in range(len(PERIODI))]})

riep = {
    'opere': n, 'architetti': n_arch, 'opere_con_piu_architetti': piu_di_uno,
    'con_coordinate': len(con_coord), 'con_anno': len(con_anno), 'con_stile': con_stile,
    'con_coordinate_senza_anno': senza_anno_coord, 'fuori_dai_quartieri': fuori_nil,
    'edifici_entro_7km_dal_duomo': edifici7, 'con_architetto_entro_7km': arch7,
    'quota_con_architetto_entro_7km_pct': round(100 * arch7 / edifici7, 1),
    'periodi': [p[0] for p in PERIODI], 'opere_per_periodo': per_periodo, 'opere_con_coordinate_per_periodo': per_periodo_coord,
    'anno_mediano': statistics.median(anni), 'anno_min': min(anni), 'anno_max': max(anni),
    'per_decennio': sorted(dec.items()),
    'quartieri_con_opere': len(nilc), 'primi_tre_quartieri': top3,
    'quota_primi_tre_pct': round(100 * sum(v for _, v in top3) / len(con_coord), 1),
    'grattacieli': grattacieli, 'tipi': tipi.most_common(8),
    'top_architetti': top,
}
meta = {'fonte': 'Wikidata (servizio SPARQL), proprieta architetto P84, costruzione P571, inaugurazione P1619, coordinate P625',
        'licenza': 'CC0', 'data_interrogazione': '2026-12-01',
        'nota': "L'anno e' la data di costruzione scritta su Wikidata (se manca, quella di inaugurazione; se ce ne sono piu', la piu' antica). Non e' un censimento: sono le opere che Wikidata conosce.",
        'programma': 'palazzi/scripts/architetti.py'}

# controlli: i totali devono tornare
assert n == 583, n
assert n_arch == 290, n_arch
assert sum(per_periodo) == len(con_anno)
assert len(con_coord) + sum(1 for o in opere if o['lon'] is None) == n

json.dump({'meta': meta, 'riepilogo': riep, 'architetti': [{'n': nomi[i], 'k': conta[qids[i]]} for i in range(len(qids))], 'opere': opere},
          open(os.path.join(OUT, 'architetti.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'architetti_opere.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['wikidata', 'opera', 'architetti', 'anno', 'stile', 'tipo', 'quartiere', 'lon', 'lat'])
    for o in opere:
        w.writerow([o['q'], o['n'], ' | '.join(nomi[i] for i in o['a']), o['y'] if o['y'] is not None else '', o['st'], o['tp'],
                    o['nil'] or '', o['lon'] if o['lon'] is not None else '', o['lat'] if o['lat'] is not None else ''])

print('opere', n, 'architetti', n_arch, 'piu di uno', piu_di_uno)
print('coord', len(con_coord), 'anno', len(con_anno), 'stile', con_stile, 'fuori quartieri', fuori_nil)
print('periodi', list(zip([p[0] for p in PERIODI], per_periodo)), 'con coord', per_periodo_coord, 'senza anno con coord', senza_anno_coord)
print('mediano', riep['anno_mediano'], 'min', riep['anno_min'], 'max', riep['anno_max'])
print('decenni', riep['per_decennio'])
print('7 km', arch7, edifici7, riep['quota_con_architetto_entro_7km_pct'])
print('quartieri', len(nilc), top3, riep['quota_primi_tre_pct'])
print('grattacieli', grattacieli, tipi.most_common(6))
for t in top:
    print(t)
for k in ('opere_per_periodo',):
    pass
for sz in ('architetti.json', 'architetti_opere.csv'):
    print(sz, os.path.getsize(os.path.join(OUT, sz)), 'byte')
