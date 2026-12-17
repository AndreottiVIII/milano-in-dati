"""Serie anno per anno 2004-2025 del comune di Milano e dell'Italia: omicidi volontari consumati denunciati (ISTAT, luogo del fatto).
Unisce due file GIA' pubblicati:
  - docs/omicidi/data/comune_milano_2004_2024.csv e area_milanese_italia_1983_2024.csv  (pagina omicidi, fino al 2024)
  - docs/reati/data/omicidi_2025.json  (pagina reati, 2004-2025, stessa misura ISTAT DCCV_DELITTIPS_1, INTENHOM)
Controlli: nei 2004-2024 i numeri del comune devono essere IDENTICI nei due file; l'Italia 2006-2024 pure (2004-2005 solo nel file omicidi).
Tasso 2025: omicidi / popolazione implicita ISTAT 2025 (da docs/reati/data/delitti_tipo_territorio_anno_2025.csv, riga TOT), come la pagina reati.
Scrive docs/omicidi/data/comune_milano_2004_2025.csv (nuovo, non sostituisce il vecchio). Si puo' rilanciare quante volte si vuole.
Uso: python -I -X utf8 05_anno_su_anno.py"""
import csv, json, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = os.path.join(R, 'docs', 'omicidi', 'data')
com = {int(r['anno']): r for r in csv.DictReader(open(os.path.join(D, 'comune_milano_2004_2024.csv'), encoding='utf-8'))}
area = {int(r['anno']): r for r in csv.DictReader(open(os.path.join(D, 'area_milanese_italia_1983_2024.csv'), encoding='utf-8'))}
rj = json.load(open(os.path.join(R, 'docs', 'reati', 'data', 'omicidi_2025.json'), encoding='utf-8'))
cj = {int(k): v for k, v in rj['comune'].items()}
ij = {int(k): v for k, v in rj['italia'].items()}
pop = {}
for r in csv.DictReader(open(os.path.join(R, 'docs', 'reati', 'data', 'delitti_tipo_territorio_anno_2025.csv'), encoding='utf-8')):
    if r['tipo_codice'] == 'TOT' and r['anno'] == '2025' and r['codice_istat'] in ('015146', 'IT'):
        pop[r['codice_istat']] = float(r['popolazione_istat_implicita'])
# controlli: le due fonti sono la stessa misura e coincidono
for y in range(2004, 2025):
    assert int(com[y]['omicidi']) == cj[y], ('comune', y)
    assert int(area[y]['italia_omicidi']) == (ij[y] if y in ij else int(area[y]['italia_omicidi'])), ('italia', y)
assert all(int(area[y]['italia_omicidi']) == ij[y] for y in range(2006, 2025))
print('controlli ok: comune 2004-2024 (21 anni) e Italia 2006-2024 (19 anni) uguali nelle due fonti')
righe = []
prev_c = prev_i = None
for y in range(2004, 2026):
    c = cj[y]
    i = int(area[y]['italia_omicidi']) if y <= 2024 else ij[y]
    tc = float(com[y]['tasso']) if y <= 2024 else round(c / pop['015146'] * 1e5, 2)
    ti = float(area[y]['italia_tasso']) if y <= 2024 else round(i / pop['IT'] * 1e5, 2)
    righe.append({'anno': y, 'omicidi': c,
                  'var_n': '' if prev_c is None else c - prev_c, 'var_pct': '' if prev_c is None else round((c / prev_c - 1) * 100, 1),
                  'tasso': tc, 'italia_omicidi': i,
                  'italia_var_n': '' if prev_i is None else i - prev_i, 'italia_var_pct': '' if prev_i is None else round((i / prev_i - 1) * 100, 1),
                  'italia_tasso': ti,
                  'fonte': 'ISTAT DCCV_DELITTIPS_1 (SDI), omicidi volontari consumati denunciati, luogo del fatto'})
    prev_c, prev_i = c, i
with open(os.path.join(D, 'comune_milano_2004_2025.csv'), 'w', encoding='utf-8', newline='\n') as f:
    w = csv.DictWriter(f, fieldnames=list(righe[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(righe)
for r in righe:
    print(r['anno'], r['omicidi'], r['var_n'], r['var_pct'], r['tasso'], '|', r['italia_omicidi'], r['italia_var_n'], r['italia_var_pct'], r['italia_tasso'])
