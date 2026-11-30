"""Droghe nelle acque di scarico: elabora i dati EUDA / SCORE e scrive i file del capitolo "Cosa dicono le fogne".
Uso: python -I -X utf8 04_droghe_euda.py <cartella_filone> <cartella_docs_pagina>
  <cartella_filone>      = ...\\milano-in-dati\\fogne-depurazione   (legge raw/euda/ww-data-long-2024-03-20.csv)
  <cartella_docs_pagina> = ...\\milano-in-dati\\docs\\fogne         (scrive data/droghe*.csv e data/droghe.json)

Fonte: Agenzia europea per le droghe (EUDA) e rete SCORE (per Milano: Istituto Mario Negri),
"Drugs in municipal wastewater in Europe - source data", pubblicata il 20/3/2024 (anni 2011-2023).
https://www.euda.europa.eu/data/drugs-municipal-wastewater-europe-source-data_en
Riuso: libero citando EMCDDA/EUDA e SCORE.
Unita' (standard della rete, non scritta nel file): mg di residuo al giorno ogni 1.000 abitanti.
Feriali = media di martedi, mercoledi, giovedi; fine settimana = media di venerdi, sabato, domenica, lunedi
(definizione della pagina EUDA). Valori sotto il limite di misura sono scritti 0 dalla fonte.
Il file e' trattato come dato non fidato: solo csv, nessun codice eseguito. Riprende da zero a ogni lancio (e' veloce).
"""
import csv, json, pathlib, statistics, sys

F = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]) / 'data'
OUT.mkdir(parents=True, exist_ok=True)
SRC = F / 'raw' / 'euda' / 'ww-data-long-2024-03-20.csv'

GIORNI = ['Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'Monday', 'Tuesday']  # ordine delle colonne nel file
SOST = [('cocaine', 'Cocaina', 'benzoilecgonina'), ('cannabis', 'Cannabis', 'THC-COOH'), ('MDMA', 'MDMA', 'MDMA'),
        ('amphetamine', 'Anfetamina', 'anfetamina'), ('methamphetamine', 'Metanfetamina', 'metanfetamina'),
        ('ketamine', 'Ketamina', 'ketamina')]
NON_EUROPA = {'BR', 'US', 'CL', 'AU', 'NZ', 'KR'}  # il file contiene anche citta' fuori Europa
# nomi italiani delle citta' mostrate nel grafico (id del sito -> nome)
IT = {'BE002': 'Anversa', 'NL001': 'Amsterdam', 'CH008': 'Zurigo', 'ES001': 'Barcellona', 'FR005': 'Parigi',
      'BE005': 'Bruxelles', 'HR001': 'Zagabria', 'CZ007': 'Praga', 'AT017': 'Vienna', 'IT001': 'Bolzano',
      'IT002': 'Milano', 'DE026': 'Monaco di Baviera', 'FI002': 'Helsinki', 'GR001': 'Atene'}


def num(s):
    s = (s or '').strip()
    return float(s) if s != '' else None


def r2(x):
    return None if x is None else round(x, 2)


rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
print('righe lette:', len(rows))
for r in rows:
    r['Year'] = int(r['Year'])

# ---------- Milano e Bolzano, tutte le sostanze, tutti gli anni
def serie(sid):
    out = {}
    for r in rows:
        if r['Site ID'] != sid:
            continue
        out.setdefault(r['Metabolite'], {})[r['Year']] = {
            'g': r2(num(r['Daily mean'])), 'f': r2(num(r['Weekday mean'])), 'w': r2(num(r['Weekend mean'])),
            'd': [r2(num(r[g])) for g in GIORNI]}
    return out


MI = serie('IT002'); BZ = serie('IT001')

# ---------- cocaina: quante citta' ogni anno e posto di Milano (solo a parita' di anno)
coc = {}
for r in rows:
    if r['Metabolite'] == 'cocaine' and num(r['Daily mean']) is not None:
        coc.setdefault(r['Year'], []).append((num(r['Daily mean']), r['Site ID'], r['Country']))
n_citta, posto, posto_eu, n_eu = {}, {}, {}, {}
for y, v in sorted(coc.items()):
    v.sort(reverse=True)
    n_citta[y] = len(v)
    posto[y] = [i + 1 for i, x in enumerate(v) if x[1] == 'IT002'][0]
    ve = [x for x in v if x[2] not in NON_EUROPA]
    n_eu[y] = len(ve)
    posto_eu[y] = [i + 1 for i, x in enumerate(ve) if x[1] == 'IT002'][0]
print('citta per anno:', n_citta)
print('posto di Milano (tutte):', posto)
print('posto di Milano (solo Europa):', posto_eu, n_eu)

# ---------- 2023: tutte le citta', tutte le sostanze
c23 = []
for r in rows:
    if r['Year'] != 2023:
        continue
    c23.append({'sostanza': r['Metabolite'], 'id': r['Site ID'], 'paese': r['Country'], 'citta': r['City'],
                'g': r2(num(r['Daily mean'])), 'f': r2(num(r['Weekday mean'])), 'w': r2(num(r['Weekend mean']))})

cocaina23 = sorted([x for x in c23 if x['sostanza'] == 'cocaine' and x['g'] is not None], key=lambda x: -x['g'])
eu = [x for x in cocaina23 if x['paese'] not in NON_EUROPA]
for i, x in enumerate(cocaina23):
    x['posto'] = i + 1
for i, x in enumerate(eu):
    x['posto_europa'] = i + 1
med_all = statistics.median([x['g'] for x in cocaina23]); med_eu = statistics.median([x['g'] for x in eu])

# ---------- confronto 2022-2023 sulle stesse citta' (perche' Milano scende in classifica)
d22 = {r['Site ID']: num(r['Daily mean']) for r in rows if r['Metabolite'] == 'cocaine' and r['Year'] == 2022}
d23 = {r['Site ID']: num(r['Daily mean']) for r in rows if r['Metabolite'] == 'cocaine' and r['Year'] == 2023}
rap = [d23[s] / d22[s] for s in d23 if s in d22 and d22[s] and d23[s] is not None]
d18 = {r['Site ID']: num(r['Daily mean']) for r in rows if r['Metabolite'] == 'cocaine' and r['Year'] == 2018}
d19 = {r['Site ID']: num(r['Daily mean']) for r in rows if r['Metabolite'] == 'cocaine' and r['Year'] == 2019}
rap1819 = [d19[s] / d18[s] for s in d19 if s in d18 and d18[s]]

mc = MI['cocaine']
riep = {
    'cocaina_2015': mc[2015]['g'], 'cocaina_2023': mc[2023]['g'],
    'variazione_2015_2023_pct': r2((mc[2023]['g'] / mc[2015]['g'] - 1) * 100),
    'anno_massimo': max(mc, key=lambda a: mc[a]['g']), 'massimo': max(v['g'] for v in mc.values()),
    'feriali_2023': mc[2023]['f'], 'fine_settimana_2023': mc[2023]['w'],
    'posto_2023_tutte': posto[2023], 'citta_2023_tutte': n_citta[2023],
    'posto_2023_europa': posto_eu[2023], 'citta_2023_europa': n_eu[2023],
    'mediana_2023_tutte': r2(med_all), 'mediana_2023_europa': r2(med_eu),
    'citta_confrontate_2022_2023': len(rap), 'mediana_rapporto_2023_su_2022': r2(statistics.median(rap)),
    'milano_rapporto_2023_su_2022': r2(mc[2023]['g'] / mc[2022]['g']),
    'citta_confrontate_2018_2019': len(rap1819), 'mediana_rapporto_2019_su_2018': r2(statistics.median(rap1819)),
    'milano_rapporto_2019_su_2018': r2(mc[2019]['g'] / mc[2018]['g']),
    'giorni_mancanti_2020': [g for g, v in zip(GIORNI, mc[2020]['d']) if v is None],
}
print(json.dumps(riep, indent=1, ensure_ascii=False))

J = {
    'fonte': {'ente': 'Agenzia europea per le droghe (EUDA) e rete SCORE', 'laboratorio_milano': 'Istituto Mario Negri',
              'file': 'Drugs in municipal wastewater in Europe: source data', 'pubblicato': '2024-03-20', 'anni': '2011-2023',
              'unita': 'mg al giorno ogni 1.000 abitanti', 'letto_il': '2026-11-30'},
    'ordine_giorni_file': GIORNI,
    'sostanze': [{'k': k, 'n': n, 'misura': m} for k, n, m in SOST],
    'milano': {k: {str(a): v for a, v in sorted(s.items())} for k, s in MI.items()},
    'bolzano': {k: {str(a): v for a, v in sorted(s.items())} for k, s in BZ.items() if k == 'cocaine'},
    'cocaina_citta_per_anno': {str(a): n_citta[a] for a in n_citta},
    'cocaina_posto_milano_per_anno': {str(a): [posto[a], n_citta[a]] for a in posto},
    'cocaina_2023': [{'id': x['id'], 'c': x['citta'], 'n': IT.get(x['id']), 'p': x['paese'], 'g': x['g'], 'f': x['f'], 'w': x['w'],
                      'posto': x['posto'], 'posto_eu': x.get('posto_europa')} for x in cocaina23],
    'scelte_grafico': ['BE002', 'NL001', 'CH008', 'ES001', 'FR005', 'BE005', 'HR001', 'CZ007', 'AT017', 'IT001', 'IT002', 'DE026', 'FI002', 'GR001'],
    'riepilogo': riep,
}
(OUT / 'droghe.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

# ---------- CSV scaricabili (separatore ;, punto decimale)
def w(path, head, lines):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        c = csv.writer(f, delimiter=';'); c.writerow(head); c.writerows(lines)


nomi = {k: n for k, n, _ in SOST}
lines = []
for k, n, _ in SOST:
    for a, v in sorted(MI.get(k, {}).items()):
        dif = '' if not v['f'] else r2((v['w'] / v['f'] - 1) * 100)
        lines.append([a, n, v['g'], v['f'], v['w'], dif] + ['' if x is None else x for x in v['d']])
w(OUT / 'droghe_milano.csv', ['anno', 'sostanza', 'media_settimana', 'feriali', 'fine_settimana', 'differenza_pct',
                              'mercoledi', 'giovedi', 'venerdi', 'sabato', 'domenica', 'lunedi', 'martedi'], lines)
lines = []
for x in sorted(c23, key=lambda x: (x['sostanza'], -(x['g'] or 0))):
    lines.append([nomi[x['sostanza']], x['citta'], x['paese'], x['g'], x['f'], x['w']])
w(OUT / 'droghe_citta_2023.csv', ['sostanza', 'citta', 'paese', 'media_settimana', 'feriali', 'fine_settimana'], lines)
print('scritti:', [p.name for p in OUT.glob('droghe*')], [p.stat().st_size for p in OUT.glob('droghe*')])
