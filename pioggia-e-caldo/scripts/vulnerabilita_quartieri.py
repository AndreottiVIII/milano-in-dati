"""Chi soffre di piu il caldo: indice di vulnerabilita sociale al caldo per quartiere (NIL) di Milano.

Fonte: Dunne D., Walther C., McCullagh D. (University College Cork, progetto REACHOUT),
"Characterisation of Social Vulnerability to the environmental hazard of heat in Milan, derived from national census and EU Copernicus datasets",
Zenodo 10.5281/zenodo.15675828 (versione 1.1.0, 16/6/2025), licenza CC BY 4.0.
Il file ha 6.079 sezioni di censimento (codici e confini 2011) con punteggi standardizzati (media 0, scarto 1): piu alto = piu vulnerabile.

Metodo nostro:
 1. Ogni sezione va nel quartiere (NIL) che contiene un punto interno della sezione (confini semplificati di docs/caldo/data/nil.geojson).
 2. Si tolgono le sezioni senza abitanti (tutti i 10 indicatori del censimento a zero: nel file i valori mancanti sono messi a 0).
 3. Per ogni quartiere: media dell'indice sulle sezioni abitate; quota di sezioni abitate nel 10% piu vulnerabile di Milano
    (soglia = 90 percentile dell'indice sulle sezioni abitate); media delle tre dimensioni (eta, mezzi per far fronte, ambiente).
 4. Si aggiungono l'indice di calore da satellite (docs/caldo/data/quartieri_caldo.json) e gli ultraottantenni del Comune
    (docs/anziani/data/quartieri.json, 31/12/2025).

Uso: python -I -X utf8 vulnerabilita_quartieri.py [geojson_zenodo] [cartella docs/caldo/data] [anziani quartieri.json]
Scrive (file NUOVI, nessun file esistente viene toccato):
  vulnerabilita_quartieri.json   un record per quartiere + note sul metodo
  vulnerabilita_quartieri.csv    la stessa tabella
Non serve scaricare nulla: legge il file Zenodo gia scaricato in _esplorazione/dati_nuovi/zenodo_caldo/.
"""
import sys, os, json, csv, collections, warnings
import numpy as np
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
warnings.filterwarnings('ignore')

B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GJ = sys.argv[1] if len(sys.argv) > 1 else os.path.join(B, '_esplorazione', 'dati_nuovi', 'zenodo_caldo', 'geojson',
                                                          'social_vulnerability_index_milan_2021_geojson', 'social_vulnerability_index_milan_2021.geojson')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(B, 'docs', 'caldo', 'data')
ANZ = sys.argv[3] if len(sys.argv) > 3 else os.path.join(B, 'docs', 'anziani', 'data', 'quartieri.json')
CENS = ['early_childhood_boy', 'early_childhood_girl', 'age_middle_to_oldest_old_male', 'age_middle_to_oldest_old_female', 'dependants',
        'unemployment', 'no_higher_education', 'foreign_nationals', 'primary_school_age', 'one_person_households']

g = json.load(open(GJ, encoding='utf8'))
nil = json.load(open(os.path.join(OUT, 'nil.geojson'), encoding='utf8'))
cal = {r['i']: r for r in json.load(open(os.path.join(OUT, 'quartieri_caldo.json'), encoding='utf8'))['q']}
anz = {r['i']: r for r in json.load(open(ANZ, encoding='utf8'))}
tr = Transformer.from_crs(4326, 3003, always_xy=True).transform
nils = [(f['properties']['i'], f['properties']['n'], transform(tr, shape(f['geometry']))) for f in nil['features']]

sez = []
for f in g['features']:
    p = f['properties']
    c = shape(f['geometry']).representative_point()
    q = None
    for i, n, ng in nils:
        if ng.contains(c):
            q = i; break
    abit = not all(abs(p[k]) < 1e-12 for k in CENS)
    sez.append((q, abit, p['social_vulnerability'], p['sensitivity'], p['adaptive_capacity'], p['enhanced_exposure']))
tot = len(sez); senza_q = sum(1 for s in sez if s[0] is None); vuote = sum(1 for s in sez if not s[1])
sv_ab = np.array([s[2] for s in sez if s[1]])
soglia = float(np.percentile(sv_ab, 90))
print('sezioni', tot, 'senza quartiere', senza_q, 'senza abitanti', vuote, 'abitate', len(sv_ab), 'soglia top10%%: %.3f' % soglia)

per = collections.defaultdict(list); per_tot = collections.Counter()
for q, ab, v, s, a, e in sez:
    if q is None: continue
    per_tot[q] += 1
    if ab: per[q].append((v, s, a, e))
rows = []
for i, n, _ in nils:
    L = np.array(per.get(i, []))
    r = {'i': i, 'n': n, 'sez': int(per_tot[i]), 'sezab': int(len(L))}
    if len(L):
        r.update({'v': round(float(L[:, 0].mean()), 3), 'q10': round(float((L[:, 0] > soglia).mean() * 100), 1),
                  'eta': round(float(L[:, 1].mean()), 3), 'mezzi': round(float(L[:, 2].mean()), 3), 'amb': round(float(L[:, 3].mean()), 3)})
    else:
        r.update({'v': None, 'q10': None, 'eta': None, 'mezzi': None, 'amb': None})
    c = cal.get(i, {}); a = anz.get(i)
    r['cal'] = c.get('cal'); r['ab'] = c.get('ab')
    r['pop'] = a['pop'] if a else None; r['o80'] = a['o80'] if a else None
    r['p80'] = round(a['o80'] / a['pop'] * 100, 1) if a and a['pop'] else None
    rows.append(r)
rows.sort(key=lambda r: r['i'])

# ---- numeri di controllo (stampati; la pagina li ricalcola dal file) ----
ok = [r for r in rows if r['v'] is not None and r['cal'] is not None]
v = np.array([r['v'] for r in ok]); cl = np.array([r['cal'] for r in ok])
print('quartieri con indice', len(ok), 'senza abitanti', [r['n'] for r in rows if r['v'] is None])
print('correlazione calore-vulnerabilita (Pearson)', round(float(np.corrcoef(v, cl)[0, 1]), 3))
from scipy.stats import spearmanr
print('Spearman', round(float(spearmanr(v, cl)[0]), 3))
big = [r for r in ok if r['sezab'] >= 20]
print('con almeno 20 sezioni', len(big), 'corr', round(float(np.corrcoef([r['v'] for r in big], [r['cal'] for r in big])[0, 1]), 3))
print('piu fragili (>=20 sezioni):')
for r in sorted(big, key=lambda r: -r['v'])[:8]: print('  ', r['n'], r['v'], r['sezab'], r['q10'], 'cal', r['cal'])
print('meno fragili:')
for r in sorted(big, key=lambda r: r['v'])[:5]: print('  ', r['n'], r['v'], r['sezab'], r['q10'], 'cal', r['cal'])
print('poche sezioni (<20):', [(r['n'], r['sezab']) for r in ok if r['sezab'] < 20])

meta = {'note': 'Un record per quartiere (NIL). v = media dell\'indice di vulnerabilita sociale al caldo sulle sezioni abitate (0 = media di Milano, piu alto = piu vulnerabile rispetto agli altri quartieri); '
        'q10 = % di sezioni abitate nel 10% piu vulnerabile di Milano; eta, mezzi, amb = media delle tre dimensioni dell\'indice (eta: bambini sotto 5 anni e over 75; '
        'mezzi: capacita di far fronte, cioe lavoro, istruzione, stranieri, famiglie di una persona, figli in eta scolare; amb: suolo impermeabile e alberi); '
        'sez = sezioni di censimento nel quartiere, sezab = quelle con abitanti; cal = indice di calore da satellite (luglio 2024, Comune di Milano); '
        'pop e o80 = residenti e ultraottantenni al 31/12/2025 (Comune di Milano); p80 = % di ultraottantenni.',
        'fonte': 'Dunne D., Walther C., McCullagh D. (University College Cork, progetto REACHOUT), Zenodo 10.5281/zenodo.15675828, versione 1.1.0 del 16/6/2025, CC BY 4.0',
        'sezioni': tot, 'sezioni_abitate': int(len(sv_ab)), 'sezioni_senza_abitanti': vuote, 'soglia_top10': round(soglia, 3),
        'origine': 'programma vulnerabilita_quartieri.py (cartella pioggia-e-caldo/scripts); confini dei quartieri semplificati di nil.geojson'}
json.dump({'meta': meta, 'q': rows}, open(os.path.join(OUT, 'vulnerabilita_quartieri.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
cols = ['i', 'n', 'sez', 'sezab', 'v', 'q10', 'eta', 'mezzi', 'amb', 'cal', 'pop', 'o80', 'p80']
w = csv.writer(open(os.path.join(OUT, 'vulnerabilita_quartieri.csv'), 'w', newline='', encoding='utf8'))
w.writerow(cols)
for r in rows: w.writerow(['' if r[c] is None else r[c] for c in cols])
print('scritti', os.path.join(OUT, 'vulnerabilita_quartieri.json'), os.path.getsize(os.path.join(OUT, 'vulnerabilita_quartieri.json')), 'byte')
