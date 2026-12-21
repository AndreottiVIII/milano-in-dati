"""Capitolo «Quanto costava il pane, dal 1605 a oggi» nella pagina Quanto costa vivere (costo-vita).

Fonti (tutte già scaricate, si rilegge solo il disco):
- Milano 1605-1860: Global Price and Income History Group (UC Davis), file Italy_Milan_1601-1710.xls e Italy_Milan_1701-1860.xls
  (preparati da P. Levin e L. Arroyo Abad) dai libri di A. De Maddalena (1949, 1974) e D. Sella (1968). Licenza non dichiarata: si cita.
  In _idee/giro_2026-12-10/fonti-archivi/raw/allen/.
- Italia 1861-1913, paga giornaliera dei muratori: P. Malanima, «Prices and Wages in Italy, 1270-1913» (serie di Fenoaltea 2002 per l'Italia),
  pubblicato sul sito di J. Munro (Università di Toronto). Licenza non dichiarata: si cita.
- Italia 1861-2010, prezzo medio al consumo del pane: ISTAT, L'Italia in 150 anni. Sommario di statistiche storiche 1861-2010, cap. 21,
  tavola 21.4 (euro in valore del 2010) e tavola 21.6 (coefficienti), CC BY 4.0.
- Italia 1953-1975, paga oraria minima contrattuale dell'operaio qualificato edile (Roma, retribuzione diretta): ISTAT, Sommario di
  statistiche storiche dell'Italia 1861-1975, tav. 113, CC BY 4.0. 1976-2010: ISTAT, Sommario 1861-2010, tav. 10.21, indice delle
  retribuzioni contrattuali orarie, operai delle costruzioni (dicembre 2005 = 100), CC BY 4.0, agganciato al livello di Roma del 1975.
- Milano oggi: paga oraria (elementi retributivi, «totale A») degli operai edili di Milano-Lodi-Monza Brianza, tabelle allegate ai decreti
  del Ministero del Lavoro (dicembre 2022 e maggio 2025; atti ufficiali); pane: Osservatorio Prezzi MIMIT, medie annue già nel sito
  (docs/costo-vita/data/prezzi_2005_oggi.csv).
I PDF sono in bozze-grafici/fonti-dicembre/capitoli/costo-vita/raw/ (fuori da git).

Scrive file NUOVI in docs/costo-vita/data/: prezzi_1605_oggi.json, pane_lavoro_1605_oggi.csv, milano_prezzi_paghe_1605_1860.csv.
Poi parte da docs/costo-vita/index.html (sola lettura) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/costo-vita/ e l'anteprima.
Uso: python -I -X utf8 fai_costo-vita.py"""
import os, sys, re, json, csv
import xlrd, pymupdf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
PAG = 'costo-vita'
ALLEN = os.path.join(R, '_idee', 'giro_2026-12-10', 'fonti-archivi', 'raw', 'allen')
RAW = os.path.join(R, 'bozze-grafici', 'fonti-dicembre', 'capitoli', 'costo-vita', 'raw')
DATA = os.path.join(R, 'docs', PAG, 'data')

# ---------- misure antiche (De Maddalena 1974, «Nota sulle misure», riportate nelle note dei file GPIH) ----------
MOGGIO_L = 146.2343      # moggio da grano, litri
BRENTA_L = 75.5544       # brenta, litri (vino)
LIBBRA_KG = 0.7625       # libbra grossa, kg
KG_LITRO_FRUMENTO = 0.75  # ipotesi nostra: un litro di frumento pesa circa 0,75 kg (un moggio circa 110 kg)
LIRE_EURO = 1936.27

def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None

def r4(x):
    return None if x is None else round(x, 4)

# ---------- 1. Milano 1605-1700 (Seicento) ----------
a = xlrd.open_workbook(os.path.join(ALLEN, 'Italy_Milan_1601-1710.xls'))
N17, P17, W17 = a.sheet_by_name('Notes'), a.sheet_by_name('Prices'), a.sheet_by_name('Wage rates')
soldo_g = {}
for r in range(N17.nrows):
    y, g = num(N17.cell_value(r, 0)), num(N17.cell_value(r, 5))
    if y and 1604 < y < 1711 and g:
        soldo_g[int(y)] = g
p17, w17 = {}, {}
for r in range(11, P17.nrows):
    y = num(P17.cell_value(r, 0))
    if not y or int(y) in p17 or not 1605 <= y <= 1710:
        continue
    # pane: soldi per 100 libbre grosse (De Maddalena); segale, riso: soldi per moggio; vino: soldi per brenta
    p17[int(y)] = {'pane': num(P17.cell_value(r, 1)), 'segale': num(P17.cell_value(r, 3)), 'riso': num(P17.cell_value(r, 4)), 'vino': num(P17.cell_value(r, 5))}
for r in range(10, W17.nrows):
    y = num(W17.cell_value(r, 0))
    if not y or int(y) in w17 or not 1605 <= y <= 1710:
        continue
    w17[int(y)] = (num(W17.cell_value(r, 3)), num(W17.cell_value(r, 4)))  # soldi al giorno: muratore, manovale (Sella)

# ---------- 2. Milano 1701-1860 ----------
b = xlrd.open_workbook(os.path.join(ALLEN, 'Italy_Milan_1701-1860.xls'))
N18, P18, W18, A18 = b.sheet_by_name('Notes'), b.sheet_by_name('Prices'), b.sheet_by_name('Wages'), b.sheet_by_name('Rents')
lira_g = {}
for r in range(N18.nrows):
    y, g = num(N18.cell_value(r, 0)), num(N18.cell_value(r, 5))
    if y and 1700 < y < 1861 and g and int(y) not in lira_g:
        lira_g[int(y)] = g
COL18 = {'segale': 1, 'frumento': 2, 'riso': 3, 'vitello': 4, 'uova': 5, 'burro': 6, 'vino': 7}
p18, w18, aff = {}, {}, {}
for r in range(10, P18.nrows):
    y = num(P18.cell_value(r, 0))
    if not y or int(y) in p18 or not 1701 <= y <= 1860:
        continue
    p18[int(y)] = {k: num(P18.cell_value(r, c)) for k, c in COL18.items()}
for r in range(10, W18.nrows):
    y = num(W18.cell_value(r, 0))
    if not y or int(y) in w18 or not 1701 <= y <= 1860:
        continue
    w18[int(y)] = (num(W18.cell_value(r, 1)), num(W18.cell_value(r, 2)))  # lire milanesi al giorno
for r in range(9, A18.nrows):
    y = num(A18.cell_value(r, 0))
    if not y or int(y) in aff or not 1701 <= y <= 1860:
        continue
    aff[int(y)] = [num(A18.cell_value(r, c)) for c in (1, 2, 3)]  # lire milanesi l'anno
assert len(p18) == 160 and len(w18) == 160 and len(lira_g) == 160, (len(p18), len(w18), len(lira_g))

# unità di oggi, in lire milanesi (Settecento-Ottocento): frumento, segale, riso per litro; vitello, burro per kg; uova per dozzina; vino per litro
def unita18(y):
    p = p18[y]
    return {'frumento_l': p['frumento'] / MOGGIO_L, 'segale_l': p['segale'] / MOGGIO_L, 'riso_l': p['riso'] / MOGGIO_L,
            'vitello_kg': p['vitello'] / (10 * LIBBRA_KG), 'burro_kg': p['burro'] / (10 * LIBBRA_KG), 'uova_dozzina': p['uova'] / 10,
            'vino_l': p['vino'] / BRENTA_L}

# ---------- 3. Italia 1861-1913: muratori (Malanima, serie di Fenoaltea) ----------
t = '\n'.join(p.get_text() for p in pymupdf.open(os.path.join(RAW, 'malanima_prezzi_salari_italia_1270_1913.pdf')))
tok = [x.strip() for x in t.split('\n') if x.strip()]
mal = {}
for i in range(len(tok) - 5):
    if re.fullmatch(r'1[2-9]\d\d', tok[i]) and all(re.fullmatch(r'-?[\d.]+', v) for v in tok[i + 1:i + 6]):
        mal.setdefault(int(tok[i]), [float(v) for v in tok[i + 1:i + 6]])
assert all(y in mal for y in range(1861, 1914)) and mal[1913][1] == 3.33, 'Malanima: tabella non letta'
# controllo: per il 1701-1860 Malanima usa le paghe di De Maddalena
assert all(abs(mal[y][1] - w18[y][0]) < 0.011 for y in range(1701, 1861)), 'Malanima e De Maddalena non coincidono'

# ---------- 4. ISTAT: pane 1861-2010 (euro 2010) e coefficienti ----------
def parole_righe(page, x_min, x_max, anni_re):
    ws = page.get_text('words'); out = {}
    for w in ws:
        if re.fullmatch(anni_re, w[4]) and w[0] < 75:
            row = sorted([v for v in ws if abs(v[1] - w[1]) < 2 and x_min < v[0] < x_max], key=lambda v: v[0])
            if row:
                v = num(row[0][4].replace('.', '').replace(',', '.'))
                if v is not None:
                    out[int(w[4])] = v
    return out
d21 = pymupdf.open(os.path.join(RAW, 'istat_sommario_2011_cap21_prezzi.pdf'))
pane_e2010 = {}
for k in range(25, 31):  # tavola 21.4, sei pagine
    ws = d21[k].get_text('words')
    assert any(w[4] == '21.4' for w in ws), 'pagina %d non è la tavola 21.4' % (k + 1)
    hp = [w for w in ws if w[4].startswith('Pane')]
    if not hp:
        continue
    px = hp[0][0]
    pane_e2010.update(parole_righe(d21[k], px - 15, px + 35, r'(18[6-9]\d|19\d\d|20[01]\d)'))
coef = {}
ws = d21[32].get_text('words')
assert any(w[4] == '21.6' for w in ws)
toks = [w[4] for w in sorted(ws, key=lambda w: (round(w[1]), w[0]))]
for i in range(len(toks) - 1):
    if re.fullmatch(r'(18[6-9]\d|19\d\d|20[01]\d)', toks[i]):
        v = num(toks[i + 1].replace('.', '').replace(',', '.'))
        if v is not None:
            coef[int(toks[i])] = v
assert len(pane_e2010) == 150 and len(coef) == 150 and coef[2010] == 1.0
def pane_nominale(y):  # lire correnti fino al 2001, euro dal 2002
    e = pane_e2010[y] / coef[y]
    return e * LIRE_EURO if y <= 2001 else e

# indice delle retribuzioni contrattuali orarie, operai delle costruzioni (dicembre 2005 = 100), 1955-2010
d10 = pymupdf.open(os.path.join(RAW, 'istat_sommario_2011_cap10_lavoro.pdf'))
ws = d10[65].get_text('words')
assert any(w[4] == 'OPERAI' for w in ws) and any(w[4] == 'Costru-' for w in ws)
xc = [w for w in ws if w[4] == 'Costru-'][0][0]
ind_costr = parole_righe(d10[65], xc - 5, xc + 25, r'(19[5-9]\d|20[01]\d)')
assert len(ind_costr) == 56, len(ind_costr)

# paga oraria minima contrattuale, operaio qualificato edile, Roma, retribuzione diretta, lire (tav. 113, 1953-1975)
dS = pymupdf.open(os.path.join(RAW, 'istat_sommario_1861_1975.pdf'))
CHIAVE = 'COSTRUZIONI - Operaio qualificato (Roma'
pS = 187 if CHIAVE in dS[187].get_text() else [i for i in range(len(dS)) if CHIAVE in dS[i].get_text()][0]
L = (dS[pS].get_text() + '\n' + dS[pS + 1].get_text()).split('\n')
i0 = [k for k, l in enumerate(L) if 'COSTRUZIONI - Operaio qualificato (Roma' in l][0]
tk = []
for l in L[i0 + 1:i0 + 400]:
    if 'Operaio' in l or 'Impiegato' in l:
        break
    tk += l.split()
fix = lambda s: s.replace('l', '1').replace('I', '1').replace('O', '0')
tk = [fix(x) for x in tk]
roma = {}
k = 0
while k < len(tk) - 7:
    if re.fullmatch(r'(19[5-7]\d|[5-7]\d)', tk[k]) and all(re.fullmatch(r'[\d.]+', v) for v in tk[k + 1:k + 8]):
        y = int(tk[k]); y = y if y > 1900 else 1900 + y
        v = [int(x.replace('.', '')) for x in tk[k + 1:k + 8]]
        if 1953 <= y <= 1975 and y not in roma and v[0] + v[1] == v[2]:
            roma[y] = v[0]
        k += 8; continue
    k += 1
# righe che il testo del PDF legge male: valori letti a occhio nella tavola e controllati con diretta + indiretta = totale
for y, (dir_, ind, tot) in {1969: (552, 169, 721), 1970: (657, 189, 846), 1974: (1106, 318, 1424)}.items():
    assert dir_ + ind == tot
    roma.setdefault(y, dir_)
assert sorted(roma) == list(range(1953, 1976)), sorted(roma)
def paga_ora_italia(y):  # lire all'ora, operaio qualificato edile
    if y <= 1975:
        return roma[y]
    return roma[1975] * ind_costr[y] / ind_costr[1975]

# ---------- 5. Milano oggi ----------
def tabella_milano(nome):
    for p in pymupdf.open(os.path.join(RAW, nome)):
        t = p.get_text()
        if 'MILANO' in t and 'LODI' in t:
            m = re.search(r'TOTALE "A"\s*\n([\d,]+)\s*\n([\d,]+)\s*\n([\d,]+)\s*\n([\d,]+)', t)
            dt = re.search(r'(GENNAIO|FEBBRAIO|MARZO|APRILE|MAGGIO|GIUGNO|LUGLIO|AGOSTO|SETTEMBRE|OTTOBRE|NOVEMBRE|DICEMBRE)\s+(20\d\d)', t)
            return [float(x.replace(',', '.')) for x in m.groups()], dt.group(1).lower() + ' ' + dt.group(2)
    raise SystemExit('Milano non trovata in ' + nome)
paghe_mi = {2022: tabella_milano('ministero_lavoro_edili_operai_dicembre2022.pdf'), 2025: tabella_milano('ministero_lavoro_edili_operai_maggio2025.pdf')}
pane_mi = {}
for row in csv.DictReader(open(os.path.join(DATA, 'prezzi_2005_oggi.csv'), encoding='utf-8'), delimiter=';'):
    if row['oggetto'] == 'Il pane' and row['tipo_dato'] == 'misurato':
        pane_mi[int(row['anno'])] = float(row['euro_di_quell_anno'])

# ---------- 6. La serie lunga: giornate di paga per 10 chili ----------
ORE = 8  # giornata di oggi, per le paghe orarie
righe = []
def add(y, tratto, dove, cosa, prezzo_kg, valuta, paga_m, paga_v, nota):
    righe.append({'anno': y, 'tratto': tratto, 'dove': dove, 'cosa': cosa, 'prezzo_kg': r4(prezzo_kg), 'valuta': valuta,
                  'paga_muratore_giorno': r4(paga_m), 'paga_manovale_giorno': r4(paga_v),
                  'giornate_10kg_muratore': r4(10 * prezzo_kg / paga_m) if paga_m else None,
                  'giornate_10kg_manovale': r4(10 * prezzo_kg / paga_v) if paga_v else None, 'nota': nota})
for y in range(1605, 1701):
    pr = p17[y]['pane']; m, v = w17.get(y, (None, None))
    if pr and m:
        add(y, 'milano_pane', 'Milano', 'pane', pr / 100 / LIBBRA_KG, 'soldi milanesi', m, v, '')
for y in range(1701, 1861):
    add(y, 'milano_frumento', 'Milano', 'frumento', unita18(y)['frumento_l'] / KG_LITRO_FRUMENTO, 'lire milanesi', w18[y][0], w18[y][1], '')
for y in range(1861, 1914):
    add(y, 'italia_pane_1', 'Italia', 'pane', pane_nominale(y), 'lire', mal[y][1], None, 'paga: media italiana dei muratori')
for y in range(1953, 2011):
    po = paga_ora_italia(y)
    # la paga dell'indice è in lire: dal 2002, come il pane, va in euro
    add(y, 'italia_pane_2', 'Italia', 'pane', pane_nominale(y), 'lire' if y <= 2001 else 'euro', po * ORE / (1 if y <= 2001 else LIRE_EURO), None,
        'paga: operaio qualificato edile, contratto (Roma fino al 1975, poi indice nazionale)')
for y in (2022, 2025):
    (l1, l2, l3, l4), quando = paghe_mi[y]
    add(y, 'milano_oggi', 'Milano', 'pane', pane_mi[y], 'euro', l2 * ORE, l1 * ORE, 'paga di %s, operaio qualificato (manovale: operaio comune)' % quando)

# ---------- 7. Milano 1701-1860: un giorno di paga in burro, uova, vino, carne; argento ----------
anni18 = list(range(1701, 1861))
giorno = {k: [] for k in ('burro_kg', 'uova', 'vino_l', 'vitello_kg')}
for y in anni18:
    u = unita18(y); m = w18[y][0]
    giorno['burro_kg'].append(r4(m / u['burro_kg'])); giorno['uova'].append(r4(12 * m / u['uova_dozzina']))
    giorno['vino_l'].append(r4(m / u['vino_l'])); giorno['vitello_kg'].append(r4(m / u['vitello_kg']))
anniA = list(range(1605, 1861))
seg_g, fru_g = [], []
for y in anniA:
    if y <= 1700:
        s = p17[y]['segale']; seg_g.append(r4(s * soldo_g[y]) if s else None); fru_g.append(None)
    else:
        seg_g.append(r4(p18[y]['segale'] * lira_g[y])); fru_g.append(r4(p18[y]['frumento'] * lira_g[y]))
seg_lire = [None if y <= 1700 and not p17[y]['segale'] else r4(p17[y]['segale'] / 20 if y <= 1700 else p18[y]['segale']) for y in anniA]
lira_arg = [r4(20 * soldo_g[y]) if y <= 1700 else r4(lira_g[y]) for y in anniA]

out = {
    'fonte': 'Milano 1605-1860: De Maddalena (1949, 1974) e Sella (1968), file del Global Price and Income History Group (UC Davis), licenza non dichiarata; '
             'Italia 1861-1913 paghe: Malanima (serie di Fenoaltea), licenza non dichiarata; pane 1861-2010 e paghe edili 1953-2010: ISTAT, CC BY 4.0; '
             'Milano oggi: Ministero del Lavoro (tabelle del costo del lavoro edile) e Osservatorio Prezzi MIMIT.',
    'ipotesi': {'kg_per_litro_frumento': KG_LITRO_FRUMENTO, 'ore_giornata_oggi': ORE, 'moggio_litri': MOGGIO_L, 'brenta_litri': BRENTA_L, 'libbra_grossa_kg': LIBBRA_KG},
    'lavoro_pane': righe,
    'milano_giorno': {'anni': anni18, 'paga_muratore_lire': [w18[y][0] for y in anni18], 'paga_manovale_lire': [w18[y][1] for y in anni18], **giorno},
    'argento': {'anni': anniA, 'segale_g_moggio': seg_g, 'frumento_g_moggio': fru_g, 'segale_lire_moggio': seg_lire, 'argento_g_per_lira': lira_arg},
}
os.makedirs(DATA, exist_ok=True)
for nome in ('prezzi_1605_oggi.json', 'pane_lavoro_1605_oggi.csv', 'milano_prezzi_paghe_1605_1860.csv'):
    f = os.path.join(DATA, nome)
    if os.path.exists(f) and not open(f, encoding='utf-8').read(200).startswith(('{"fonte"', 'anno;tratto', 'anno;fonte_milano')):
        raise SystemExit('Non sovrascrivo un file che non è nostro: ' + f)
json.dump(out, open(os.path.join(DATA, 'prezzi_1605_oggi.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(DATA, 'pane_lavoro_1605_oggi.csv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter=';')
    cols = ['anno', 'tratto', 'dove', 'cosa', 'prezzo_kg', 'valuta', 'paga_muratore_giorno', 'paga_manovale_giorno', 'giornate_10kg_muratore', 'giornate_10kg_manovale', 'nota']
    w.writerow(cols)
    for rw in righe:
        w.writerow(['' if rw[c] is None else rw[c] for c in cols])
with open(os.path.join(DATA, 'milano_prezzi_paghe_1605_1860.csv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['anno', 'fonte_milano', 'argento_g_per_lira', 'paga_muratore_lire_giorno', 'paga_manovale_lire_giorno',
                'frumento_lire_moggio', 'segale_lire_moggio', 'riso_lire_moggio', 'vino_lire_brenta', 'uova_lire_dozzina', 'burro_lire_kg', 'vitello_lire_kg', 'pane_lire_kg',
                'frumento_g_argento_moggio', 'segale_g_argento_moggio', 'affitto_casa1_lire_anno', 'affitto_casa2_lire_anno', 'affitto_casa3_lire_anno'])
    for y in anniA:
        if y <= 1700:
            pr = p17[y]; m, v = w17.get(y, (None, None))
            L_ = lambda s: '' if not s else r4(s / 20)
            w.writerow([y, 'De Maddalena 1949, Sella 1968', r4(20 * soldo_g[y]), L_(m), L_(v), '', L_(pr['segale']), L_(pr['riso']), L_(pr['vino']), '', '', '',
                        '' if not pr['pane'] else r4(pr['pane'] / 20 / 100 / LIBBRA_KG), '', '' if not pr['segale'] else r4(pr['segale'] * soldo_g[y]), '', '', ''])
        else:
            p = p18[y]; u = unita18(y); af = aff.get(y, [None] * 3)
            w.writerow([y, 'De Maddalena 1974', r4(lira_g[y]), w18[y][0], w18[y][1], p['frumento'], p['segale'], p['riso'], p['vino'], r4(u['uova_dozzina']),
                        r4(u['burro_kg']), r4(u['vitello_kg']), '', r4(p['frumento'] * lira_g[y]), r4(p['segale'] * lira_g[y])] + ['' if x is None else x for x in af])

# ---------- riepilogo per controllo ----------
def g(tr, y):
    q = [rw for rw in righe if rw['tratto'] == tr and rw['anno'] == y]
    return q[0]['giornate_10kg_muratore'] if q else None
print('giornate di paga per 10 kg:', {y: g(tr, y) for tr, y in [('milano_pane', 1605), ('milano_pane', 1629), ('milano_pane', 1650), ('milano_pane', 1700), ('milano_frumento', 1701),
      ('milano_frumento', 1801), ('milano_frumento', 1817), ('milano_frumento', 1860), ('italia_pane_1', 1861), ('italia_pane_1', 1913), ('italia_pane_2', 1953),
      ('italia_pane_2', 1975), ('italia_pane_2', 2010), ('milano_oggi', 2022), ('milano_oggi', 2025)]})
mx = max([rw for rw in righe], key=lambda rw: rw['giornate_10kg_muratore'])
print('massimo', mx['anno'], mx['giornate_10kg_muratore'])
for f in ('prezzi_1605_oggi.json', 'pane_lavoro_1605_oggi.csv', 'milano_prezzi_paghe_1605_1860.csv'):
    print(f, os.path.getsize(os.path.join(DATA, f)) // 1024, 'KB')

# ---------- 8. la bozza della pagina ----------
if '--solo-dati' in sys.argv:
    raise SystemExit
HTML = open(os.path.join(QUI, 'cap_costo-vita.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_costo-vita.js'), encoding='utf-8').read() + '\n'
RIS = os.path.join(QUI, 'riserva_costo-vita.txt')
RISERVA = open(RIS, encoding='utf-8').read().strip() if os.path.exists(RIS) else ''
TJ = os.path.join(QUI, 'titoli_costo-vita.json')
IDS = ('t-sv1', 't-sv2', 't-sv3')
T = json.load(open(TJ, encoding='utf-8')) if os.path.exists(TJ) else {k: 'x' for k in IDS}
h = leggi(PAG)
# elenco per chi non ha JavaScript: dopo i grafici sulla casa, prima di «Scegli una voce»
h = prima_di(h, '<li><a href="#t-voce">', ''.join('<li><a href="#%s">%s</a></li>' % (k, T[k]) for k in IDS))
# capitolo, prima di «Scegli una voce di spesa»
h = sost(h, '<!-- ============ 6 ============ -->', HTML + '<!-- ============ 6 ============ -->')
# dati e disegno
FOI = "$('t-cs3').textContent='Dati non caricati'});\n"
h = dopo(h, FOI, "  fetch(DATA+'prezzi_1605_oggi.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error('dati');return r.json()}).then(function(s){SV=s;svInit();draw(svLungo);draw(svGiorno);draw(svArgento)}).catch(function(e){console.error(e);['t-sv1','t-sv2','t-sv3'].forEach(function(i){$(i).textContent='Dati non caricati'})});\n")
h = sost(h, '/* ---------- in fondo ---------- */', JS + '/* ---------- in fondo ---------- */')
# limiti, metodo, parole, file, fonti
LIM = [
 '<b>Dal 1605 a oggi: Milano, poi l’Italia, poi di nuovo Milano.</b> Fino al 1860 prezzi e paghe sono di Milano. Dal 1861 al 2010 sono medie italiane: il prezzo del pane è la media nazionale dell’ISTAT e la paga è quella media dei muratori italiani (fino al 1913) o quella del contratto degli edili (dal 1953). Solo il 2022 e il 2025 tornano a Milano. Nel grafico i tratti di Milano sono rossi, quelli dell’Italia grigi: non vanno letti come una sola linea continua.',
 '<b>Due buchi dichiarati.</b> Dal 1914 al 1952 non abbiamo trovato una paga degli edili in una fonte libera; dal 2011 al 2021 manca il prezzo del pane (la serie ISTAT finisce nel 2010, quella del Ministero a Milano comincia nel 2022). In quegli anni il grafico è vuoto: non abbiamo unito i pezzi.',
 '<b>Frumento e pane non sono la stessa cosa.</b> Per il Seicento c’è il prezzo del pane, dal 1701 al 1860 solo quello del frumento, dal 1861 di nuovo il pane. Un chilo di pane costa di solito un po’ più di un chilo di frumento: nel 1701-1710, dove ci sono tutti e due, il pane costava tra il 10% e il 30% in più. Il frumento si comprava a volume (il moggio, 146 litri): per averlo in chili abbiamo supposto che un litro pesi 0,75 kg, quindi un moggio circa 110 kg.',
 '<b>Una giornata di allora non è una giornata di oggi.</b> Le paghe fino al 1913 sono a giornata e la giornata era più lunga di oggi; non si lavorava nei giorni di festa e di pioggia. Dal 1953 le paghe sono orarie e la giornata è contata di 8 ore. Una giornata di paga non è il reddito di una famiglia.',
 '<b>Muratore e manovale.</b> Fino al 1860 sono il «maestro da muro» e il suo aiutante pagati dalle istituzioni milanesi; dal 1861 al 1913 la media dei muratori italiani (serie di Fenoaltea, nei conti di Malanima); dal 1953 al 2010 l’operaio qualificato edile del contratto (fino al 1975 il livello di Roma, poi lo stesso aumento dell’indice nazionale degli operai delle costruzioni); oggi l’operaio qualificato (il muratore) e l’operaio comune (il manovale) di Milano, Lodi e Monza Brianza. Sono paghe minime di contratto, non quanto prende davvero ognuno.',
 '<b>Prezzi di poche istituzioni.</b> I prezzi e le paghe milanesi dal 1605 al 1860 vengono dai libri dei conti di poche istituzioni: l’Ospedale Maggiore (poi Luoghi Pii Elemosinieri), la Fabbrica del Duomo e la Camera del Broletto nel Settecento e nell’Ottocento; la Misericordia e altri enti di carità nel Seicento. Sono prezzi pagati da grandi compratori, medie dell’anno: non sono i prezzi del fornaio sotto casa.',
 '<b>Fonti citate, licenza non dichiarata.</b> I libri di Aldo De Maddalena (1949 e 1974) e di Domenico Sella (1968) sono stati trascritti in fogli di calcolo dal Global Price and Income History Group dell’Università della California (Davis), file preparati da Patricia Levin e Leticia Arroyo Abad; le paghe italiane 1861-1913 sono nella tabella di Paolo Malanima pubblicata sul sito di John Munro (Università di Toronto). In nessuno dei due casi è dichiarata una licenza: citiamo la fonte e pubblichiamo solo i nostri conti.',
 '<b>Il Seicento ha dei vuoti.</b> Le paghe del muratore milanese nel Seicento mancano in molti anni (anche nel 1626-1630, gli anni della peste): lì il grafico non ha punti. Tra il 1701 e il 1710 i due libri di De Maddalena danno prezzi un po’ diversi per gli stessi beni; abbiamo usato il primo fino al 1700 e il secondo dal 1701.',
 '<b>L’argento.</b> I prezzi in grammi d’argento sono il prezzo in lire (o soldi) moltiplicato per l’argento contenuto nella moneta di quell’anno, come calcolato nei file di partenza. Dicono quanto argento valeva una cosa, non quanto costerebbe oggi.',
 '<b>Gli eventi sul grafico dell’argento</b> sono segnati solo dove i dati mostrano davvero un picco o un crollo. Che un evento abbia causato il picco è una lettura storica, non un risultato dei dati.',
 '<b>Pane di oggi.</b> Il prezzo di Milano del 2022 e del 2025 è la media dell’anno del «pane fresco con farina di grano» rilevato dal Ministero; la media italiana del 2010 (ISTAT) era molto più bassa. Parte del salto tra 2010 e 2022 viene dal passaggio dalla media italiana a Milano.',
]
h = prima_di(h, "  $('limiti-lista').innerHTML=", ''.join("  L.push('%s');\n" % x.replace("'", "\\'") for x in LIM))
MET = [
 '<b>Pane e lavoro, dal 1605.</b> Giornate di paga per 10 chili = 10 × prezzo di un chilo ÷ paga di una giornata, nella stessa moneta dello stesso anno: così la moneta non conta. Seicento: pane in soldi per 100 libbre grosse (0,7625 kg l’una), paga del muratore di Sella in soldi al giorno. 1701-1860: frumento in lire milanesi al moggio (146,2343 litri, circa 110 kg), paga di De Maddalena. 1861-1913: pane ISTAT (tavola 21.4 in euro del 2010, riportata alla moneta di ogni anno con i coefficienti della tavola 21.6) e paga giornaliera dei muratori di Malanima. 1953-1975: paga oraria minima dell’operaio qualificato edile a Roma (retribuzione diretta, tavola 113 del Sommario ISTAT 1861-1975) × 8 ore; 1976-2010: lo stesso livello del 1975 fatto crescere con l’indice delle retribuzioni contrattuali orarie degli operai delle costruzioni (tavola 10.21, dicembre 2005 = 100); controllo: tra il 1955 e il 1975 l’indice cresce di 7,9 volte, la paga di Roma di 7,5. Milano 2022 e 2025: elementi della paga oraria («totale A»: minimo, contingenza, EDR, elemento variabile e indennità territoriale) delle tabelle del Ministero del Lavoro (dicembre 2022 e maggio 2025) × 8 ore, e pane medio dell’anno del Ministero.',
 '<b>Un giorno di paga, 1701-1860.</b> Paga del muratore in lire milanesi divisa per il prezzo di un chilo di burro e di carne di vitello (10 libbre grosse = 7,625 kg), di una dozzina di uova e di un litro di vino (la brenta = 75,5544 litri). Il confronto del titolo è tra le medie degli anni 1701-1710 e 1851-1860.',
 '<b>Argento.</b> Prezzo al moggio × grammi d’argento in una lira (o in un soldo, nel Seicento) di quell’anno, dalle note dei file di partenza. Seicento dal libro del 1949, poi da quello del 1974.',
]
h = prima_di(h, "  $('metodo-lista').innerHTML=", ''.join("  L.push('%s');\n" % x.replace("'", "\\'") for x in MET))
h = sost(h, '</dl></div></details>', """<dt>Moggio, brenta, libbra</dt><dd>Le misure di Milano prima del metro: il moggio per i cereali (circa 146 litri), la brenta per il vino (circa 75 litri), la libbra grossa per i cibi (circa 760 grammi).</dd>
<dt>Lira milanese e soldo</dt><dd>La moneta di conto di Milano fino all’unità d’Italia. Una lira valeva 20 soldi.</dd>
<dt>Grammi d’argento</dt><dd>L’argento contenuto nelle monete con cui si pagava. La lira ne conteneva sempre meno: contare in argento toglie questo effetto, come contare in euro di oggi toglie l’inflazione.</dd>
<dt>Muratore e manovale</dt><dd>Il muratore è l’operaio esperto (allora il «maestro da muro», oggi l’operaio qualificato); il manovale è l’aiutante senza qualifica.</dd>
</dl></div></details>""")
h = prima_di(h, '</ul>\n<p>Non ripubblichiamo', """<li><a href="data/pane_lavoro_1605_oggi.csv">Pane e lavoro dal 1605</a>: prezzo di un chilo, paga di una giornata e giornate per 10 chili, anno per anno, con il tratto (Milano o Italia)</li>
<li><a href="data/milano_prezzi_paghe_1605_1860.csv">Milano 1605-1860</a>: prezzi, paghe del muratore e del manovale, affitti di tre case, argento contenuto nella lira</li>
<li><a href="data/prezzi_1605_oggi.json">Gli stessi numeri</a>, nel formato letto dalla pagina</li>
""")
h = prima_di(h, '</ul>\n<p>Programmi e note:', """<li><b>Prezzi e paghe a Milano, 1605-1860</b>: Aldo De Maddalena, <i>Prezzi e aspetti di mercato in Milano durante il secolo XVII</i> (1949) e <i>Prezzi e mercedi a Milano dal 1701 al 1860</i> (1974); Domenico Sella, <i>Salari e lavoro nell’edilizia lombarda durante il secolo XVII</i> (1968). Trascritti dal <a href="https://gpih.ucdavis.edu/Datafilelist.htm">Global Price and Income History Group</a>, Università della California, Davis (file di Patricia Levin e Leticia Arroyo Abad, 2001-2005). Licenza non dichiarata: citiamo la fonte.</li>
<li><b>Paghe dei muratori in Italia, 1861-1913</b>: Paolo Malanima, «Prices and Wages in Italy, 1270-1913», tabella pubblicata sul sito di John Munro, Università di Toronto (serie italiana di Stefano Fenoaltea, 2002). Licenza non dichiarata: citiamo la fonte.</li>
<li><b>Pane in Italia 1861-2010 e paghe degli edili 1953-2010</b>: ISTAT, <i>L’Italia in 150 anni. Sommario di statistiche storiche 1861-2010</i> (tavole 21.4, 21.6 e 10.21) e <i>Sommario di statistiche storiche dell’Italia 1861-1975</i> (tavola 113), licenza CC BY 4.0 (<a href="https://www.istat.it/note-legali/">note legali ISTAT</a>).</li>
<li><b>Paga degli edili a Milano, 2022 e 2025</b>: Ministero del Lavoro e delle Politiche Sociali, <a href="https://lavoro.gov.it/temi-e-priorita/rapporti-di-lavoro-e-relazioni-industriali/focus-on/Analisi-economiche-costo-lavoro/Pagine/Settore-delle-imprese-edili-e-affini">costo medio orario del lavoro nelle imprese edili</a>, tabelle degli operai di Milano, Lodi e Monza Brianza allegate ai decreti direttoriali (dicembre 2022 e maggio 2025): sono atti ufficiali. Scaricati il 10 dicembre 2026.</li>
""")
if RISERVA:
    h = sost(h, '</style><!--/riserva-->', RISERVA + '</style><!--/riserva-->')
scrivi(PAG, h)
