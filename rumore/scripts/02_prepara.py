"""Prepara i file della pagina "Il rumore di Milano" in docs/rumore/data/.
Uso: python -I -X utf8 02_prepara.py        (prima 01_scarica.py)

Letture:
 1. PDF del Piano d'azione 2024 (Regione Lombardia): tabelle 10-15, persone per fascia di Lden e Lnight, anno di
    riferimento 2021, agglomerato Milano-Monza. Le tabelle si leggono dal testo del PDF e si controllano:
    ogni tabella deve sommare a 2.312.197 abitanti.
 2. EEA, file Excel della figura sul rumore stradale nelle citta' europee (foglio "Map Data", 437 agglomerati).
 3. Comune di Milano, controlli sul rumore (ds1678, CC BY).
 4. Comune di Milano, classificazione acustica 2025 (CC BY 4.0), incrociata con i 88 quartieri (NIL).
Scrive CSV e un riepilogo.json con tutti i numeri della pagina.
"""
import csv, glob, json, os, re, sys
import openpyxl, pypdf
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform
from shapely.strtree import STRtree
from shapely.validation import make_valid

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))       # .../rumore
ROOT = os.path.dirname(R)
OUT = os.path.join(ROOT, 'docs', 'rumore', 'data')
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(R, 'pulito'), exist_ok=True)
CTRL = {}   # controlli eseguiti, finiscono nel riepilogo


def scrivi_csv(nome, intestazione, righe):
    for d in (OUT,):
        with open(os.path.join(d, nome), 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter=';')
            w.writerow(intestazione)
            for r in righe:
                w.writerow([('%s' % x).replace('.', ',') if isinstance(x, float) else x for x in r])


# ---------------------------------------------------------------- 1. PDF
pdf = pypdf.PdfReader(os.path.join(R, 'raw', 'regione', 'piano_azione_00045.pdf'))
testo = '\n'.join((pdf.pages[i].extract_text() or '') for i in (23, 24))   # pagine 24 e 25
num = lambda s: int(s.replace('.', ''))
BLOCCHI = {10: 'strade_tutte', 11: 'strade_principali', 12: 'industria', 13: 'ferrovie', 14: 'aeroporto', 15: 'tutte'}
tab = {}
corrente = None
for riga in testo.splitlines():
    m = re.match(r'Tabella (\d+) ', riga)
    if m:
        corrente = BLOCCHI.get(int(m.group(1)))
        if corrente and not corrente in tab:
            tab[corrente] = {'lden': [], 'lnight': []}
        continue
    if corrente is None or corrente not in tab:
        continue
    m = re.match(r'(Lden\w+)\s+([\d.]+)(?:\s+(Lnight\w+)\s+([\d.]+))?\s*$', riga.strip())
    if m:
        tab[corrente]['lden'].append(num(m.group(2)))
        if m.group(4):
            tab[corrente]['lnight'].append(num(m.group(4)))
POP = 2312197
for k, v in tab.items():
    assert len(v['lden']) == 9 and len(v['lnight']) == 8, (k, v)
    assert abs(sum(v['lden']) - POP) <= 5 and abs(sum(v['lnight']) - POP) <= 5, (k, sum(v['lden']), sum(v['lnight']))
CTRL['tabelle_pdf_somme_ok'] = True
LD = ['<40', '40-44', '45-49', '50-54', '55-59', '60-64', '65-69', '70-74', '≥75']
LN = ['<40', '40-44', '45-49', '50-54', '55-59', '60-64', '65-69', '≥70']
t = tab['tutte']
scrivi_csv('persone_per_fascia_2021.csv', ['fonte', 'indicatore', 'fascia_dB', 'persone'],
           [(k, 'Lden', LD[i], v) for k, tt in tab.items() for i, v in enumerate(tt['lden'])] +
           [(k, 'Lnight', LN[i], v) for k, tt in tab.items() for i, v in enumerate(tt['lnight'])])
sopra = lambda L, i0: sum(L[i0:])
giorno55 = sopra(t['lden'], 4)        # Lden >= 55
notte50 = sopra(t['lnight'], 3)       # Lnight >= 50
giorno65 = sopra(t['lden'], 6)        # Lden >= 65
notte55 = sopra(t['lnight'], 4)
notte60 = sopra(t['lnight'], 5)
assert abs(giorno55 / POP * 100 - 47.6) < 0.1 and abs(notte50 / POP * 100 - 38.4) < 0.1   # come scrive il Piano
FONTI = [('Strade', 'strade_tutte'), ('Ferrovie', 'ferrovie'), ('Aeroporto', 'aeroporto'), ('Industria', 'industria')]
fonti = []
for nome, k in FONTI:
    g = sopra(tab[k]['lden'], 4); n = sopra(tab[k]['lnight'], 3)
    fonti.append({'n': nome, 'g': g, 'gp': g / POP * 100, 'nn': n, 'np': n / POP * 100})
scrivi_csv('fonti_2021.csv', ['sorgente', 'persone_Lden_55_e_oltre', 'percento', 'persone_Lnight_50_e_oltre', 'percento_notte'],
           [('Tutte insieme', giorno55, round(giorno55 / POP * 100, 1), notte50, round(notte50 / POP * 100, 1))] +
           [(f['n'], f['g'], round(f['gp'], 1), f['nn'], round(f['np'], 1)) for f in fonti])
# strade: soglia OMS di notte (45 dB): la fascia 45-49 e' tutta sopra la soglia
strade_notte45 = sopra(tab['strade_tutte']['lnight'], 2)
strade_giorno_50_54 = tab['strade_tutte']['lden'][3]

# 2017: nel documento ci sono solo le due percentuali (55% e 46%), citate dal Piano come risultati del ciclo precedente
ANNI = {'giorno': {'2017': 55.0, '2021': round(giorno55 / POP * 100, 1)}, 'notte': {'2017': 46.0, '2021': round(notte50 / POP * 100, 1)}}
scrivi_csv('anni_2017_2021.csv', ['indicatore', 'soglia', 'percento_2017', 'percento_2021'],
           [('Lden', '55 dB e oltre', 55, ANNI['giorno']['2021']), ('Lnight', '50 dB e oltre', 46, ANNI['notte']['2021'])])

# ---------------------------------------------------------------- 2. EEA: agglomerati europei, rumore stradale
wb = openpyxl.load_workbook(os.path.join(R, 'raw', 'eea', 'mappa_ue', 'estratto', 'Map-package', 'FIG2-287892-TERM005-v2-Data.xlsx'), read_only=True)
righe = list(wb['Map Data'].iter_rows(values_only=True))
IT_NOMI = {'Paris': 'Parigi', 'Berlin': 'Berlino', 'Madrid': 'Madrid', 'Rome': 'Roma', 'Amsterdam': 'Amsterdam', 'Milan-Monza': 'Milano e Monza',
           'Budapest': 'Budapest', 'Bucharest': 'Bucarest', 'Vienna': 'Vienna', 'Marseille': 'Marsiglia', 'Hamburg': 'Amburgo',
           'Warsaw': 'Varsavia', 'Barcelona': 'Barcellona', 'Dublin': 'Dublino', 'Munich': 'Monaco di Baviera', 'Prague': 'Praga',
           'Zurich': 'Zurigo', 'The Hague': "L'Aia", 'Lyon': 'Lione', 'Rotterdam': 'Rotterdam', 'Turin': 'Torino', 'Sofia': 'Sofia',
           'Copenhagen': 'Copenaghen', 'Brussels': 'Bruxelles', 'Lille': 'Lille', 'Oslo': 'Oslo', 'Cologne': 'Colonia',
           'Naples': 'Napoli', 'Genoa': 'Genova', 'Florence': 'Firenze', 'Bologna': 'Bologna'}
paesi = {}
for r in righe[1:]:
    nome, paese, abit = r[0], r[2], r[5]
    f55, f60, f65, f70, f75 = r[7:12]
    if None in (f55, f60, f65, f70, f75) or not abit:
        continue   # agglomerato senza dati sul rumore stradale
    tot = f55 + f60 + f65 + f70 + f75
    paesi[nome] = paese
    r_ = {'nome': nome, 'paese': paese, 'abitanti': abit, 'sopra55': tot, 'pct': tot / abit * 100,
          'stimato': (r[13] not in ('No', None, '')), 'fonte': r[16], 'aggiornato': r[16] == 'RN3_update_241118'}
    paesi[nome] = r_
tutte_eea = sorted(paesi.values(), key=lambda x: -x['pct'])
scrivi_csv('agglomerati_europei_strade_2022.csv', ['agglomerato', 'paese', 'abitanti', 'persone_Lden_55_e_oltre_strade', 'percento', 'stimato_da_EEA', 'dato_piu_vecchio'],
           [(x['nome'], x['paese'] or '', x['abitanti'], x['sopra55'], round(x['pct'], 1), 'si' if x['stimato'] else 'no', 'no' if x['aggiornato'] else 'si')
            for x in tutte_eea])
grandi = [x for x in paesi.values() if x['abitanti'] >= 1_000_000 or x['nome'] in ('Naples', 'Genoa', 'Florence', 'Bologna')]
grandi.sort(key=lambda x: -x['pct'])
for x in grandi:
    x['it'] = IT_NOMI[x['nome']]
mil = paesi['Milan-Monza']
assert mil['sopra55'] == sopra(tab['strade_tutte']['lden'], 4), 'il dato EEA di Milano deve coincidere con il Piano'
CTRL['eea_milano_uguale_al_piano'] = True
posto_milano = [x['nome'] for x in grandi].index('Milan-Monza') + 1
n_mln = len([x for x in grandi if x['abitanti'] >= 1_000_000])
mln = sorted([x for x in grandi if x['abitanti'] >= 1_000_000], key=lambda x: -x['pct'])
posto_mln = [x['nome'] for x in mln].index('Milan-Monza') + 1
CITTA = [{'n': x['it'], 'ab': x['abitanti'], 'p': round(x['pct'], 1), 'it': x['paese'] == 'IT' or x['nome'] == 'Milan-Monza',
          'mi': x['nome'] == 'Milan-Monza', 'st': x['stimato'], 'vec': not x['aggiornato']} for x in grandi]
for c, x in zip(CITTA, grandi):
    c['paese'] = x['paese']
    c['it'] = c['paese'] == 'IT'

# ---------------------------------------------------------------- 3. controlli del Comune
ctr = {}
for r in csv.DictReader(open(os.path.join(R, 'raw', 'comune', 'ds1678.csv'), encoding='utf-8'), delimiter=';'):
    if r['inquinanti_acustico_tipologia'].startswith('Attività di servizio'):
        ctr.setdefault(int(r['anno']), {})[r['inquinanti_acustico_indicatore']] = int(r['valore'])
CONTROLLI = [{'a': a, 'c': v['Controlli effettuati'], 's': v['Superamenti del limite']} for a, v in sorted(ctr.items())]
scrivi_csv('controlli_locali_2012_2024.csv', ['anno', 'controlli', 'con_superamento'], [(x['a'], x['c'], x['s']) for x in CONTROLLI])
altre = {}
for r in csv.DictReader(open(os.path.join(R, 'raw', 'comune', 'ds1678.csv'), encoding='utf-8'), delimiter=';'):
    if r['inquinanti_acustico_indicatore'] == 'Controlli effettuati' and not r['inquinanti_acustico_tipologia'].startswith('Attività di servizio'):
        altre[int(r['anno'])] = altre.get(int(r['anno']), 0) + int(r['valore'])
tot_c = sum(x['c'] for x in CONTROLLI); tot_s = sum(x['s'] for x in CONTROLLI)

# ---------------------------------------------------------------- 4. classificazione acustica per quartiere
nil = json.load(open(os.path.join(ROOT, 'docs', 'alberi', 'data', 'nil.geojson'), encoding='utf-8'))
proj = Transformer.from_crs(4326, 32632, always_xy=True).transform
quartieri = [(f['properties']['i'], f['properties']['n'], make_valid(transform(proj, shape(f['geometry'])))) for f in nil['features']]
poligoni, classi = [], []
for fn in sorted(glob.glob(os.path.join(R, 'raw', 'comune', 'classif_*.geojson'))):
    for f in json.load(open(fn, encoding='utf-8'))['features']:
        poligoni.append(make_valid(transform(proj, shape(f['geometry']))))
        classi.append(f['properties']['CLASSE_ACU'])
assert len(poligoni) == 8828
albero = STRtree(poligoni)
QUART = []
tot_cl = [0.0] * 7
for i, n, g in quartieri:
    sh = [0.0] * 7
    for j in albero.query(g):
        a = g.intersection(poligoni[j]).area
        sh[classi[j]] += a
    s = sum(sh)
    for c in range(1, 7):
        tot_cl[c] += sh[c]
    QUART.append({'i': i, 'n': n, 'km2': round(g.area / 1e6, 2), 'copertura': round(s / g.area, 4), 'q': [round(sh[c] / s * 100, 1) for c in range(1, 7)]})
S = sum(tot_cl)
CITTA_CL = [round(tot_cl[c] / S * 100, 1) for c in range(1, 7)]
for q in QUART:
    q['iv'] = round(sum(q['q'][3:]), 1)          # classe IV, V, VI
    q['bassa'] = round(sum(q['q'][:2]), 1)       # classe I, II
scrivi_csv('quartieri_classi_acustiche_2025.csv', ['id_quartiere', 'quartiere', 'km2', 'pct_classe_I', 'pct_classe_II', 'pct_classe_III', 'pct_classe_IV', 'pct_classe_V', 'pct_classe_VI', 'pct_classe_IV_o_piu'],
           [(q['i'], q['n'], q['km2']) + tuple(q['q']) + (q['iv'],) for q in QUART])
CTRL['copertura_minima_quartieri'] = min(q['copertura'] for q in QUART)

# ---------------------------------------------------------------- scala dei decibel (OMS, 6/3/2026) e soglie
SCALA = [(30, 'Sussurro'), (40, 'Biblioteca'), (60, 'Conversazione normale'), (80, 'Campanello'), (85, "Traffico pesante (dentro un'auto)"),
         (90, 'Conversazione urlata'), (95, 'Moto'), (100, 'Asciugacapelli'), (105, 'Clacson a 5 metri'), (110, 'Urlo in un orecchio'),
         (120, 'Vicino a una sirena'), (130, 'Martello pneumatico'), (140, 'Aereo che decolla')]
scrivi_csv('scala_decibel_oms.csv', ['decibel', 'esempio'], SCALA)

# ---------------------------------------------------------------- riepilogo
riep = {
    'meta': {'popolazione': POP, 'anno_riferimento': 2021, 'sistema': 'Milano, Monza e comuni contigui'},
    'lden': {'fasce': LD, 'tutte': t['lden'], 'strade': tab['strade_tutte']['lden']},
    'lnight': {'fasce': LN, 'tutte': t['lnight'], 'strade': tab['strade_tutte']['lnight']},
    'numeri': {
        'giorno55': giorno55, 'giorno55_pct': giorno55 / POP * 100, 'notte50': notte50, 'notte50_pct': notte50 / POP * 100,
        'giorno65': giorno65, 'giorno65_pct': giorno65 / POP * 100, 'notte55': notte55, 'notte55_pct': notte55 / POP * 100,
        'notte60': notte60, 'notte60_pct': notte60 / POP * 100,
        'strade_notte45': strade_notte45, 'strade_notte45_pct': strade_notte45 / POP * 100, 'strade_giorno_50_54': strade_giorno_50_54,
        'sotto40_notte': t['lnight'][0], 'sotto40_notte_pct': t['lnight'][0] / POP * 100,
        'edifici_scolastici_55': 677 + 937 + 846 + 398 + 44, 'edifici_scolastici_tot': 9230,
        'edifici_ospedalieri_55': 204 + 233 + 239 + 130 + 15, 'edifici_ospedalieri_tot': 3336,
    },
    'anni': ANNI,
    'fonti': fonti,
    'citta': CITTA,
    'citta_n': {'milano_posto_tra_grandi': posto_mln, 'n_grandi': n_mln, 'milano_pct': round(mil['pct'], 1), 'n_agglomerati': len(tutte_eea),
                'milano_posto_tutti': [x['nome'] for x in tutte_eea].index('Milan-Monza') + 1},
    'controlli': {'anni': CONTROLLI, 'tot_controlli': tot_c, 'tot_superamenti': tot_s, 'altre_fonti_per_anno': altre},
    'quartieri': QUART,
    'citta_classi': CITTA_CL,
    'scala': SCALA,
    'controlli_eseguiti': CTRL,
}
with open(os.path.join(OUT, 'riepilogo.json'), 'w', encoding='utf-8') as f:
    json.dump(riep, f, ensure_ascii=False, separators=(',', ':'))
shutil_target = os.path.join(R, 'pulito', 'riepilogo.json')
with open(shutil_target, 'w', encoding='utf-8') as f:
    json.dump(riep, f, ensure_ascii=False, indent=1)
print('ok', {k: round(v, 1) if isinstance(v, float) else v for k, v in riep['numeri'].items()})
print('Milano tra le grandi: %d su %d (%.1f%%)' % (posto_mln, n_mln, mil['pct']), '| su tutti', riep['citta_n']['milano_posto_tutti'], 'di', len(tutte_eea))
print('classi citta', CITTA_CL)
for f in sorted(os.listdir(OUT)):
    print(f, os.path.getsize(os.path.join(OUT, f)))
