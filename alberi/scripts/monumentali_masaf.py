"""Scrive i file dati degli alberi monumentali di Milano dall'elenco nazionale del Ministero dell'Agricoltura (MASAF).

Uso (percorsi assoluti, si puo' rilanciare):
  python -I -X utf8 monumentali_masaf.py <progetto_milano_in_dati_dir>

Legge (gia' sul disco, nessuno scaricamento):
  _esplorazione/dati_nuovi/alberi_monumentali/milano_in_elenco.csv   26 alberi del comune di Milano (MASAF, 11 aggiornamento, decreto del 23/11/2026, CC BY 4.0)
                                                                      estratti dal file Excel della Lombardia da _esplorazione/dati_nuovi_scripts/alberi_monumentali_milano.py
  _esplorazione/dati_nuovi/alberi_monumentali/milano_eliminati.csv   1 albero tolto dall'elenco
  docs/alberi/data/riepilogo.json   chiave "monumentali": i 13 alberi della lista del Comune (3/11/2023), per il confronto
  docs/alberi/data/nil.geojson      confini dei 88 quartieri
Scrive in docs/alberi/data/ (file NUOVI: monumentali.csv e riepilogo.json usati dalla pagina pubblicata non si toccano):
  monumentali_masaf.json   alberi + numeri di confronto (per la pagina)
  monumentali_masaf.csv    una riga per albero (per chi scarica)
Misure: l'elenco nazionale da' circonferenza del tronco e altezza (non l'eta'). Dove il tronco e' un intervallo (due alberi di Villa Litta) o
un gruppo (ginco: media e massimo) la circonferenza usata nei grafici e' il valore piu' alto; il testo originale resta nel campo circ_testo.
"""
import sys, os, re, csv, json, math
from shapely.geometry import shape, Point

P = sys.argv[1]
SRC = os.path.join(P, '_esplorazione', 'dati_nuovi', 'alberi_monumentali')
OUT = os.path.join(P, 'docs', 'alberi', 'data')

rows = list(csv.DictReader(open(os.path.join(SRC, 'milano_in_elenco.csv'), encoding='utf-8'), delimiter=';'))
elim = list(csv.DictReader(open(os.path.join(SRC, 'milano_eliminati.csv'), encoding='utf-8'), delimiter=';'))
D = json.load(open(os.path.join(OUT, 'riepilogo.json'), encoding='utf-8'))
com = D['monumentali']
geo = json.load(open(os.path.join(OUT, 'nil.geojson'), encoding='utf-8'))
polys = [(shape(f['geometry']), f['properties']['n']) for f in geo['features']]

def nil_di(lon, lat):
    p = Point(lon, lat)
    for g, n in polys:
        if g.contains(p):
            return n
    best = min(polys, key=lambda t: t[0].distance(p))
    return best[1] if best[0].distance(p) < 0.0015 else None

def numeri(t):
    return [float(x.replace(',', '.')) for x in re.findall(r'\d+(?:[.,]\d+)?', t)]

# pulizia dei nomi dei luoghi (solo spazi e maiuscole; il resto resta com'e' nell'elenco)
LUOGHI = {'22/F205/MI/03': 'Orto Botanico di Brera - Via Brera 28', '81/F205/MI/03': 'Orto Botanico di Brera - Via Brera 28',
          '85/F205/MI/03': 'Orto Botanico di Brera - Via Brera 28'}
def luogo(r):
    if r['id_scheda'] in LUOGHI:
        return LUOGHI[r['id_scheda']]
    t = re.sub(r'\s+', ' ', r['localita']).strip().replace('Xxiv', 'XXIV').replace(' - Villa Litta Modignani', ' - Villa Litta')
    return t.replace('Viale Affori - Villa Litta', 'Villa Litta - Viale Affori')

def testo_circ(raw, gruppo):
    n = numeri(raw)
    if gruppo == 'si':
        return 'in media %s m, al massimo %s m' % (('%.2f' % (n[0] / 100)).replace('.', ','), ('%.2f' % (n[1] / 100)).replace('.', ','))
    if len(n) > 1:
        return 'tra %s e %s m' % (('%.2f' % (min(n) / 100)).replace('.', ','), ('%.2f' % (max(n) / 100)).replace('.', ','))
    return '%s m' % ('%.2f' % (n[0] / 100)).replace('.', ',')

def specie(s):
    s = s.replace('Insieme omogeneo di ', '').replace('disticum', 'distichum')
    return re.sub(r'\s+', ' ', s).strip()

# abbinamento con la lista del Comune: stesso nome comune, stessa altezza, stesse misure di tronco
def chiave_com(c):
    return (c['nome'], float(c['altezza_m']), tuple(sorted(numeri(c['circonferenza_cm']))))
def chiave_masaf(r):
    return (r['nome_comune'], float(r['altezza_m']), tuple(sorted(numeri(r['circ_grezza'].split('(')[0]))))
dc = {}
for c in com:
    dc.setdefault(chiave_com(c), []).append(c)

alberi = []
usati = set()
for r in rows:
    k = chiave_masaf(r)
    m = dc.get(k, [])
    c = m[0] if len(m) == 1 else None
    if c:
        usati.add(c['id'])
    n = numeri(r['circ_grezza'])
    lon, lat = float(r['lon']), float(r['lat'])
    alberi.append({
        'id': r['id_scheda'], 'luogo': luogo(r), 'nome': r['nome_comune'], 'specie': specie(r['nome_scientifico']),
        'gruppo': r['gruppo'] == 'si', 'circ_cm': max(n), 'circ_testo': testo_circ(r['circ_grezza'], r['gruppo']),
        'alt_m': float(r['altezza_m']), 'lon': lon, 'lat': lat, 'nil': nil_di(lon, lat),
        'criteri': r['criteri'].replace('eta`', 'età').replace('rarita`', 'rarità'),
        'nel_comune': bool(c), 'scheda_comune': c['scheda_del_comune'] if c else None, 'id_comune': c['id'] if c else None,
        'distanza_m': round(math.hypot((lon - c['lon']) * 78000, (lat - c['lat']) * 111000)) if c else None})
assert len(alberi) == 26, len(alberi)
assert len(usati) == len(com) == 13, (len(usati), len(com))     # tutti e 13 gli alberi del Comune ci sono, uno per uno

nome_alto = max(alberi, key=lambda a: a['alt_m'])
nome_grosso = max(alberi, key=lambda a: a['circ_cm'])
specie_n = {}
for a in alberi:
    specie_n[a['nome']] = specie_n.get(a['nome'], 0) + 1
per_luogo = {}
for a in alberi:
    k = a['luogo'].split(' - ')[0].split(',')[0]
    per_luogo[k] = per_luogo.get(k, 0) + 1
diff = [(a['id'], a['nome'], a['luogo']) for a in alberi if a['nel_comune']]
# differenze di misura tra le due liste (per gli alberi presenti in entrambe)
dif_misure = []
for a in alberi:
    if a['nel_comune']:
        c = [x for x in com if x['id'] == a['id_comune']][0]
        if float(c['altezza_m']) != a['alt_m']:
            dif_misure.append((a['id'], 'altezza', c['altezza_m'], a['alt_m']))
        if max(numeri(c['circonferenza_cm'])) != a['circ_cm']:
            dif_misure.append((a['id'], 'circonferenza', c['circonferenza_cm'], a['circ_cm']))

riep = {
    'alberi': len(alberi), 'nella_lista_del_comune': len(usati), 'solo_elenco_nazionale': len(alberi) - len(usati),
    'specie': sorted(specie_n.items(), key=lambda t: (-t[1], t[0])), 'specie_distinte': len(specie_n),
    'piu_alto': {'nome': nome_alto['nome'], 'luogo': nome_alto['luogo'], 'alt_m': nome_alto['alt_m'], 'circ_cm': nome_alto['circ_cm']},
    'piu_grosso': {'nome': nome_grosso['nome'], 'luogo': nome_grosso['luogo'], 'alt_m': nome_grosso['alt_m'], 'circ_cm': nome_grosso['circ_cm']},
    'montanelli': sum(1 for a in alberi if 'Montanelli' in a['luogo']),
    'montanelli_nella_lista_del_comune': sum(1 for a in alberi if 'Montanelli' in a['luogo'] and a['nel_comune']),
    'per_luogo': sorted(per_luogo.items(), key=lambda t: (-t[1], t[0])),
    'differenze_misure_con_la_lista_del_comune': dif_misure,
    'tolti_dall_elenco': [{'nome': e['nome_comune'], 'luogo': re.sub(r'\s+', ' ', e['localita']), 'circ_cm': float(e['circonferenza_cm']), 'alt_m': float(e['altezza_m'])} for e in elim],
    'con_criterio_eta_dimensioni': sum(1 for a in alberi if a['criteri'].startswith('a)')),
    'comune_altezza_max_m': max(float(c['altezza_m']) for c in com),
    'lista_comune_alberi': len(com),
}
meta = {'fonte': "Ministero dell'agricoltura, della sovranità alimentare e delle foreste (MASAF), Elenco degli alberi monumentali d'Italia, undicesimo aggiornamento, decreto del 23/11/2026",
        'licenza': 'CC BY 4.0', 'scaricato': '2026-12-01', 'programma': 'alberi/scripts/monumentali_masaf.py',
        'nota': "L'elenco nazionale non ha l'eta' dell'albero: solo circonferenza del tronco e altezza. Per gli intervalli e i gruppi la circonferenza dei grafici e' il valore piu' alto."}
json.dump({'meta': meta, 'riepilogo': riep, 'alberi': alberi}, open(os.path.join(OUT, 'monumentali_masaf.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'monumentali_masaf.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['numero_scheda', 'luogo', 'nome', 'specie', 'gruppo', 'circonferenza_tronco_cm', 'circonferenza_testo', 'altezza_m', 'quartiere', 'lon', 'lat', 'criterio', 'nella_lista_del_comune'])
    for a in alberi:
        w.writerow([a['id'], a['luogo'], a['nome'], a['specie'], 'si' if a['gruppo'] else 'no', int(a['circ_cm']), a['circ_testo'], int(a['alt_m']), a['nil'] or '', a['lon'], a['lat'], a['criteri'], 'si' if a['nel_comune'] else 'no'])

print('alberi', len(alberi), 'nella lista del Comune', len(usati), 'solo nazionale', len(alberi) - len(usati))
print('specie', riep['specie'])
print('piu alto', riep['piu_alto']); print('piu grosso', riep['piu_grosso'])
print('luoghi', riep['per_luogo']); print('montanelli', riep['montanelli'], 'di cui nel Comune', riep['montanelli_nella_lista_del_comune'])
print('differenze di misura', dif_misure)
print('distanze (m) tra le due liste', sorted(a['distanza_m'] for a in alberi if a['distanza_m'] is not None))
print('tolti', riep['tolti_dall_elenco'], 'criterio a)', riep['con_criterio_eta_dimensioni'])
print('senza nil', [a['id'] for a in alberi if not a['nil']])
for a in alberi:
    print(a['id'], a['nome'], '|', a['luogo'], '|', a['circ_testo'], a['alt_m'], a['nil'], a['nel_comune'])
for f in ('monumentali_masaf.json', 'monumentali_masaf.csv'):
    print(f, os.path.getsize(os.path.join(OUT, f)), 'byte')
