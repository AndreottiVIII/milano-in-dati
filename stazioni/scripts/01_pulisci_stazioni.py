"""Stazioni ferroviarie di Milano: passeggeri saliti 2015-2025 (Regione Lombardia / Trenord, CC0).
Legge raw/, scrive pulito/ e i file della pagina in docs/stazioni/data/.
Uso: python -I -X utf8 stazioni/scripts/01_pulisci_stazioni.py
Riprende da zero a ogni lancio (nessuno stato): si puo' rilanciare quando si vuole."""
import csv, json, os, re, sys, collections, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # .../milano-in-dati/stazioni
ROOT = os.path.dirname(BASE)                                                 # .../milano-in-dati
RAW = os.path.join(BASE, 'raw')
PUL = os.path.join(BASE, 'pulito')
OUT = os.path.join(ROOT, 'docs', 'stazioni', 'data')
for d in (PUL, OUT):
    os.makedirs(d, exist_ok=True)

ANNI = list(range(2015, 2026))

# ---------- nomi: i due file (2015-2023 e 2024-2025) chiamano le stesse stazioni in modi diversi ----------
CANON = {
    'MILANO AFFORI': 'Affori',
    'MILANO BOVISA POLITECNICO': 'Bovisa Politecnico', 'MILANO NORD BOVISA': 'Bovisa Politecnico',
    'MILANO BRUZZANO': 'Bruzzano', 'MILANO BRUZZANO PARCO NORD': 'Bruzzano',
    'MILANO CADORNA': 'Cadorna', 'MILANO NORD CADORNA': 'Cadorna',
    'MILANO CENTRALE': 'Centrale', 'MILANO CERTOSA': 'Certosa', 'MILANO DATEO': 'Dateo',
    'MILANO DOMODOSSOLA': 'Domodossola', 'MILANO NORD DOMODOSSOLA': 'Domodossola',
    'MILANO FORLANINI': 'Forlanini', 'MILANO GRECO PIRELLI': 'Greco Pirelli',
    'MILANO LAMBRATE': 'Lambrate', 'MILANO LANCETTI': 'Lancetti',
    'MILANO P. VENEZIA': 'Porta Venezia', 'MILANO PORTA VENEZIA': 'Porta Venezia',
    'MILANO P.G. PASS.': 'Porta Garibaldi (Passante)', 'MILANO PORTA GARIBALDI SOTTERRANEA': 'Porta Garibaldi (Passante)',
    'MILANO PORTA GARIBALDI': 'Porta Garibaldi (superficie)',
    'MILANO P.VITTORIA PASS.': 'Porta Vittoria', 'MILANO PORTA VITTORIA': 'Porta Vittoria',
    'MILANO PORTA GENOVA': 'Porta Genova', 'MILANO PORTA ROMANA': 'Porta Romana',
    'MILANO QUARTO OGGIARO': 'Quarto Oggiaro', 'MILANO REPUBBLICA': 'Repubblica',
    'MILANO ROGOREDO': 'Rogoredo', 'MILANO ROMOLO': 'Romolo',
    'MILANO S. CRISTOFORO': 'San Cristoforo', 'MILANO S.CRISTOFORO': 'San Cristoforo',
    "MILANO TIBALDI UNIVERSITA' BOCCONI": 'Tibaldi Bocconi', 'MILANO VILLAPIZZONE': 'Villapizzone',
}
# nome della fermata nell'orario Trenord (GTFS, CC BY 4.0, scheda 3z4k-mxz9) per le coordinate
GTFS = {
    'Affori': 'Milano Affori', 'Bovisa Politecnico': 'Milano Bovisa Politecnico', 'Bruzzano': 'Milano Bruzzano Parco Nord',
    'Cadorna': 'Milano Cadorna', 'Centrale': 'Milano Centrale', 'Certosa': 'Milano Certosa', 'Dateo': 'Milano Dateo',
    'Domodossola': 'Milano Domodossola', 'Forlanini': 'Milano Forlanini', 'Greco Pirelli': 'Milano Greco Pirelli',
    'Lambrate': 'Milano Lambrate', 'Lancetti': 'Milano Lancetti', 'Porta Venezia': 'Milano Porta Venezia',
    'Porta Garibaldi (Passante)': 'Milano Porta Garibaldi Passante', 'Porta Garibaldi (superficie)': 'Milano Porta Garibaldi',
    'Porta Vittoria': 'Milano Porta Vittoria', 'Porta Romana': 'Milano Scalo Romana', 'Quarto Oggiaro': 'Milano Quarto Oggiaro',
    'Repubblica': 'Milano Repubblica', 'Rogoredo': 'Milano Rogoredo', 'Romolo': 'Milano Romolo',
    'San Cristoforo': 'Milano S.Cristoforo', 'Tibaldi Bocconi': 'Milano Tibaldi - Bocconi', 'Villapizzone': 'Milano Villapizzone',
}
PORTA_GENOVA = (45.452378, 9.169606)   # fermata M2 omonima (ATM/AMAT, GTFS): la stazione non e' nell'orario Trenord


def gruppo(linea):
    l = linea.upper()
    if l.startswith('PASSANTE'):
        return 'Passante'
    if l.startswith('MILANO NORD'):
        return 'Ferrovie Nord'
    return 'Altre linee'


def a_int(v):
    v = (v or '').strip()
    return int(float(v)) if v not in ('', '-') else None


def tipo(t):
    t = t.strip().lower()
    return 'Feriale' if t.startswith('fer') else 'Sabato' if t.startswith('sab') else 'Festivo' if t.startswith('fes') else None


def mese(c):
    c = c.lower()
    return 11 if 'nov' in c else 7 if 'lug' in c else 5 if 'mag' in c else None


# ---------- 1. lettura e pulizia ----------
rows, scartate = [], collections.Counter()
nomi_visti = collections.defaultdict(set)
for f, ds in (('flussi_2015_2023_tutta_lombardia.csv', 'm2u2-frtq'), ('freq_tutta_lombardia.csv', 'ut63-s688')):
    for r in csv.DictReader(open(os.path.join(RAW, f), encoding='utf-8')):
        if not r['comune'].strip().lower().startswith('milano'):
            continue
        k = re.sub(r'\s+', ' ', r['stazione'].upper().strip())
        if k not in CANON:
            scartate[k] += 1
            continue
        nomi_visti[CANON[k]].add(k)
        t, m = tipo(r['tipo_giorno']), mese(r['campagna'])
        if t is None or m is None:
            scartate['tipo/mese:' + r['tipo_giorno'] + '/' + r['campagna']] += 1
            continue
        rows.append({'stazione': CANON[k], 'anno': int(r['anno']), 'mese': m, 'tipo_giorno': t,
                     'saliti_24h': a_int(r['saliti24h']), 'saliti_7_9': a_int(r['saliti7_9']),
                     'discesi_7_9': a_int(r['discesi7_9']), 'corse_24h': a_int(r['corse24h']),
                     'linea_fisica': r['linea_fisica'].strip(), 'scheda': ds})
if scartate:
    print('SCARTATE:', dict(scartate))
ctrl_nomi = sum(1 for v in nomi_visti.values() if len(v) > 1)
# unicita'
cnt = collections.Counter((r['stazione'], r['anno'], r['mese'], r['tipo_giorno']) for r in rows)
dup = {k: v for k, v in cnt.items() if v > 1}
print('righe Milano:', len(rows), '| duplicati:', len(dup))
assert not dup, dup
rows.sort(key=lambda r: (r['stazione'], r['anno'], r['mese'], r['tipo_giorno']))
with open(os.path.join(PUL, 'stazioni_milano_pulito.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['stazione', 'anno', 'mese_rilevazione', 'tipo_giorno', 'saliti_24h', 'saliti_7_9', 'discesi_7_9', 'corse_24h', 'linea_fisica', 'scheda'])
    for r in rows:
        w.writerow([r['stazione'], r['anno'], r['mese'], r['tipo_giorno'], r['saliti_24h'], r['saliti_7_9'], r['discesi_7_9'], r['corse_24h'], r['linea_fisica'], r['scheda']])

V = {(r['stazione'], r['anno'], r['mese'], r['tipo_giorno']): r for r in rows}


def val(s, a, m=11, t='Feriale', c='saliti_24h'):
    r = V.get((s, a, m, t))
    return r[c] if r else None


STAZ = sorted({r['stazione'] for r in rows})
LINEA = {}
for r in rows:
    LINEA.setdefault(r['stazione'], r['linea_fisica'])
print(len(STAZ), 'stazioni')

# ---------- 2. coordinate ----------
gt = {r['stop_name']: r for r in csv.DictReader(open(os.path.join(RAW, 'gtfs_trenord_fermate_milano.csv'), encoding='utf-8'))}
coord = {}
for s in STAZ:
    if s == 'Porta Genova':
        coord[s] = PORTA_GENOVA
    else:
        g = gt[GTFS[s]]
        coord[s] = (float(g['stop_lat']), float(g['stop_lon']))

# ---------- 3. serie novembre feriale ----------
def pct(a, b):
    return None if a in (None, 0) or b is None else round((b / a - 1) * 100, 1)

staz_out = []
for s in STAZ:
    ser = [val(s, a) for a in ANNI]
    s19, s20, s25 = val(s, 2019), val(s, 2020), val(s, 2025)
    sal79, des79 = val(s, 2019, c='saliti_7_9'), val(s, 2019, c='discesi_7_9')
    staz_out.append({
        'id': re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-'), 'nome': s, 'gruppo': gruppo(LINEA[s]), 'linea_fisica': LINEA[s],
        'lat': round(coord[s][0], 5), 'lon': round(coord[s][1], 5), 'nov': ser,
        's2019': s19, 's2020': s20, 's2025': s25, 'var25': pct(s19, s25),
        'p25': None if not s19 or s25 is None else round(s25 / s19 * 100, 1),
        'p20': None if not s19 or s20 is None else round(s20 / s19 * 100, 1),
        'sal79_2019': sal79, 'des79_2019': des79,
        'arr': round(des79 / sal79, 2) if sal79 else None,
        'sab2025': val(s, 2025, 11, 'Sabato'), 'fes2025': val(s, 2025, 11, 'Festivo'),
        'sab2024': val(s, 2024, 11, 'Sabato'), 'fes2024': val(s, 2024, 11, 'Festivo'),
        'mag2025': val(s, 2025, 5), 'mag2024': val(s, 2024, 5),
        'sal79_2025': val(s, 2025, c='saliti_7_9'), 'des79_2025': val(s, 2025, c='discesi_7_9'),
        'corse2025': val(s, 2025, c='corse_24h'), 'corse2019': val(s, 2019, c='corse_24h'),
    })
CONF = [x for x in staz_out if x['s2019'] and x['s2025'] is not None]   # le stazioni che esistono nel 2019 e nel 2025
print('confrontabili 2019-2025:', len(CONF), [x['nome'] for x in staz_out if x not in CONF])

# totale (le stesse stazioni di tutti gli anni: senza Tibaldi, aperta dopo)
STESSE = [x['nome'] for x in CONF]
tot = []
for i, a in enumerate(ANNI):
    tot.append(sum(val(s, a) or 0 for s in STESSE))
print('totale', dict(zip(ANNI, tot)))
t19, t20, t25 = tot[ANNI.index(2019)], tot[ANNI.index(2020)], tot[ANNI.index(2025)]

# ---------- 4. controlli ----------
ctrl = {'righe_milano': len(rows), 'stazioni_nome_diverso_tra_le_due_schede': 0}
# controllo con il numero trovato in esplorazione
cad = [x for x in staz_out if x['nome'] == 'Cadorna'][0]
ctrl['cadorna'] = {'2019': cad['s2019'], '2020': cad['s2020'], '2025': cad['s2025'], 'var': cad['var25']}
assert (cad['s2019'], cad['s2025']) == (48360, 35190), cad
ctrl['stazioni_nome_diverso_tra_le_due_schede'] = ctrl_nomi
# stagionalita': maggio contro novembre (2024, 2025) sullo stesso gruppo di stazioni
for a in (2024, 2025):
    n = sum(val(s, a, 11) or 0 for s in STESSE); m = sum(val(s, a, 5) or 0 for s in STESSE)
    ctrl['nov_su_mag_%d' % a] = {'novembre': n, 'maggio': m, 'pct': round((n / m - 1) * 100, 1)}
# distanza tra le coordinate della scheda e quelle dell'orario
ctrl['coordinate_scheda_fuori_posto'] = []
sch = {}
for r in csv.DictReader(open(os.path.join(RAW, 'freq_tutta_lombardia.csv'), encoding='utf-8')):
    if r['comune'].lower().startswith('milano') and r['campagna'] == 'c2025Novembre' and r['tipo_giorno'] == 'Feriale':
        m = re.search(r'POINT \(([\d.]+) ([\d.]+)\)', r['location'])
        if m:
            sch[CANON[re.sub(r'\s+', ' ', r['stazione'].upper().strip())]] = (float(m.group(2)), float(m.group(1)))
import math
for s, (la, lo) in sch.items():
    d = math.hypot((la - coord[s][0]) * 111.2, (lo - coord[s][1]) * 111.2 * math.cos(math.radians(45.47)))
    if d > 0.3:
        ctrl['coordinate_scheda_fuori_posto'].append([s, round(d, 2)])
print('coordinate scheda a piu di 300 m da quelle dell orario:', ctrl['coordinate_scheda_fuori_posto'])

# legame tra "dove si arriva al mattino" (2019) e la ripresa 2025/2019: la prova di metodo sta nelle note, non in un grafico
def _corr(a, b):
    n = len(a); ma = sum(a) / n; mb = sum(b) / n
    return sum((i - ma) * (j - mb) for i, j in zip(a, b)) / math.sqrt(sum((i - ma) ** 2 for i in a) * sum((j - mb) ** 2 for j in b))
def _rk(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v)
    for k, i in enumerate(o):
        r[i] = k
    return r
_c = [x for x in staz_out if x['p25'] is not None and x['arr']]
ctrl['legame_arrivi_ripresa'] = {'n': len(_c), 'pearson': round(_corr([x['arr'] for x in _c], [x['p25'] for x in _c]), 2),
                                 'spearman': round(_corr(_rk([x['arr'] for x in _c]), _rk([x['p25'] for x in _c])), 2)}
print(ctrl['legame_arrivi_ripresa'])

# ---------- 5. gruppi ----------
gr = {}
for x in CONF:
    g = gr.setdefault(x['gruppo'], {'n': 0, 's2019': 0, 's2025': 0})
    g['n'] += 1; g['s2019'] += x['s2019']; g['s2025'] += x['s2025']
for g in gr.values():
    g['var'] = pct(g['s2019'], g['s2025'])
print('gruppi', gr)

# ---------- 6. mappa: le due Garibaldi vicinissime diventano un punto ----------
def km_duomo(la, lo):
    return round(math.hypot((la - 45.4642) * 111.2, (lo - 9.1900) * 111.2 * math.cos(math.radians(45.46))), 1)

mappa = []
for x in staz_out:
    if x['nome'].startswith('Porta Garibaldi'):
        continue
    mappa.append({'id': x['id'], 'nome': x['nome'], 'parti': [x['nome']], 'lat': x['lat'], 'lon': x['lon'],
                  's2019': x['s2019'], 's2025': x['s2025'], 'var': x['var25'], 'km_duomo': km_duomo(x['lat'], x['lon'])})
gs = [x for x in staz_out if x['nome'].startswith('Porta Garibaldi')]
ga19, ga25 = sum(x['s2019'] for x in gs), sum(x['s2025'] for x in gs)
mappa.append({'id': 'porta-garibaldi', 'nome': 'Porta Garibaldi', 'parti': [x['nome'] for x in gs],
              'lat': round(sum(x['lat'] for x in gs) / 2, 5), 'lon': round(sum(x['lon'] for x in gs) / 2, 5),
              's2019': ga19, 's2025': ga25, 'var': pct(ga19, ga25),
              'km_duomo': km_duomo(sum(x['lat'] for x in gs) / 2, sum(x['lon'] for x in gs) / 2)})
mappa.sort(key=lambda m: -(m['s2025'] or 0))

# ---------- 7. treni e metro ----------
met = json.load(open(os.path.join(RAW, 'riepilogo_metro_copia.json'), encoding='utf-8'))
pm = {r['anno']: r['totale'] for r in met['linee_anno']}                 # milioni di passeggeri, intera rete, anno
base_m = pm[2019]
base_t = t19
tm = []
for a in range(2016, 2026):
    tm.append({'anno': a, 'metro_mln': pm[a], 'metro_idx': round(pm[a] / base_m * 100, 1),
               'treni_saliti': tot[ANNI.index(a)], 'treni_idx': round(tot[ANNI.index(a)] / base_t * 100, 1)})

# ---------- 8. linee S ----------
lin = {}
for r in csv.DictReader(open(os.path.join(RAW, 'freq_linee.csv'), encoding='utf-8')):
    if r['tipo_giorno'] != 'Feriale':
        continue
    lin.setdefault(r['n_linea'], {'nome': r['linea']})[r['campagna']] = (int(r['viaggiatori']), int(r['n_corse']))
SEL = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'S11', 'S12', 'S13']
linee = []
for n in SEL:
    d = lin[n]
    a, b = d['c2024Novembre'], d['c2025Novembre']
    mg = d['c2025Maggio']
    linee.append({'n': n, 'nome': re.sub(r'^S\d+\s*', '', d['nome']), 'v2024': a[0], 'v2025': b[0], 'var': pct(a[0], b[0]),
                  'corse2024': a[1], 'corse2025': b[1], 'mag2024': d['c2024Maggio'][0], 'mag2025': mg[0],
                  'passante': 'Passante' in d['nome']})
linee.sort(key=lambda l: -l['v2025'])
for l in linee:
    print(l['n'], l['v2024'], l['v2025'], l['var'], 'corse', l['corse2024'], l['corse2025'], 'maggio', l['mag2024'], l['mag2025'])

# ---------- 9. numeri della pagina ----------
sopra = [x['nome'] for x in CONF if x['s2025'] > x['s2019']]
sotto80 = [x['nome'] for x in CONF if x['p25'] < 80]
grandi = [x for x in CONF if x['s2019'] >= 10000]
grandi_ord = sorted(grandi, key=lambda x: x['p25'])
cres_linee = [l for l in linee if l['v2024'] >= 10000]
best_l = max(cres_linee, key=lambda l: l['var'])
weekend = {
    'sab_su_fer': round(sum(x['sab2025'] for x in CONF) / sum(x['s2025'] for x in CONF) * 100, 1),
    'fes_su_fer': round(sum(x['fes2025'] for x in CONF) / sum(x['s2025'] for x in CONF) * 100, 1),
}
pend = json.load(open(os.path.join(RAW, 'riepilogo_pendolari_copia.json'), encoding='utf-8'))
m4 = sum(1 for st in met['stazioni'] if 'M4' in st['l'])
numeri = {
    'metro_stazioni_m4': m4, 'pendolari_entrano_2021': int(round(pend['totali']['2021']['entra'], -4)),
    'tot2019': t19, 'tot2020': t20, 'tot2025': t25, 'tot_var25': round((t25 / t19 - 1) * 100, 2), 'tot_var20': pct(t19, t20),
    'n_confrontabili': len(CONF), 'sopra_2019': sopra, 'sotto_80': sotto80,
    'metro_var25': pct(pm[2019], pm[2025]), 'metro2019': pm[2019], 'metro2025': pm[2025],
    'grandi_peggiore': [grandi_ord[0]['nome'], grandi_ord[0]['p25'], grandi_ord[0]['var25']],
    'grandi_migliore': [grandi_ord[-1]['nome'], grandi_ord[-1]['p25'], grandi_ord[-1]['var25']],
    'linea_che_cresce': [best_l['n'], best_l['v2024'], best_l['v2025'], best_l['var']],
    'weekend': weekend, 'gruppi': gr,
    'piu_usata_2025': max(CONF, key=lambda x: x['s2025'])['nome'],
    'treni_al_giorno_2019': sum(x['corse2019'] for x in CONF), 'treni_al_giorno_2025': sum(x['corse2025'] for x in CONF),
}
print(json.dumps(numeri, ensure_ascii=False, indent=1))

# ---------- 10. scrittura ----------
meta = {
    'generato': datetime.date.today().isoformat(), 'anni': ANNI,
    'fonti': {
        'stazioni_2015_2023': {'scheda': 'm2u2-frtq', 'titolo': 'Flussi Stazioni Ferroviarie', 'link': 'https://www.dati.lombardia.it/d/m2u2-frtq', 'licenza': 'CC0'},
        'stazioni_2024_2025': {'scheda': 'ut63-s688', 'titolo': 'Frequentazione delle stazioni del servizio ferroviario regionale', 'link': 'https://www.dati.lombardia.it/d/ut63-s688', 'licenza': 'CC0'},
        'linee_2024_2025': {'scheda': 'dpns-ehdj', 'titolo': 'Dati di frequentazione delle linee del servizio ferroviario regionale', 'link': 'https://www.dati.lombardia.it/d/dpns-ehdj', 'licenza': 'CC0'},
        'coordinate': {'scheda': '3z4k-mxz9', 'titolo': 'Orario Ferroviario Regionale GTFS (Trenord)', 'link': 'https://www.dati.lombardia.it/d/3z4k-mxz9', 'licenza': 'CC BY 4.0'},
    },
}
out = {'meta': meta, 'stazioni': staz_out, 'totale': {'anni': ANNI, 'saliti': tot, 'stazioni': STESSE},
       'mappa': mappa, 'treni_metro': tm, 'linee': linee, 'numeri': numeri, 'controlli': ctrl}
json.dump(out, open(os.path.join(OUT, 'riepilogo.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


def num(v, dec=None):
    if v is None:
        return ''
    return ('%.1f' % v).replace('.', ',') if dec else str(v)

# i file da scaricare: punto e virgola, punto per i decimali
with open(os.path.join(OUT, 'stazioni_novembre_feriale_2015_2025.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['stazione', 'gruppo_linea'] + ANNI)
    for x in sorted(staz_out, key=lambda x: -(x['s2025'] or 0)):
        w.writerow([x['nome'], x['gruppo']] + ['' if v is None else v for v in x['nov']])
with open(os.path.join(OUT, 'stazioni_2019_2025.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['stazione', 'gruppo_linea', 'saliti_2019', 'saliti_2020', 'saliti_2025', 'variazione_2025_su_2019_pct', 'saliti_sabato_2025', 'saliti_festivo_2025', 'latitudine', 'longitudine'])
    for x in sorted(staz_out, key=lambda x: -(x['s2025'] or 0)):
        w.writerow([x['nome'], x['gruppo'], '' if x['s2019'] is None else x['s2019'], '' if x['s2020'] is None else x['s2020'], x['s2025'],
                    '' if x['var25'] is None else x['var25'], x['sab2025'], x['fes2025'], x['lat'], x['lon']])
with open(os.path.join(OUT, 'treni_e_metro_indice.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['anno', 'treni_saliti_24_stazioni_nov_feriale', 'treni_indice_2019_100', 'metro_passeggeri_mln_anno', 'metro_indice_2019_100'])
    for r in tm:
        w.writerow([r['anno'], r['treni_saliti'], r['treni_idx'], r['metro_mln'], r['metro_idx']])
with open(os.path.join(OUT, 'linee_s_2024_2025.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['linea', 'percorso', 'viaggiatori_nov_2024', 'viaggiatori_nov_2025', 'variazione_pct', 'corse_nov_2024', 'corse_nov_2025'])
    for l in linee:
        w.writerow([l['n'], l['nome'], l['v2024'], l['v2025'], l['var'], l['corse2024'], l['corse2025']])
for f in sorted(os.listdir(OUT)):
    print(f, os.path.getsize(os.path.join(OUT, f)), 'byte')
