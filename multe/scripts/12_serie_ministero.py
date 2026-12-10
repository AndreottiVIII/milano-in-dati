"""Legge le pagine del Ministero dell'Interno (certificati al conto consuntivo, quadro 02 Entrate) in raw/ministero_certificati/
e scrive pulito/ministero_1998_2015.csv: per ogni anno accertamenti, riscossioni in competenza e in residui della voce
'Polizia municipale - Risorse finalizzate codice della strada' e il totale delle entrate extratributarie (titolo III).
Uso: python -I -X utf8 12_serie_ministero.py"""
import re, os, glob, html, csv
QUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(QUI)
os.makedirs(os.path.join(B, 'pulito'), exist_ok=True)
def num(s): return float(s.replace('.', '').replace(',', '.'))
rows = []
for fn in sorted(glob.glob(os.path.join(B, 'raw', 'ministero_certificati', 'cons_*_E_02.html'))):
    anno = int(re.search(r'cons_(\d{4})_', fn).group(1))
    s = open(fn, encoding='utf-8', errors='replace').read()
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S)
    t = re.sub(r'</t[dh]>', ' | ', t); t = re.sub(r'</tr>', '\n', t)
    t = html.unescape(re.sub(r'<[^>]+>', '', t))
    cds = tot3 = None
    for l in t.split('\n'):
        if re.search(r'Polizia municipale - Risorse finalizzate codice della strada', l, re.I):
            cds = [num(x.strip()) for x in l.split('|')[1:4]]
        if re.match(r'\s*TOTALE ENTRATE EXTRATRIBUTARIE', l, re.I) and tot3 is None:
            tot3 = [num(x.strip()) for x in l.split('|')[1:4]]
    if cds is None:
        print(anno, 'nessuna riga'); continue
    rows.append((anno, cds[0], cds[1], cds[2], tot3[0] if tot3 else '', tot3[1] if tot3 else '', tot3[2] if tot3 else ''))
with open(os.path.join(B, 'pulito', 'ministero_1998_2015.csv'), 'w', encoding='utf-8', newline='\n') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['anno', 'accertato', 'incassato_competenza', 'incassato_residui', 'extratrib_accertato', 'extratrib_inc_competenza', 'extratrib_inc_residui'])
    w.writerows(rows)
for r in rows: print(r)
