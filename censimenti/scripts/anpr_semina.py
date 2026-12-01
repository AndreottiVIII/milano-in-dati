"""Capitolo "E oggi?" della pagina Censimenti: prepara i file di partenza in docs/censimenti/data/.

Scrive (senza mai toccare i file gia' esistenti della pagina):
- anpr_milano_giornaliero.csv: residenti di Milano giorno per giorno dall'8/12/2022 (ANPR, CC0). Se il file c'e' gia'
  (perche' il programma notturno ha aggiunto righe) le sue righe restano: si aggiungono solo i giorni che mancano.
- anpr_confronto.csv: a fine anno 2022-2025, i residenti secondo ANPR (31 dicembre, o l'ultimo giorno disponibile),
  secondo l'anagrafe del Comune (31 dicembre) e secondo l'ISTAT (1 gennaio dopo, corretto con il censimento permanente).
- anpr_milano.json: lo ricava dal CSV con aggiorna_anpr.py --solo-json (e' il file che legge il contatore in home).

Dati di partenza (non si ripubblicano, restano sul PC): la serie ricostruita leggendo le versioni del file ANPR
(_esplorazione/dati_nuovi/anpr_giornaliero/milano_serie_giornaliera.csv, programmi anpr_*.py in _esplorazione/dati_nuovi_scripts/)
e popolazione/pulito/confronto_istat_comune.csv (Comune di Milano, ISTAT).
Da lì in avanti i giorni li aggiunge ogni notte aggiorna_anpr.py.

Uso: python -I -X utf8 censimenti/scripts/anpr_semina.py
"""
import csv, datetime as dt, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'docs', 'censimenti', 'data')
SERIE = os.path.join(ROOT, '_esplorazione', 'dati_nuovi', 'anpr_giornaliero', 'milano_serie_giornaliera.csv')
CONFR = os.path.join(ROOT, 'popolazione', 'pulito', 'confronto_istat_comune.csv')
F_CSV = os.path.join(OUT, 'anpr_milano_giornaliero.csv')
F_CONF = os.path.join(OUT, 'anpr_confronto.csv')

# 1. serie giornaliera
ser = {}
for r in csv.DictReader(open(SERIE, encoding='utf-8')):
    ser[dt.date.fromisoformat(r['data'])] = int(r['residenti_milano'])
if os.path.exists(F_CSV):
    for r in csv.DictReader(open(F_CSV, encoding='utf-8')):
        ser[dt.date.fromisoformat(r['data'])] = int(r['residenti'])   # il file attuale vince
with open(F_CSV, 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['data', 'residenti'])
    for d in sorted(ser):
        w.writerow([d.isoformat(), ser[d]])
print('serie:', len(ser), 'giorni,', min(ser), '->', max(ser))

# 2. confronto a fine anno (solo gli anni in cui ANPR c'e' per tutto l'anno: dal 2022)
righe = []
for r in csv.DictReader(open(CONFR, encoding='utf-8')):
    y = int(r['anno_comune_31dic'])
    if y < 2022:
        continue
    d = next((x for x in (dt.date(y, 12, 31), dt.date(y, 12, 30), dt.date(y, 12, 29)) if x in ser), None)
    if d is None:
        continue
    righe.append([y, d.isoformat(), ser[d], int(r['comune_totale']), int(float(r['istat_1gen_totale']))])
with open(F_CONF, 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['anno', 'data_anpr', 'anpr', 'comune_31dic', 'istat_1gen_dopo'])
    w.writerows(righe)
print('confronto:', righe)

# 3. json per il contatore
subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'aggiorna_anpr.py'), '--solo-json'], check=True)
for n in ('anpr_milano_giornaliero.csv', 'anpr_confronto.csv', 'anpr_milano.json'):
    print(n, os.path.getsize(os.path.join(OUT, n)), 'byte')
