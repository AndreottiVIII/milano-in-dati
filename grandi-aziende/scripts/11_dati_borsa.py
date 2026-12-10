"""File per il capitolo «Le quotate in Borsa hanno sede a Milano» della pagina Le grandi aziende stanno a Milano.
Legge grandi-aziende/raw/borsa/ (scaricati da 10_borsa_sedi.py e dal sito della Consob) e scrive file NUOVI in docs/grandi-aziende/data/:
  quotate_sedi.json / quotate_sedi.csv  (le società dell'Euronext Milan, mercato principale, e la città della sede legale)
  quotate_consob.json / quotate_consob.csv  (società italiane quotate per trimestre, ammissioni e revoche per anno: Consob, Bollettino statistico n. 29, Mercati, Tav. 1.1 e 1.3)
Fonti: ESMA (registro FIRDS, citazione della fonte), GLEIF (CC0), Consob (riuso con citazione, senza alterare il senso).
Uso: python -I -X utf8 11_dati_borsa.py [AAAAMMGG]"""
import os, sys, re, json, csv
from collections import Counter
import xlrd
QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
RAW = os.path.join(R, 'grandi-aziende', 'raw', 'borsa')
OUT = os.path.join(R, 'docs', 'grandi-aziende', 'data')
DATA = sys.argv[1] if len(sys.argv) > 1 else '20261205'
S = json.load(open(os.path.join(RAW, 'quotate_sedi_%s.json' % DATA), encoding='utf-8'))
ALIAS = {'MILAAN': 'MILANO', 'MILAN': 'MILANO'}
# Dei singoli emittenti si pubblicano solo i conteggi per città di sede legale (niente nomi di società).
def cittaN(c):
    c = ALIAS.get((c or '').upper(), (c or '').upper())
    t = c.title()
    return re.sub(r"(Di|Del|Della|In|D'|Sul|Sopra|Da)", lambda m: m.group(1).lower() if m.group(1) != "D'" else "d'", t).replace("'I", "'i").replace("'A", "'a")
conta = Counter()
for s_ in S['societa']:
    conta[(cittaN(s_['citta']), s_['paese'])] += 1
righe = sorted(([c, n, p] for (c, p), n in conta.items()), key=lambda r: (-r[1], r[0]))
it = Counter({c: n for c, n, p in righe if p == 'IT'})
print(len(S['societa']), 'emittenti; Milano', it['Milano'], 'Roma', it['Roma'], 'Torino', it['Torino'], 'estero', sum(n for c, n, p in righe if p != 'IT'))
print(righe[:12])
json.dump({'data_registro': S['data_registro'], 'emittenti': len(S['societa']), 'titoli': S['titoli'], 'citta': righe}, open(os.path.join(OUT, 'quotate_sedi.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'quotate_sedi.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['citta_sede_legale', 'paese', 'societa_quotate', 'data_registro_ESMA'])
    for c, n, p in righe: w.writerow([c, p, n, S['data_registro']])
# Consob
wb = xlrd.open_workbook(os.path.join(RAW, 'bs29-mercati.xls'))
def num(x):
    try: return int(float(x))
    except Exception: return 0 if str(x).strip() in ('--', '—') else None
sh = wb.sheet_by_name('Tav. 1.1')
trim = []
for r in range(4, sh.nrows):
    a, q = sh.cell_value(r, 0), str(sh.cell_value(r, 1))
    if not isinstance(a, float) or not q.startswith('Q'): continue
    trim.append({'a': int(a), 'q': int(q[1]), 'exm': num(sh.cell_value(r, 3)), 'egm': num(sh.cell_value(r, 5)), 'exm_vigilate': num(sh.cell_value(r, 2))})
sh = wb.sheet_by_name('Tav. 1.3')
anni = []
for r in range(3, sh.nrows):
    a, q = sh.cell_value(r, 0), str(sh.cell_value(r, 1))
    if isinstance(a, float) and q == 'totale':
        anni.append({'a': int(a), 'exm_amm': num(sh.cell_value(r, 2)), 'exm_rev': num(sh.cell_value(r, 3)), 'egm_amm': num(sh.cell_value(r, 4)), 'egm_rev': num(sh.cell_value(r, 5))})
print(trim[0], trim[-1]); print(anni[0], anni[-2], anni[-1])
assert trim[0]['exm'] == 276 and trim[-1]['exm'] == 184 and trim[-1]['exm_vigilate'] == 195
json.dump({'fonte': 'Consob, Bollettino statistico n. 29, Mercati, Tav. 1.1 e Tav. 1.3 (luglio 2026). Solo società italiane, mercato principale (Euronext Milan) e mercato per le piccole imprese (Euronext Growth Milan).',
           'trimestri': trim, 'anni': anni}, open(os.path.join(OUT, 'quotate_consob.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'quotate_consob.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['anno', 'trimestre', 'societa_italiane_Euronext_Milan', 'societa_italiane_Euronext_Growth_Milan'])
    for t in trim: w.writerow([t['a'], t['q'], t['exm'], t['egm']])
    w.writerow([]); w.writerow(['anno', 'ammissioni_Euronext_Milan', 'revoche_Euronext_Milan', 'ammissioni_Euronext_Growth_Milan', 'revoche_Euronext_Growth_Milan'])
    for a in anni: w.writerow([a['a'], a['exm_amm'], a['exm_rev'], a['egm_amm'], a['egm_rev']])
