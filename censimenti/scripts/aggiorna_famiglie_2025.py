"""Censimenti: aggiunge a docs/censimenti/data/censimenti_v2.json il 2025 delle famiglie di Milano (solo totale comune).
Uso: python -I -X utf8 censimenti/scripts/aggiorna_famiglie_2025.py <percorso assoluto di censimenti/> <percorso assoluto di censimenti_v2.json>
FONTE: ISTAT, DF_DCSS_FAMIGLIE_TV_1 (censimento permanente, famiglie per numero di componenti, comune 015146), CC BY 4.0,
file censimenti/raw/censimento_famiglie.csv scaricato il 21/12/2026. Il 2025 non c'e' per sezione ne' per quartiere.
CONTROLLO: 2021 e 2023 del file nuovo uguali a quelli gia' in pagina (somma delle sezioni)."""
import json, sys, os
import pandas as pd
base, jf = sys.argv[1], sys.argv[2]
d = pd.read_csv(os.path.join(base, 'raw', 'censimento_famiglie.csv'), dtype=str)
d = d[(d.REF_AREA == '015146') & (d.NUM_FR_MENB == 'TOT')]
V = d.set_index(['NUM_MEMB', 'TIME_PERIOD']).OBS_VALUE.astype(float)
j = json.load(open(jf, encoding='utf-8'))
c = j['comune']
for i, y in enumerate(j['anni']):
    if y in (2021, 2023):
        assert V[('TOT', str(y))] == c['fam'][i] and V[('N1', str(y))] == c['fam1'][i], y
j['comune']['fam_2025'] = {'fam': int(V[('TOT', '2025')]), 'fam1': int(V[('N1', '2025')])}
open(jf, 'w', encoding='utf-8', newline='').write(json.dumps(j, ensure_ascii=False, separators=(',', ':')))
print(j['comune']['fam_2025'], round(V[('N1', '2025')] / V[('TOT', '2025')] * 100, 2))
