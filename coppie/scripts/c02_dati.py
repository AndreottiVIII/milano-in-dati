# Costruisce i dati della pagina "Le coppie di Milano" dalle tabelle ISTAT del censimento permanente (CC BY 4.0).
#  - DF_DCSS_FAMILY_NUCLEI_2_GC: coppie per tipo, stato coniugale, presenza di figli (7 grandi comuni, provincia di Milano, Italia), 2021
#  - DF_DCSS_FAMILY_NUCLEI_3_GC: coppie per classe di eta' dei due partner e presenza di figli, stesse aree, 2021
#  - DF_DCSS_FAMILY_NUCLEI_1_GC: nuclei per tipo e numero di figli (se scaricata)
#  - DF_DCSS_HCUE_COM_5_COM: nuclei per tipo di nucleo, tutti i comuni (se scaricata), filtrata sui 188 comuni della mappa
# Uso: python -I -X utf8 coppie/scripts/c02_dati.py     -> scrive bozze-grafici/coppie-v2/data/*.json
import csv, json, os, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.dirname(BASE)
RAW = os.path.join(BASE, 'raw')
RAW_ALTRI = os.path.join(R, '_idee', 'istat_esplorazione', 'altri', 'raw')
OUT = os.path.join(R, 'bozze-grafici', 'coppie-v2', 'data')
os.makedirs(OUT, exist_ok=True)
AREE = [('015146', 'Milano', 'comune'), ('001272', 'Torino', 'comune'), ('037006', 'Bologna', 'comune'), ('048017', 'Firenze', 'comune'),
        ('058091', 'Roma', 'comune'), ('063049', 'Napoli', 'comune'), ('010025', 'Genova', 'comune'),
        ('ITC45', 'Provincia di Milano', 'provincia'), ('IT', 'Italia', 'italia')]
def leggi(p):
    return list(csv.DictReader(open(p, encoding='utf-8')))
def dump(nome, o):
    open(os.path.join(OUT, nome), 'w', encoding='utf-8').write(json.dumps(o, ensure_ascii=False, separators=(',', ':')))

# ---------- 1. tipo di coppia, stato coniugale, figli ----------
r2 = leggi(os.path.join(RAW_ALTRI, 'DF_DCSS_FAMILY_NUCLEI_2_GC__9terr.csv'))
D = {(x['REF_AREA'], x['COUPLE_FAM_TYPE'], x['PRESENCE_CHILDREN'], x['MARRIED_CONS_UN_COUPLES']): int(x['OBS_VALUE']) for x in r2}
def g(a, t, p, m):
    return D.get((a, t, p, m))
aree = []
for cod, nome, tipo in AREE:
    a = {'cod': cod, 'nome': nome, 'tipo': tipo}
    a['coppie'] = g(cod, 'ALL', '9', 'ALL')
    a['sposate'] = g(cod, 'ALL', '9', 'MAR_SSCIV')
    a['nonsposate'] = g(cod, 'ALL', '9', 'UNMAR_NSSCIV')
    a['figli'] = g(cod, 'ALL', '1', 'ALL')
    a['senza_figli'] = g(cod, 'ALL', '0', 'ALL')
    a['sposate_figli'] = g(cod, 'ALL', '1', 'MAR_SSCIV')
    a['sposate_senza'] = g(cod, 'ALL', '0', 'MAR_SSCIV')
    a['non_figli'] = g(cod, 'ALL', '1', 'UNMAR_NSSCIV')
    a['non_senza'] = g(cod, 'ALL', '0', 'UNMAR_NSSCIV')
    a['ss'] = g(cod, 'SAME_SEX', '9', 'ALL')
    a['ss_sposate'] = g(cod, 'SAME_SEX', '9', 'MAR_SSCIV')
    a['ss_non'] = g(cod, 'SAME_SEX', '9', 'UNMAR_NSSCIV')
    a['ss_figli'] = g(cod, 'SAME_SEX', '1', 'ALL')
    a['ds'] = g(cod, 'OPPO_SEX', '9', 'ALL')
    # controlli di coerenza (devono tornare)
    assert a['sposate'] + a['nonsposate'] == a['coppie'], nome
    assert a['figli'] + a['senza_figli'] == a['coppie'], nome
    assert a['sposate_figli'] + a['sposate_senza'] == a['sposate'], nome
    assert a['non_figli'] + a['non_senza'] == a['nonsposate'], nome
    assert a['ss'] + a['ds'] == a['coppie'], nome
    aree.append(a)
dump('citta.json', {'anno': 2021, 'aree': aree})

# ---------- 2. coppie per eta' dei due partner ----------
CL = ['Y_UN24', 'Y25-34', 'Y35-44', 'Y45-54', 'Y55-64', 'Y65-74', 'Y75-84', 'Y_GE85']
ETI = ['meno di 25 anni', '25-34', '35-44', '45-54', '55-64', '65-74', '75-84', '85 e più']
r3 = leggi(os.path.join(RAW, 'DF_DCSS_FAMILY_NUCLEI_3_GC__9terr.csv'))
M = collections.defaultdict(dict)
for x in r3:
    M[(x['REF_AREA'], x['PRESENCE_CHILDREN'])][(x['AGE_CLASS_COHABIT_P1'], x['AGE_CLASS_COHABIT_P2'])] = int(x['OBS_VALUE'])
eta = {'classi': ETI, 'aree': {}}
for cod, nome, tipo in AREE:
    o = {}
    for p, k in (('9', 'tutte'), ('1', 'con_figli')):
        d = M[(cod, p)]
        mat = [[d.get((a, b), 0) for b in CL] for a in CL]
        o[k] = mat
        tot = d[('TOTAL', 'TOTAL')]
        # le celle devono sommare al totale (le celle vuote sono zero per riservatezza/assenza)
        assert sum(sum(riga) for riga in mat) == tot, (nome, p, sum(sum(riga) for riga in mat), tot)
    eta['aree'][cod] = o
dump('eta.json', eta)
print('citta.json, eta.json ok')

# ---------- 3. figli in casa: solo minorenni, solo maggiorenni, misti; numero di figli ----------
p1 = os.path.join(RAW, 'DF_DCSS_FAMILY_NUCLEI_1_GC__9terr.csv')
if os.path.exists(p1) and os.path.getsize(p1) > 0:
    N = {(x['REF_AREA'], x['FAMILY_NUCLEI_TYPE'], x['NUM_CHILDREN']): int(x['OBS_VALUE']) for x in leggi(p1)}
    nu = []
    for cod, nome, tipo in AREE:
        senza = N[(cod, 'COUP_NCH', 'TOT')]
        con = N[(cod, 'COUP_WCH', 'TOT')]
        minori = N[(cod, 'C_ALLCH_UNDER18', 'TOT')]
        adulti = N[(cod, 'C_ALLCH_GE18', 'TOT')]
        misti = N[(cod, 'C_ATL1CH_UND18_GE18', 'TOT')]
        assert minori + adulti + misti == con, nome
        assert senza + con == [a for a in aree if a['cod'] == cod][0]['coppie'], nome
        o = {'cod': cod, 'nome': nome, 'senza': senza, 'con': con, 'minori': minori, 'adulti': adulti, 'misti': misti,
             'n1': N[(cod, 'COUP_WCH', 'N1')], 'n2': N[(cod, 'COUP_WCH', 'N2')], 'n3p': con - N[(cod, 'COUP_WCH', 'N1')] - N[(cod, 'COUP_WCH', 'N2')]}
        nu.append(o)
    dump('figli.json', {'anno': 2021, 'aree': nu})
    print('figli.json ok')

# ---------- 4. comuni (se c'e' la tabella) ----------
p5 = os.path.join(RAW, 'DF_DCSS_HCUE_COM_5_COM__tutti_comuni.csv')
if os.path.exists(p5) and os.path.getsize(p5) > 0:
    com = {}
    for x in csv.DictReader(open(os.path.join(R, 'docs', 'hinterland', 'data', 'comuni.csv'), encoding='utf-8')):
        com[x['cod']] = x
    V = collections.defaultdict(dict)
    for x in leggi(p5):
        if x['REF_AREA'] in com and x['TIME_PERIOD'] == '2021':
            V[x['REF_AREA']][x['FAMILY_NUCLEI_TYPE']] = int(x['OBS_VALUE'])
    righe = []
    for cod, v in V.items():
        if 'CON_UN_COUP' in v and 'MAR_SSCIV_COUP' in v:
            c = com[cod]
            tot = v['CON_UN_COUP'] + v['MAR_SSCIV_COUP']
            righe.append({'cod': cod, 'nome': c['comune'], 'g': c['gruppo'], 'pop': int(c['pop_2019']) if c['pop_2019'] else None,
                          'coppie': tot, 'nonsp': v['CON_UN_COUP'], 'pc': round(100 * v['CON_UN_COUP'] / tot, 2) if tot else None,
                          'nuclei': v.get('FNUCLEI'), 'padri': v.get('LOFATH'), 'madri': v.get('LOMOTH')})
    dump('comuni.json', righe)
    print('comuni.json', len(righe), 'su', len(com))
