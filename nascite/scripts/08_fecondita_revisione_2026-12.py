"""Nascite: aggiorna i figli per donna ISTAT (TFR) con lo scaricamento del 21/12/2026 (flusso 25_326_DF_DCIS_FECONDITA1_5, 2020-2025).
Uso: python -I -X utf8 08_fecondita_revisione_2026-12.py <fecondita_5.csv> <docs/nascite/data>
Cambia solo i valori che ISTAT ha rivisto (nel 2025, che e' una stima: provincia di Milano 1,13 -> 1,12; Lombardia italiane e straniere; Italia straniere).
Riscrive tfr_eta_madre_istat.csv (colonna tasso_fecondita_totale) e riepilogo.json (istat.<area>.<cittadinanza>.tfr). L'eta' media delle madri non cambia."""
import sys, os, csv, json
src, D = sys.argv[1], sys.argv[2]
A = {'IT': 'Italia', 'ITC4': 'Lombardia', 'ITC45': 'Provincia di Milano'}
C = {'TOTAL': 'tutte', 'ITL': 'italiana', 'FRG': 'straniera'}
nuovi = {}
for r in csv.DictReader(open(src, encoding='utf-8')):
    if r['DATA_TYPE'] == 'TOTFERR' and r['REF_AREA'] in A and r['CITIZENSHIP'] in C and r['MOTHER_AGE'] == 'TOTAL':
        nuovi[(A[r['REF_AREA']], C[r['CITIZENSHIP']], int(r['TIME_PERIOD']))] = float(r['OBS_VALUE'])
fn = os.path.join(D, 'tfr_eta_madre_istat.csv')
raw = open(fn, encoding='utf-8', newline='').read()
eol = '\r\n' if '\r\n' in raw else '\n'
righe = list(csv.reader(raw.splitlines()))
h = righe[0]
cambi = []
for r in righe[1:]:
    k = (r[0], r[1], int(r[2]))
    if k in nuovi and float(r[3]) != nuovi[k]:
        cambi.append((k, r[3], nuovi[k])); r[3] = ('%g' % nuovi[k])
with open(fn, 'w', encoding='utf-8', newline='') as f:
    csv.writer(f, lineterminator=eol).writerows(righe)
fj = os.path.join(D, 'riepilogo.json')
J = json.load(open(fj, encoding='utf-8'))
for (a, c, y), v in nuovi.items():
    J['istat'][a][c]['tfr'][y - 2000] = round(v, 2)
json.dump(J, open(fj, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for c in cambi: print(c)
print(len(cambi), 'valori rivisti')
