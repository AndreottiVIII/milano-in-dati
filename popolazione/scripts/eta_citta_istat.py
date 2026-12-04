"""Pagina Età e centenari, capitolo «Milano e le altre città»: quota di over 65 (e over 75, indice di vecchiaia)
nel comune di Milano, nelle altre sei grandi città e in Italia, 2001-2024.

Fonte e metodo
- ISTAT, censimento della popolazione (2001, 2011 e censimento permanente dal 2018), indicatori demografici dei comuni:
  DF_DCSS_POP_DEMCITMIG_TV_1 (residenti per classe di età di 5 anni), file __4terr_015146 (Milano, Lombardia,
  provincia, Italia) e __15terr_058091 (le altre sei città e le province). Scaricati il 2 dicembre 2026 in
  istat_scarico_2026-12/raw/. Solo lettura locale.
- Comuni: 015146 Milano, 001272 Torino, 010025 Genova, 037006 Bologna, 048017 Firenze, 058091 Roma, 063049 Napoli.
  Si usa il comune, non la provincia: nessun problema di confini con Monza e Brianza.
- Over 65 = classi da 65-69 a 100 e più, divise per il totale dei residenti. Over 75 = da 75-79. Indice di vecchiaia =
  over 65 ogni 100 residenti sotto i 15 anni (classi 0-4, 5-9, 10-14).
- Anni: 2001 e 2011 (censimenti tradizionali, ottobre) e ogni anno dal 2018 al 2024 (censimento permanente, 31 dicembre).

Controlli (si ferma se uno non torna)
1. Le classi di età sommano al totale, per ogni città e anno (scarto 0).
2. Secondo file, per singola età (DF_DCSS_POP_DEMCITMIG_SETA_1: le età singole ci sono solo per il 2021-2024): stesse quote di over 65 e stesso indice.
3. Terzo file (DF_DCSS_POP_DEMCITMIG_TV_5): la quota di over 75 pubblicata da ISTAT coincide con quella calcolata.
4. Milano al 1° gennaio 2025 (POPRES1_24, per singola età) = Milano al 31 dicembre 2024 del censimento.
5. Italia, confronto con gli indicatori demografici (INDDEMOG1, al 1° gennaio) e la ricostruzione 2002-2019 (RICPOPRES2011):
   solo stampato, perché le date e i metodi sono diversi.
6. Italiani + stranieri (età singole 2024) = totale; da qui la quota di over 65 per cittadinanza.
7. Anagrafe del Comune (docs/eta/data/eta_singola_citta.json, al 31 dicembre): quota di over 65 per gli stessi anni,
   stampata per i limiti dei dati.

Uso: python -I -X utf8 popolazione/scripts/eta_citta_istat.py   (dalla radice di milano-in-dati o da qualunque cartella)
Scrive: docs/eta/data/citta_istat.json
"""
import csv, json, os, sys
from collections import defaultdict

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'eta', 'data', 'citta_istat.json')

CITTA = [('015146', 'Milano'), ('001272', 'Torino'), ('010025', 'Genova'), ('037006', 'Bologna'),
         ('048017', 'Firenze'), ('058091', 'Roma'), ('063049', 'Napoli'), ('IT', 'Italia')]
ANZ = ['Y65-69', 'Y70-74', 'Y75-79', 'Y80-84', 'Y85-89', 'Y90-94', 'Y95-99', 'Y_GE100']
O75 = ANZ[2:]
GIO = ['Y_UN4', 'Y5-9', 'Y10-14']


def righe(fn):
    with open(os.path.join(RAW, fn), encoding='utf-8', newline='') as f:
        yield from csv.DictReader(f)


def ferma(msg):
    print('CONTROLLO NON PASSATO:', msg)
    sys.exit(1)


# ---------- serie principale: classi di 5 anni ----------
V = {}  # (terr, anno, classe) -> residenti
for fn in ('DF_DCSS_POP_DEMCITMIG_TV_1__4terr_015146.csv', 'DF_DCSS_POP_DEMCITMIG_TV_1__15terr_058091.csv'):
    for r in righe(fn):
        if r['GENDER'] != 'T' or r['CITIZENSHIP'] != 'TOTAL':
            continue
        k = (r['REF_AREA'], int(r['TIME_PERIOD']), r['AGE_CLASS'])
        v = float(r['OBS_VALUE'])
        if k in V and V[k] != v:
            ferma('valore doppio diverso %s' % (k,))
        V[k] = v
anni = sorted({k[1] for k in V if k[0] == '015146'})
classi = sorted({k[2] for k in V if k[2] != 'TOTAL'})
print('anni', anni, '| classi', len(classi))

S = {}
for t, n in CITTA:
    for a in anni:
        tot = V[(t, a, 'TOTAL')]
        sc = sum(V[(t, a, c)] for c in classi)
        if abs(sc - tot) > 0:  # controllo 1
            ferma('%s %d: somma classi %d, totale %d' % (n, a, sc, tot))
        o65 = sum(V[(t, a, c)] for c in ANZ); o75 = sum(V[(t, a, c)] for c in O75); u15 = sum(V[(t, a, c)] for c in GIO)
        S[(t, a)] = dict(tot=tot, o65=o65, o75=o75, u15=u15, q65=o65 / tot * 100, q75=o75 / tot * 100, iv=o65 / u15 * 100)
print('controllo 1: le classi sommano al totale in %d casi su %d' % (len(S), len(CITTA) * len(anni)))

# ---------- controllo 2: singole età (complete solo 2021-2024) ----------
E = defaultdict(float); TT = {}; CIT = defaultdict(float)  # CIT: over 65 e totale per cittadinanza (italiani ITL, stranieri FRGAPO)
for fn in ('DF_DCSS_POP_DEMCITMIG_SETA_1__4terr_015146.csv', 'DF_DCSS_POP_DEMCITMIG_SETA_1__15terr_058091.csv'):
    for r in righe(fn):
        if r['GENDER'] == 'T' and r['CITIZENSHIP'] in ('ITL', 'FRGAPO') and r['TIME_PERIOD'] == '2024' and r['AGE_NOCLASS'] != 'TOTAL':
            e = 100 if r['AGE_NOCLASS'] == 'Y_GE100' else int(r['AGE_NOCLASS'][1:])
            CIT[(r['REF_AREA'], r['CITIZENSHIP'], 'tot')] += float(r['OBS_VALUE'])
            if e >= 65:
                CIT[(r['REF_AREA'], r['CITIZENSHIP'], 'o65')] += float(r['OBS_VALUE'])
        if r['GENDER'] != 'T' or r['CITIZENSHIP'] != 'TOTAL':
            continue
        t, a, c = r['REF_AREA'], int(r['TIME_PERIOD']), r['AGE_NOCLASS']
        v = float(r['OBS_VALUE'])
        if c == 'TOTAL':
            TT[(t, a)] = v; continue
        e = 100 if c == 'Y_GE100' else int(c[1:])
        E[(t, a, 'o65' if e >= 65 else ('u15' if e < 15 else 'mid'))] += v
n2 = 0
for t, n in CITTA:
    for a in anni:
        if (t, a) not in TT or E[(t, a, 'u15')] == 0:  # 2018-2020: nel file solo il totale
            continue
        tot2 = E[(t, a, 'o65')] + E[(t, a, 'u15')] + E[(t, a, 'mid')]
        q = E[(t, a, 'o65')] / tot2 * 100; iv = E[(t, a, 'o65')] / E[(t, a, 'u15')] * 100
        if abs(tot2 - TT[(t, a)]) > 0 or abs(q - S[(t, a)]['q65']) > 0.01 or abs(iv - S[(t, a)]['iv']) > 0.1:
            ferma('singole età %s %d: %.3f/%.1f contro %.3f/%.1f' % (n, a, q, iv, S[(t, a)]['q65'], S[(t, a)]['iv']))
        n2 += 1
print('controllo 2: le singole età danno le stesse quote e lo stesso indice in %d casi' % n2)

# ---------- controllo 3: quota di over 75 pubblicata ----------
n3 = 0
for fn in ('DF_DCSS_POP_DEMCITMIG_TV_5__4terr_015146.csv', 'DF_DCSS_POP_DEMCITMIG_TV_5__15terr_058091.csv'):
    for r in righe(fn):
        if r['INDICATOR'] != 'POP75_PV' or r['GENDER'] != 'T':
            continue
        k = (r['REF_AREA'], int(r['TIME_PERIOD']))
        if k in S:
            if abs(float(r['OBS_VALUE']) - S[k]['q75']) > 0.01:
                ferma('over 75 %s: ISTAT %s, calcolato %.3f' % (k, r['OBS_VALUE'], S[k]['q75']))
            n3 += 1
print('controllo 3: la quota di over 75 pubblicata da ISTAT coincide in %d casi' % n3)

# ---------- controllo 4: Milano al 1° gennaio 2025 ----------
P = defaultdict(float)
for r in righe('22_289_DF_DCIS_POPRES1_24__mi__dal2024.csv'):
    if r['SEX'] != '9' or r['TIME_PERIOD'] != '2025' or r['AGE'] == 'TOTAL':
        continue
    e = 100 if r['AGE'] == 'Y_GE100' else int(r['AGE'][1:])
    P['o65' if e >= 65 else 'tot_altri'] += float(r['OBS_VALUE'])
q25 = P['o65'] / (P['o65'] + P['tot_altri']) * 100
print('controllo 4: Milano 1/1/2025 (POPRES1) over 65 %.3f%%, censimento 31/12/2024 %.3f%%' % (q25, S[('015146', 2024)]['q65']))
if abs(q25 - S[('015146', 2024)]['q65']) > 0.05:
    ferma('POPRES1 e censimento non coincidono per Milano')

# ---------- controllo 5: Italia con indicatori demografici e ricostruzione (solo stampa) ----------
ind = {}
for r in righe('22_293_DF_DCIS_INDDEMOG1_1__4terr_015146.csv'):
    if r['REF_AREA'] == 'IT' and r['DATA_TYPE'] in ('POP65OVER', 'AGEINDEX'):
        ind[(r['DATA_TYPE'], int(r['TIME_PERIOD']))] = float(r['OBS_VALUE'])
print('controllo 5: Italia, censimento contro indicatori demografici del 1° gennaio dell\'anno dopo')
for a in anni:
    print('   %d  over 65 %.2f%% / %s   indice %.1f / %s' % (a, S[('IT', a)]['q65'], ind.get(('POP65OVER', a + 1)), S[('IT', a)]['iv'], ind.get(('AGEINDEX', a + 1))))
ric = defaultdict(float)
for r in righe('164_164_DF_DCIS_RICPOPRES2011_1__4terr_015146.csv'):
    if r['REF_AREA'] != 'IT' or r['SEX'] != '9' or r['CITIZENSHIP'] != 'TOTAL' or r['AGE'] == 'TOTAL':
        continue
    e = 100 if r['AGE'] == 'Y_GE100' else int(r['AGE'][1:])
    ric[(int(r['TIME_PERIOD']), e >= 65)] += float(r['OBS_VALUE'])
for a in (2002, 2012, 2019):
    print('   ricostruzione Italia 1/1/%d over 65 %.2f%%' % (a, ric[(a, True)] / (ric[(a, True)] + ric[(a, False)]) * 100))

# ---------- controllo 7: anagrafe del Comune (solo stampa, per i limiti) ----------
CT = json.load(open(os.path.join(R, 'docs', 'eta', 'data', 'eta_singola_citta.json'), encoding='utf-8'))
print('controllo 7: Milano, anagrafe del Comune al 31/12 contro censimento ISTAT')
for a in anni:
    if a not in CT['anni']:
        continue
    i = CT['anni'].index(a)
    t = [CT['F'][i][e] + CT['M'][i][e] for e in range(101)]
    print('   %d  anagrafe %d residenti, over 65 %.2f%%  |  ISTAT %d, over 65 %.2f%%' % (a, sum(t), sum(t[65:]) / sum(t) * 100, S[('015146', a)]['tot'], S[('015146', a)]['q65']))

# ---------- riepilogo e file ----------
print('\nover 65 su 100 residenti')
print('         ' + ' '.join('%6d' % a for a in anni))
for t, n in CITTA:
    print('%-8s ' % n + ' '.join('%6.2f' % S[(t, a)]['q65'] for a in anni))
print('\nover 75 su 100 residenti')
for t, n in CITTA:
    print('%-8s ' % n + ' '.join('%6.2f' % S[(t, a)]['q75'] for a in anni))
print('\nindice di vecchiaia')
for t, n in CITTA:
    print('%-8s ' % n + ' '.join('%6.1f' % S[(t, a)]['iv'] for a in anni))

# primo anno (dal 2018) in cui Milano ha meno over 65 dell'Italia
sotto = [a for a in anni if S[('015146', a)]['q65'] < S[('IT', a)]['q65']]
print('\nanni con Milano sotto l\'Italia (over 65):', sotto)

cit = {}
print('\nover 65 su 100 per cittadinanza, 2024 (età singole)')
for t, n in CITTA:
    it_ = CIT[(t, 'ITL', 'o65')] / CIT[(t, 'ITL', 'tot')] * 100; st_ = CIT[(t, 'FRGAPO', 'o65')] / CIT[(t, 'FRGAPO', 'tot')] * 100
    stq = CIT[(t, 'FRGAPO', 'tot')] / (CIT[(t, 'ITL', 'tot')] + CIT[(t, 'FRGAPO', 'tot')]) * 100
    if abs(CIT[(t, 'ITL', 'tot')] + CIT[(t, 'FRGAPO', 'tot')] - S[(t, 2024)]['tot']) > 0:
        ferma('italiani + stranieri diverso dal totale per %s' % n)
    print('   %-8s italiani %.2f%%  stranieri %.2f%%  (stranieri %.1f%% dei residenti)' % (n, it_, st_, stq))
    cit[t] = {'ita': round(it_, 4), 'str': round(st_, 4), 'qstr': round(stq, 4)}
print('   italiani + stranieri = totale in tutte le città')

out = {
    'fonte': 'ISTAT, censimento della popolazione: indicatori demografici dei comuni (DF_DCSS_POP_DEMCITMIG_TV_1), scaricato il 2 dicembre 2026',
    'nota': 'q65 e q75: residenti con 65 (75) anni e piu ogni 100 residenti; iv: residenti con 65 anni e piu ogni 100 sotto i 15 anni; 2001 e 2011 censimenti di ottobre, dal 2018 censimento permanente al 31 dicembre',
    'anni': anni,
    'terr': [{'k': t, 'n': n,
              'tot': [int(S[(t, a)]['tot']) for a in anni],
              'q65': [round(S[(t, a)]['q65'], 4) for a in anni],
              'q75': [round(S[(t, a)]['q75'], 4) for a in anni],
              'iv': [round(S[(t, a)]['iv'], 1) for a in anni],
              'cit2024': cit[t]} for t, n in CITTA],
}
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print('scritto', OUT, os.path.getsize(OUT), 'byte')
