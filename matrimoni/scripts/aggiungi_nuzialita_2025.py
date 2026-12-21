"""Matrimoni: aggiunge a docs/matrimoni/data/matrimoni_v2.json la nuzialita' ISTAT della provincia di Milano 2022-2025.
Uso: python -I -X utf8 matrimoni/scripts/aggiungi_nuzialita_2025.py <percorso assoluto di matrimoni/> <percorso assoluto di matrimoni_v2.json>
FONTE: ISTAT, 24_84_DF_DCIS_MATRIND_1 (Matrimoni e indicatori di nuzialita'), dato NUPTRATE_FROM2017 (matrimoni per 1.000 abitanti),
territorio ITC45 = Citta' metropolitana di Milano, CC BY 4.0, file matrimoni/raw/matrimoni_ind1.csv scaricato il 21/12/2026.
CONTROLLO: il 2024 (2,1) e il 2024 'civili' (CMARRGP 79,1%) tornano con il dato gia' in pagina."""
import json, sys, os
import pandas as pd
base, jf = sys.argv[1], sys.argv[2]
d = pd.read_csv(os.path.join(base, 'raw', 'matrimoni_ind1.csv'), dtype=str)
m = d[(d.REF_AREA == 'ITC45') & (d.DATA_TYPE == 'NUPTRATE_FROM2017')].set_index('TIME_PERIOD').OBS_VALUE.astype(float)
assert list(m.index) == ['2022', '2023', '2024', '2025'] and m['2024'] == 2.1 and m['2025'] == 2.0
c = d[(d.REF_AREA == 'ITC45') & (d.DATA_TYPE == 'CMARRGP_FROM2017') & (d.TIME_PERIOD == '2024')].OBS_VALUE.astype(float)
assert c.iloc[0] == 79.1
j = json.load(open(jf, encoding='utf-8'))
j['nuzialita_provincia'] = {'fonte': 'ISTAT, matrimoni e indicatori di nuzialita\' (24_84_DF_DCIS_MATRIND_1), provincia di Milano, matrimoni per 1.000 abitanti',
                            'per_mille': {k: float(v) for k, v in m.items()}}
open(jf, 'w', encoding='utf-8', newline='').write(json.dumps(j, ensure_ascii=False, separators=(',', ':')))
print(j['nuzialita_provincia'])
