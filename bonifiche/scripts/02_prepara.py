"""Prepara i dati aggregati della pagina 'La terra da pulire' a partire da bonifiche/raw/.
Legge solo CSV (mai eseguiti). Scrive in bozze-grafici/bonifiche-v2/data/ file piccoli e aggregati:
niente punti singoli, niente nomi di siti ne' indirizzi.
Uso (dalla radice del progetto): python -I -X utf8 bonifiche/scripts/02_prepara.py"""
import csv, json, os, re, math, collections, unicodedata, shutil
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'bonifiche', 'raw')
OUT = os.path.join(R, 'bozze-grafici', 'bonifiche-v2', 'data')
os.makedirs(OUT, exist_ok=True)

def rd(f):
    return list(csv.DictReader(open(os.path.join(RAW, f), encoding='utf-8')))
def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', s)
def wcsv(name, rows, cols):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])

# ---------- 1. Citta' metropolitana: pratiche, punti -> quartieri NIL ----------
cm = rd('cm_bonifiche_citta_metropolitana.csv')
cmM = rd('cm_bonifiche_comune_milano.csv')
assert len(cm) == 2442 and len(cmM) == 1280
nil = json.load(open(os.path.join(R, 'docs', 'caldo', 'data', 'nil.geojson'), encoding='utf-8'))
polys = [shape(f['geometry']) for f in nil['features']]
tree = STRtree(polys)
k = math.cos(math.radians(45.46))
def area_kmq(g):
    from shapely import affinity
    g2 = affinity.scale(g, xfact=111.32 * k, yfact=110.57, origin=(0, 0))
    return g2.area

# classificazione "distributore" dal nome (controllo con l'elenco regionale nel NOTE)
PV = re.compile(r'\bP\.?\s?V\.?\b|distributor|stazione\s+di\s+servizio|punto\s+vendita|area\s+di\s+servizio|impianto\s+(di\s+)?(distribuzione\s+)?carburant|\b(Esso|Q8|Tamoil|Agip|Shell|Total|TotalErg|IP|Api|Eni|Kuwait|Italiana\s+Petroli|ERG\s+Petroli)\b', re.I)
cnt = collections.Counter(); pv = collections.Counter(); fuori = 0; fuori_pv = 0
for r in cmM:
    p = Point(float(r['x_wgs84']), float(r['y_wgs84']))
    idx = [i for i in tree.query(p) if polys[i].contains(p)]
    is_pv = bool(PV.search(r['denominazionesito']))
    if not idx:
        # entro 200 m dal confine di un quartiere: si assegna al piu' vicino
        near = sorted((polys[i].distance(p), i) for i in tree.query(p.buffer(0.003)))
        if near and near[0][0] * 111320 * k < 200:
            idx = [near[0][1]]
    if not idx:
        fuori += 1; fuori_pv += is_pv; continue
    i = idx[0]
    cnt[i] += 1; pv[i] += is_pv
print('Milano: assegnati', sum(cnt.values()), 'fuori dai quartieri', fuori, 'distributori (nome)', sum(pv.values()) + fuori_pv)
q = []
for i, f in enumerate(nil['features']):
    a = area_kmq(polys[i])
    q.append({'id': f['properties']['i'], 'nome': f['properties']['n'], 'pratiche': cnt[i], 'distributori': pv[i],
              'area_kmq': round(a, 3), 'per_kmq': round(cnt[i] / a, 2)})
wcsv('quartieri.csv', q, ['id', 'nome', 'pratiche', 'distributori', 'area_kmq', 'per_kmq'])
# confini semplificati (gia' nel sito): copia
shutil.copyfile(os.path.join(R, 'docs', 'caldo', 'data', 'nil.geojson'), os.path.join(OUT, 'nil.geojson'))

# ---------- 2. Regione Lombardia: stato e tipo ----------
rc = rd('regione_contaminati_lombardia_2024.csv'); rb = rd('regione_bonificati_lombardia_2024.csv')
c19 = rd('regione_contaminati_milano_2019.csv'); b19 = rd('regione_bonificati_milano_2019.csv')
ATT = lambda r: 'attesa' in (r.get('note') or '').lower()
def stato_c(r): return 'attesa' if ATT(r) else 'corso'
# province
prov = collections.defaultdict(lambda: {'corso': 0, 'attesa': 0, 'cert': 0})
for r in rc: prov[r['provincia']][stato_c(r)] += 1
for r in rb: prov[r['provincia']]['cert'] += 1
P = []
for n, v in prov.items():
    P.append({'provincia': n, 'in_corso': v['corso'], 'in_attesa': v['attesa'], 'certificati': v['cert'], 'totale': sum(v.values())})
P.sort(key=lambda x: -x['totale'])
wcsv('province.csv', P, ['provincia', 'in_corso', 'in_attesa', 'certificati', 'totale'])
print('province', P[:3], 'Lombardia', sum(p['totale'] for p in P), sum(p['in_corso'] + p['in_attesa'] for p in P), sum(p['certificati'] for p in P))

# Milano citta': 2019 e 2023
def mil(rows): return [r for r in rows if r['comune'] == 'MILANO']
M23c = mil(rc); M23b = mil(rb)
st = [
 {'data': '2019-08-31', 'in_corso': sum(1 for r in c19 if not ATT(r)), 'in_attesa': sum(1 for r in c19 if ATT(r)), 'certificati': len(b19)},
 {'data': '2023-12-31', 'in_corso': sum(1 for r in M23c if not ATT(r)), 'in_attesa': sum(1 for r in M23c if ATT(r)), 'certificati': len(M23b)},
]
for s in st: s['totale'] = s['in_corso'] + s['in_attesa'] + s['certificati']
wcsv('stato_milano.csv', st, ['data', 'in_corso', 'in_attesa', 'certificati', 'totale'])
print(st)

# tipi (raggruppati)
G = {
 'aree industriali dismesse': 'Fabbriche e aree industriali dismesse',
 'aree industriali in attività': 'Fabbriche e aree industriali in attività',
 'impianti di stoccaggio o adduzione carburanti': 'Distributori e depositi di carburante',
 'serbatoi carburante per riscaldamento': 'Serbatoi del riscaldamento',
 'rilasci accidentali o dolosi di sostanze': 'Sversamenti e rilasci',
 'discariche abusive o incontrollate': 'Rifiuti e discariche',
 'smaltimenti non autorizzati - abbandono rifiuti': 'Rifiuti e discariche',
 'discariche autorizzate': 'Rifiuti e discariche',
 'operazioni di recupero rifiuti': 'Rifiuti e discariche',
 'impianti di stoccaggio rifiuti': 'Rifiuti e discariche',
 'altre operazioni di gestione rifiuti': 'Rifiuti e discariche',
 'altri siti non meglio specificati': 'Altro o non indicato',
}
def tipo(r):
    t = (r.get('tipologia_attivita') or '').strip().lower()
    if not t or t == 'n.d.': return 'Altro o non indicato'
    return G.get(t, 'Altro o non indicato')
T = collections.defaultdict(lambda: {'in_corso': 0, 'in_attesa': 0, 'certificati': 0})
for r in M23c: T[tipo(r)]['in_attesa' if ATT(r) else 'in_corso'] += 1
for r in M23b: T[tipo(r)]['certificati'] += 1
TT = [{'tipo': k2, 'in_corso': v['in_corso'], 'in_attesa': v['in_attesa'], 'certificati': v['certificati'],
       'totale': v['in_corso'] + v['in_attesa'] + v['certificati']} for k2, v in T.items()]
TT.sort(key=lambda x: (x['tipo'] == 'Altro o non indicato', -x['totale']))
wcsv('tipi_milano.csv', TT, ['tipo', 'in_corso', 'in_attesa', 'certificati', 'totale'])
print(TT)
# controllo distributori: nome (CM) contro tipologia (Regione)
reg_carb = sum(1 for r in M23c + M23b if (r['tipologia_attivita'] or '').lower().startswith('impianti di stoccaggio o adduzione carb'))
print('distributori Milano: Regione tipologia', reg_carb, '| CM nome', sum(pv.values()) + fuori_pv)

# ---------- 3. comuni della citta' metropolitana ----------
geo = json.load(open(os.path.join(R, 'docs', 'hinterland', 'data', 'comuni.geojson'), encoding='utf-8'))
by = {norm(f['properties']['n']): f['properties'] for f in geo['features'] if f['properties']['g'] in ('MI', 'MILANO')}
by['vermezzo'] = by['vermezzoconzelo']  # nome nei dati: Vermezzo (dal 2019 Vermezzo con Zelo)
pop = {r['cod']: r for r in csv.DictReader(open(os.path.join(R, 'docs', 'hinterland', 'data', 'comuni.csv'), encoding='utf-8'))}
com = collections.defaultdict(lambda: {'in_corso': 0, 'in_attesa': 0, 'certificati': 0, 'cm': 0})
for r in rc:
    if r['provincia'] == 'MILANO': com[norm(r['comune'])]['in_attesa' if ATT(r) else 'in_corso'] += 1
for r in rb:
    if r['provincia'] == 'MILANO': com[norm(r['comune'])]['certificati'] += 1
for r in cm: com[norm(r['comune'])]['cm'] += 1
miss = [k2 for k2 in com if k2 not in by]
print('comuni non trovati nel geojson:', miss)
C = []
for k2, v in com.items():
    if k2 not in by: continue
    p = by[k2]; po = pop.get(p['i'], {})
    ab = float(po['pop_2026_stima']) if po.get('pop_2026_stima') else None
    tot = v['in_corso'] + v['in_attesa'] + v['certificati']
    C.append({'cod': p['i'], 'comune': p['n'], 'in_corso': v['in_corso'] + v['in_attesa'], 'certificati': v['certificati'], 'totale': tot,
              'pratiche_cm': v['cm'], 'abitanti': int(ab) if ab else '', 'per_10mila': round(tot / ab * 10000, 1) if ab else ''})
C.sort(key=lambda x: -x['totale'])
wcsv('comuni.csv', C, ['cod', 'comune', 'in_corso', 'certificati', 'totale', 'pratiche_cm', 'abitanti', 'per_10mila'])
print(len(C), 'comuni; senza siti:', len(by) - len(C)); print(C[:6])
print('somma totale prov Milano Regione', sum(c['totale'] for c in C), 'CM', sum(c['pratiche_cm'] for c in C))
# comuni senza alcun sito
# comuni senza alcun sito nell'elenco regionale; tra questi, quelli che hanno pratiche nell'elenco della Citta' metropolitana
senza = [p['n'] for k2, p in by.items() if k2 != 'vermezzoconzelo' and (k2 not in com or com[k2]['in_corso'] + com[k2]['in_attesa'] + com[k2]['certificati'] == 0)]
solo_cm = [p['n'] for k2, p in by.items() if k2 in com and com[k2]['in_corso'] + com[k2]['in_attesa'] + com[k2]['certificati'] == 0 and com[k2]['cm'] > 0]
print('senza siti', len(senza))

# ---------- riepilogo ----------
rie = {'cm_aggiornamento': '2025-01-03', 'regione_aggiornamento': '2023-12-31', 'cm_milano': len(cmM), 'cm_metro': len(cm),
       'quartieri_assegnati': sum(cnt.values()), 'fuori_quartieri': fuori, 'distributori_nome_cm': sum(pv.values()) + fuori_pv,
       'distributori_regione': reg_carb, 'senza_siti': sorted(senza), 'senza_siti_ma_con_pratiche_cm': sorted(solo_cm)}
json.dump(rie, open(os.path.join(OUT, 'riepilogo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
