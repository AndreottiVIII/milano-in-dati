"""Nati da genitori non sposati (nati fuori dal matrimonio), provincia di Milano, Lombardia e Italia, 2002-2025.

Fonte: ISTAT, IstatData, rilevazione degli iscritti in anagrafe per nascita, file scaricati il 2 dicembre 2026
in istat_scarico_2026-12/raw/ (licenza CC BY 4.0):
  - 25_74_DF_DCIS_NATI2_6  nati dentro e fuori dal matrimonio (LIVE_BIRTHS_WITHIN_MARRIGE: ALL, BPM, AT1PM, BPNM)
  - 25_74_DF_DCIS_NATI2_9  nati per stato civile della madre e del padre e cittadinanza dei genitori
  - 25_74_DF_DCIS_NATI2_1  nati, totale (controllo)
  - 25_74_DF_DCIS_NATI2_8  nati per cittadinanza dei genitori (controllo dei totali per cittadinanza)
  - 25_74_DF_DCIS_NATI2_2  nati di cittadinanza straniera (controllo: = figli di due genitori stranieri)

Metodo.
  - «Fuori dal matrimonio» = tutti i nati meno quelli da genitori sposati tra loro (BPM). È la definizione
    dell'ISTAT: comprende i genitori entrambi non sposati (BPNM) e i casi con un solo genitore sposato o
    sposati con altre persone (AT1PM). Italia 2022 = 41,5%: dovrebbe essere il valore del comunicato ISTAT sulla
    natalità 2022 (ricordato, da ricontrollare: durante lo scarico non si fanno richieste online).
  - Per cittadinanza dei genitori si usa NATI2_9: «sposati» = madre e padre entrambi coniugati (codice 2).
    Controllo: la somma di questi nati coincide con BPM di NATI2_6 in ogni anno e territorio.
  - Codici della cittadinanza dei genitori: BITP entrambi italiani, BFP entrambi stranieri, ITFFM padre italiano
    e madre straniera, ITMFF madre italiana e padre straniero ("misti" = ITFFM + ITMFF).
  - La serie parte dal 2002: nel 1999-2001 ISTAT conta nella provincia di Milano anche i comuni che dal 2009 sono
    la provincia di Monza e Brianza (circa 6.700 nati l'anno in più, mentre il totale della Lombardia non cambia).
  - Confini (controllo del 4 dicembre 2026): Monza e Brianza (IT108, copia «9terr_ITE43» di NATI2_6) c'è dal 2002.
    Nel 2002 la provincia di Milano perde 6.750 nati e Monza ne ha 7.470: Milano + Monza 2002 = 35.765, +2,1% sul
    2001, come la Lombardia (+1,8%). Quindi dal 2002, e anche nel 2008 e nel 2009, ITC45 ha i confini di oggi.
    Il salto 2008-2009 della quota di nati fuori dal matrimonio (26,8 -> 21,3) non viene dai confini: i nati restano
    quasi uguali (30.732 -> 30.390) e nel resto della Lombardia (Lombardia meno provincia) la quota sale
    (21,0 -> 21,8). Nel 2007-2008 la provincia sta circa 6 punti sopra il resto della Lombardia, dal 2009 alla pari:
    il cambio riguarda solo i dati della provincia di Milano e i file non dicono perché. Lo script lo controlla.
  - Non si sommano mai voci di livelli diversi: per ogni territorio si usano solo i totali (TOTAL/ALL/99) e le
    voci di una sola variabile.

Scrive docs/nascite/data/genitori_sposati.json.
Uso (dalla cartella del progetto): python -I -X utf8 nascite/scripts/06_genitori_sposati.py
"""
import csv, json, os
from collections import defaultdict

P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(P, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(P, 'docs', 'nascite', 'data', 'genitori_sposati.json')
TER = {'ITC45': 'provincia', 'ITC4': 'lombardia', 'IT': 'italia'}
ANNI = list(range(2002, 2026))


def rd(nome):
    with open(os.path.join(RAW, nome), encoding='utf-8') as f:
        return list(csv.DictReader(f))


def chiave(r, *col):
    return tuple(r[c] for c in col)


# --- NATI2_6: dentro e fuori dal matrimonio
m6 = {}
for r in rd('25_74_DF_DCIS_NATI2_6__ITC45_ITC4_IT.csv'):
    for c in ('CITIZENSHIP_MOTHER', 'MOTHER_AGE', 'FATHERS_AGE'):
        assert r[c] == 'TOTAL'
    assert r['PARENTS_CITIZENSHIP'] == 'ALL' and r['MARITAL_STATUS_MOTHER'] == '99'
    m6[(r['RESIDENCE_TERR'], int(r['TIME_PERIOD']), r['LIVE_BIRTHS_WITHIN_MARRIGE'])] = int(float(r['OBS_VALUE']))

# --- NATI2_9: stato civile dei genitori x cittadinanza dei genitori
m9 = defaultdict(int)
for r in rd('25_74_DF_DCIS_NATI2_9__ITC45_ITC4_IT.csv'):
    m9[(r['RESIDENCE_TERR'], int(r['TIME_PERIOD']), r['PARENTS_CITIZENSHIP'], r['MARITAL_STATUS_MOTHER'], r['MARITAL_STATUS_FATHER'])] = int(float(r['OBS_VALUE']))

# --- controlli con altri file
m1 = {(r['RESIDENCE_TERR'], int(r['TIME_PERIOD'])): int(float(r['OBS_VALUE'])) for r in rd('25_74_DF_DCIS_NATI2_1__ITC45_ITC4_IT.csv')}
m8 = {}
for r in rd('25_74_DF_DCIS_NATI2_8__ITC45_ITC4_IT.csv'):
    if r['MOTHER_AGE'] == 'TOTAL' and r['FATHERS_AGE'] == 'TOTAL':
        m8[(r['RESIDENCE_TERR'], int(r['TIME_PERIOD']), r['PARENTS_CITIZENSHIP'])] = int(float(r['OBS_VALUE']))
m2 = {(r['RESIDENCE_TERR'], int(r['TIME_PERIOD']), r['DATA_TYPE']): int(float(r['OBS_VALUE'])) for r in rd('25_74_DF_DCIS_NATI2_2__ITC45_ITC4_IT.csv')}

# --- confini: Monza e Brianza (IT108) da che anno, e continuità dei nati
mb = {}
for r in rd('25_74_DF_DCIS_NATI2_6__9terr_ITE43.csv'):
    if (r['RESIDENCE_TERR'] == 'IT108' and r['LIVE_BIRTHS_WITHIN_MARRIGE'] == 'ALL' and r['PARENTS_CITIZENSHIP'] == 'ALL'
            and r['CITIZENSHIP_MOTHER'] == 'TOTAL' and r['MOTHER_AGE'] == 'TOTAL' and r['FATHERS_AGE'] == 'TOTAL'
            and r['MARITAL_STATUS_MOTHER'] == '99'):
        mb[int(r['TIME_PERIOD'])] = int(float(r['OBS_VALUE']))
assert sorted(mb) == ANNI, sorted(mb)            # Monza a parte dal 2002: la serie da 2002 ha i confini di oggi
v01, v02 = m6[('ITC45', 2001, 'ALL')], m6[('ITC45', 2002, 'ALL')] + mb[2002]
l01, l02 = m6[('ITC4', 2001, 'ALL')], m6[('ITC4', 2002, 'ALL')]
assert abs(v02 / v01 - l02 / l01) < 0.01, (v01, v02, l01, l02)   # Milano+Monza 2002 cresce come la Lombardia
assert abs(m6[('ITC45', 2009, 'ALL')] / m6[('ITC45', 2008, 'ALL')] - 1) < 0.02   # nessun salto di confini 2008-2009


def resto(y):  # quota fuori dal matrimonio nella Lombardia senza la provincia di Milano
    f = lambda t: m6[(t, y, 'ALL')] - m6[(t, y, 'BPM')]
    return round(100 * (f('ITC4') - f('ITC45')) / (m6[('ITC4', y, 'ALL')] - m6[('ITC45', y, 'ALL')]), 1)


print('confini: Milano+Monza 2002 / Milano 2001 = %.3f, Lombardia %.3f; resto della Lombardia 2007-2010:' % (v02 / v01, l02 / l01),
      [resto(y) for y in range(2007, 2011)])

CIT = ['BITP', 'BFP', 'ITFFM', 'ITMFF']
controlli = []
sc = []
for t in TER:
    for y in range(1999, 2026):
        tot = m6[(t, y, 'ALL')]
        # 1. le tre voci di NATI2_6 danno il totale
        assert m6[(t, y, 'BPM')] + m6[(t, y, 'AT1PM')] + m6[(t, y, 'BPNM')] == tot, (t, y)
        # 2. il totale è lo stesso negli altri file
        assert m1[(t, y)] == tot and m8[(t, y, 'ALL')] == tot and m9[(t, y, 'ALL', '99', '99')] == tot, (t, y)
        assert m2[(t, y, 'LBIRTH')] == tot, (t, y)
        # 3. le cittadinanze dei genitori danno il totale (NATI2_8 e NATI2_9)
        assert sum(m8[(t, y, c)] for c in CIT) == tot, (t, y)
        assert sum(m9[(t, y, c, '99', '99')] for c in CIT) == tot, (t, y)
        assert all(m9[(t, y, c, '99', '99')] == m8[(t, y, c)] for c in CIT), (t, y)
        # 4. genitori entrambi coniugati (NATI2_9) = nati da genitori sposati (NATI2_6), con scarti minimi
        s22 = m9[(t, y, 'ALL', '2', '2')]
        assert abs(s22 - m6[(t, y, 'BPM')]) <= tot * 0.0005, (t, y, s22, m6[(t, y, 'BPM')])
        assert abs(sum(m9[(t, y, c, '2', '2')] for c in CIT) - s22) <= tot * 0.0005, (t, y)
        sc.append(abs(s22 - m6[(t, y, 'BPM')]))
        # 5. nati stranieri (NATI2_2) = figli di due genitori stranieri (NATI2_8)
        controlli.append((t, y, m2[(t, y, 'LBIRTH_FOREIGN')] - m8[(t, y, 'BFP')]))
dif = [c for c in controlli if c[2] != 0]
print('scarto massimo coniugati (NATI2_9) - sposati (NATI2_6):', max(sc), 'nati')
print('controllo nati stranieri = due genitori stranieri: anni con differenza', len(dif), dif[:6])


def pct(a, b):
    return round(100 * a / b, 1)


out = {'anni': ANNI, 'fuori': {}, 'nati': {}, 'fuori_n': {}, 'per_cittadinanza': {}}
for t, k in TER.items():
    out['nati'][k] = [m6[(t, y, 'ALL')] for y in ANNI]
    out['fuori_n'][k] = [m6[(t, y, 'ALL')] - m6[(t, y, 'BPM')] for y in ANNI]
    out.setdefault('un_solo_sposato_o_con_altri', {})[k] = [pct(m6[(t, y, 'AT1PM')], m6[(t, y, 'ALL')]) for y in ANNI]
    out['fuori'][k] = [pct(m6[(t, y, 'ALL')] - m6[(t, y, 'BPM')], m6[(t, y, 'ALL')]) for y in ANNI]
    g = {}
    for nome, cods in (('italiani', ['BITP']), ('stranieri', ['BFP']), ('misti', ['ITFFM', 'ITMFF'])):
        n = [sum(m9[(t, y, c, '99', '99')] for c in cods) for y in ANNI]
        s = [sum(m9[(t, y, c, '2', '2')] for c in cods) for y in ANNI]
        g[nome] = {'nati': n, 'fuori': [pct(a - b, a) for a, b in zip(n, s)], 'quota_sui_nati': [pct(a, b) for a, b in zip(n, out['nati'][k])]}
    out['per_cittadinanza'][k] = g

print('Italia 2022 (da confrontare col comunicato ISTAT, 41,5?):', out['fuori']['italia'][ANNI.index(2022)])
out['nota'] = ('Fuori dal matrimonio = nati da genitori non sposati tra loro (tutti i nati meno quelli da genitori sposati), '
               'in % dei nati. Residenza della madre. Provincia di Milano = Città metropolitana, confini attuali dal 2002. '
               'Fonte: ISTAT, iscritti in anagrafe per nascita (NATI2_6, NATI2_9), scaricati il 2/12/2026, CC BY 4.0.')
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print('scritto', OUT, os.path.getsize(OUT), 'byte')
for k in TER.values():
    print(k, 'fuori 2002 %.1f 2008 %.1f 2009 %.1f 2020 %.1f 2021 %.1f 2024 %.1f 2025 %.1f' % tuple(out['fuori'][k][ANNI.index(y)] for y in (2002, 2008, 2009, 2020, 2021, 2024, 2025)))
    for g, v in out['per_cittadinanza'][k].items():
        print('   ', g, 'fuori', [v['fuori'][ANNI.index(y)] for y in (2002, 2008, 2009, 2010, 2020, 2021, 2024, 2025)], 'quota', [v['quota_sui_nati'][ANNI.index(y)] for y in (2002, 2025)])
