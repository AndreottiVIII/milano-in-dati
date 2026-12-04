"""Dati della pagina "Interruzioni di gravidanza" (cartella pagina: ivg).

Fonte: ISTAT, banca dati IstatData, scarico locale del 2 dicembre 2026 (istat_scarico_2026-12/raw/, CSV SDMX).
Nessuna richiesta online: il programma legge solo i file locali.
  - 42_1108 DCIS_IVG_CARATTEV1: interruzioni volontarie di gravidanza (IVG) per luogo dell'intervento.
      tavola 3  = tipo di intervento (MIF, MIFP, PROS e fino al 2012 PHAR = metodo farmacologico; DILCUR, KARMM,
                  OTKVAP, OTH2 = chirurgico o altro; INRP = non indicato)
      tavola 5  = settimane di amenorrea (W_UN8 = fino a 8 settimane)
      tavola 8  = giorni tra certificato e intervento (D_UN14 fino a 14, D15-21, D22-28, D_GE28 oltre 28, NSP non indicato)
  - 42_70 DCIS_IVG_CARATTDON: IVG per residenza della donna.
      tavola 11 = per eta' (residenti in Italia, Lombardia, provincia di Milano)
      tavola 6  = tassi ISTAT per 1.000 donne (solo Italia e Lombardia): usata solo come controllo
  - 42_210 DCIS_IVG_MIGRAZIONE: tavola 1 = residenti che fanno l'IVG nella propria provincia (NOTMIG), in un'altra
      provincia della regione (EMISAM) o in un'altra regione (EMIOTH), anche per le altre grandi province;
      tavola 2 = IVG fatte in provincia di Milano da donne residenti altrove (IMMSAM, IMMOTH), 2023-2024.
  - Popolazione femminile 15-49 anni al 1 gennaio: 164_164 DCIS_RICPOPRES2011 (2010-2018, serie ricostruita
      dopo il censimento 2011) e 22_289 DCIS_POPRES1 (2019-2025). Le due serie coincidono nel 2019 (controllo).
DATA_TYPE 64 = numero (65 = percentuale, non usata: le quote si ricalcolano dai numeri).

Metodo:
  - tasso ogni 1.000 donne = IVG di donne residenti (tutte le eta') / media delle donne residenti di 15-49 anni
    al 1 gennaio dell'anno e al 1 gennaio dell'anno dopo x 1.000. Per le altre grandi province le IVG delle
    residenti sono la somma NOTMIG + EMISAM + EMIOTH della tavola migrazione (per Milano e Lombardia la somma
    coincide con la tavola per eta': controllo).
  - attesa: quote sui casi con attesa indicata (si toglie NSP), come in IDEE_2.md.
  - metodo farmacologico: (MIF + MIFP + PROS + PHAR) / totale.
  - tassi per eta': IVG di residenti per classe di eta' / media delle donne residenti della stessa classe.
  - Il codice 015146 (comune di Milano) non esiste in queste tavole: il dato piu' vicino e' la provincia (ITC45).

Uso: python -I -X utf8 ivg/scripts/build_ivg.py
Scrive bozze-grafici/ivg-v2/data/*.json e ivg_milano.csv (pagina nuova: i dati stanno accanto alla bozza).
"""
import csv, io, json, os

QUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(QUI))
RAW = os.path.join(REPO, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(REPO, 'bozze-grafici', 'ivg-v2', 'data')

ANNI = list(range(2010, 2025))
NOMI = {'ITC45': 'Milano', 'IT': 'Italia', 'ITC4': 'Lombardia', 'ITC11': 'Torino', 'ITC33': 'Genova',
        'ITD55': 'Bologna', 'ITE14': 'Firenze', 'ITE43': 'Roma', 'ITF33': 'Napoli', 'IT108': 'Monza e Brianza',
        'ITC46': 'Bergamo', 'ITC47': 'Brescia'}
GRANDI = ['ITC11', 'ITC33', 'ITD55', 'ITE14', 'ITE43', 'ITF33']      # altre grandi citta' (province)
LOMB = ['IT108', 'ITC46', 'ITC47']                                    # province lombarde vicine
FARMACO = ['MIF', 'MIFP', 'PROS', 'PHAR']
CLASSI_ETA = [('Y15-19', 15, 19), ('Y20-24', 20, 24), ('Y25-29', 25, 29), ('Y30-34', 30, 34),
              ('Y35-39', 35, 39), ('Y40-44', 40, 44), ('Y45-49', 45, 49)]


def leggi(nome):
    """Legge un CSV SDMX: lista di dizionari con OBS_VALUE numerico (None se vuoto)."""
    with open(os.path.join(RAW, nome), encoding='utf-8', newline='') as f:
        righe = list(csv.DictReader(f))
    for r in righe:
        v = r.get('OBS_VALUE', '')
        r['v'] = float(v) if v not in ('', None) else None
    return righe


def tutti(prefisso):
    """Unisce i file di una tavola (piu' gruppi di territori), senza righe doppie."""
    visti, out = set(), []
    for f in sorted(os.listdir(RAW)):
        if f.startswith(prefisso + '__') and f.endswith('.csv'):
            for r in leggi(f):
                k = tuple((c, r[c]) for c in r if c not in ('v', 'DATAFLOW') and not c.startswith('NOTE_'))
                if k not in visti:
                    visti.add(k)
                    out.append(r)
    return out


def tab(righe, area, dim, filtro=None):
    """{(area, anno): {codice: valore}} con DATA_TYPE 64."""
    t = {}
    for r in righe:
        if r.get('DATA_TYPE') != '64' or r['v'] is None:
            continue
        if filtro and not all(r.get(k) == v for k, v in filtro.items()):
            continue
        t.setdefault((r[area], int(r['TIME_PERIOD'])), {})[r[dim]] = r['v']
    return t


def r1(x):
    return None if x is None else round(x, 1)


def r2(x):
    return None if x is None else round(x, 2)


CONTROLLI = []


def scarto_rel(t, tot):
    """Scarto relativo massimo tra somma delle voci e totale, e la riga dove capita."""
    peg, dove = 0, None
    for k, d in t.items():
        e = abs(sum(v for c, v in d.items() if c != tot) - d[tot]) / d[tot] if d[tot] else 0
        if e > peg:
            peg, dove = e, k
    return peg, dove


def controlla(cond, testo):
    CONTROLLI.append(('OK  ' if cond else 'NO  ') + testo)
    if not cond:
        raise SystemExit('Controllo fallito: ' + testo)


# ---------------- tipo di intervento (luogo dell'intervento) ----------------
ti = tab(tutti('42_1108_DF_DCIS_IVG_CARATTEV1_3'), 'REF_AREA', 'TYPE_INTERVENTION')
err = {k: sum(v for c, v in d.items() if c != 'TOT') - d['TOT'] for k, d in ti.items()}
fuori = {k: e for k, e in err.items() if abs(e) > 0.5}
controlla(set(fuori) <= {('IT', 2019)} and abs(err[('IT', 2019)]) / ti[('IT', 2019)]['TOT'] < 0.005,
          'tipo di intervento: la somma delle voci da\' il totale in tutte le righe, tranne Italia 2019 (+%d su %d, 0,2%%: dato ISTAT)' % (err[('IT', 2019)], ti[('IT', 2019)]['TOT']))
AREE_EV = ['ITC45', 'IT', 'ITC4'] + GRANDI + LOMB
metodo = {}
for a in AREE_EV:
    metodo[a] = [r1(sum(ti[(a, y)].get(c, 0) for c in FARMACO) / ti[(a, y)]['TOT'] * 100) for y in ANNI]
tot_ev = {a: [int(ti[(a, y)]['TOT']) for y in ANNI] for a in AREE_EV}

# ---------------- attesa tra certificato e intervento ----------------
wt = tab(leggi('42_1108_DF_DCIS_IVG_CARATTEV1_8__4terr_015146.csv'), 'REF_AREA', 'WAIT_DAYS_CERTIF_ABORT')
err, dove = scarto_rel(wt, 'TOTAL')
controlla(err < 0.001, 'attesa: la somma delle classi da\' il totale in tutte le righe (scarto massimo %.3f%% in %s)' % (err * 100, dove))
attesa = {}
for a in ['ITC45', 'ITC4', 'IT']:
    s = {'c15_21': [], 'c22_28': [], 'c28': [], 'oltre14': [], 'nsp': [], 'n_oltre14': [], 'n_ind': []}
    for y in ANNI:
        d = wt[(a, y)]
        ind = d['TOTAL'] - d['NSP']
        s['c15_21'].append(r1(d['D15-21'] / ind * 100))
        s['c22_28'].append(r1(d['D22-28'] / ind * 100))
        s['c28'].append(r1(d['D_GE28'] / ind * 100))
        s['oltre14'].append(r1((d['D15-21'] + d['D22-28'] + d['D_GE28']) / ind * 100))
        s['nsp'].append(r1(d['NSP'] / d['TOTAL'] * 100))
        s['n_oltre14'].append(int(d['D15-21'] + d['D22-28'] + d['D_GE28']))
        s['n_ind'].append(int(ind))
        controlla(int(d['TOTAL']) == int(ti[(a, y)]['TOT']), 'stesso totale in due tavole (attesa e tipo di intervento) %s %d: %d' % (a, y, d['TOTAL'])) if y in (2010, 2019, 2024) else None
    attesa[a] = s

# ---------------- settimane di amenorrea ----------------
st = tab(tutti('42_1108_DF_DCIS_IVG_CARATTEV1_5'), 'REF_AREA', 'WEEKS_OF_AMENORRHEA')
err, dove = scarto_rel(st, 'TOTAL')
controlla(err < 0.001, 'settimane: la somma delle classi da\' il totale in tutte le righe (scarto massimo %.3f%% in %s)' % (err * 100, dove))
entro8 = {a: [r1(st[(a, y)]['W_UN8'] / (st[(a, y)]['TOTAL'] - st[(a, y)].get('NSP', 0)) * 100) for y in ANNI] for a in ['ITC45', 'ITC4', 'IT']}
for a in ['ITC45', 'IT']:
    controlla(int(st[(a, 2024)]['TOTAL']) == tot_ev[a][-1], 'stesso totale in tre tavole (settimane, attesa, tipo) %s 2024: %d' % (a, tot_ev[a][-1]))

# ---------------- popolazione femminile 15-49 al 1 gennaio ----------------
def pop_eta(righe, filtro):
    """{(area, anno): {eta: n}} donne, eta' singole 15-49."""
    p = {}
    for r in righe:
        if r.get('SEX') != '2' or r['v'] is None or not all(r.get(k) == v for k, v in filtro.items()):
            continue
        a = r['AGE']
        if not a.startswith('Y') or not a[1:].isdigit():
            continue
        e = int(a[1:])
        if 15 <= e <= 49:
            p.setdefault((r['REF_AREA'], int(r['TIME_PERIOD'])), {})[e] = r['v']
    return p

pv = pop_eta(leggi('164_164_DF_DCIS_RICPOPRES2011_1__4terr_015146.csv') + leggi('164_164_DF_DCIS_RICPOPRES2011_1__15terr_058091.csv'), {'CITIZENSHIP': 'TOTAL'})
pn = pop_eta(leggi('22_289_DF_DCIS_POPRES1_1__ITC45_ITC4_IT.csv') + leggi('22_289_DF_DCIS_POPRES1_1__9terr_ITE43.csv'), {'MARITAL_STATUS': '99'})
AREE_RES = ['ITC45', 'IT', 'ITC4'] + GRANDI + LOMB
for a in AREE_RES:
    controlla(abs(sum(pv[(a, 2019)].values()) - sum(pn[(a, 2019)].values())) < 1, 'popolazione: le due serie coincidono al 1/1/2019 per %s (%d donne 15-49)' % (a, sum(pn[(a, 2019)].values())))
POP = {}
for (a, y), d in pv.items():
    if y < 2019:
        POP[(a, y)] = d
POP.update(pn)


def donne(a, y, e0=15, e1=49):
    """Media delle donne di e0-e1 anni al 1 gennaio di y e di y+1."""
    return sum(sum(v for e, v in POP[(a, yy)].items() if e0 <= e <= e1) for yy in (y, y + 1)) / 2


# ---------------- IVG per residenza ----------------
re_ = tab(leggi('42_70_DF_DCIS_IVG_CARATTDON_11__4terr_015146.csv'), 'RESIDENCE_TERR', 'AGE')
err, dove = scarto_rel(re_, 'TOTAL')
controlla(err < 0.001, 'residenza: la somma delle classi di eta\' da\' il totale (scarto massimo %.3f%% in %s)' % (err * 100, dove))
mg = tab(tutti('42_210_DF_DCIS_IVG_MIGRAZIONE_1'), 'RESIDENCE_TERR', 'MIGRATION')
for a in ['ITC45', 'ITC4']:
    for y in ANNI:
        controlla(abs(sum(mg[(a, y)].values()) - re_[(a, y)]['TOTAL']) < 0.5, 'residenti %s %d: tavola per eta\' = tavola migrazione (%d)' % (a, y, re_[(a, y)]['TOTAL'])) if y in (2010, 2024) else None
ivg_res = {}
for a in AREE_RES:
    if a in ('ITC45', 'ITC4', 'IT'):
        ivg_res[a] = [int(re_[(a, y)]['TOTAL']) for y in ANNI]
    else:
        ivg_res[a] = [int(sum(mg[(a, y)].values())) for y in ANNI]
tasso = {a: [r2(ivg_res[a][i] / donne(a, y) * 1000) for i, y in enumerate(ANNI)] for a in AREE_RES}

# controllo con i tassi ISTAT (solo Italia e Lombardia): stesso ordine di grandezza, metodo un po' diverso
dati6 = {}
for r in leggi('42_70_DF_DCIS_IVG_CARATTDON_6__4terr_015146.csv'):
    if r['AGE'] == 'Y15-49':
        dati6[(r['RESIDENCE_TERR'], int(r['TIME_PERIOD']))] = r['v']
diff = [abs(tasso[a][i] - dati6[(a, y)]) for a in ['IT', 'ITC4'] for i, y in enumerate(ANNI)]
controlla(max(diff) < 0.35, 'tasso calcolato contro tasso ISTAT 15-49 (Italia e Lombardia, 2010-2024): scarto massimo %.2f per 1.000' % max(diff))

# tassi per eta' (provincia di Milano, Italia)
eta = {'classi': [c[0][1:] for c in CLASSI_ETA], 'anni': [2010, 2019, 2024]}
for a in ['ITC45', 'IT']:
    eta[a] = {}
    for y in eta['anni']:
        eta[a][str(y)] = [r2(re_[(a, y)][c] / donne(a, y, e0, e1) * 1000) for c, e0, e1 in CLASSI_ETA]
    eta[a]['n2024'] = [int(re_[(a, 2024)][c]) for c, e0, e1 in CLASSI_ETA]
eta['ITC45']['n2010'] = [int(re_[('ITC45', 2010)][c]) for c, e0, e1 in CLASSI_ETA]
fuori_classi = {y: int(re_[('ITC45', y)]['Y_UN14'] + re_[('ITC45', y)]['Y_GE50'] + re_[('ITC45', y)]['NSP']) for y in (2010, 2024)}
for y in (2010, 2024):
    tot_cl = sum(re_[('ITC45', y)][c] for c, e0, e1 in CLASSI_ETA)
    controlla(int(tot_cl + fuori_classi[y]) == int(re_[('ITC45', y)]['TOTAL']), 'eta\' Milano %d: 7 classi + sotto 15, 50 e piu\', non indicata = totale' % y)
d6 = []
for c, e0, e1 in CLASSI_ETA:
    for r in leggi('42_70_DF_DCIS_IVG_CARATTDON_6__4terr_015146.csv'):
        if r['AGE'] == c and r['RESIDENCE_TERR'] == 'IT' and r['TIME_PERIOD'] == '2024':
            d6.append(abs(r['v'] - eta['IT']['2024'][[x[0] for x in CLASSI_ETA].index(c)]))
controlla(max(d6) < 0.5, 'tassi per eta\' Italia 2024 contro ISTAT: scarto massimo %.2f per 1.000' % max(d6))

# ---------------- chi viene da fuori ----------------
m2 = tab(leggi('42_210_DF_DCIS_IVG_MIGRAZIONE_2__4terr_015146.csv'), 'PLACE_REGISTR_EVENT', 'MIGRATION', {'RESIDENCE_TERR': 'IT'})
da_fuori = {}
for y in (2023, 2024):
    n = m2[('ITC45', y)]['IMMSAM'] + m2[('ITC45', y)]['IMMOTH']
    i = ANNI.index(y)
    da_fuori[str(y)] = {'n': int(n), 'lombardia': int(m2[('ITC45', y)]['IMMSAM']), 'altre_regioni': int(m2[('ITC45', y)]['IMMOTH']),
                        'p': r1(n / tot_ev['ITC45'][i] * 100)}
    # controllo: chi fa l'IVG a Milano = residenti che restano + chi arriva da fuori (scarto: residenza estera o non indicata)
    resta = mg[('ITC45', y)]['NOTMIG']
    da_fuori[str(y)]['scarto'] = int(tot_ev['ITC45'][i] - resta - n)
    controlla(0 <= da_fuori[str(y)]['scarto'] < 0.01 * tot_ev['ITC45'][i], 'IVG a Milano %d: residenti rimaste (%d) + arrivate (%d) = totale (%d) meno %d casi senza residenza italiana' % (y, resta, n, tot_ev['ITC45'][i], da_fuori[str(y)]['scarto']))
vanno = {}
for y in (2010, 2024):
    d = mg[('ITC45', y)]
    vanno[str(y)] = {'n': int(d['EMISAM'] + d['EMIOTH']), 'lombardia': int(d['EMISAM']), 'altre_regioni': int(d['EMIOTH']),
                     'p': r1((d['EMISAM'] + d['EMIOTH']) / sum(d.values()) * 100)}

# ---------------- controlli con IDEE_2.md ----------------
i24, i19, i10 = ANNI.index(2024), ANNI.index(2019), ANNI.index(2010)
controlla(attesa['ITC45']['oltre14'][i24] == 32.7 and attesa['IT']['oltre14'][i24] == 17.9 and attesa['ITC4']['oltre14'][i24] == 28.1, 'attesa oltre 14 giorni 2024 come IDEE_2: 32,7 / 28,1 / 17,9')
controlla(metodo['ITC45'][i24] == 52.1 and metodo['IT'][i24] == 64.2 and metodo['ITC45'][i10] == 1.1 and metodo['ITC45'][i19] == 15.0, 'metodo farmacologico come IDEE_2: Milano 52,1 (2010 1,1; 2019 15,0), Italia 64,2')

# ---------------- scrittura ----------------
os.makedirs(OUT, exist_ok=True)


def scrivi(nome, obj):
    with open(os.path.join(OUT, nome), 'w', encoding='utf-8', newline='') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))


scrivi('tasso.json', {'anni': ANNI, 'aree': [{'k': a, 'n': NOMI[a], 'tasso': tasso[a], 'ivg': ivg_res[a]} for a in AREE_RES]})
scrivi('attesa.json', {'anni': ANNI, 'aree': {a: dict(attesa[a], n=NOMI[a]) for a in attesa}, 'entro8': entro8})
scrivi('metodo.json', {'anni': ANNI, 'aree': [{'k': a, 'n': NOMI[a], 'f': metodo[a], 'tot': tot_ev[a]} for a in AREE_EV]})
scrivi('eta.json', eta)

mi = lambda s: s[i24]
classifica = sorted([a for a in AREE_RES if a not in ('IT', 'ITC4')], key=lambda a: -tasso[a][i24])
riep = {
    'anno': 2024,
    'ivg_luogo': {'2010': tot_ev['ITC45'][i10], '2019': tot_ev['ITC45'][i19], '2024': tot_ev['ITC45'][i24]},
    'ivg_res': {'2010': ivg_res['ITC45'][i10], '2024': ivg_res['ITC45'][i24]},
    'tasso': {a: {'2010': tasso[a][i10], '2020': tasso[a][ANNI.index(2020)], '2024': tasso[a][i24]} for a in AREE_RES},
    'tasso_pos': classifica.index('ITC45') + 1, 'tasso_n': len(classifica),
    'da_fuori': da_fuori, 'vanno_fuori': vanno,
    'attesa': {a: {'2010': attesa[a]['oltre14'][i10], '2019': attesa[a]['oltre14'][i19], '2020': attesa[a]['oltre14'][ANNI.index(2020)], '2024': attesa[a]['oltre14'][i24],
                   'c28_2024': attesa[a]['c28'][i24], 'nsp_2024': attesa[a]['nsp'][i24], 'n_oltre14_2024': attesa[a]['n_oltre14'][i24]} for a in attesa},
    'entro8': {a: {'2019': entro8[a][i19], '2024': entro8[a][i24]} for a in entro8},
    'metodo': {a: {'2010': metodo[a][i10], '2019': metodo[a][i19], '2024': metodo[a][i24]} for a in AREE_EV},
    'metodo_n2024': int(sum(ti[('ITC45', 2024)].get(c, 0) for c in FARMACO)),
    'fuori_classi_eta': fuori_classi,
}
scrivi('riepilogo.json', riep)

# tabella CSV per chi vuole i numeri (punto e virgola, virgola decimale)
buf = io.StringIO()
w = csv.writer(buf, delimiter=';', lineterminator='\r\n')
w.writerow(['anno', 'ivg_in_provincia_di_milano', 'ivg_di_residenti', 'tasso_per_1000_donne_15_49_milano', 'tasso_italia',
            'attesa_oltre_14_giorni_pct_milano', 'attesa_oltre_14_giorni_pct_italia', 'farmacologico_pct_milano', 'farmacologico_pct_italia',
            'entro_8_settimane_pct_milano', 'entro_8_settimane_pct_italia'])
fmt = lambda x: '' if x is None else str(x).replace('.', ',')
for i, y in enumerate(ANNI):
    w.writerow([y, tot_ev['ITC45'][i], ivg_res['ITC45'][i], fmt(tasso['ITC45'][i]), fmt(tasso['IT'][i]),
                fmt(attesa['ITC45']['oltre14'][i]), fmt(attesa['IT']['oltre14'][i]), fmt(metodo['ITC45'][i]), fmt(metodo['IT'][i]),
                fmt(entro8['ITC45'][i]), fmt(entro8['IT'][i])])
with open(os.path.join(OUT, 'ivg_milano.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    f.write(buf.getvalue())

print('\n'.join(CONTROLLI))
print('Milano 2024: IVG in provincia %d, di residenti %d, tasso %.2f (Italia %.2f); posto %d su %d province' % (
    tot_ev['ITC45'][i24], ivg_res['ITC45'][i24], tasso['ITC45'][i24], tasso['IT'][i24], riep['tasso_pos'], riep['tasso_n']))
print('classifica tasso 2024:', ', '.join('%s %.2f' % (NOMI[a], tasso[a][i24]) for a in classifica))
print('da fuori', da_fuori, 'vanno fuori', vanno)
print('entro 8 settimane 2024', {NOMI[a]: entro8[a][i24] for a in entro8})
print('eta Milano', eta['ITC45'])
print('file scritti in', OUT, ':', ', '.join(sorted(os.listdir(OUT))))
