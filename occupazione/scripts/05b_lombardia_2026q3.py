"""Occupazione: aggiunge il 3o trimestre 2026 della Lombardia (disoccupazione 15-74 anni) a docs/occupazione/data/disoccupazione.json.
Uso: python -I -X utf8 occupazione/scripts/05b_lombardia_2026q3.py <percorso assoluto di occupazione/> <percorso assoluto di disoccupazione.json>
FONTE: ISTAT, 151_914_DF_DCCV_TAXDISOCCU1_8 (forze di lavoro, tasso di disoccupazione), territorio ITC4 = Lombardia, sesso totale (9),
15-74 anni, CC BY 4.0; file occupazione/raw/lavoro_disoccupazione_prov.csv scaricato il 21/12/2026.
A livello di provincia ISTAT non da' il trimestre: la provincia di Milano resta al 2025.
CONTROLLO: i trimestri 2025-Q1 ... 2026-Q2 del file nuovo sono uguali a quelli gia' in pagina."""
import json, sys, os
import pandas as pd
base, jf = sys.argv[1], sys.argv[2]
d = pd.read_csv(os.path.join(base, 'raw', 'lavoro_disoccupazione_prov.csv'), dtype=str)
x = d[(d.FREQ == 'Q') & (d.REF_AREA == 'ITC4') & (d.AGE == 'Y15-74') & (d.SEX == '9')]
assert not x.duplicated('TIME_PERIOD').any()
q = {r.TIME_PERIOD: round(float(r.OBS_VALUE), 3) for r in x.itertuples()}
j = json.load(open(jf, encoding='utf-8'))
t = j['lombardia']['trimestri']
for k, v in t.items():
    assert q[k] == v, (k, q[k], v)
t['2026-Q3'] = q['2026-Q3']
open(jf, 'w', encoding='utf-8', newline='').write(json.dumps(j, ensure_ascii=False, separators=(',', ':')))
print(t)
