"""Dai conteggi in ../pulito/ ai file della pagina (docs/infortuni/data/).

Uso:  python -I -X utf8 02_prepara_pagina.py
Legge ../pulito/cubo_milano.csv, mesi_giorni_milano.csv, controlli_milano.json.
Scrive in docs/infortuni/data/: riepilogo.json e 4 file csv (separatore ;, punto decimale).
Definizioni usate:
  denuncia            una riga del file INAIL (un infortunio denunciato), per anno dell'infortunio
  riconosciuta        esito amministrativo "P" (positivo); "F" = franchigia (fino a 3 giorni di assenza), "N" = negativo, "I" = in istruttoria
  decesso denunciato  riga con una data di morte
  decesso riconosciuto  decisione INAIL 015, 016 (sul lavoro) o 017, 018 (in itinere): "morte con/senza superstiti"
  lavoratori          gestione I (industria e servizi) + A (agricoltura); gestione S = "per conto dello Stato" (scuola e altro)
"""
import csv, json, os, collections, datetime

QUI = os.path.dirname(os.path.abspath(__file__))
FILONE = os.path.dirname(QUI)
ROOT = os.path.dirname(FILONE)
PUL = os.path.join(FILONE, 'pulito')
OUT = os.path.join(ROOT, 'docs', 'infortuni', 'data')
os.makedirs(OUT, exist_ok=True)

rows = []
with open(os.path.join(PUL, 'cubo_milano.csv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter=';'):
        r['anno'] = int(r['anno']); r['n'] = int(r['denunce'])
        rows.append(r)
ANNI = list(range(2010, 2026))
RIC_LAV = ('015', '016'); RIC_ITI = ('017', '018')


def S(filtro=lambda r: True, anni=ANNI):
    c = collections.Counter()
    for r in rows:
        if filtro(r):
            c[r['anno']] += r['n']
    return [c[a] for a in anni]


def pct(a, b):
    return round(a / b * 100, 1) if b else None


den = S()
out = {'anni': ANNI}
out['denunce'] = den
out['positive'] = S(lambda r: r['esito'] == 'P')
out['franchigia'] = S(lambda r: r['esito'] == 'F')
out['negative'] = S(lambda r: r['esito'] == 'N')
out['istruttoria'] = S(lambda r: r['esito'] == 'I')
out['decessi_denunciati'] = S(lambda r: r['decesso'] == 'decesso')
out['decessi_riconosciuti'] = S(lambda r: r['decisione_decesso'] in RIC_LAV + RIC_ITI)
out['decessi_riconosciuti_itinere'] = S(lambda r: r['decisione_decesso'] in RIC_ITI)
out['in_itinere'] = S(lambda r: r['modalita'] == 'itinere')
out['donne'] = S(lambda r: r['genere'] == 'F')
out['estero'] = S(lambda r: r['nascita'] == 'estero')
out['stato'] = S(lambda r: r['gestione'] == 'S')
out['lavoratori'] = S(lambda r: r['gestione'] != 'S')
# esiti dei decessi denunciati nell'ultimo anno
dec25 = collections.Counter()
for r in rows:
    if r['anno'] == 2025 and r['decesso'] == 'decesso':
        dec25[r['decisione_decesso'] or 'ND'] += r['n']
out['decessi_2025_per_decisione'] = dict(dec25)

# --- mesi ---
mg = collections.defaultdict(lambda: [0, 0]); gg = collections.defaultdict(lambda: [0, 0])
with open(os.path.join(PUL, 'mesi_giorni_milano.csv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter=';'):
        a, m, g = int(r['anno']), int(r['mese']), int(r['giorno_settimana_0lun'])
        mg[(a, m)][0] += int(r['denunce']); mg[(a, m)][1] += int(r['di_cui_in_itinere'])
        gg[(a, g)][0] += int(r['denunce']); gg[(a, g)][1] += int(r['di_cui_in_itinere'])
out['mesi'] = [[mg[(a, m)][0] for m in range(1, 13)] for a in ANNI]
out['mesi_itinere'] = [[mg[(a, m)][1] for m in range(1, 13)] for a in ANNI]
# giorni della settimana: ultimi tre anni (2023-2025), lunedi = 0
out['giorni_2023_2025'] = [sum(gg[(a, g)][0] for a in (2023, 2024, 2025)) for g in range(7)]
out['giorni_2023_2025_itinere'] = [sum(gg[(a, g)][1] for a in (2023, 2024, 2025)) for g in range(7)]

# --- settori ---
NOMI = {
    'A': 'Agricoltura, silvicoltura e pesca', 'B': 'Cave e miniere', 'C': 'Manifattura', 'D': 'Energia elettrica e gas',
    'E': 'Acqua, fogne e rifiuti', 'F': 'Costruzioni', 'G': 'Commercio', 'H': 'Trasporti e magazzini',
    'I': 'Alloggio e ristorazione', 'J': 'Informazione e comunicazione', 'K': 'Banche e assicurazioni', 'L': 'Attività immobiliari',
    'M': 'Professioni, scienza e tecnica', 'N': 'Servizi alle imprese (pulizie, vigilanza, agenzie per il lavoro)',
    'O': 'Pubblica amministrazione', 'P': 'Istruzione', 'Q': 'Sanità e assistenza sociale', 'R': 'Arte, sport e spettacolo',
    'S': 'Altri servizi', 'T': 'Famiglie come datori di lavoro (lavoro domestico)', 'U': 'Organizzazioni extraterritoriali'}
BREVI = dict(NOMI); BREVI['N'] = 'Servizi alle imprese'; BREVI['T'] = 'Lavoro domestico'; BREVI['A'] = 'Agricoltura'; BREVI['M'] = 'Professioni e tecnica'
BREVI['L'] = 'Immobiliari'; BREVI['J'] = 'Informazione e comunicazione'
STATO = 'STATO'; NDS = 'ND'
ANNI_S = list(range(2021, 2026))


def settore(r):
    if r['gestione'] == 'S':
        return STATO
    return r['settore']  # ND se manca


cod = sorted({settore(r) for r in rows})
sett = {}
for c in cod:
    f = (lambda r, c=c: settore(r) == c)
    sett[c] = {
        'den': S(f, ANNI_S),
        'mor': S(lambda r, c=c: settore(r) == c and r['decisione_decesso'] in RIC_LAV + RIC_ITI, ANNI_S),
        'den_2010': S(f, [2010])[0]}
nomi_out = dict(NOMI); nomi_out[STATO] = 'Scuola e altre gestioni «per conto dello Stato»'; nomi_out[NDS] = 'Settore non indicato'
brevi_out = dict(BREVI); brevi_out[STATO] = 'Scuola e altre gestioni dello Stato'; brevi_out[NDS] = 'Settore non indicato'
out['anni_settori'] = ANNI_S
out['settori'] = [{'c': c, 'nome': nomi_out.get(c, c), 'breve': brevi_out.get(c, c), 'den': sett[c]['den'], 'mor': sett[c]['mor']} for c in cod]
# di cui nella gestione "per conto dello Stato": eta (2025)
eta_s = collections.Counter()
for r in rows:
    if r['anno'] == 2025 and r['gestione'] == 'S':
        eta_s[r['fascia_eta']] += r['n']
out['stato_2025_fasce'] = dict(eta_s)
out['stato_2025_sotto_20'] = sum(v for k, v in eta_s.items() if k in ('00-14', '15-19'))

# --- eta e sesso (lavoratori: gestioni I e A) ---
FASCE = ['00-14', '15-19', '20-24', '25-29', '30-34', '35-39', '40-44', '45-49', '50-54', '55-59', '60-64', '65-69', '70+']
eta = {}
for a in (2010, 2025):
    for g in 'MF':
        c = collections.Counter()
        for r in rows:
            if r['anno'] == a and r['gestione'] != 'S' and r['genere'] == g:
                c[r['fascia_eta']] += r['n']
        eta['%d_%s' % (a, g)] = [c[x] for x in FASCE]
out['eta_fasce'] = FASCE
out['eta'] = eta
oltre55 = ['55-59', '60-64', '65-69', '70+']
out['over55_lavoratori'] = {a: sum(r['n'] for r in rows if r['anno'] == a and r['gestione'] != 'S' and r['fascia_eta'] in oltre55) for a in (2010, 2025)}
out['over55_tutti'] = {a: sum(r['n'] for r in rows if r['anno'] == a and r['fascia_eta'] in oltre55) for a in (2010, 2025)}
out['over55_serie_lavoratori'] = [sum(r['n'] for r in rows if r['anno'] == a and r['gestione'] != 'S' and r['fascia_eta'] in oltre55) for a in ANNI]

# --- in itinere per gruppi ---
grp = {}
filtri = {'tutti': lambda r: True, 'uomini': lambda r: r['genere'] == 'M', 'donne': lambda r: r['genere'] == 'F',
          'italia': lambda r: r['nascita'] == 'italia', 'estero': lambda r: r['nascita'] == 'estero'}
for k, f in filtri.items():
    grp[k] = {'den': S(f), 'iti': S(lambda r, f=f: f(r) and r['modalita'] == 'itinere')}
out['gruppi'] = grp

# --- note sui dati ---
ctrl = json.load(open(os.path.join(PUL, 'controlli_milano.json'), encoding='utf-8'))
pm = ctrl['mensile']['per_anno_mese']
m26 = sum(v for k, v in pm.items() if k.startswith('2026-')); m25 = sum(v for k, v in pm.items() if k.startswith('2025-'))
out['primi_nove_mesi'] = {'2026': m26, '2025_visti_a_fine_settembre_2025': m25, 'var_pct': round((m26 / m25 - 1) * 100, 1)}
out['rilevazione'] = {'2010-2014': '31/10/2015', '2015-2019': '31/10/2020', '2020': '31/10/2021', '2021-2025': '30/04/2026'}
out['controlli'] = {'righe_milano': {k: v['righe_milano'] for k, v in ctrl['file'].items()}, 'casi_ripetuti': sum(v['casi_ripetuti'] for v in ctrl['file'].values())}
# somma dei pezzi = totale
for i, a in enumerate(ANNI):
    assert out['positive'][i] + out['franchigia'][i] + out['negative'][i] + out['istruttoria'][i] <= den[i], a
    assert out['lavoratori'][i] + out['stato'][i] == den[i], a
assert sum(s['den'][-1] for s in out['settori']) == den[-1]
out['meta'] = {'fonte': 'INAIL, Open data, infortuni sul lavoro (dati con cadenza semestrale e mensile), CC BY 4.0', 'luogo': 'provincia di Milano (codice 015), luogo di accadimento'}
json.dump(out, open(os.path.join(OUT, 'riepilogo.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---- csv ----
def fmt(x):
    return ('%.1f' % x) if isinstance(x, float) else x
def scrivi(nome, intest, righe):
    with open(os.path.join(OUT, nome), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(intest)
        for r in righe:
            w.writerow([fmt(x) for x in r])

righe = []
for i, a in enumerate(ANNI):
    righe.append([a, den[i], round((den[i] / den[0] - 1) * 100, 1), out['positive'][i], out['franchigia'][i], out['negative'][i], out['istruttoria'][i],
                  out['decessi_denunciati'][i], out['decessi_riconosciuti'][i], out['decessi_riconosciuti_itinere'][i], out['in_itinere'][i],
                  out['donne'][i], out['estero'][i], out['stato'][i]])
scrivi('denunce_per_anno.csv', ['anno', 'denunce', 'variazione_su_2010_pct', 'riconosciute_esito_positivo', 'franchigia_fino_3_giorni', 'esito_negativo', 'in_istruttoria',
                                  'denunce_con_decesso', 'decessi_riconosciuti', 'di_cui_in_itinere', 'denunce_in_itinere', 'donne', 'nati_all_estero', 'per_conto_dello_Stato'], righe)
scrivi('denunce_per_mese.csv', ['anno', 'mese', 'denunce', 'di_cui_in_itinere'],
       [[a, m + 1, out['mesi'][i][m], out['mesi_itinere'][i][m]] for i, a in enumerate(ANNI) for m in range(12)])
righe = []
for s in out['settori']:
    for j, a in enumerate(ANNI_S):
        v = s['den'][j]; v0 = s['den'][0]
        righe.append([s['c'], s['nome'], a, v, round((v / v0 - 1) * 100, 1) if v0 else '', s['mor'][j]])
scrivi('settori_2021_2025.csv', ['codice', 'settore', 'anno', 'denunce', 'variazione_su_2021_pct', 'decessi_riconosciuti'], righe)
righe = []
for k, fa in enumerate(FASCE):
    for g, nome in (('M', 'uomini'), ('F', 'donne')):
        a, b = eta['2010_' + g][k], eta['2025_' + g][k]
        righe.append([fa, nome, a, b, round((b / a - 1) * 100, 1) if a else ''])
scrivi('eta_sesso_2010_2025.csv', ['fascia_eta', 'sesso', 'denunce_2010', 'denunce_2025', 'variazione_pct'], righe)
print('ok', os.listdir(OUT))
for k in ('denunce', 'positive', 'franchigia', 'negative', 'istruttoria', 'decessi_denunciati', 'decessi_riconosciuti', 'decessi_riconosciuti_itinere', 'in_itinere', 'estero', 'stato'):
    print(k, out[k])
print('2025 decessi per decisione', out['decessi_2025_per_decisione'])
print('over55', out['over55_lavoratori'], out['over55_tutti'], 'stato<20', out['stato_2025_sotto_20'])
print('nove mesi', out['primi_nove_mesi'])
print('giorni', out['giorni_2023_2025'], out['giorni_2023_2025_itinere'])
print('settori 2025', sorted([(s['den'][-1], s['mor'][-1], s['breve']) for s in out['settori']], reverse=True)[:16])
mm = [sum(out['mesi'][i][m] for i in range(13, 16)) for m in range(12)]; print('mesi 2023-25', mm)
