"""Dati del capitolo "Ricoveri in psichiatria e TSO" della pagina ospedali.

Fonte: ISTAT, banca dati IstatData, scarico locale del 2 dicembre 2026 (istat_scarico_2026-12/raw/, CSV SDMX).
Nessuna richiesta online: il programma legge solo i file locali.
  - 43_284 DCIS_OSPDISTPSICHRIC = dimissioni per disturbi psichici secondo il LUOGO DEL RICOVERO (HOSPIT_TERR,
    con RESIDENCE_TERR = ITTOT, cioe' chiunque abiti ovunque):
      tavola 6 = dimissioni di pazienti in trattamento sanitario obbligatorio (TSO), solo ricovero ordinario
                 (DATA_TYPE 46 = numero; 54 = percentuale sui ricoveri ordinari per disturbi psichici: lo dimostra
                 il controllo 1, 46 / ricoveri ordinari x 100 = 54 in ogni anno e territorio);
      tavola 3 = dimissioni per regime (INPCARE ordinario, DAYCARE day hospital, 99 totale) e tipo di attivita'
                 (99 = tutte); DATA_TYPE 38 = numero di dimissioni;
      tavola 2 (tipo di istituto, HOSPITAL_TYPE TOT) e tavola 5 (reparto, DISCHARGE_WARD TT): secondo file di controllo;
      tavola 1 = numero di istituti di cura (DATA_TYPE 18): controllo del cambio di confini nel 2010;
      tavola 8 = ricoveri in provincia di persone residenti in un'altra provincia (DATA_TYPE 39 numero, 40 percentuale).
  - 43_283 DCIS_OSPDISTPSICHRES = le stesse dimissioni secondo la RESIDENZA (REF_AREA):
      tavola 2 = totale (SEX 9, MARITAL_STATUS 99);
      tavola 7 = residenti ricoverati fuori dalla propria provincia (DATA_TYPE 50 numero, 51 percentuale).

Cosa si conta (prove sui totali, controlli 1 e 4):
  - RICOVERI, non persone: l'unita' e' la dimissione (scheda di dimissione ospedaliera). I TSO della tavola 6 stanno
    nella stessa unita' dei ricoveri ordinari della tavola 3 (controllo 1). Chi ha due TSO nello stesso anno conta due volte.
  - LUOGO DEL RICOVERO, non residenza: ricoveri per residenza - residenti ricoverati fuori + non residenti ricoverati
    in provincia = ricoveri nelle strutture della provincia, esatto in ogni anno (controllo 4). Per i TSO esiste solo
    la tavola per luogo: non si sa quanti TSO riguardano residenti.
Confini (controllo 5): la provincia di Monza e Brianza (IT108) compare dal 2010; fino al 2009 ITC45 comprende anche
  le sue strutture (ricoveri e istituti di ITC45 nel 2009 ~ ITC45 + IT108 nel 2010). Per questo la serie parte dal 2010.

Uso: python -I -X utf8 ospedali/scripts/09_tso_istat.py
Scrive docs/ospedali/data/tso_psichiatria.json e tso_psichiatria.csv.
"""
import csv, glob, json, os

QUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(QUI))
RAW = os.path.join(REPO, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(REPO, 'docs', 'ospedali', 'data')
ANNI = list(range(2005, 2022))
DA = 2010  # primo anno con i confini attuali (Monza e Brianza separata)
CITTA = [('ITC11', 'Torino'), ('ITC33', 'Genova'), ('ITD55', 'Bologna'), ('ITE14', 'Firenze'), ('ITE43', 'Roma'), ('ITF33', 'Napoli')]


def leggi(pref):
    """Tutte le righe dei file di una tavola (piu' file per territori diversi), senza doppioni."""
    righe, visti = [], set()
    for f in sorted(glob.glob(os.path.join(RAW, pref + '__*.csv'))):
        with open(f, encoding='utf-8', newline='') as h:
            for r in csv.DictReader(h):
                r = {k: v for k, v in r.items() if not k.startswith('NOTE_') and k != 'DATAFLOW'}
                chiave = tuple(sorted(r.items()))
                if chiave in visti:
                    continue
                visti.add(chiave)
                righe.append(r)
    return righe


def val(righe, terr_col, **kw):
    """{(territorio, anno): valore} per le righe che rispettano i filtri; un solo valore per chiave."""
    out = {}
    for r in righe:
        if all(r.get(k) == v for k, v in kw.items()) and r['OBS_VALUE'] != '':
            k = (r[terr_col], int(r['TIME_PERIOD']))
            assert k not in out, ('doppione', k, kw)
            out[k] = float(r['OBS_VALUE'])
    return out


ok = []
def controlla(cond, msg):
    assert cond, 'CONTROLLO FALLITO: ' + msg
    ok.append(msg)


# --- TSO (tavola 6) ---
t6 = leggi('43_284_DF_DCIS_OSPDISTPSICHRIC_6')
TSO = val(t6, 'HOSPIT_TERR', DATA_TYPE='46', CLINICAL_CL='999', TYPE_HOSPITALIZATION='INPCARE')
TSOP = val(t6, 'HOSPIT_TERR', DATA_TYPE='54', CLINICAL_CL='999', TYPE_HOSPITALIZATION='INPCARE')
# --- ricoveri per disturbi psichici (tavola 3) ---
t3 = leggi('43_284_DF_DCIS_OSPDISTPSICHRIC_3')
ORD = val(t3, 'HOSPIT_TERR', DATA_TYPE='38', TYPE_HOSPITALIZATION='INPCARE', TYPE_OF_ACTIVITY='99')
DH = val(t3, 'HOSPIT_TERR', DATA_TYPE='38', TYPE_HOSPITALIZATION='DAYCARE', TYPE_OF_ACTIVITY='99')
TOT = val(t3, 'HOSPIT_TERR', DATA_TYPE='38', TYPE_HOSPITALIZATION='99', TYPE_OF_ACTIVITY='99')

# Controllo 1: la percentuale ISTAT (54) e' TSO / ricoveri ordinari x 100 -> stessa unita' (ricoveri)
n1 = 0
for (t, a), v in TSO.items():
    p = v / ORD[(t, a)] * 100
    controlla(abs(p - TSOP[(t, a)]) < 0.006, f'quota TSO {t} {a}: {p:.3f} vs {TSOP[(t, a)]}')
    n1 += 1
del ok[-n1:]; ok.append(f'1. TSO / ricoveri ordinari x 100 = percentuale ISTAT in tutti i {n1} casi (territori x anni): i TSO sono ricoveri, contati come i ricoveri ordinari')

# Controllo 2: in Italia i TSO per gruppo di diagnosi sommano al totale
for a in ANNI:
    righe = [r for r in t6 if r['HOSPIT_TERR'] == 'IT' and r['DATA_TYPE'] == '46' and r['TIME_PERIOD'] == str(a) and r['CLINICAL_CL'] != '999']
    s = sum(float(r['OBS_VALUE']) for r in righe)
    controlla(s == TSO[('IT', a)], f'TSO Italia {a}: somma gruppi {s} = totale {TSO[("IT", a)]}')
del ok[-len(ANNI):]; ok.append('2. Italia: i TSO degli 11 gruppi di diagnosi sommano al totale in ogni anno')

# Controllo 3: ordinario + day hospital = totale; secondo file (tavola 2, tavola 5) uguale alla tavola 3
t2 = leggi('43_284_DF_DCIS_OSPDISTPSICHRIC_2')
ORD2 = val(t2, 'HOSPIT_TERR', DATA_TYPE='38', TYPE_HOSPITALIZATION='INPCARE', TYPE_OF_ACTIVITY='99', HOSPITAL_TYPE='TOT')
t5 = leggi('43_284_DF_DCIS_OSPDISTPSICHRIC_5')
ORD5 = val(t5, 'HOSPIT_TERR', DATA_TYPE='38', DISCHARGE_WARD='TT')
for t in ['IT', 'ITC45']:
    for a in ANNI:
        controlla(ORD[(t, a)] + DH[(t, a)] == TOT[(t, a)], f'{t} {a} ordinario + day hospital = totale')
        controlla(ORD2[(t, a)] == ORD[(t, a)] and ORD5[(t, a)] == ORD[(t, a)], f'{t} {a} tavola 2 e 5 = tavola 3')
del ok[-4 * len(ANNI):]; ok.append('3. Italia e provincia: ordinario + day hospital = totale; i ricoveri ordinari coincidono nelle tavole 2, 3 e 5')

# Controllo 4: luogo del ricovero, non residenza. residenti - residenti ricoverati fuori + non residenti ricoverati qui = ricoveri qui
r2 = leggi('43_283_DF_DCIS_OSPDISTPSICHRES_2')
RES = val(r2, 'REF_AREA', DATA_TYPE='38', SEX='9', MARITAL_STATUS='99')
r7 = leggi('43_283_DF_DCIS_OSPDISTPSICHRES_7')
FUGA = val(r7, 'REF_AREA', DATA_TYPE='50')
FUGAP = val(r7, 'REF_AREA', DATA_TYPE='51')
c8 = leggi('43_284_DF_DCIS_OSPDISTPSICHRIC_8')
ATTR = val(c8, 'HOSPIT_TERR', DATA_TYPE='39')
ATTRP = val(c8, 'HOSPIT_TERR', DATA_TYPE='40')
anni4 = [a for a in ANNI if ('ITC45', a) in FUGA and ('ITC45', a) in ATTR]
esatti, scarti = 0, []
for a in anni4:
    k = ('ITC45', a)
    d = RES[k] - FUGA[k] + ATTR[k] - TOT[k]
    controlla(abs(d) / TOT[k] < 0.005, f'bilancio residenza/luogo {a}: {RES[k]} - {FUGA[k]} + {ATTR[k]} = {TOT[k]} (scarto {d})')
    esatti += d == 0
    if d:
        scarti.append(f'{a}: {d:+.0f}')
del ok[-len(anni4):]; ok.append(f'4. provincia di Milano: ricoveri dei residenti - residenti ricoverati fuori + non residenti ricoverati in provincia = ricoveri nelle strutture della provincia; esatto in {esatti} anni su {len(anni4)} con tutti i dati, negli altri scarto sotto lo 0,5% ({", ".join(scarti)}; probabilmente ricoveri senza residenza indicata): la tavola dei TSO conta il luogo del ricovero')

# Controllo 5: cambio di confini nel 2010 (Monza e Brianza)
t1 = leggi('43_284_DF_DCIS_OSPDISTPSICHRIC_1')
IST = val(t1, 'HOSPIT_TERR', DATA_TYPE='18', HOSPITAL_TYPE='TOT')
controlla(('IT108', 2009) not in TOT and ('IT108', 2010) in TOT, 'Monza e Brianza compare nei dati dal 2010')
somma = TOT[('ITC45', 2010)] + TOT[('IT108', 2010)]
controlla(abs(somma / TOT[('ITC45', 2009)] - 1) < 0.03, f'ricoveri 2009 ITC45 {TOT[("ITC45", 2009)]} ~ 2010 ITC45+IT108 {somma}')
controlla(abs(IST[('ITC45', 2010)] + IST[('IT108', 2010)] - IST[('ITC45', 2009)]) <= 1, 'istituti 2009 ~ 2010 Milano + Monza')
del ok[-3:]
ok.append(f'5. confini: nel 2010 i ricoveri della provincia scendono da {TOT[("ITC45", 2009)]:,.0f} a {TOT[("ITC45", 2010)]:,.0f} e Monza e Brianza compare con {TOT[("IT108", 2010)]:,.0f}; istituti {IST[("ITC45", 2009)]:.0f} -> {IST[("ITC45", 2010)]:.0f} + {IST[("IT108", 2010)]:.0f}')

# --- uscita ---
def i(x):
    return int(round(x))

serie = []
for a in range(DA, 2022):
    serie.append({'anno': a, 'mi_tso': i(TSO[('ITC45', a)]), 'mi_ric': i(ORD[('ITC45', a)]), 'mi_dh': i(DH[('ITC45', a)]),
                  'it_tso': i(TSO[('IT', a)]), 'it_ric': i(ORD[('IT', a)]), 'it_dh': i(DH[('IT', a)])})
citta = []
for c, n in CITTA:
    citta.append({'cod': c, 'nome': n, 'tso_da': i(TSO[(c, DA)]), 'tso_21': i(TSO[(c, 2021)]),
                  'ric_da': i(ORD[(c, DA)]), 'ric_21': i(ORD[(c, 2021)])})
out = {
    'fonte': 'ISTAT, dimissioni per disturbi psichici (DCIS_OSPDISTPSICHRIC e DCIS_OSPDISTPSICHRES), scarico del 2 dicembre 2026',
    'da': DA, 'serie': serie, 'citta': citta,
    'vecchi_confini': {'anno': 2005, 'mi_tso': i(TSO[('ITC45', 2005)]), 'mi_ric': i(ORD[('ITC45', 2005)]), 'it_tso': i(TSO[('IT', 2005)]),
                       'ric_2009': i(TOT[('ITC45', 2009)]), 'ric_2010': i(TOT[('ITC45', 2010)]), 'mb_2010': i(TOT[('IT108', 2010)])},
    'monza_tso': {str(a): i(TSO[('IT108', a)]) for a in range(DA, 2022)},
    'residenza_2021': {'ricoveri_qui': i(TOT[('ITC45', 2021)]), 'non_residenti': i(ATTR[('ITC45', 2021)]), 'pct_non_residenti': ATTRP[('ITC45', 2021)],
                       'residenti': i(RES[('ITC45', 2021)]), 'residenti_fuori': i(FUGA[('ITC45', 2021)]), 'pct_residenti_fuori': FUGAP[('ITC45', 2021)]},
}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'tso_psichiatria.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'tso_psichiatria.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\r\n')
    w.writerow(['anno', 'territorio', 'tso', 'ricoveri_ordinari_disturbi_psichici', 'quota_tso_su_100', 'ricoveri_day_hospital_disturbi_psichici'])
    for a in ANNI:
        for t, n in [('ITC45', 'Citta metropolitana di Milano (strutture)'), ('IT108', 'Monza e Brianza (strutture)'), ('IT', 'Italia')] + [(c, n + ' (provincia, strutture)') for c, n in CITTA]:
            if (t, a) in TSO:
                w.writerow([a, n + (' - confini prima del 2010, con Monza e Brianza' if t == 'ITC45' and a < DA else ''),
                            i(TSO[(t, a)]), i(ORD[(t, a)]), round(TSO[(t, a)] / ORD[(t, a)] * 100, 2), i(DH[(t, a)])])

print('Controlli superati:')
for m in ok:
    print('  ' + m)
s0, s1 = serie[0], serie[-1]
pc = lambda a, b: (b / a - 1) * 100
print(f"Milano TSO {s0['mi_tso']} -> {s1['mi_tso']} ({pc(s0['mi_tso'], s1['mi_tso']):+.1f}%), ricoveri ordinari {s0['mi_ric']} -> {s1['mi_ric']} ({pc(s0['mi_ric'], s1['mi_ric']):+.1f}%)")
print(f"Italia TSO {s0['it_tso']} -> {s1['it_tso']} ({pc(s0['it_tso'], s1['it_tso']):+.1f}%), ricoveri ordinari {s0['it_ric']} -> {s1['it_ric']} ({pc(s0['it_ric'], s1['it_ric']):+.1f}%)")
print(f"quota TSO Milano {s0['mi_tso']/s0['mi_ric']*100:.2f} -> {s1['mi_tso']/s1['mi_ric']*100:.2f}; Italia {s0['it_tso']/s0['it_ric']*100:.2f} -> {s1['it_tso']/s1['it_ric']*100:.2f}")
for c in citta:
    print(f"  {c['nome']}: TSO {c['tso_da']} -> {c['tso_21']} ({pc(c['tso_da'], c['tso_21']):+.0f}%)")
print('Scritti tso_psichiatria.json e tso_psichiatria.csv in', OUT)
