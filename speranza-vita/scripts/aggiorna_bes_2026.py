"""Speranza di vita: aggiorna con il Bes dei territori, edizione 2026, le colonne bes_* di docs/speranza-vita/data/citta_anno.csv
(provincia di Milano, Lombardia, Italia; uomini, donne, totale; indicatore 01SAL001; anni 2012-2024 come la pagina).
Uso: python -I -X utf8 aggiorna_bes_2026.py <bes_0T.csv> <citta_anno.csv>
Fonte: ISTAT, IstatData, flusso DF_BES_TERRIT_0T (edizione 2026), CC BY 4.0, scaricato il 21/12/2026.
Il 2025 (84,8 per la provincia) non e' aggiunto: la serie della citta' di Milano, con cui si confronta, finisce nel 2024."""
import sys, csv
src, dst = sys.argv[1], sys.argv[2]
AREA = {'ITC45': 'Milano', 'ITC4': 'Lombardia', 'IT': 'Italia'}
SEX = {'M': 'Maschi', 'F': 'Femmine', 'T': 'Totale'}
nuovi = {}
for r in csv.DictReader(open(src, encoding='utf-8')):
    if r['DATA_TYPE'] == '01SAL001' and r['REF_AREA'] in AREA and r['SEX'] in SEX and r['EDITION'] == '2026':
        nuovi[(int(r['TIME_PERIOD']), 'bes_%s_%s' % (AREA[r['REF_AREA']], SEX[r['SEX']]))] = float(r['OBS_VALUE'])
righe = list(csv.reader(open(dst, encoding='utf-8'), delimiter=';'))
h = righe[0]
cambi = 0
for r in righe[1:]:
    a = int(r[h.index('anno')])
    for k, c in enumerate(h):
        if c.startswith('bes_'):
            v = nuovi[(a, c)]
            nv = ('%g' % v).replace('.', ',')
            if nv != r[k]:
                cambi += 1; print(a, c, r[k], '->', nv)
            r[k] = nv
with open(dst, 'w', encoding='utf-8', newline='') as f:
    csv.writer(f, delimiter=';', lineterminator='\r\n').writerows(righe)
print('celle cambiate:', cambi)
