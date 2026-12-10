"""Somma per anno le righe di Milano lette da SIOPE (raw/siope_milano/*.csv) e scrive pulito/siope_milano_annuo.csv.
Importi SIOPE in centesimi di euro (confermato: 2024, codice 3.02.02.01.004, somma dei 12 mesi = 20.457.676.950 = 204.576.769,50 euro, uguale alla relazione sui proventi).
Uso: python -I -X utf8 13_serie_siope.py"""
import csv, glob, os, collections
QUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(QUI)
S = collections.defaultdict(int)
for fn in sorted(glob.glob(os.path.join(B, 'raw', 'siope_milano', 'ENTRATE_*_milano.csv'))):
    for r in csv.DictReader(open(fn, encoding='utf-8')):
        S[(int(r['anno']), r['codice'])] += int(r['importo'])
cod = sorted({k[1] for k in S}); anni = sorted({k[0] for k in S})
with open(os.path.join(B, 'pulito', 'siope_milano_annuo.csv'), 'w', encoding='utf-8', newline='\n') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['anno', 'codice', 'euro'])
    for a in anni:
        for c in cod:
            if (a, c) in S: w.writerow([a, c, '%.2f' % (S[(a, c)] / 100)])
for a in anni:
    print(a, {c: round(S[(a, c)] / 100) for c in cod if (a, c) in S and S[(a, c)]})
