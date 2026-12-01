"""Droghe, alcol e nicotina nelle acque di scarico: elabora l'edizione 2026 EUDA / SCORE e scrive i file del capitolo "Cosa dicono le fogne".
Uso: python -I -X utf8 05_droghe_euda_2026.py <cartella_filone> <cartella_docs_pagina>
  <cartella_filone>      = ...\\milano-in-dati\\fogne-depurazione   (legge raw/euda/edizione_2026/*.csv)
  <cartella_docs_pagina> = ...\\milano-in-dati\\docs\\fogne         (scrive data/droghe_2026.json, droghe_milano_2011_2025.csv, droghe_citta_2025.csv)

Fonte: Agenzia europea per le droghe (EUDA) e rete SCORE (per Milano: Istituto Mario Negri),
"Drugs in municipal wastewater in Europe: source data", edizione 2026 (anni 2011-2025), file scaricati a mano dal sito EUDA
(le pagine dell'agenzia rispondono 403 ai programmi). Riuso: libero citando EUDA e SCORE (testo verificato solo per l'edizione 2024).
Unita' (standard della rete, non scritta nei file): mg di residuo al giorno ogni 1.000 abitanti.
Feriali = media di martedi, mercoledi, giovedi; fine settimana = media di venerdi, sabato, domenica, lunedi.
Valori sotto il limite di misura sono scritti 0 dalla fonte; giorni non misurati sono "NA" (qui None).
Gli ID dei punti di misura sono stati RINUMERATI rispetto all'edizione 2024 (Milano IT002 -> IT003, Bolzano IT001 -> IT002,
Zurigo CH008 -> CH019, Vienna AT017 -> AT020...): per questo ogni citta' scelta e' controllata anche per nome.
I file sono dati non fidati: solo csv, nessun codice eseguito. Riprende da zero a ogni lancio (e' veloce).
"""
import csv, json, pathlib, statistics, sys

F = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]) / 'data'
OUT.mkdir(parents=True, exist_ok=True)
SRC = F / 'raw' / 'euda' / 'edizione_2026'
ANNO = 2025
MI_ID, BZ_ID = 'IT003', 'IT002'

GIORNI = ['Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'Monday', 'Tuesday']  # ordine delle colonne nel file
SOST = [('cocaine', 'Cocaina', 'benzoilecgonina'), ('cannabis', 'Cannabis', 'THC-COOH'), ('MDMA', 'MDMA', 'MDMA'),
        ('amphetamine', 'Anfetamina', 'anfetamina'), ('methamphetamine', 'Metanfetamina', 'metanfetamina'),
        ('ketamine', 'Ketamina', 'ketamina')]
EXTRA = [('ets', 'Alcol', 'etilsolfato'), ('cot', 'Nicotina', 'cotinina')]
NOMI = {k: n for k, n, _ in SOST + EXTRA}
NON_EUROPA = {'BR', 'US', 'CL', 'AU', 'NZ', 'KR', 'CA'}  # il file contiene anche localita' fuori Europa (la Turchia resta tra le europee, come nella vecchia edizione)
# nomi italiani delle citta' mostrate nei grafici: id -> (nome italiano, testo che deve comparire nel nome della fonte)
IT = {'GB003': ('Middlesbrough', 'Middlesbrough'), 'BE002': ('Anversa', 'Antwerp'), 'NL001': ('Amsterdam', 'Amsterdam'),
      'CH019': ('Zurigo', 'Zurich'), 'BE008': ('Bruxelles', 'Brussels'), 'ES001': ('Barcellona', 'Barcelona'),
      'AT020': ('Vienna', 'Wien'), 'CZ006': ('Praga', 'Prague'), 'IT002': ('Bolzano', 'Bozen'), 'IT003': ('Milano', 'Milan'),
      'FR005': ('Parigi', 'Paris'), 'DE031': ('Monaco di Baviera', 'Munich'), 'GR001': ('Atene', 'Athens'),
      'FI002': ('Helsinki', 'Helsinki'), 'HR002': ('Zagabria', 'Zagreb'), 'PL003': ('Cracovia', 'Krakow'),
      'DK003': ('Copenaghen', 'Copenhagen'), 'NO007': ('Oslo', 'Oslo'), 'IE001': ('Dublino', 'Dublin'),
      'SE006': ('Stoccolma', 'Stockholm'), 'SI004': ('Lubiana', 'Ljubljana'), 'LU002': ('Lussemburgo', 'Luxembourg'),
      'SI005': ('Maribor', 'Maribor'), 'DE002': ('Berlino', 'Berlin'), 'PT002': ('Lisbona', 'Lisbon'),
      'DE022': ('Amburgo', 'Hamburg'), 'GB001': ('Bristol', 'Bristol')}
SCELTE_COCA = ['GB003', 'BE002', 'NL001', 'CH019', 'BE008', 'ES001', 'AT020', 'CZ006', 'IT002', 'IT003', 'FR005', 'DE031', 'GR001', 'FI002', 'HR002']
SCELTE_ETS = ['CZ006', 'PL003', 'DK003', 'NO007', 'IE001', 'IT003', 'ES001', 'HR002', 'SE006', 'SI004', 'GR001', 'LU002']
SCELTE_COT = ['SI005', 'SE006', 'DE002', 'CZ006', 'GR001', 'FR005', 'DE031', 'IE001', 'ES001', 'IT003', 'GB001']


def num(s):
    s = (s or '').strip()
    return None if s in ('', 'NA') else float(s)


def r2(x):
    return None if x is None else round(x, 2)


rows = list(csv.DictReader(open(SRC / 'ww2026-all-data.csv', encoding='latin-1')))
site = {r['SiteID']: r for r in csv.DictReader(open(SRC / 'ww2026-site-info-table.csv', encoding='latin-1'))}
print('righe lette:', len(rows), '- punti di misura:', len(site))
for r in rows:
    r['Year'] = int(r['Year'])

# controllo dei nomi: l'ID da solo non basta (rinumerati)
by_id_city = {r['Site ID']: r['City'] for r in rows}
for sid, (it, frag) in IT.items():
    assert sid in by_id_city and frag.lower() in by_id_city[sid].lower(), ('ID/nome non coincidono', sid, it, by_id_city.get(sid))
assert site[MI_ID]['Location'] == 'Nosedo' and site[MI_ID]['City'] == 'Milan'
POP_MI = int(site[MI_ID]['Population'])


def serie(sid):
    out = {}
    for r in rows:
        if r['Site ID'] != sid:
            continue
        out.setdefault(r['Metabolite'], {})[r['Year']] = {
            'g': r2(num(r['Daily mean'])), 'f': r2(num(r['Weekday mean'])), 'w': r2(num(r['Weekend mean'])),
            'd': [r2(num(r[g])) for g in GIORNI]}
    return out


MI = serie(MI_ID); BZ = serie(BZ_ID)

# ---------- cocaina: quante citta' ogni anno e posto di Milano (solo a parita' di anno)
coc = {}
for r in rows:
    if r['Metabolite'] == 'cocaine' and num(r['Daily mean']) is not None:
        coc.setdefault(r['Year'], []).append((num(r['Daily mean']), r['Site ID'], r['Country']))
n_citta, posto, posto_eu, n_eu = {}, {}, {}, {}
for y, v in sorted(coc.items()):
    v.sort(reverse=True)
    n_citta[y] = len(v)
    posto[y] = [i + 1 for i, x in enumerate(v) if x[1] == MI_ID][0]
    ve = [x for x in v if x[2] not in NON_EUROPA]
    n_eu[y] = len(ve)
    posto_eu[y] = [i + 1 for i, x in enumerate(ve) if x[1] == MI_ID][0]
print('citta per anno:', n_citta)
print('posto di Milano (tutte):', posto)
print('posto di Milano (solo Europa):', posto_eu, n_eu)


def classifica(metab, anno):
    """Tutte le citta' misurate in quell'anno per quella sostanza, con posto (tutte e solo Europa) e mediane."""
    L = []
    for r in rows:
        if r['Year'] == anno and r['Metabolite'] == metab and num(r['Daily mean']) is not None:
            sid = r['Site ID']
            L.append({'id': sid, 'c': r['City'], 'n': IT.get(sid, (None,))[0], 'p': r['Country'], 'g': r2(num(r['Daily mean'])),
                      'f': r2(num(r['Weekday mean'])), 'w': r2(num(r['Weekend mean'])), 'ab': int(site[sid]['Population'] or 0) or None})
    L.sort(key=lambda x: -x['g'])
    for i, x in enumerate(L):
        x['posto'] = i + 1
    eu = [x for x in L if x['p'] not in NON_EUROPA]
    for i, x in enumerate(eu):
        x['posto_eu'] = i + 1
    return L, eu, statistics.median([x['g'] for x in L]), statistics.median([x['g'] for x in eu])


coca25, coca25_eu, med_all, med_eu = classifica('cocaine', ANNO)
mi25 = [x for x in coca25 if x['id'] == MI_ID][0]
assert mi25['posto'] == posto[ANNO] and mi25['posto_eu'] == posto_eu[ANNO]

# ---------- stesse citta' in due anni (perche' le classifiche di anni diversi non si confrontano)
def per_id(metab, anno):
    return {r['Site ID']: num(r['Daily mean']) for r in rows if r['Metabolite'] == metab and r['Year'] == anno and num(r['Daily mean']) is not None}


def rapporti(a0, a1):
    d0, d1 = per_id('cocaine', a0), per_id('cocaine', a1)
    return [d1[s] / d0[s] for s in d1 if s in d0 and d0[s]]


rap2425, rap1819 = rapporti(2024, 2025), rapporti(2018, 2019)
mc = MI['cocaine']

# ---------- 2024 di Milano: manca meta' del fine settimana. Confronto a parita' di giorni.
d24 = mc[2024]['d']; d25 = mc[2025]['d']
presenti24 = [i for i, v in enumerate(d24) if v is not None]
media25_stessi_giorni = statistics.mean([d25[i] for i in presenti24])
media24_presenti = statistics.mean([d24[i] for i in presenti24])
giorni_mancanti = {a: [g for g, v in zip(GIORNI, mc[a]['d']) if v is None] for a in sorted(mc) if any(v is None for v in mc[a]['d'])}
print('giorni mancanti cocaina Milano:', giorni_mancanti)

riep = {
    'cocaina_2015': mc[2015]['g'], 'cocaina_2024': mc[2024]['g'], 'cocaina_2025': mc[2025]['g'],
    'variazione_2015_2025_pct': r2((mc[2025]['g'] / mc[2015]['g'] - 1) * 100),
    'variazione_2024_2025_pct': r2((mc[2025]['g'] / mc[2024]['g'] - 1) * 100),
    'anno_massimo': max(mc, key=lambda a: mc[a]['g']), 'massimo': max(v['g'] for v in mc.values()),
    'secondo_massimo_anno': sorted(mc, key=lambda a: -mc[a]['g'])[1], 'secondo_massimo': sorted(v['g'] for v in mc.values())[-2],
    'feriali_2025': mc[2025]['f'], 'fine_settimana_2025': mc[2025]['w'],
    'posto_2025_tutte': posto[ANNO], 'citta_2025_tutte': n_citta[ANNO],
    'posto_2025_europa': posto_eu[ANNO], 'citta_2025_europa': n_eu[ANNO],
    'posto_2024_tutte': posto[2024], 'citta_2024_tutte': n_citta[2024],
    'mediana_2025_tutte': r2(med_all), 'mediana_2025_europa': r2(med_eu),
    'citta_confrontate_2024_2025': len(rap2425), 'mediana_rapporto_2025_su_2024': r2(statistics.median(rap2425)),
    'milano_rapporto_2025_su_2024': r2(mc[2025]['g'] / mc[2024]['g']),
    'milano_giorni_2024': len(presenti24), 'milano_2024_media_giorni_presenti': r2(media24_presenti),
    'milano_2025_media_stessi_giorni': r2(media25_stessi_giorni), 'milano_rapporto_2025_su_2024_stessi_giorni': r2(media25_stessi_giorni / media24_presenti),
    'citta_confrontate_2018_2019': len(rap1819), 'mediana_rapporto_2019_su_2018': r2(statistics.median(rap1819)),
    'milano_rapporto_2019_su_2018': r2(mc[2019]['g'] / mc[2018]['g']),
    'giorni_mancanti_2020': giorni_mancanti.get(2020, []), 'giorni_mancanti_2024': giorni_mancanti.get(2024, []),
    'abitanti_nosedo': POP_MI,
}

# ---------- alcol e nicotina (solo 2025)
af = {}
for k in ('ets', 'cot'):
    L, eu, ma, me = classifica(k, ANNO)
    m = [x for x in L if x['id'] == MI_ID][0]
    v = MI[k][ANNO]
    af[k] = {'misura': dict((a, c) for a, _, c in EXTRA)[k], 'n_citta': len(L), 'n_paesi': len(set(x['p'] for x in L)), 'n_europa': len(eu),
             'n_zero': sum(1 for x in L if x['g'] == 0),
             'mediana_tutte': r2(ma), 'mediana_europa': r2(me), 'posto_milano': m['posto'], 'posto_milano_europa': m['posto_eu'],
             'milano': {'g': v['g'], 'f': v['f'], 'w': v['w'], 'd': v['d'], 'dif_pct': r2((v['w'] / v['f'] - 1) * 100)},
             'tutte': L}
for k in ('ets', 'cot'):
    print(k, {a: b for a, b in af[k].items() if a != 'tutte'})
assert 'MI' and all(x is not None for x in MI['ets'][ANNO]['d']) and all(x is not None for x in MI['cot'][ANNO]['d'])
riep['alcol_dif_pct'] = af['ets']['milano']['dif_pct']; riep['nicotina_dif_pct'] = af['cot']['milano']['dif_pct']
riep['cocaina_dif_pct_2025'] = r2((mc[2025]['w'] / mc[2025]['f'] - 1) * 100)
print(json.dumps(riep, indent=1, ensure_ascii=False))

J = {
    'fonte': {'ente': 'Agenzia europea per le droghe (EUDA) e rete SCORE', 'laboratorio_milano': 'Istituto Mario Negri',
              'file': 'Drugs in municipal wastewater in Europe: source data', 'edizione': '2026', 'anni': '2011-2025',
              'unita': 'mg al giorno ogni 1.000 abitanti', 'punto_milano': 'Nosedo', 'letto_il': '2026-12-01'},
    'ordine_giorni_file': GIORNI,
    'sostanze': [{'k': k, 'n': n, 'misura': m} for k, n, m in SOST],
    'milano': {k: {str(a): v for a, v in sorted(s.items())} for k, s in MI.items()},
    'bolzano': {k: {str(a): v for a, v in sorted(s.items())} for k, s in BZ.items() if k == 'cocaine'},
    'cocaina_citta_per_anno': {str(a): n_citta[a] for a in n_citta},
    'cocaina_citta_europa_per_anno': {str(a): n_eu[a] for a in n_eu},
    'cocaina_posto_milano_per_anno': {str(a): [posto[a], n_citta[a]] for a in posto},
    'cocaina_2025': [{'id': x['id'], 'c': x['c'], 'n': x['n'], 'p': x['p'], 'g': x['g'], 'f': x['f'], 'w': x['w'], 'ab': x['ab'],
                      'posto': x['posto'], 'posto_eu': x.get('posto_eu')} for x in coca25],
    'scelte_grafico': SCELTE_COCA,
    'alcol_nicotina': {k: {a: b for a, b in v.items() if a != 'tutte'} | {
        'citta': [{'id': x['id'], 'c': x['c'], 'n': x['n'], 'p': x['p'], 'g': x['g'], 'f': x['f'], 'w': x['w'], 'posto': x['posto'],
                   'posto_eu': x.get('posto_eu')} for x in v['tutte']]} for k, v in af.items()},
    'scelte_alcol': SCELTE_ETS, 'scelte_nicotina': SCELTE_COT,
    'riepilogo': riep,
}
(OUT / 'droghe_2026.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


# ---------- CSV scaricabili (separatore ;, punto decimale)
def w(path, head, lines):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        c = csv.writer(f, delimiter=';'); c.writerow(head); c.writerows(lines)


etich = {k: n for k, n, _ in SOST}; etich['ets'] = 'Alcol (etilsolfato)'; etich['cot'] = 'Nicotina (cotinina)'
lines = []
for k, _, _ in SOST + EXTRA:
    for a, v in sorted(MI.get(k, {}).items()):
        dif = '' if not v['f'] else r2((v['w'] / v['f'] - 1) * 100)
        lines.append([a, etich[k], v['g'], v['f'], v['w'], dif] + ['' if x is None else x for x in v['d']])
w(OUT / 'droghe_milano_2011_2025.csv', ['anno', 'sostanza', 'media_settimana', 'feriali', 'fine_settimana', 'differenza_pct',
                                        'mercoledi', 'giovedi', 'venerdi', 'sabato', 'domenica', 'lunedi', 'martedi'], lines)
lines = []
for k in [s[0] for s in SOST + EXTRA]:
    for r in sorted((x for x in rows if x['Year'] == ANNO and x['Metabolite'] == k), key=lambda x: -(num(x['Daily mean']) or 0)):
        sid = r['Site ID']
        lines.append([etich[k], r['City'], r['Country'], r2(num(r['Daily mean'])), r2(num(r['Weekday mean'])), r2(num(r['Weekend mean'])),
                      int(site[sid]['Population'] or 0) or ''])
w(OUT / 'droghe_citta_2025.csv', ['sostanza', 'citta', 'paese', 'media_settimana', 'feriali', 'fine_settimana', 'abitanti_serviti_indicativi'], lines)
print('scritti:', [(p.name, p.stat().st_size) for p in sorted(OUT.glob('droghe*'))])
