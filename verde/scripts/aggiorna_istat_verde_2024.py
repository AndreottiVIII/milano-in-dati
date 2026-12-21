"""Verde: sostituisce la serie ISTAT dei m2 di verde urbano per abitante in docs/verde/data/riepilogo.json con quella
rivista da ISTAT (esploradati, DF 609_1_DF_DCCV_URBANENV_19, dato AVURSQM, comune 015146, 2011-2024, CC BY 4.0,
file verde/raw/ambiente_verde_disp.csv scaricato il 21/12/2026). Prima la serie veniva dal Comune (ds2926, tavola ISTAT 12.1,
edizione precedente): ISTAT ha rivisto quasi tutti gli anni (per es. 2023: 18,8 -> 18,7) e aggiunto il 2024 (18,9).
Uso: python -I -X utf8 verde/scripts/aggiorna_istat_verde_2024.py <percorso assoluto di verde/> <percorso assoluto di riepilogo.json>
Non tocca istat_pct_superficie / istat_pct_20xx: la pagina non li usa e la tavola nuova (AVUSURSQM) ha valori diversi."""
import json, sys, os
import pandas as pd
base, jf = sys.argv[1], sys.argv[2]
d = pd.read_csv(os.path.join(base, 'raw', 'ambiente_verde_disp.csv'), dtype=str)
n = d[(d.REF_AREA == '015146') & (d.DATA_TYPE == 'AVURSQM')].set_index('TIME_PERIOD').OBS_VALUE.astype(float)
assert list(n.index) == [str(a) for a in range(2011, 2025)]
j = json.load(open(jf, encoding='utf-8'))
for r in j['serie']['ds1323_2011_2024']:
    r['istat_mq_per_abitante'] = float(n[str(r['anno'])])
s = j['serie']
s['istat_mq_ab_2011'] = float(n['2011']); s['istat_mq_ab_2023'] = float(n['2023']); s['istat_mq_ab_2024'] = float(n['2024'])
s['istat_mq_ab_2023_prima_della_revisione'] = 18.8
# il file originale usa rientro di 1 spazio e a capo Windows
open(jf, 'w', encoding='utf-8', newline='').write(json.dumps(j, ensure_ascii=False, indent=1).replace('\n', '\r\n'))
print(s['istat_mq_ab_2011'], s['istat_mq_ab_2023'], s['istat_mq_ab_2024'])
