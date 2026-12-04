r"""Dati per due capitoli nuovi della pagina docs\bilancio-comune: "Ogni entrata, anno per anno" e "Milano e le altre grandi citta'".

FONTI (tutte gia' sul PC, nessuna richiesta online):
  1. Bilancio del Comune di Milano, consuntivi 2015-2025 (dati.comune.milano.it, CC BY 4.0, scaricati il 29-30/10/2026):
       <bilancio-comune>\pulito\entrate.csv          (titolo / tipologia / categoria / IV livello, colonna da_usare)
       <bilancio-comune>\pulito\bilancio_capitoli.csv (capitoli: PNRR, fondi europei, dividendi per societa')
     e i numeri gia' pubblicati nella pagina (<docs>\bilancio-comune\data\riepilogo.json: tributi, biglietti TPL, Area C, abitanti, FOI).
     Sono ACCERTAMENTI (entrate dovute per l'anno), come il resto della pagina.
  2. SIOPE, "Movimenti cumulati mensili di Entrata" (BDAP, Ragioneria generale dello Stato, CC BY), un file per regione e anno,
     filtrato sulle 7 citta' dalla pagina Tasse il 3/11/2026: <tasse>\raw\siope\siope_entrate_<Regione>_<anno>.csv.
     Sono INCASSI di cassa: si prende il valore cumulato di dicembre.
  3. Abitanti delle 7 citta': residenti ISTAT al 1 gennaio (<tasse>\pulito\popolazione_1gen_citta.csv, gia' controllata dalla pagina Tasse).
  4. Prezzi: indice FOI senza tabacchi, 2025 = 100 (stesso indice della pagina).

METODO
  - Milano, una voce alla volta: una sola edizione del bilancio per anno (da_usare; per i capitoli l'edizione piu' recente che contiene l'anno).
    Voci per codice del piano dei conti; PNRR, altri fondi europei e dividendi per societa' scelti dal NOME del capitolo (stima).
    euro di oggi = importo * 100 / FOI(anno); a testa = diviso gli abitanti usati dalla pagina (2025 = 2024, stima).
  - Citta': incassi SIOPE di dicembre per codice gestionale (11 caratteri: E + titolo + tipologia(2) + categoria(2) + IV livello(2) + V(3)).
    Si contano i titoli 1-4 (tasse, trasferimenti, entrate proprie, entrate per investimenti); NON prestiti (6), anticipazioni (7),
    partite di giro (9), riduzione di attivita' finanziarie (5) e "incassi da regolarizzare" (E0, non attribuiti a una voce).
    Il fondo di solidarieta' comunale (titolo 1, tipologia 301) va con lo Stato: e' un trasferimento, anche se sta tra le tasse.
    Anni: 2023 e 2025. Il 2024 si salta per tutte: a fine 2024 Milano aveva 601 milioni incassati ma non attribuiti (Roma 333, Napoli 134).
    Ogni anno in euro di oggi e diviso i residenti al 1 gennaio, poi media dei due anni.
CONTROLLI (escono con codice 1 se uno fallisce): somme delle voci = totali di titolo; gruppi delle citta' = totale titoli 1-4;
  PNRR <= contributi + trasferimenti; dividendi per societa' = dividendi totali; 73 milioni "impianti sportivi" in SIOPE 2025 (San Siro).
Uso: python -I -X utf8 entrate_capitoli.py <cartella bilancio-comune> <cartella tasse> <cartella docs>
"""
import sys, os, json, glob, math
import pandas as pd

BC, TA, DOCS = sys.argv[1], sys.argv[2], sys.argv[3]
PUL = os.path.join(BC, 'pulito')
OUT = os.path.join(DOCS, 'bilancio-comune', 'data')
ANNI = list(range(2015, 2026))
ERR = []


def ctrl(ok, msg):
    print(('ok   ' if ok else 'ERRORE ') + msg)
    if not ok:
        ERR.append(msg)


R = json.load(open(os.path.join(OUT, 'riepilogo.json'), encoding='utf-8'))
assert R['meta']['anni'] == ANNI
FOI = dict(zip(ANNI, R['indice_foi']))
POP = dict(zip(ANNI, R['abitanti']['usati']))


def M(x):
    return round(float(x) / 1e6, 2)


# ---------------------------------------------------------------- 1. Milano, accertamenti
e = pd.read_csv(os.path.join(PUL, 'entrate.csv'), sep=';', low_memory=False)
e = e[(e.fase == 'consuntivo') & (e.da_usare == 1) & (e.anno.between(2015, 2025))]
ctrl(sorted(e.groupby('anno').fonte.nunique().unique()) == [1], 'entrate.csv: una sola edizione per anno')


def serie_e(q):
    g = e.query(q).groupby('anno').importo.sum()
    return [float(g.get(a, 0.0)) for a in ANNI]


c = pd.read_csv(os.path.join(PUL, 'bilancio_capitoli.csv'), sep=';', low_memory=False)
c = c[(c.tipo == 'entrate') & (c.fase == 'consuntivo') & c.anno.between(2015, 2025)]
ORD = ['ds397', 'ds396', 'ds399', 'ds400', 'ds401', 'ds1936', 'ds2352', 'ds2738', 'ds2956', 'ds3013']
c = c.assign(o=c.fonte.map(ORD.index))
c = c[c.o == c.anno.map(c.groupby('anno').o.max())]
c = c.assign(D=c.desc_capitolo.astype(str).str.upper().str.strip())
ctrl(abs(c[c.liv1.between(1, 4)].importo.sum() - e[e.titolo.between(1, 4)].importo.sum()) < 1e4,
     'capitoli (una edizione per anno) = entrate.csv sui titoli 1-4')


def serie_c(mask):
    g = c[mask].groupby('anno').importo.sum()
    return [float(g.get(a, 0.0)) for a in ANNI]


TRIB = {t['id']: [x * 1e6 for x in t['nom_milioni']] for t in R['entrate']['tributi']}
pnrr_m = c.D.str.startswith('PNRR') & c.liv1.isin([2, 4])
compl_m = c.D.str.contains('PNRR') & ~c.D.str.startswith('PNRR') & c.liv1.isin([2, 4])
ue_m = (c.D.str.contains(r'PON |PON-|REACT|UNIONE EUROPEA|PROGETTI UE|FESR|POR-FSE|COMUNITARI|H2020|EUROPE|U\.E\.|TERRITORIO UE')
        & ~c.D.str.contains('SPONSORIZZ') & ~c.D.str.contains('PNRR') & c.liv1.isin([2, 4]))
a2a_m = c.D.str.contains('DIVIDENDI A2A')
sea_m = c.D.str.contains(r'DIVIDENDI S\.E\.A\.')

V = [  # id, nome, gruppo, serie euro, nota
    ('tutte', 'Tutte le entrate, senza prestiti', 'tot', serie_e('titolo>=1 and titolo<=4'),
     'Tasse, trasferimenti, entrate proprie ed entrate per investire (titoli 1-4). Non ci sono prestiti, prelievi dai conti in banca e partite di giro.'),
    ('imu', 'IMU e TASI (tasse sulla casa)', 'tasse', TRIB['casa'], 'Solo la parte ordinaria; il recupero degli importi non pagati è una voce a parte.'),
    ('tari', 'TARI (tassa sui rifiuti)', 'tasse', TRIB['rifiuti'], ''),
    ('irpef', 'Addizionale comunale IRPEF', 'tasse', TRIB['irpef'], 'Il Comune la mette a bilancio con cifre tonde, stimate: non è l’importo pagato dai milanesi in quell’anno.'),
    ('soggiorno', 'Imposta di soggiorno', 'tasse', TRIB['soggiorno'], 'La pagano i visitatori che dormono a Milano, non i residenti.'),
    ('evasione', 'Recupero di tasse non pagate', 'tasse', TRIB['evasione'], 'IMU, TARI, pubblicità e altri tributi chiesti dopo un controllo: dovuti, non tutti incassati.'),
    ('stato', 'Trasferimenti dallo Stato', 'trasf', serie_e('titolo==2 and tipologia==1 and categoria==1 and livello4==1'),
     'Soldi dei ministeri per la spesa di tutti i giorni (titolo 2). Nel 2020 e nel 2021 ci sono i fondi straordinari per il Covid.'),
    ('locali', 'Trasferimenti da Regione e altri enti locali', 'trasf', serie_e('titolo==2 and tipologia==1 and categoria==1 and livello4==2'),
     'Regione Lombardia, Agenzia del trasporto pubblico, Città metropolitana e altri enti locali: circa 265 milioni l’anno sono i contributi per il trasporto pubblico.'),
    ('tpl', 'Biglietti del trasporto pubblico', 'propri', [x * 1e6 for x in R['voci']['tpl']['tariffe']['nom_milioni']],
     'A Milano i biglietti di ATM entrano nel bilancio del Comune, che poi paga il servizio: in molte altre città non è così.'),
    ('multe', 'Multe e sanzioni, tutte', 'propri', serie_e('titolo==3 and tipologia==2'),
     'Multe del codice della strada e altre sanzioni, anche di anni precedenti: messe a bilancio come dovute, non tutte pagate.'),
    ('areac', 'Area C', 'propri', [x * 1e6 for x in R['voci']['area_c']['nom_milioni']], ''),
    ('dividendi', 'Dividendi, tutte le società', 'propri', serie_e('titolo==3 and tipologia==4 and categoria==2'),
     'La parte di utile che le società del Comune versano al Comune.'),
    ('a2a', 'Dividendi di A2A (energia, acqua, rifiuti)', 'propri', serie_c(a2a_m), 'Capitolo scelto dal nome.'),
    ('sea', 'Dividendi di SEA (aeroporti)', 'propri', serie_c(sea_m), 'Capitoli scelti dal nome; nel 2024 e nel 2025 ci sono anche dividendi straordinari.'),
    ('contrib', 'Contributi per gli investimenti', 'inv', serie_e('titolo==4 and tipologia==2'),
     'Soldi di Stato, Regione, Unione europea e imprese per costruire e rinnovare (titolo 4), compreso il PNRR.'),
    ('pnrr', 'Fondi PNRR', 'inv', serie_c(pnrr_m),
     'Capitoli che cominciano con «PNRR», per investimenti e spesa corrente: arrivano dai ministeri, ma vengono dal fondo europeo per la ripresa dopo il Covid.'),
    ('ue', 'Altri fondi europei', 'inv', serie_c(ue_m),
     'PON Metro, REACT-EU, Fondo sociale e progetti UE, anche quando arrivano passando dallo Stato o dalla Regione: capitoli scelti dal nome.'),
    ('vendite', 'Vendite di immobili e terreni', 'inv', serie_e('titolo==4 and tipologia==4'),
     'Immobili, aree, diritti di superficie. Nel 2025 il Comune ha venduto a Inter e Milan lo stadio di San Siro e le aree intorno '
     'per circa 197 milioni, da pagare a rate: alla firma, il 5 novembre 2025, ne sono arrivati 73, che nei conti di cassa compaiono '
     'come «vendita di impianti sportivi». Il bilancio non dice quali beni ci sono dentro le vendite di ogni anno.'),
    ('permessi', 'Permessi di costruire', 'inv', serie_e('titolo==4 and tipologia==5 and categoria==1'),
     'Quello che pagano i costruttori al Comune per le opere di urbanizzazione.'),
    ('prestiti', 'Mutui e prestiti presi', 'inv', serie_e('titolo==6'),
     'Non sono soldi del Comune: vanno restituiti con gli interessi. Sono fuori dal totale delle entrate.'),
]

# controlli Milano
tot = serie_e('titolo>=1 and titolo<=4')
for i, a in enumerate(ANNI):
    ctrl(abs(TRIB['totale'][i] - float(e[(e.anno == a) & (e.titolo == 1)].importo.sum())) < 2e4, f'tributi pagina = titolo 1 ({a})')
    dvs = serie_c(c.D.str.contains('DIVIDEND') & (c.liv1 == 3))[i]
    dvt = [v for v in V if v[0] == 'dividendi'][0][3][i]
    ctrl(abs(dvs - dvt) < 2e4, f'capitoli DIVIDENDI = tipologia dividendi ({a}: {dvs/1e6:.1f} M)')
    pn = serie_c(pnrr_m)[i]
    ct = serie_e('titolo==4 and tipologia==2')[i] + serie_e('titolo==2')[i]
    ctrl(pn <= ct, f'PNRR <= contributi + trasferimenti ({a})')
compl = serie_c(compl_m)

voci = []
for vid, nome, gr, s, nota in V:
    reale = [s[i] * 100 / FOI[a] for i, a in enumerate(ANNI)]
    voci.append({'id': vid, 'nome': nome, 'gruppo': gr, 'nota': nota,
                 'nom_milioni': [M(x) for x in s], 'reale_milioni': [M(x) for x in reale],
                 'reale_pc': [round(reale[i] / POP[a], 2) for i, a in enumerate(ANNI)],
                 'nom_pc': [round(s[i] / POP[a], 2) for i, a in enumerate(ANNI)]})

# ---------------------------------------------------------------- 2. citta', incassi SIOPE
fr = []
for f in sorted(glob.glob(os.path.join(TA, 'raw', 'siope', 'siope_entrate_*.csv'))):
    d = pd.read_csv(f, sep=';', dtype=str, encoding='utf-8')
    d.columns = [x.strip() for x in d.columns]
    d = d[[x for x in d.columns if x and not x.startswith('Unnamed')]]
    d = d[d['Anno/Mese calendario'].str.endswith('/12')]
    fr.append(d)
s = pd.concat(fr)
s['imp'] = s['Importo cumulato'].astype(float)
s['anno'] = s['Anno/Mese calendario'].str[:4].astype(int)
s['cod'] = s['Codice Gestionale Enti Locali'].str.strip()
NOMI = {'COMUNE DI MILANO': 'Milano', 'ROMA CAPITALE': 'Roma', 'COMUNE DI TORINO': 'Torino', 'COMUNE DI NAPOLI': 'Napoli',
        'COMUNE DI BOLOGNA': 'Bologna', 'COMUNE DI FIRENZE': 'Firenze', 'COMUNE DI GENOVA': 'Genova'}
s['citta'] = s['Descrizione Ente BDAP'].map(NOMI)
ctrl(s.citta.notna().all(), 'SIOPE: solo le 7 citta\'')
s = s[s.cod.str.len() == 11]   # nuovo piano dei conti (dal 2017); Milano 2015-2016 ha il vecchio schema: non serve
ctrl(abs(s[(s.citta == 'Milano') & (s.anno == 2025) & (s.cod == 'E4040108015')].imp.sum() - 73e6) < 1,
     'SIOPE Milano 2025: 73.000.000,00 euro "Alienazione di impianti sportivi" = prima rata di San Siro')


def gruppo(cod):
    # tip = titolo + tipologia (es. '101' = titolo 1 tipologia 01; '103' = titolo 1 tipologia 03, fondi perequativi)
    t, tip, cat, l4 = cod[1], cod[1:4], cod[4:6], cod[6:8]
    if t == '1':
        if tip == '103':
            return 'stato', 'fsc'
        sub = {'06': 'casa', '08': 'casa', '76': 'casa', '16': 'addizionale', '41': 'soggiorno',
               '51': 'rifiuti', '61': 'rifiuti', '60': 'rifiuti'}.get(l4, 'altre_tasse') if (tip == '101' and cat == '01') else 'altre_tasse'
        return 'tasse', sub
    if t == '2':
        if tip == '201' and cat == '01' and l4 == '01':
            return 'stato', 'stato_correnti'
        return 'regione', ('regione_locali' if (tip == '201' and cat == '01' and l4 == '02') else 'altri_enti')
    if t == '3':
        return {'301': ('servizi', 'servizi'), '302': ('multe', 'multe'), '303': ('dividendi', 'interessi'),
                '304': ('dividendi', 'dividendi'), '305': ('rimborsi', 'rimborsi')}.get(tip, ('rimborsi', 'rimborsi'))
    if t == '4':
        if tip == '402':
            return 'inv', ('inv_stato' if cat == '01' and l4 == '01' else 'inv_altri')
        return 'vendite', ('vendite' if tip == '404' else 'permessi_altro')
    return None, None


s = s[s.cod.str[1].isin(list('1234'))]
g = s.cod.map(gruppo)
s['gr'] = [x[0] for x in g]
s['sub'] = [x[1] for x in g]
pop = pd.read_csv(os.path.join(TA, 'pulito', 'popolazione_1gen_citta.csv'), sep=';')
pop['citta'] = pop.citta.str.capitalize()
POPC = {(r.citta, r.anno_1_gennaio): float(r.residenti) for r in pop.itertuples()}
ANNI_C = [2023, 2025]
GR = ['tasse', 'stato', 'regione', 'servizi', 'multe', 'dividendi', 'rimborsi', 'inv', 'vendite']
SUB = ['casa', 'addizionale', 'rifiuti', 'soggiorno', 'altre_tasse', 'fsc', 'stato_correnti', 'regione_locali', 'altri_enti',
       'servizi', 'multe', 'interessi', 'dividendi', 'rimborsi', 'inv_stato', 'inv_altri', 'vendite', 'permessi_altro']
citta = []
for cn in ['Milano', 'Roma', 'Torino', 'Napoli', 'Bologna', 'Firenze', 'Genova']:
    row = {'nome': cn, 'gr': {}, 'sub': {}, 'anni': {}}
    for key, col, lst in [('gr', 'gr', GR), ('sub', 'sub', SUB)]:
        for k in lst:
            vals = []
            for a in ANNI_C:
                v = s[(s.citta == cn) & (s.anno == a) & (s[col] == k)].imp.sum()
                vals.append(v * 100 / FOI[a] / POPC[(cn, a)])
            row[key][k] = round(sum(vals) / len(vals), 1)
    for a in [2023, 2024, 2025]:
        tt = s[(s.citta == cn) & (s.anno == a)].imp.sum()
        row['anni'][str(a)] = {'titoli_1_4_milioni': M(tt), 'abitanti_1_gennaio': int(POPC[(cn, a)]),
                               'pc_euro_oggi': round(tt * 100 / FOI[a] / POPC[(cn, a)], 1)}
    row['totale'] = round(sum(row['gr'].values()), 1)
    row['abitanti'] = int(round(sum(POPC[(cn, a)] for a in ANNI_C) / len(ANNI_C)))
    ctrl(abs(sum(row['sub'].values()) - row['totale']) < 1, f'{cn}: sottovoci = gruppi')
    full = sum(s[(s.citta == cn) & (s.anno == a)].imp.sum() * 100 / FOI[a] / POPC[(cn, a)] for a in ANNI_C) / len(ANNI_C)
    ctrl(abs(full - row['totale']) < 1, f'{cn}: gruppi = totale titoli 1-4 ({full:.0f} euro a testa)')
    citta.append(row)

# confronto Milano: incassi SIOPE contro accertamenti del bilancio (stessi titoli)
conf = []
for a in [2023, 2024, 2025]:
    inc = s[(s.citta == 'Milano') & (s.anno == a)].imp.sum()
    acc = tot[ANNI.index(a)]
    conf.append({'anno': a, 'incassi_siope_milioni': M(inc), 'accertato_bilancio_milioni': M(acc), 'rapporto': round(inc / acc, 3)})
    print(f'Milano {a}: incassi SIOPE titoli 1-4 {inc/1e6:,.0f} M, accertato {acc/1e6:,.0f} M ({inc/acc:.0%})')

out = {
    'meta': {'anni': ANNI, 'abitanti_usati': [POP[a] for a in ANNI], 'pop_2025_stimata': True,
             'scarico_bilancio': '29-30/10/2026', 'scarico_siope': '3/11/2026', 'base_prezzi': 2025,
             'pnrr_fondo_complementare_e_sostegno_milioni': [M(x) for x in compl]},
    'voci': voci,
    'citta': {'anni': ANNI_C, 'anno_saltato': 2024,
              'da_regolarizzare_2024_milioni': None,
              'gruppi': GR, 'sottovoci': SUB, 'righe': citta, 'confronto_milano': conf},
}
# incassi non attribuiti a fine 2024 (codice E0), dai file grezzi (servono per spiegare perche' il 2024 si salta)
nr = []
for f in sorted(glob.glob(os.path.join(TA, 'raw', 'siope', 'siope_entrate_*_2024.csv'))):
    d = pd.read_csv(f, sep=';', dtype=str, encoding='utf-8')
    d.columns = [x.strip() for x in d.columns]
    d = d[(d['Anno/Mese calendario'] == '2024/12') & d['Codice Titolo CG'].str.startswith('E0')]
    for ente, v in d.groupby('Descrizione Ente BDAP')['Importo cumulato'].apply(lambda z: z.astype(float).sum()).items():
        nr.append((NOMI[ente], M(v)))
out['citta']['da_regolarizzare_2024_milioni'] = dict(nr)
ctrl(dict(nr).get('Milano', 0) > 590, 'Milano fine 2024: oltre 590 milioni incassati e non attribuiti')

json.dump(out, open(os.path.join(OUT, 'entrate_voci_citta.json'), 'w', encoding='utf-8', newline=''), ensure_ascii=False, separators=(',', ':'))
print('scritto', os.path.join(OUT, 'entrate_voci_citta.json'), os.path.getsize(os.path.join(OUT, 'entrate_voci_citta.json')), 'byte')
for r in citta:
    print(r['nome'], r['totale'], r['gr'])
for v in voci:
    print(v['id'], v['nom_milioni'][0], v['nom_milioni'][-1], v['reale_pc'][0], v['reale_pc'][-1])
print('PNRR fondo complementare e sostegno', [M(x) for x in compl])
if ERR:
    print(len(ERR), 'controlli falliti'); sys.exit(1)
print('tutti i controlli ok')
