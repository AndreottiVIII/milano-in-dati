"""L'eta' di ogni palazzo: epoca di costruzione per edificio, ricostruita da dati aperti gia' sul disco.

FONTI (tutto locale, niente richieste online)
  - Attestati energetici CENED+2, Regione Lombardia (dati.lombardia.it, bbky-sde5), licenza CC0:
      case-energia/raw/cened2_milano.csv  (indirizzo + anno o fascia di costruzione; NON va sul sito)
  - Numeri civici con coordinate, Comune di Milano (ds634), CC BY:
      citta-15-minuti/raw/comune_milano/civici/estratto/ds634_civici_coordinategeografiche_20261001_final.csv
  - Database Topografico 2020 del Comune (ds2889), CC BY 4.0, sagome degli edifici (EDIFC_CR_EDF_IS) e uso (EDIFC_EDIFC_USO):
      costruzioni/raw/dbt2020/x/DBT 2020 - SHAPE/
  - Censimento ISTAT 2011 per sezione (CC BY 4.0): censimenti/pulito/sezioni_2011.csv e geometrie/sezioni_2011_Milano.geojson
  - Quartieri (NIL) con dati ISTAT 2011 gia' pronti: docs/palazzi/data/nil.geojson e nil.csv; municipi: docs/elezioni/data/municipi.geojson
  - Contesto storico: confine dell'Area C = Cerchia dei Bastioni (docs/area-c/data/confine.json, Comune, CC BY);
      strade della Cerchia dei Navigli da OpenStreetMap (ODbL, eta-palazzi/pulito/osm_cerchia.json, vedi 01_osm_cerchia.py);
      resti delle mura romane dal Catalogo generale dei beni culturali (ICCD, CC BY-SA 4.0, beni-culturali/pulito/beni_milano.csv);
      monumenti datati da Wikidata (CC0, docs/palazzi/data/architetti.json).

METODO
  1. indirizzo dell'attestato -> civico del Comune (nome via normalizzato + numero; riserva: ultima parola del nome + numero se univoca);
  2. civico -> edificio del DBT 2020 piu' vicino entro 20 m;
  3. anno esatto -> fascia CENED (prima del 1930, 1930-45, 46-60, 61-76, 77-92, 93-2006, dopo il 2006);
     epoca dell'edificio = fascia piu' citata dai suoi attestati; a pari merito vince la piu' vecchia
     (i palazzi vecchi risultano sottostimati, vedi il confronto con il censimento);
  4. per gli edifici residenziali senza attestati: stima = fascia prevalente nella sezione di censimento 2011 che li contiene
     (le 9 epoche ISTAT ripartite nelle 7 fasce CENED in proporzione agli anni in comune); sulla pagina e' segnata come stima.

CONTROLLI (stampati; si ferma se un totale non torna)
  - somma degli edifici per fascia = edifici con epoca; somma per municipio = edifici totali;
  - confronto per quartiere con il censimento 2011 (Spearman sulla quota di prima del 1946);
  - la stima per sezione confrontata con l'epoca degli attestati, dove ci sono entrambe.

USCITA (bozze-grafici/eta-palazzi-v2/data/): m1.json ... m9.json (sagome + codice epoca, nient'altro),
  contesto.json (confini, mura, monumenti), riepilogo.json (numeri della pagina), eta_quartieri.csv.
  Sul sito va SOLO l'epoca per edificio: nessun indirizzo, classe energetica o conteggio di attestati.

Uso: python -I -X utf8 eta-palazzi/scripts/02_prepara.py <cartella milano-in-dati>
"""
import sys, os, csv, re, json, math, unicodedata, collections, statistics
import numpy as np, shapefile
from shapely.geometry import Polygon, Point, MultiPolygon, shape, LineString
from shapely.ops import transform, unary_union
from shapely import STRtree
from pyproj import Transformer
from scipy.stats import spearmanr

R = sys.argv[1]
OUT = os.path.join(R, 'bozze-grafici', 'eta-palazzi-v2', 'data')
os.makedirs(OUT, exist_ok=True)
SH = os.path.join(R, 'costruzioni', 'raw', 'dbt2020', 'x', 'DBT 2020 - SHAPE')
TO_M = Transformer.from_crs(4326, 7791, always_xy=True)
TO_LL = Transformer.from_crs(7791, 4326, always_xy=True)
def tm(geom):
    return transform(lambda x, y, z=None: TO_M.transform(x, y), geom)

BANDE = ['prima del 1930', '1930-1945', '1946-1960', '1961-1976', '1977-1992', '1993-2006', 'dopo il 2006']
BI = {'Prima del 1930': 0, '1930-1945': 1, '1946-1960': 2, '1961-1976': 3, '1977-1992': 4, '1993-2006': 5, 'Dopo il 2006': 6}
def banda(a):
    a = a.strip()
    if a.isdigit():
        y = int(a)
        if y < 1000 or y > 2026:
            return None
        return 0 if y < 1930 else 1 if y <= 1945 else 2 if y <= 1960 else 3 if y <= 1976 else 4 if y <= 1992 else 5 if y <= 2006 else 6
    return BI.get(a)

def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().upper()
    s = re.sub(r"[^A-Z0-9 ]", ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

ABBR = {'V': 'VIA', 'V LE': 'VIALE', 'VLE': 'VIALE', 'C SO': 'CORSO', 'CSO': 'CORSO', 'P ZA': 'PIAZZA', 'PZA': 'PIAZZA',
        'P LE': 'PIAZZALE', 'PLE': 'PIAZZALE', 'P ZZA': 'PIAZZA', 'L GO': 'LARGO', 'LGO': 'LARGO', 'P ZALE': 'PIAZZALE'}
TIPI = ['VIA', 'VIALE', 'CORSO', 'PIAZZA', 'PIAZZALE', 'LARGO', 'VICOLO', 'PIAZZETTA', 'ALZAIA', 'STRADA', 'RIPA', 'GALLERIA',
        'BASTIONI', 'PASSAGGIO', 'VIA PRIVATA', 'CASCINA', 'FORO', 'SPALTO', 'BALUARDO', 'RONCHETTO', 'TRAVERSA', 'VIOLO']

# ------------------------------------------------------------------ 1. civici
civ = {}
f = os.path.join(R, 'citta-15-minuti', 'raw', 'comune_milano', 'civici', 'estratto', 'ds634_civici_coordinategeografiche_20261001_final.csv')
for r in csv.DictReader(open(f, encoding='utf-8-sig'), delimiter=';'):
    if r['DATA_SOPPRESSIONE'] not in ('0', ''):
        continue
    try:
        x = float(r['7791_X'].replace(',', '.')); y = float(r['7791_Y'].replace(',', '.'))
    except ValueError:
        continue
    num = r['NUMERO'].strip()
    if not num.isdigit():
        continue
    tipo, desc = norm(r['TIPO']), norm(r['DESCRITTIVO'])
    civ.setdefault((tipo + ' ' + desc, int(num)), (x, y))
    civ.setdefault(('*' + desc, int(num)), (x, y))
riserva = collections.defaultdict(set)
for (k, n), p in list(civ.items()):
    if k.startswith('*') and k[1:]:
        riserva[(k[1:].split()[-1], n)].add(p)
print('civici attivi con numero:', sum(1 for k in civ if not k[0].startswith('*')))

def chiave(ind):
    s = norm(ind)
    m = re.match(r'^(.*?)\s+(\d+)\b', s)
    if not m:
        return None, None
    via, n = m.group(1), int(m.group(2))
    for a, b in ABBR.items():
        if via.startswith(a + ' '):
            via = b + via[len(a):]; break
    return via, n

def trova(ind):
    via, n = chiave(ind)
    if via is None:
        return None
    if (via, n) in civ:
        return civ[(via, n)]
    for t in sorted(TIPI, key=len, reverse=True):
        if via.startswith(t + ' '):
            d = via[len(t) + 1:]
            for cand in (d, 'DEL ' + d, 'DELLA ' + d, 'DEI ' + d, 'DEGLI ' + d, 'DELLE ' + d, 'DELLO ' + d, 'DI ' + d):
                if ('*' + cand, n) in civ:
                    return civ[('*' + cand, n)]
            break
    if ('*' + via, n) in civ:
        return civ[('*' + via, n)]
    s = riserva.get((via.split()[-1], n)) if via.split() else None
    return next(iter(s)) if s and len(s) == 1 else None

# ------------------------------------------------------------------ 2. attestati -> civico
tot = senza_anno = senza_civ = 0
per_civ = collections.defaultdict(list)
for r in csv.DictReader(open(os.path.join(R, 'case-energia', 'raw', 'cened2_milano.csv'), encoding='utf-8')):
    tot += 1
    b = banda(r['anno_costruzione'])
    if b is None:
        senza_anno += 1; continue
    p = trova(r['indirizzo'])
    if p is None:
        senza_civ += 1; continue
    per_civ[p].append(b)
agganciati = tot - senza_anno - senza_civ
print('attestati', tot, '| senza anno', senza_anno, '| senza civico', senza_civ, '| agganciati', agganciati, '| civici con attestati', len(per_civ))

# ------------------------------------------------------------------ 3. edifici DBT 2020
uso = {k: v for k, v in shapefile.Reader(os.path.join(SH, 'EDIFC_EDIFC_USO.dbf'), encoding='latin1').iterRecords()}
rs = shapefile.Reader(os.path.join(SH, 'EDIFC_CR_EDF_IS'), encoding='latin1')
polys, ids = [], []
for sr in rs.iterShapeRecords():
    pts = [p[:2] for p in sr.shape.points]
    parts = list(sr.shape.parts) + [len(pts)]
    rings = [pts[parts[i]:parts[i + 1]] for i in range(len(parts) - 1)]
    rings = [rg for rg in rings if len(rg) >= 3]
    if not rings:
        continue
    # i ring orari sono esterni, gli antiorari buchi (convenzione shapefile)
    ext, holes = [], []
    for rg in rings:
        a = sum(rg[i][0] * rg[(i + 1) % len(rg)][1] - rg[(i + 1) % len(rg)][0] * rg[i][1] for i in range(len(rg)))
        (ext if a < 0 else holes).append(rg)
    if not ext:
        ext, holes = holes, []
    pp = [Polygon(e) for e in ext]
    g = unary_union([p.buffer(0) for p in pp])
    for h in holes:
        g = g.difference(Polygon(h).buffer(0))
    if g.is_empty:
        continue
    polys.append(g); ids.append(sr.record[0])
N = len(polys)
area = np.array([g.area for g in polys])
rp = [g.representative_point() for g in polys]
RX = np.array([p.x for p in rp]); RY = np.array([p.y for p in rp])
res = np.array([uso.get(ids[k], '') in ('01', '0101') for k in range(N)])
print('edifici DBT 2020:', N, '| residenziali', int(res.sum()))
tree = STRtree(polys)

pts = list(per_civ.keys())
ii, jj = tree.query_nearest([Point(p) for p in pts], max_distance=20, all_matches=False)
per_ed = collections.defaultdict(list)
for i, j in zip(ii, jj):
    per_ed[int(j)].extend(per_civ[pts[i]])
print('civici agganciati a un edificio entro 20 m:', len(set(ii.tolist())), 'su', len(pts))

EP = np.full(N, -1)
accordo = []
for j, L in per_ed.items():
    c = collections.Counter(L); m = max(c.values())
    EP[j] = min(b for b, v in c.items() if v == m)  # a pari merito la piu' vecchia
    accordo.append(m / len(L))
con = EP >= 0
print('edifici con epoca:', int(con.sum()), '| residenziali con epoca', int((con & res).sum()),
      '| superficie residenziale coperta %', round(100 * area[con & res].sum() / area[res].sum(), 1))
n_att = [len(L) for L in per_ed.values()]

# ------------------------------------------------------------------ 4. quartieri, municipi
nilg = json.load(open(os.path.join(R, 'docs', 'palazzi', 'data', 'nil.geojson'), encoding='utf-8'))['features']
NILP = [tm(shape(f['geometry'])).buffer(0) for f in nilg]
NILI = [f['properties']['i'] for f in nilg]; NILN = [f['properties']['n'] for f in nilg]; NILM = [f['properties']['m'] for f in nilg]
ntree = STRtree(NILP)
NIL = np.full(N, -1)
a_, b_ = ntree.query(rp, predicate='within')
for a, b in zip(a_, b_):
    NIL[a] = b
fuori = np.where(NIL < 0)[0]
if len(fuori):
    a_, b_ = ntree.query_nearest([rp[k] for k in fuori], all_matches=False)
    for a, b in zip(a_, b_):
        NIL[fuori[a]] = b
MUN = np.array([NILM[k] for k in NIL])
print('edifici fuori dai quartieri (assegnati al piu vicino):', len(fuori))

# ------------------------------------------------------------------ 5. stima per sezione 2011 (solo residenziali)
s11 = {int(r['NSEZ']): r for r in csv.DictReader(open(os.path.join(R, 'censimenti', 'pulito', 'sezioni_2011.csv'), encoding='utf-8'))}
W = {'E8': [1, 0, 0, 0, 0, 0, 0], 'E9': [11 / 27, 16 / 27, 0, 0, 0, 0, 0], 'E10': [0, 0, 1, 0, 0, 0, 0], 'E11': [0, 0, 0, 1, 0, 0, 0],
     'E12': [0, 0, 0, .6, .4, 0, 0], 'E13': [0, 0, 0, 0, 1, 0, 0], 'E14': [0, 0, 0, 0, .2, .8, 0], 'E15': [0, 0, 0, 0, 0, 1, 0],
     'E16': [0, 0, 0, 0, 0, 1 / 6, 5 / 6]}
sg = json.load(open(os.path.join(R, 'censimenti', 'pulito', 'geometrie', 'sezioni_2011_Milano.geojson'), encoding='utf-8'))['features']
SEZP, SEZB = [], []
for f in sg:
    nsez = int(float(f['properties']['SEZ']))
    r = s11.get(nsez)
    if r is None:
        continue
    def v(k):
        try:
            return float(r[k] or 0)
        except ValueError:
            return 0.0
    if v('E3') < 3:
        continue
    d = np.zeros(7)
    for k, w in W.items():
        d += v(k) * np.array(w)
    if d.sum() <= 0:
        continue
    SEZP.append(shape(f['geometry']).buffer(0)); SEZB.append(int(np.argmax(d)))
stree = STRtree(SEZP)
ST = np.full(N, -1)
a_, b_ = stree.query(rp, predicate='within')
for a, b in zip(a_, b_):
    if res[a]:
        ST[a] = SEZB[b]
both = res & con & (ST >= 0)
stima_esatta = float(np.mean(EP[both] == ST[both])); stima_vicina = float(np.mean(np.abs(EP[both] - ST[both]) <= 1))
print('stima per sezione: confrontabile su', int(both.sum()), 'edifici; stessa fascia %.1f%%, fascia vicina %.1f%%' % (100 * stima_esatta, 100 * stima_vicina))
solo_stima = res & ~con & (ST >= 0)
print('edifici residenziali con sola stima:', int(solo_stima.sum()))

# ------------------------------------------------------------------ 6. controlli
cnt = np.bincount(EP[con], minlength=7)
assert cnt.sum() == con.sum()
assert sum((MUN == m).sum() for m in range(1, 10)) == N
# confronto ISTAT per quartiere
ist = {int(r['id_nil']): (float(r['quota_prima_del_1946_pct']), int(r['edifici_residenziali_2011']))
       for r in csv.DictReader(open(os.path.join(R, 'docs', 'palazzi', 'data', 'nil.csv'), encoding='utf-8'))}
xs, ys = [], []
for k in range(len(NILP)):
    sel = (NIL == k) & res & con
    n = int(sel.sum())
    i = NILI[k]
    if n >= 50 and i in ist and ist[i][1] >= 100:
        xs.append(100 * np.mean(EP[sel] <= 1)); ys.append(ist[i][0])
rho = spearmanr(xs, ys).correlation
print('confronto ISTAT 2011: quartieri', len(xs), 'Spearman', round(rho, 2), '| media attestati', round(np.mean(xs), 1), 'media ISTAT', round(np.mean(ys), 1))

# ------------------------------------------------------------------ 7. contesto storico
DUOMO = Point(TO_M.transform(9.19199, 45.46416))
def ring_from_streets(names, rmax):
    P = []
    for w in json.load(open(os.path.join(R, 'eta-palazzi', 'pulito', 'osm_cerchia.json'), encoding='utf-8'))['strade']:
        if w['tags'].get('name') not in names:
            continue
        ln = LineString([TO_M.transform(a, b) for a, b in w['c']]) if len(w['c']) > 1 else None
        if ln is None:
            continue
        for t in np.arange(0, ln.length + 1e-9, 10):
            p = ln.interpolate(t)
            if p.distance(DUOMO) <= rmax:
                P.append((p.x, p.y))
    P = np.array(P)
    ang = np.degrees(np.arctan2(P[:, 1] - DUOMO.y, P[:, 0] - DUOMO.x)) % 360
    rad = np.hypot(P[:, 0] - DUOMO.x, P[:, 1] - DUOMO.y)
    step = 4; nb = 360 // step
    med = np.full(nb, np.nan)
    for b in range(nb):
        s = (ang >= b * step) & (ang < (b + 1) * step)
        if s.sum() >= 3:
            med[b] = np.median(rad[s])
    ok = ~np.isnan(med)
    idx = np.arange(nb)
    med = np.interp(idx, idx[ok], med[ok], period=nb)
    sm = np.array([np.mean([med[(b + d) % nb] for d in (-1, 0, 1)]) for b in range(nb)])
    out = []
    for b in range(nb):
        a = math.radians(b * step + step / 2)
        out.append((DUOMO.x + sm[b] * math.cos(a), DUOMO.y + sm[b] * math.sin(a)))
    return Polygon(out), int(ok.sum()), nb
NAVIGLI_VIE = ['Via Fatebenefratelli', 'Via Senato', 'Via San Damiano', 'Via Visconti di Modrone', 'Via Francesco Sforza', 'Via Santa Sofia',
               'Via Molino delle Armi', 'Via Edmondo De Amicis', 'Via Giosuè Carducci', 'Via Pontaccio']
NAV, nb_ok, nb = ring_from_streets(NAVIGLI_VIE, 1400)
print('Cerchia dei Navigli: settori di 4 gradi con strade %d su %d (gli altri interpolati); raggio medio %.0f m' % (nb_ok, nb, math.sqrt(NAV.area / math.pi)))
ac = json.load(open(os.path.join(R, 'docs', 'area-c', 'data', 'confine.json'), encoding='utf-8'))['geometry']
BAS = max(list(tm(shape(ac)).geoms) if ac['type'] == 'MultiPolygon' else [tm(shape(ac))], key=lambda g: g.area)
# il confine dell'Area C ha strette rientranze e sporgenze lungo alcune vie: le togliamo (chiusura e apertura di 80 m)
BAS = Polygon(BAS.exterior).buffer(80, join_style=1).buffer(-160, join_style=1).buffer(80, join_style=1)
BAS = Polygon(max(BAS.geoms, key=lambda g: g.area).exterior if isinstance(BAS, MultiPolygon) else BAS.exterior).simplify(8)
print('Cerchia dei Bastioni (confine Area C): raggio medio %.0f m' % math.sqrt(BAS.area / math.pi))
ROMA = []
seen = set()
for r in csv.DictReader(open(os.path.join(R, 'beni-culturali', 'pulito', 'beni_milano.csv'), encoding='utf-8')):
    t = r['titolo'].lower()
    if r['tipo_scheda'] in ('MA', 'CA') and (t.startswith('mura tardorepubblicane') or t.startswith('mura massimianee')
                                             or t.startswith('cinta muraria massimianea') or t.startswith('torre di ansperto')):
        k = (r['lat'][:7], r['long'][:6])
        if k in seen or not r['lat']:
            continue
        seen.add(k)
        x, y = TO_M.transform(float(r['long']), float(r['lat']))
        nome = 'Mura romane di Massimiano (III-IV secolo)' if 'massim' in t or 'ansperto' in t else 'Mura romane di età repubblicana (I secolo a.C.)'
        if 'ansperto' in t:
            nome = 'Torre di Ansperto, nelle mura di Massimiano'
        ROMA.append((x, y, nome))
print('resti delle mura romane (punti):', len(ROMA), '| dentro il tracciato della Cerchia dei Navigli:', sum(NAV.contains(Point(x, y)) for x, y, _ in ROMA))
arch = json.load(open(os.path.join(R, 'docs', 'palazzi', 'data', 'architetti.json'), encoding='utf-8'))
MON = []
for o in arch['opere']:
    if o.get('y') and o['y'] < 1930 and o.get('lon'):
        x, y = TO_M.transform(o['lon'], o['lat'])
        MON.append((x, y, o['n'], o['y']))
print('monumenti Wikidata con anno prima del 1930:', len(MON))

# dentro / fuori dalle mura
cen = [Point(x, y) for x, y in zip(RX, RY)]
inNav = np.array([NAV.contains(p) for p in cen]); inBas = np.array([BAS.contains(p) for p in cen])
def quote(sel):
    s = sel & con
    return {'edifici': int(sel.sum()), 'con_epoca': int(s.sum()),
            'per_fascia': np.bincount(EP[s], minlength=7).tolist(),
            'quota_pct': [round(100 * v / max(1, s.sum()), 1) for v in np.bincount(EP[s], minlength=7)]}
mura = {'navigli': quote(inNav), 'tra_navigli_e_bastioni': quote(inBas & ~inNav), 'fuori_bastioni': quote(~inBas)}

# ------------------------------------------------------------------ 8. anelli dal Duomo
dist = np.hypot(RX - DUOMO.x, RY - DUOMO.y)
STEP = 500
nbin = int(dist.max() // STEP) + 1
tutti = []
for k in range(nbin):
    sel = (dist >= k * STEP) & (dist < (k + 1) * STEP)
    tutti.append((k, sel))
ultimo = max(k for k, sel in tutti if (sel & con).sum() >= 100)
anelli = [{'da_m': k * STEP, 'a_m': (k + 1) * STEP, 'edifici': int(sel.sum()), 'con_epoca': int((sel & con).sum()),
           'per_fascia': np.bincount(EP[sel & con], minlength=7).tolist()} for k, sel in tutti if k <= ultimo]
sel = dist >= (ultimo + 1) * STEP
anelli_oltre = {'da_m': (ultimo + 1) * STEP, 'edifici': int(sel.sum()), 'con_epoca': int((sel & con).sum()),
                'per_fascia': np.bincount(EP[sel & con], minlength=7).tolist()}
assert sum(a['con_epoca'] for a in anelli) + anelli_oltre['con_epoca'] == con.sum()
def rmed(poly):
    c = np.array(poly.exterior.coords)
    return int(round(float(np.median(np.hypot(c[:, 0] - DUOMO.x, c[:, 1] - DUOMO.y))), -1))
dist_mura = {'romane': int(round(float(np.median([math.hypot(x - DUOMO.x, y - DUOMO.y) for x, y, _ in ROMA])), -1)),
             'navigli': rmed(NAV), 'bastioni': rmed(BAS)}
print('distanza mediana dal Duomo: romane %(romane)d, navigli %(navigli)d, bastioni %(bastioni)d m' % dist_mura)

# ------------------------------------------------------------------ 9. quartieri
quart = []
for k in range(len(NILP)):
    sel = NIL == k
    s = sel & con
    quart.append({'i': NILI[k], 'n': NILN[k], 'm': NILM[k], 'edifici': int(sel.sum()), 'residenziali': int((sel & res).sum()),
                  'con_epoca': int(s.sum()), 'per_fascia': np.bincount(EP[s], minlength=7).tolist()})
assert sum(q['edifici'] for q in quart) == N
big = [q for q in quart if q['con_epoca'] >= 100]
for q in big:
    q['boom_pct'] = round(100 * (q['per_fascia'][2] + q['per_fascia'][3]) / q['con_epoca'], 1)
    q['vecchi_pct'] = round(100 * q['per_fascia'][0] / q['con_epoca'], 1)
boom = max(big, key=lambda q: q['boom_pct'])
vecchio = max(big, key=lambda q: q['vecchi_pct'])
nuovi = max(quart, key=lambda q: q['per_fascia'][6])
print('quartiere piu boom:', boom['n'], boom['boom_pct'], '| piu vecchio:', vecchio['n'], vecchio['vecchi_pct'], '| piu edifici dopo 2006:', nuovi['n'], nuovi['per_fascia'][6])

# ------------------------------------------------------------------ 10. passeggiate: finestre di 700 m scelte dai dati
X0 = math.floor(min(g.bounds[0] for g in polys) / 100) * 100
Y0 = math.floor(min(g.bounds[1] for g in polys) / 100) * 100
CELL, WIN = 100, 7
nx = int((max(RX) - X0) // CELL) + 2; ny = int((max(RY) - Y0) // CELL) + 2
cx = ((RX - X0) // CELL).astype(int); cy = ((RY - Y0) // CELL).astype(int)
A = np.zeros((7, ny, nx)); NC = np.zeros((ny, nx)); AT = np.zeros((ny, nx)); AC = np.zeros((ny, nx))
for k in range(N):
    AT[cy[k], cx[k]] += area[k]
    if con[k]:
        A[EP[k], cy[k], cx[k]] += area[k]; NC[cy[k], cx[k]] += 1; AC[cy[k], cx[k]] += area[k]
def win(M):
    c = np.zeros((M.shape[0] + 1, M.shape[1] + 1)); c[1:, 1:] = M.cumsum(0).cumsum(1)
    return c[WIN:, WIN:] - c[:-WIN, WIN:] - c[WIN:, :-WIN] + c[:-WIN, :-WIN]
WA = np.array([win(A[b]) for b in range(7)]); WN = win(NC); WT = win(AT); WC = win(AC)
scelte = []
def scegli(bande, chiave, titolo, nmin):
    ok = (WN >= nmin) & (WC >= 0.5 * np.maximum(WT, 1))
    sc = np.where(ok, WA[bande].sum(0) / np.maximum(WC, 1), -1)
    trovate = []
    for (j, i) in sorted(zip(*np.unravel_index(np.argsort(-sc, axis=None)[:6000], sc.shape)), key=lambda t: -sc[t]):
        if sc[j, i] < 0:
            break
        x = X0 + i * CELL; y = Y0 + j * CELL
        if any(abs(x - s['x']) < WIN * CELL * 1.5 and abs(y - s['y']) < WIN * CELL * 1.5 for s in scelte + trovate):
            continue
        c = Point(x + WIN * CELL / 2, y + WIN * CELL / 2)
        h = ntree.query(c, predicate='within')
        nome = NILN[h[0]] if len(h) else ''
        sel = (RX >= x) & (RX < x + WIN * CELL) & (RY >= y) & (RY < y + WIN * CELL)
        s = sel & con
        d = {'chiave': chiave, 'titolo': titolo, 'x': int(x), 'y': int(y), 'lato_m': WIN * CELL, 'quartiere': nome,
             'edifici': int(sel.sum()), 'con_epoca': int(s.sum()), 'per_fascia': np.bincount(EP[s], minlength=7).tolist(),
             'quota_superficie_bande_pct': round(100 * float(sc[j, i]), 1), 'bande': bande,
             'monumenti': sorted([(m[3], m[2]) for m in MON if x <= m[0] < x + WIN * CELL and y <= m[1] < y + WIN * CELL])[:6]}
        trovate.append(d)
        if len(trovate) == 5:
            break
    print('candidate', chiave, [(t['quartiere'], t['quota_superficie_bande_pct'], t['con_epoca']) for t in trovate])
    scelte.append(trovate[0])
    return trovate[0]
scegli([0], 'vecchia', 'prima del 1930', 60)
scegli([2, 3], 'boom', 'gli anni del boom, 1946-1976', 60)
scegli([6], 'nuova', 'dopo il 2006', 25)
for s in scelte:
    print('passeggiata', s['chiave'], s['quartiere'], s['quota_superficie_bande_pct'], '% della superficie con epoca; edifici con epoca', s['con_epoca'], 'su', s['edifici'])

# ------------------------------------------------------------------ 11. file per municipio (formato compatto)
def enc_ring(coords):
    xy = []
    for a, b in coords[:-1]:
        p = (int(round(a - X0)), int(round(b - Y0)))
        if not xy or p != xy[-1]:
            xy.append(p)
    if len(xy) > 1 and xy[0] == xy[-1]:
        xy.pop()
    if len(xy) < 3:
        return None
    d = [xy[0][0], xy[0][1]]
    for (a1, b1), (a2, b2) in zip(xy, xy[1:]):
        d += [a2 - a1, b2 - b1]
    return d
CODE = '0123456'; STIMA = 'abcdefg'
pesi = {}
for m in range(1, 10):
    ks = [k for k in range(N) if MUN[k] == m]
    e, g = [], []
    for k in ks:
        s = polys[k].simplify(1.0, preserve_topology=True)
        if s.is_empty:
            s = polys[k]
        rings = []
        for part in (s.geoms if isinstance(s, MultiPolygon) else [s]):
            r0 = enc_ring(list(part.exterior.coords))
            if r0 is None:
                continue
            rings.append(r0)
            for h in part.interiors:
                if Polygon(h).area >= 30:
                    rh = enc_ring(list(h.coords))
                    if rh:
                        rings.append(rh)
        if not rings:
            continue
        e.append(CODE[EP[k]] if EP[k] >= 0 else (STIMA[ST[k]] if ST[k] >= 0 else '-'))
        g.append(rings)
    fn = os.path.join(OUT, 'm%d.json' % m)
    with open(fn, 'w', encoding='utf-8', newline='') as fo:
        json.dump({'m': m, 'x0': X0, 'y0': Y0, 'e': ''.join(e), 'g': g}, fo, separators=(',', ':'))
    pesi['m%d.json' % m] = os.path.getsize(fn)
    print('municipio', m, 'edifici', len(g), 'peso KB', round(os.path.getsize(fn) / 1024))

# ------------------------------------------------------------------ 12. contesto
def enc_poly(g, tol):
    out = []
    for part in (g.geoms if isinstance(g, MultiPolygon) else [g]):
        s = part.simplify(tol)
        r = enc_ring(list(s.exterior.coords))
        if r:
            out.append(r)
    return out
mg = json.load(open(os.path.join(R, 'docs', 'elezioni', 'data', 'municipi.geojson'), encoding='utf-8'))['features']
cont = {
    'x0': X0, 'y0': Y0,
    'duomo': [int(DUOMO.x - X0), int(DUOMO.y - Y0)],
    'municipi': [{'m': f['properties']['n'], 'g': enc_poly(tm(shape(f['geometry'])).buffer(0), 12)} for f in mg],
    'nil': [{'n': NILN[k], 'm': NILM[k], 'g': enc_poly(NILP[k], 12)} for k in range(len(NILP))],
    'mura': {'navigli': enc_ring(list(NAV.simplify(5).exterior.coords)), 'bastioni': enc_ring(list(BAS.exterior.coords))},
    'romane': [[int(x - X0), int(y - Y0), n] for x, y, n in ROMA],
    'monumenti': [[int(x - X0), int(y - Y0), n, yy] for x, y, n, yy in MON],
}
fn = os.path.join(OUT, 'contesto.json')
with open(fn, 'w', encoding='utf-8', newline='') as fo:
    json.dump(cont, fo, ensure_ascii=False, separators=(',', ':'))
pesi['contesto.json'] = os.path.getsize(fn)

# ------------------------------------------------------------------ 13. riepilogo
ares = area[res].sum()
riep = {
    'meta': {'bande': BANDE, 'data_scarico': '2 dicembre 2026', 'generato_da': 'eta-palazzi/scripts/02_prepara.py',
             'nota': 'Epoca per edificio ricostruita dagli attestati energetici CENED+2 (Regione Lombardia, CC0) agganciati ai civici del Comune (ds634) e alle sagome del DBT 2020. Fasce larghe: la piu vecchia e prima del 1930.'},
    'attestati': {'totale': tot, 'senza_anno': senza_anno, 'senza_civico': senza_civ, 'agganciati_civico': agganciati,
                  'quota_agganciati_pct': round(100 * agganciati / tot, 1), 'civici_con_attestati': len(per_civ),
                  'civici_su_edificio': len(set(ii.tolist())),
                  'attestati_per_edificio_mediana': statistics.median(n_att), 'edifici_un_solo_attestato': sum(1 for v in n_att if v == 1),
                  'accordo_mediano_pct': round(100 * statistics.median(accordo)), 'edifici_accordo_80': sum(1 for a in accordo if a >= .8)},
    'edifici': {'totale': N, 'con_epoca': int(con.sum()), 'quota_con_epoca_pct': round(100 * con.mean(), 1),
                'residenziali': int(res.sum()), 'residenziali_con_epoca': int((res & con).sum()),
                'quota_residenziali_con_epoca_pct': round(100 * (res & con).sum() / res.sum(), 1),
                'quota_superficie_residenziale_con_epoca_pct': round(100 * area[res & con].sum() / ares, 1),
                'residenziali_solo_stima': int(solo_stima.sum()),
                'residenziali_senza_niente': int((res & ~con & (ST < 0)).sum()),
                'non_residenziali_con_epoca': int((~res & con).sum()), 'non_residenziali': int((~res).sum()),
                'per_fascia': cnt.tolist(),
                'per_fascia_pct': [round(100 * v / con.sum(), 1) for v in cnt],
                'superficie_per_fascia_pct': [round(100 * area[con & (EP == b)].sum() / area[con].sum(), 1) for b in range(7)],
                'residenziali_per_fascia': np.bincount(EP[res & con], minlength=7).tolist(),
                'residenziali_prima_1946_pct': round(100 * np.mean(EP[res & con] <= 1), 1),
                'superficie_prima_1946_pct': round(100 * area[con & (EP <= 1)].sum() / area[con].sum(), 1),
                'superficie_1946_1976_pct': round(100 * area[con & ((EP == 2) | (EP == 3))].sum() / area[con].sum(), 1),
                'edifici_1946_1976_pct': round(100 * np.mean((EP[con] == 2) | (EP[con] == 3)), 1)},
    'controlli': {'quartieri_confrontati': len(xs), 'spearman_prima_1946': round(float(rho), 2),
                  'media_quartieri_attestati_prima_1946_pct': round(float(np.mean(xs)), 1),
                  'media_quartieri_istat_prima_1946_pct': round(float(np.mean(ys)), 1),
                  'stima_sezione_confrontabili': int(both.sum()), 'stima_sezione_stessa_fascia_pct': round(100 * stima_esatta, 1),
                  'stima_sezione_fascia_vicina_pct': round(100 * stima_vicina, 1),
                  'istat_2011_citta_prima_1946_pct': 35.8},
    'mura': mura, 'distanza_mura_m': dist_mura, 'romane_dentro_navigli': int(sum(NAV.contains(Point(x, y)) for x, y, _ in ROMA)), 'romane_punti': len(ROMA),
    'monumenti_prima_1930': len(MON),
    'anelli': anelli, 'anelli_oltre': anelli_oltre,
    'quartieri': {'boom': {k: boom[k] for k in ('n', 'boom_pct', 'con_epoca')},
                  'vecchio': {k: vecchio[k] for k in ('n', 'vecchi_pct', 'con_epoca')},
                  'nuovi': {'n': nuovi['n'], 'dopo_2006': nuovi['per_fascia'][6]}},
    'passeggiate': scelte,
    'quartieri_tutti': [{k: q[k] for k in ('i', 'n', 'm', 'edifici', 'residenziali', 'con_epoca', 'per_fascia')} for q in sorted(quart, key=lambda q: q['n'])],
    'municipi': [{'m': m, 'edifici': int((MUN == m).sum()), 'con_epoca': int(((MUN == m) & con).sum()),
                  'per_fascia': np.bincount(EP[(MUN == m) & con], minlength=7).tolist()} for m in range(1, 10)],
}
fn = os.path.join(OUT, 'riepilogo.json')
with open(fn, 'w', encoding='utf-8', newline='') as fo:
    json.dump(riep, fo, ensure_ascii=False, indent=1)
pesi['riepilogo.json'] = os.path.getsize(fn)
fn = os.path.join(OUT, 'eta_quartieri.csv')
with open(fn, 'w', encoding='utf-8', newline='') as fo:
    w = csv.writer(fo, delimiter=';', lineterminator='\n')
    w.writerow(['id_nil', 'quartiere', 'municipio', 'edifici_dbt_2020', 'edifici_residenziali', 'edifici_con_epoca'] + ['edifici_' + b.replace(' ', '_') for b in BANDE])
    for q in sorted(quart, key=lambda q: q['i']):
        w.writerow([q['i'], q['n'], q['m'], q['edifici'], q['residenziali'], q['con_epoca']] + q['per_fascia'])
pesi['eta_quartieri.csv'] = os.path.getsize(fn)
print('PESI (KB):', {k: round(v / 1024) for k, v in pesi.items()}, '| totale KB', round(sum(pesi.values()) / 1024))
assert max(pesi.values()) < 2_000_000, 'un file supera 2 MB'
