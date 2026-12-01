"""Fondi europei per la ricerca (CORDIS, Commissione europea): contributo UE assegnato agli enti con sede a Milano.
Scrive file NUOVI in docs/universita/data/.  Uso: python -I -X utf8 universita/scripts/05_cordis.py
Fonte: CORDIS, archivi interi in CSV dei tre programmi: Settimo programma quadro (FP7, 2007-2013), Horizon 2020 (2014-2020), Horizon Europe (2021-2027, in corso).
Gli archivi stanno in universita/raw/cordis/ (se mancano li scarica da cordis.europa.eu/data/, i file ufficiali del catalogo dei dati aperti dell'UE).
Licenza dei dati CORDIS: CC BY 4.0 (decisione della Commissione 2011/833/UE).
Metodo:
 - una riga = una partecipazione di un ente a un progetto (file «organization»); somma di «ecContribution» = contributo UE assegnato a quell'ente;
 - si tolgono le «terze parti collegate» (thirdParty): in Horizon Europe il loro importo è già dentro quello del beneficiario, sommarlo lo conterebbe due volte;
 - «ente di Milano» = campo città uguale a Milano / Milan (senza la sigla della provincia); i comuni vicini (Rozzano, Segrate, San Donato...) sono fuori;
 - Italia = campo paese IT; stessa regola per le altre città (Roma, Torino, Bologna, Padova, Napoli);
 - anno = anno di inizio del progetto (file «project»)."""
import os, re, io, csv, json, zipfile, unicodedata, urllib.request
import pandas as pd

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'universita', 'raw', 'cordis')
OUT = os.path.join(R, 'docs', 'universita', 'data')
os.makedirs(RAW, exist_ok=True); os.makedirs(OUT, exist_ok=True)
PROG = [('fp7', 'fp7projects-csv', 'cordis-fp7projects-csv.zip', 'Settimo programma quadro', '2007-2013'),
        ('h2020', 'h2020projects-csv', 'cordis-h2020projects-csv.zip', 'Horizon 2020', '2014-2020'),
        ('he', 'HORIZONprojects-csv', 'cordis-HORIZONprojects-csv.zip', 'Horizon Europe', '2021-2027, in corso')]

def prepara(cart, zipn):
    d = os.path.join(RAW, cart)
    if os.path.exists(os.path.join(d, 'organization.csv')) and os.path.exists(os.path.join(d, 'project.csv')): return d
    z = os.path.join(RAW, zipn)
    if not os.path.exists(z):
        urllib.request.urlretrieve(urllib.request.Request('https://cordis.europa.eu/data/' + zipn, headers={'User-Agent': 'milano-in-dati/1.0'}).full_url, z)
    os.makedirs(d, exist_ok=True)
    with zipfile.ZipFile(z) as zf:
        for n in ('organization.csv', 'project.csv'): zf.extract(n, d)
    return d

RP = re.compile(r'^"(\d+)";"([^"]*)";"([^"]*)";"(.*?)";"(\d{4}-\d\d-\d\d)?";"(\d{4}-\d\d-\d\d)?";"([^"]*)";"([^"]*)"', re.S)
def progetti(d):
    """project.csv ha virgolette rotte dentro il testo: leggiamo solo i primi campi di ogni record."""
    t = open(os.path.join(d, 'project.csv'), encoding='utf-8').read()
    out = {}
    for r in re.split(r'\n(?="\d+";")', t)[1:]:
        m = RP.match(r)
        if m: out[m.group(1)] = {'stato': m.group(3), 'inizio': m.group(5) or ''}
    return out

def asc(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().upper()
    s = re.sub(r'[()\-,.]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()
CITTA = {'Milano': ('MILANO', 'MILAN'), 'Roma': ('ROMA', 'ROME'), 'Torino': ('TORINO', 'TURIN'), 'Bologna': ('BOLOGNA',), 'Padova': ('PADOVA', 'PADUA'), 'Napoli': ('NAPOLI', 'NAPLES')}
SIGLE = {'Milano': 'MI', 'Roma': 'RM', 'Torino': 'TO', 'Bologna': 'BO', 'Padova': 'PD', 'Napoli': 'NA'}
def citta_di(c):
    s = asc(c)
    for nome, alias in CITTA.items():
        s2 = re.sub(r'\s(' + SIGLE[nome] + r'|PROV ' + SIGLE[nome] + r')$', '', s)
        if s2 in alias: return nome
    return None

# nomi: un ente può avere più codici o scritture; riuniamo i principali
def ente(n):
    s = asc(n)
    if s.startswith('FONDAZIONE POLITECNICO'): return 'Fondazione Politecnico di Milano'
    if 'POLITECNICO DI MILANO' in s: return 'Politecnico di Milano'
    if 'BICOCCA' in s: return 'Università di Milano-Bicocca'
    if re.match(r"^UNIVERSITA'? DEGLI STUDI DI MILANO$", s): return 'Università degli Studi di Milano (Statale)'
    if 'BOCCONI' in s: return 'Università Bocconi'
    if 'CATTOLICA' in s: return 'Università Cattolica del Sacro Cuore'
    if 'VITA SALUTE' in s: return 'Università Vita-Salute San Raffaele'
    if 'SAN RAFFAELE' in s: return 'Ospedale e Fondazione San Raffaele'
    if 'MARIO NEGRI' in s: return 'Istituto Mario Negri'
    if 'IFOM' in s: return 'IFOM (oncologia molecolare)'
    if 'ISTITUTO EUROPEO DI ONCOLOGIA' in s: return 'Istituto Europeo di Oncologia'
    if 'TELECOM ITALIA' in s: return 'TIM (Telecom Italia)'
    if 'RICERCA SUL SISTEMA ENERGETICO' in s: return 'RSE (ricerca sul sistema energetico)'
    if 'ISTITUTO NAZIONALE DEI TUMORI' in s: return 'Istituto Nazionale dei Tumori'
    if 'FONDAZIONE REGIONALE PER LA RICERCA BIOMEDICA' in s: return 'Fondazione regionale per la ricerca biomedica'
    if 'HUMAN TECHNOPOLE' in s: return 'Human Technopole'
    if 'COMUNE DI MILANO' in s: return 'Comune di Milano'
    return str(n).strip().title()
TIPO = {'HES': 'Università', 'REC': 'Centri di ricerca e ospedali', 'PRC': 'Imprese', 'PUB': 'Enti pubblici', 'OTH': 'Altri'}

righe = []
anni = []
info = {}
for pid, cart, zipn, nome, periodo in PROG:
    d = prepara(cart, zipn)
    o = pd.read_csv(os.path.join(d, 'organization.csv'), sep=';', dtype=str, low_memory=False)
    n_tot = len(o)
    o = o[o['role'].isin(['coordinator', 'participant', 'partner', 'internationalPartner'])]     # via thirdParty, associatedPartner e la riga con i campi spostati
    o = o.assign(ec=pd.to_numeric(o['ecContribution'], errors='coerce').fillna(0.0), prog=pid)
    pr = progetti(d)
    o['anno'] = o['projectID'].map(lambda x: (pr.get(x) or {}).get('inizio', '')[:4])
    info[pid] = {'nome': nome, 'periodo': periodo, 'righe_file': n_tot, 'righe_usate': len(o), 'progetti_file': len(pr)}
    righe.append(o)
O = pd.concat(righe, ignore_index=True)
IT = O[O['country'] == 'IT'].copy()
IT['citta'] = IT['city'].map(citta_di)
MI = IT[IT['citta'] == 'Milano'].copy()
M = 1e6

# ---------- programmi ----------
progs = []
for pid, cart, zipn, nome, periodo in PROG:
    it = IT[IT.prog == pid]; mi = MI[MI.prog == pid]
    progs.append({'id': pid, 'nome': nome, 'periodo': periodo,
                  'milano_M': round(mi['ec'].sum() / M, 1), 'italia_M': round(it['ec'].sum() / M, 1), 'quota_pct': round(100 * mi['ec'].sum() / it['ec'].sum(), 1),
                  'progetti_milano': int(mi['projectID'].nunique()), 'progetti_italia': int(it['projectID'].nunique()),
                  'coordinati_milano': int((mi['role'] == 'coordinator').sum()), 'partecipazioni_milano': int(len(mi)),
                  'europa_M': round(O[O.prog == pid]['ec'].sum() / M, 1)})
tot_mi = MI['ec'].sum()

# ---------- enti ----------
MI['ente'] = MI['name'].map(ente)
OSPEDALI = ('Ospedale e Fondazione San Raffaele', 'Istituto Europeo di Oncologia')     # nei dati sono società (PRC), ma sono ospedali di ricerca
MI['tipo'] = [('REC' if e in OSPEDALI else t if isinstance(t, str) else 'OTH') for e, t in zip(MI['ente'], MI['activityType'])]
g = MI.groupby('ente')
enti = []
for nome, df in g:
    tipo = df['tipo'].value_counts().index[0]
    r = {'ente': nome, 'tipo': TIPO.get(tipo, 'Altri'), 'progetti': int(df['projectID'].nunique()), 'coordinati': int((df['role'] == 'coordinator').sum())}
    for pid, *_ in PROG: r[pid] = round(df[df.prog == pid]['ec'].sum() / M, 1)
    r['totale'] = round(df['ec'].sum() / M, 1)
    enti.append(r)
enti.sort(key=lambda r: -r['totale'])
tipi = {TIPO.get(k, 'Altri'): round(v / M, 1) for k, v in MI.groupby('tipo')['ec'].sum().sort_values(ascending=False).items()}
n_enti = int(MI['organisationID'].nunique())

# ---------- città a confronto ----------
cit = []
for nome in CITTA:
    df = IT[IT['citta'] == nome]
    r = {'citta': nome}
    for pid, *_ in PROG: r[pid] = round(df[df.prog == pid]['ec'].sum() / M, 1)
    r['totale'] = round(df['ec'].sum() / M, 1)
    r['progetti'] = int(df['projectID'].nunique())
    cit.append(r)
cit.sort(key=lambda r: -r['totale'])
it_tot = {pid: round(IT[IT.prog == pid]['ec'].sum() / M, 1) for pid, *_ in PROG}

# ---------- per anno di inizio del progetto ----------
ya = []
for pid, *_ in PROG:
    mi = MI[MI.prog == pid]
    for a, v in mi.groupby('anno')['ec'].sum().items():
        if a: ya.append({'anno': int(a), 'prog': pid, 'milano_M': round(v / M, 1)})
ya.sort(key=lambda r: (r['anno'], r['prog']))

# ---------- controlli ----------
nuts = IT[IT['nutsCode'].fillna('').str.startswith('ITC4C') & (IT['citta'] != 'Milano')]
extra = {pid: round(nuts[nuts.prog == pid]['ec'].sum() / M, 1) for pid, *_ in PROG}
sedi = IT[(IT['citta'] == 'Roma') & IT['name'].map(asc).str.contains('CONSIGLIO NAZIONALE DELLE RICERCHE|AGENZIA NAZIONALE PER LE NUOVE TECNOLOGIE')]      # CNR ed ENEA: tutti gli istituti sotto la sede legale di Roma
ctrl = {'roma_cnr_enea_M': round(sedi['ec'].sum() / M, 1), 'milano_per_nuts3_ma_non_citta_M': extra, 'rozzano_M': round(IT[IT['city'].map(asc).str.startswith('ROZZANO')]['ec'].sum() / M, 1),
        'enti_milano': n_enti, 'righe_per_citta_milano': int(len(MI)), 'dati': info}

res = {'meta': {'fonte': 'CORDIS, Commissione europea (CC BY 4.0)', 'scaricato': '1 dicembre 2026'},
       'programmi': progs, 'milano_totale_M': round(tot_mi / M, 1), 'italia_totale_M': round(IT['ec'].sum() / M, 1),
       'enti': enti[:40], 'tipi_M': tipi, 'citta': cit, 'italia_per_programma_M': it_tot, 'anni': ya, 'controlli': ctrl}
json.dump(res, open(os.path.join(OUT, 'fondi_europei.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

def csvw(nome, head, rows):
    with open(os.path.join(OUT, nome), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';'); w.writerow(head); w.writerows(rows)
csvw('fondi_europei_programmi.csv', ['programma', 'periodo', 'milano_milioni_euro', 'italia_milioni_euro', 'quota_milano_su_italia_pct', 'progetti_con_enti_di_milano'],
     [[p['nome'], p['periodo'], p['milano_M'], p['italia_M'], p['quota_pct'], p['progetti_milano']] for p in progs])
csvw('fondi_europei_enti.csv', ['ente', 'tipo', 'FP7_milioni', 'Horizon2020_milioni', 'HorizonEurope_milioni', 'totale_milioni', 'progetti'],
     [[e['ente'], e['tipo'], e['fp7'], e['h2020'], e['he'], e['totale'], e['progetti']] for e in enti[:40]])
csvw('fondi_europei_citta.csv', ['citta', 'FP7_milioni', 'Horizon2020_milioni', 'HorizonEurope_milioni', 'totale_milioni'],
     [[c['citta'], c['fp7'], c['h2020'], c['he'], c['totale']] for c in cit])
csvw('fondi_europei_anni.csv', ['anno_inizio_progetto', 'programma', 'milano_milioni_euro'], [[a['anno'], a['prog'], a['milano_M']] for a in ya])

print(json.dumps(info, indent=1))
for p in progs: print(p)
print('Totale Milano M', res['milano_totale_M'], 'Italia', res['italia_totale_M'], 'quota', round(100 * tot_mi / IT['ec'].sum(), 1))
print('Tipi', tipi)
for e in enti[:16]: print(e)
for c in cit: print(c)
print('Italia per programma', it_tot)
print('Anni', ya)
print('Controlli', {k: v for k, v in ctrl.items() if k != 'dati'})
