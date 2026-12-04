"""Turisti, passo 12: quanto pesa la provincia di Milano sugli arrivi in Italia, per paese di residenza degli ospiti.
Uso: python -I -X utf8 turisti/scripts/12_quota_provincia.py      (dalla radice del repo, o con il percorso del repo come argomento)

FONTE
  ISTAT, "Movimento dei clienti negli esercizi ricettivi per paese di residenza" (licenza CC BY 4.0).
  File CSV scaricati il 2 dicembre 2026 dal servizio SDMX dell'ISTAT in istat_scarico_2026-12/raw/
  (qui si leggono soltanto, nessuna richiesta in rete):
    - 122_54_DF_DCSC_TUR_9__4terr_015146.csv  annuale e mensile, Italia (IT), Lombardia (ITC4), Citta' metropolitana
                                              di Milano (ITC45) -> file principale;
    - 122_54_DF_DCSC_TUR_5__4terr_015146.csv  mensile, solo Italia -> secondo file, per il controllo dei totali italiani.
  Per il confronto con il comune: docs/turisti/data/paesi_anno.csv (Comune di Milano, dati ISTAT / PoliS-Lombardia),
  gia' usato dalla pagina.

METODO
  Quota della provincia = arrivi (o notti) nella Citta' metropolitana di Milano / arrivi (o notti) in Italia, stesso paese
  di residenza, stesso anno, tutti gli esercizi (TYPE_ACCOMMODATION = ALL). Anno principale: 2025.
  Si tengono le origini con almeno 500.000 arrivi in Italia nel 2025 (paesi singoli e gruppi "altri paesi..."),
  piu' gli italiani come riferimento; OTH ("altri paesi del mondo", senza nome) e i totali non sono origini.
  Codici aggregati (non si sommano alle origini): WORLD (tutti), WRL_X_ITA (stranieri), EU (Unione europea),
  EUR_NEU (Europa fuori dall'UE: il programma verifica che sia la somma di CH_LI, NO, RU, TR, IS, EUR_OTH,
  con UK solo nel 2025 e HR prima del 2013: un altro segno che l'elenco dei paesi cambia nel tempo).
  I nomi dei gruppi sono quelli dell'elenco ufficiale ISTAT dei codici (CL_ISO), verificato il 4/12/2026 in
  istat_scarico_2026-12/metadati_xml/: ASI_W_OTH = "Altri Paesi del medio oriente" (Arabia Saudita, Bahrein, Emirati Arabi Uniti,
  Giordania, Iraq, Iran, Kuwait, Oman, Qatar, Siria, Yemen; Israele e Turchia sono contati a parte);
  ASI_OTH = "Altri Paesi dell'Asia"; AME_C_S_OTH = "Altri Paesi dell'America centro-meridionale" (non "America Latina");
  EUR_OTH = "Altri paesi europei". Il Comune di Milano usa nomi suoi per le stesse voci (es. "America Latina"): sono
  solo la chiave per il controllo 6 (mappa COM).
  Il controllo 6 confronta i numeri del comune con quelli della provincia.
  Per il cambio di conteggio del 2025 (entrano gli affitti brevi non imprenditoriali e il codice nazionale degli alloggi)
  il programma scrive anche la quota del 2024 (vecchio conteggio) e la quota 2025 dei soli alberghi (HOTELLIKE).

CONTROLLI (il programma si ferma se uno non torna)
  1. Ogni anno 2008-2025, territorio, tipo di esercizio, arrivi e notti: somma delle origini (codici non aggregati) = WORLD.
  2. Ogni anno: WRL_X_ITA + IT = WORLD; EUR_NEU = CH_LI+NO+RU+TR+IS+EUR_OTH (+UK nel 2025, +HR prima del 2013).
  3. Italia 2025: per ogni origine la somma dei 12 mesi del secondo file (TUR_5) = dato annuale del file principale;
     e la somma dei 12 mesi dello stesso file principale = dato annuale.
  4. Per ogni origine e anno: provincia <= Lombardia <= Italia.
  5. Alberghi + altri esercizi = tutti gli esercizi (ALL), per ogni origine, territorio e anno.
  6. Comune di Milano (Comune, paesi_anno.csv) <= provincia (ISTAT) per le voci in comune nel 2019 e nel 2025.
  Il programma stampa anche quanti arrivi restano "senza paese" (OTH) in Italia e in provincia: il gruppo e' quasi
  sparito in Lombardia dal 2020 (cambio nell'elenco dei paesi) ma non nel resto d'Italia.

Output: docs/turisti/data/quota_provincia.json (file nuovo: non sostituisce nessun file della pagina).
"""
import csv, json, os, sys
import pandas as pd

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(ROOT, 'docs', 'turisti', 'data', 'quota_provincia.json')
COMUNE = os.path.join(ROOT, 'docs', 'turisti', 'data', 'paesi_anno.csv')
K = ['FREQ', 'REF_AREA', 'DATA_TYPE', 'TYPE_ACCOMMODATION', 'COUNTRY_RES_GUESTS', 'TIME_PERIOD']
AGG = {'WORLD', 'WRL_X_ITA', 'EU', 'EUR_NEU'}
EUR_NEU = ['CH_LI', 'NO', 'UK', 'RU', 'TR', 'IS', 'EUR_OTH']
SOGLIA = 500000
ANNO = '2025'
NOMI = {  # nome corto per il grafico, nome lungo per il riquadro
    'IT': ('Italiani', 'Italiani (residenti in Italia)'),
    'ASI_W_OTH': ('Medio Oriente', 'Altri paesi del Medio Oriente (Israele e Turchia a parte)'),
    'ASI_OTH': ('Altra Asia', 'Altri paesi dell’Asia'),
    'AME_C_S_OTH': ('Altra America centro-merid.', 'Altri paesi dell’America centro-meridionale'),
    'EUR_OTH': ('Altra Europa', 'Altri paesi europei'),
    'DE': ('Germania',), 'US': ('Stati Uniti',), 'FR': ('Francia',), 'UK': ('Regno Unito',),
    'CH_LI': ('Svizzera', 'Svizzera e Liechtenstein'), 'PL': ('Polonia',), 'AT': ('Austria',), 'ES': ('Spagna',),
    'NL': ('Paesi Bassi',), 'CN': ('Cina',), 'BE': ('Belgio',), 'BR': ('Brasile',), 'AU': ('Australia',),
    'CA': ('Canada',), 'RO': ('Romania',), 'CZ': ('Rep. Ceca', 'Repubblica Ceca'), 'KR': ('Corea del Sud',),
    'HU': ('Ungheria',), 'AR': ('Argentina',), 'SE': ('Svezia',), 'MX': ('Messico',), 'IL': ('Israele',),
    'DK': ('Danimarca',), 'TR': ('Turchia',), 'IE': ('Irlanda',), 'JP': ('Giappone',), 'PT': ('Portogallo',),
    'IN': ('India',), 'RU': ('Russia',), 'GR': ('Grecia',), 'SI': ('Slovenia',), 'HR': ('Croazia',),
    'NO': ('Norvegia',), 'EG': ('Egitto',), 'AFRMED': ('Africa Mediterranea', 'Paesi dell’Africa Mediterranea'),
}
GRUPPI = {'ASI_W_OTH', 'ASI_OTH', 'AME_C_S_OTH', 'EUR_OTH', 'AFRMED'}


def leggi(nome):
    d = pd.read_csv(os.path.join(RAW, nome), dtype=str, usecols=K + ['OBS_VALUE'])
    d['OBS_VALUE'] = pd.to_numeric(d['OBS_VALUE'], errors='coerce')
    assert not d.duplicated(K).any(), nome
    return d


t9 = leggi('122_54_DF_DCSC_TUR_9__4terr_015146.csv')
t5 = leggi('122_54_DF_DCSC_TUR_5__4terr_015146.csv')
assert set(t5.REF_AREA) == {'IT'} and set(t5.FREQ) == {'M'}
A = t9[t9.FREQ == 'A'].dropna(subset=['OBS_VALUE'])
V = A.set_index(['REF_AREA', 'DATA_TYPE', 'TYPE_ACCOMMODATION', 'COUNTRY_RES_GUESTS', 'TIME_PERIOD']).OBS_VALUE.to_dict()
ANNI = sorted(A.TIME_PERIOD.unique())
TER = ['IT', 'ITC4', 'ITC45']
assert ANNI[0] == '2008' and ANNI[-1] == '2025', ANNI


def v(ter, dt, anno, cod, tipo='ALL'):
    return V.get((ter, dt, tipo, cod, anno))


# --- controllo 1 e 2: le origini sommano ai totali
n1 = 0
for (ter, dt, tipo, anno), g in A.groupby(['REF_AREA', 'DATA_TYPE', 'TYPE_ACCOMMODATION', 'TIME_PERIOD']):
    if tipo not in ('ALL', 'HOTELLIKE', 'OTHER'):
        continue
    s = g[~g.COUNTRY_RES_GUESTS.isin(AGG)].OBS_VALUE.sum()
    w = v(ter, dt, anno, 'WORLD', tipo)
    assert abs(s - w) < 0.5, ('somma origini', ter, dt, tipo, anno, s, w)
    assert abs(v(ter, dt, anno, 'WRL_X_ITA', tipo) + v(ter, dt, anno, 'IT', tipo) - w) < 0.5, ('stranieri+italiani', ter, dt, tipo, anno)
    # nella fonte il Regno Unito entra in EUR_NEU solo dal 2025; la Croazia ne esce nel 2013 (entra nell'UE)
    en = sum(v(ter, dt, anno, c, tipo) for c in EUR_NEU if c != 'UK' or anno >= '2025') + (v(ter, dt, anno, 'HR', tipo) if anno < '2013' else 0)
    assert abs(en - v(ter, dt, anno, 'EUR_NEU', tipo)) < 0.5, ('EUR_NEU', ter, dt, tipo, anno, en)
    n1 += 1
print('controllo 1-2: origini = totale, stranieri + italiani = totale, EUR_NEU = somma: ok in', n1, 'combinazioni')

# --- controllo 3: i mesi tornano con l'anno (Italia), con due file
for dt in ['AR', 'NI']:
    m5 = t5[(t5.DATA_TYPE == dt) & (t5.TYPE_ACCOMMODATION == 'ALL') & t5.TIME_PERIOD.str.startswith(ANNO + '-')]
    m9 = t9[(t9.FREQ == 'M') & (t9.REF_AREA == 'IT') & (t9.DATA_TYPE == dt) & (t9.TYPE_ACCOMMODATION == 'ALL') & t9.TIME_PERIOD.str.startswith(ANNO + '-')]
    for nome, m in [('TUR_5', m5), ('TUR_9 mensile', m9)]:
        assert (m.groupby('COUNTRY_RES_GUESTS').size() == 12).all(), (nome, dt)
        sm = m.groupby('COUNTRY_RES_GUESTS').OBS_VALUE.sum()
        sm = sm[[c for c in sm.index if ('IT', dt, 'ALL', c, ANNO) in V]]  # TUR_5 ha anche voci che TUR_9 non ha (es. WRL_X_EUR)
        tutte = set(A[(A.REF_AREA == 'IT') & (A.TIME_PERIOD == ANNO) & (A.DATA_TYPE == dt) & (A.TYPE_ACCOMMODATION == 'ALL')].COUNTRY_RES_GUESTS)
        if set(sm.index) != tutte:
            print('  ', nome, dt, 'voci annuali senza mesi:', sorted(tutte - set(sm.index)))
        assert 'ASI_W_OTH' in sm.index and 'WORLD' in sm.index and len(sm) >= 55, (nome, dt, len(sm))
        for cod, x in sm.items():
            a = v('IT', dt, ANNO, cod)
            assert a is not None and abs(a - x) < 0.5, ('mesi', nome, dt, cod, a, x)
        print('controllo 3:', nome, dt, ANNO, 'somma dei mesi = anno per', len(sm), 'origini; Medio Oriente', int(sm['ASI_W_OTH']))

# --- controllo 4 e 5
n_manca = 0
for (ter, dt, tipo, cod, anno), x in V.items():
    if ter == 'ITC45' and tipo in ('ALL', 'HOTELLIKE'):
        assert x <= V[('ITC4', dt, tipo, cod, anno)] + 0.5 <= V[('IT', dt, tipo, cod, anno)] + 1, ('provincia<=Lombardia<=Italia', dt, tipo, cod, anno)
    if tipo == 'ALL':
        h, o = V.get((ter, dt, 'HOTELLIKE', cod, anno)), V.get((ter, dt, 'OTHER', cod, anno))
        if h is None or o is None:  # valori mancanti solo per voci minuscole (es. AME_N_OTH in Lombardia)
            assert x < 1000, ('alberghi+altri mancante', ter, dt, cod, anno, x)
            n_manca += 1
            continue
        assert abs(h + o - x) < 0.5, ('alberghi+altri', ter, dt, cod, anno)
print('controllo 4-5: provincia <= Lombardia <= Italia; alberghi + altri esercizi = tutti: ok (%d voci minuscole senza dettaglio)' % n_manca)

# --- controllo 6: il comune sta dentro la provincia (e conferma i nomi dei gruppi)
COM = {'Altri Paesi del Medio Oriente': 'ASI_W_OTH', "Altri Paesi dell'Asia": 'ASI_OTH', "Altri Paesi dell'America Latina": 'AME_C_S_OTH',
       'Altri Paesi Europei': 'EUR_OTH', 'Israele': 'IL', 'Turchia': 'TR', 'Egitto': 'EG', 'Cina': 'CN', 'India': 'IN',
       "Stati Uniti d'America": 'US', 'Germania': 'DE', "Paesi dell'Africa Mediterranea": 'AFRMED', 'Italia': 'IT'}
comune = {}
with open(COMUNE, encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        if r['paese'] in COM and r['anno'] in ('2019', '2025'):
            comune[(COM[r['paese']], r['anno'])] = int(r['arrivi'])
for (cod, anno), c in sorted(comune.items()):
    p = v('ITC45', 'AR', anno, cod)
    assert c <= p, ('comune<=provincia', cod, anno, c, p)
    print('controllo 6: %-10s %s comune %9d  provincia %9d  comune/provincia %5.1f%%' % (cod, anno, c, p, c / p * 100))
for anno in ['2008', '2012', '2017', '2019', '2020', '2024', '2025']:
    print('senza paese (OTH) arrivi', anno, 'Italia', int(v('IT', 'AR', anno, 'OTH')), 'provincia', int(v('ITC45', 'AR', anno, 'OTH')))


# --- dati per la pagina
def q(cod, dt='AR', anno=ANNO, tipo='ALL'):
    a, b = v('ITC45', dt, anno, cod, tipo), v('IT', dt, anno, cod, tipo)
    return None if a is None or b is None else round(a / b * 100, 2)


origini = [c for c in A[(A.REF_AREA == 'IT') & (A.TIME_PERIOD == ANNO)].COUNTRY_RES_GUESTS.unique()
           if c not in AGG and c != 'OTH' and (c == 'IT' or v('IT', 'AR', ANNO, c) >= SOGLIA)]
mancano = [c for c in origini if c not in NOMI]
assert not mancano, ('nomi mancanti', mancano)
righe = []
for c in sorted(origini, key=lambda c: -v('IT', 'AR', ANNO, c)):
    n = NOMI[c]
    righe.append({
        'cod': c, 'nome': n[0], 'nome_lungo': n[-1], 'gruppo': int(c in GRUPPI),
        'arrivi_italia': int(v('IT', 'AR', ANNO, c)), 'arrivi_provincia': int(v('ITC45', 'AR', ANNO, c)),
        'notti_italia': int(v('IT', 'NI', ANNO, c)), 'notti_provincia': int(v('ITC45', 'NI', ANNO, c)),
        'quota_arrivi': q(c), 'quota_notti': q(c, 'NI'),
        'quota_arrivi_2019': q(c, anno='2019'), 'quota_arrivi_2024': q(c, anno='2024'),
        'quota_arrivi_alberghi': q(c, tipo='HOTELLIKE'),
    })
# piccole origini citate nel testo (sotto la soglia)
piccole = [{'cod': c, 'nome': NOMI[c][0], 'arrivi_italia': int(v('IT', 'AR', ANNO, c)), 'quota_arrivi': q(c), 'quota_notti': q(c, 'NI')}
           for c in ['EG', 'AFRMED']]
mo = 'ASI_W_OTH'
out = {
    'nota': ("Arrivi e notti negli esercizi ricettivi (alberghi e altri alloggi) per paese di residenza dell'ospite: Citta' "
             "metropolitana di Milano (provincia) e Italia, ISTAT. quota = provincia / Italia x 100. Origini con almeno "
             "500.000 arrivi in Italia nel 2025, piu' gli italiani. Il 2025 conta anche gli affitti brevi non imprenditoriali: "
             "quota_arrivi_2024 e' l'ultimo anno con il vecchio conteggio, quota_arrivi_alberghi conta solo gli alberghi (2025)."),
    'anno': int(ANNO), 'soglia_arrivi_italia': SOGLIA,
    'tutti': {'arrivi_italia': int(v('IT', 'AR', ANNO, 'WORLD')), 'arrivi_provincia': int(v('ITC45', 'AR', ANNO, 'WORLD')),
              'notti_italia': int(v('IT', 'NI', ANNO, 'WORLD')), 'notti_provincia': int(v('ITC45', 'NI', ANNO, 'WORLD')),
              'quota_arrivi': q('WORLD'), 'quota_notti': q('WORLD', 'NI'), 'quota_arrivi_2019': q('WORLD', anno='2019'),
              'quota_arrivi_2024': q('WORLD', anno='2024'), 'quota_arrivi_alberghi': q('WORLD', tipo='HOTELLIKE')},
    'stranieri': {'quota_arrivi': q('WRL_X_ITA'), 'quota_notti': q('WRL_X_ITA', 'NI')},
    'medio_oriente_serie': {a: {'arrivi_italia': int(v('IT', 'AR', a, mo)), 'arrivi_provincia': int(v('ITC45', 'AR', a, mo))}
                            for a in ['2008', '2019', '2024', '2025']},
    'senza_paese_2025': {'arrivi_italia': int(v('IT', 'AR', ANNO, 'OTH')), 'arrivi_provincia': int(v('ITC45', 'AR', ANNO, 'OTH')),
                         'arrivi_provincia_2019': int(v('ITC45', 'AR', '2019', 'OTH')), 'arrivi_provincia_2017': int(v('ITC45', 'AR', '2017', 'OTH'))},
    'origini': righe, 'piccole': piccole,
}
s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    f.write(s)
print('scritto', OUT, len(s), 'byte,', len(righe), 'origini')
for r in sorted(righe, key=lambda r: -r['quota_arrivi']):
    print('%-20s arrivi Italia %9d  provincia %8d  quota arrivi %5.1f  notti %5.1f  2019 %5.1f  2024 %5.1f  alberghi %5.1f' % (
        r['nome'], r['arrivi_italia'], r['arrivi_provincia'], r['quota_arrivi'], r['quota_notti'], r['quota_arrivi_2019'] or 0,
        r['quota_arrivi_2024'], r['quota_arrivi_alberghi']))
print('tutti', out['tutti'])
print('stranieri', out['stranieri'])
print('piccole', piccole)
