"""Lavoro, passo 6: aggiunge a docs/lavoro/data/laureati.json il 2025 del solo comune di Milano.
Uso: python -I -X utf8 lavoro/scripts/06_laureati_2025.py <percorso assoluto di lavoro/> <percorso assoluto di docs/lavoro/data/laureati.json>
FONTE: ISTAT, censimento permanente, DF_DCSS_ISTR_LAV_PEN_2_TV_1 (CC BY 4.0), file lavoro/raw/censimento_istruzione.csv
(scaricato il 21/12/2026, solo comune 015146, anni 2018-2025). Gli altri territori (Citta' metropolitana, Lombardia, Italia)
non hanno ancora il 2025 nel file: il grafico resta 2018-2024, il 2025 di Milano e' in 'milano_2025'.
CONTROLLO: il 2018-2024 del file nuovo deve essere uguale a quello gia' in pagina; somma delle voci = totale; M + F = T."""
import json, sys, os
import pandas as pd
base, jf = sys.argv[1], sys.argv[2]
d = pd.read_csv(os.path.join(base, 'raw', 'censimento_istruzione.csv'), dtype=str)
d['v'] = pd.to_numeric(d.OBS_VALUE)
V = d.set_index(['GENDER', 'AGE_NOCLASS', 'EDU_ATTAIN', 'TIME_PERIOD']).v
assert not V.index.duplicated().any()
def res(s, a, y): return int(V[(s, 'Y25-49', 'ALL', str(y))])
def lau(s, a, y): return int(V[(s, 'Y25-49', 'BL', str(y))] + V[(s, 'Y25-49', 'ML_RDD', str(y))])
j = json.load(open(jf, encoding='utf-8'))
for i, y in enumerate(j['anni']):
    for s in 'TMF':
        o = j['eta_25_49']['015146'][s]
        assert res(s, 0, y) == o['residenti'][i] and lau(s, 0, y) == o['laureati'][i], (y, s)
for s in 'TMF':
    tot = sum(int(V[(s, 'Y25-49', e, '2025')]) for e in ['BL', 'LSE', 'ML_RDD', 'NED', 'PSE', 'USE_IF'])
    assert abs(tot - res(s, 0, 2025)) <= 2, ('voci', s)
assert abs(res('M', 0, 2025) + res('F', 0, 2025) - res('T', 0, 2025)) <= 2
assert abs(lau('M', 0, 2025) + lau('F', 0, 2025) - lau('T', 0, 2025)) <= 2
j['milano_2025'] = {s: {'residenti': res(s, 0, 2025), 'laureati': lau(s, 0, 2025)} for s in 'TMF'}
j['nota_2025'] = 'Il 2025 e\' disponibile per ora solo per il comune di Milano (ISTAT, scaricato il 21 dicembre 2026): Citta\' metropolitana, Lombardia e Italia arrivano al 2024.'
open(jf, 'w', encoding='utf-8', newline='').write(json.dumps(j, ensure_ascii=False, separators=(',', ':')))
t = j['milano_2025']['T']; print('2025', t, round(t['laureati'] / t['residenti'] * 100, 2))
