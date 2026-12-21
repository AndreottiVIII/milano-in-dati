"""Cause di morte: aggiunge il 2024 alle tavole RES_1 gia' scaricate (2003-2023) e controlla che il 2023 non sia stato rivisto.
Uso: python -I -X utf8 06_aggiungi_2024.py <cartella cause-morte (copia di lavoro)> <raw delle tavole 2003-2023, di sola lettura>
Legge:  <raw vecchio>/istat_RES_1_<area>.csv           (scaricati il 30/11/2026, 2003-2023)
        raw/cause_res1_dal2023_<area>.csv               (IstatData, flusso 39_494_DF_DCIS_CMORTE1_RES_1, dal 2023, scaricati il 21/12/2026)
Scrive: raw/istat_RES_1_<area>.csv                      (2003-2022 dai file vecchi, 2023-2024 dai nuovi), raw/demo_decessi_tassi_Milano.csv (copia)
Stampa quante righe del 2023 sono cambiate tra i due scaricamenti (revisioni ISTAT)."""
import sys, os, shutil
import pandas as pd

QUI, VECCHIO = sys.argv[1], sys.argv[2]
RAW = os.path.join(QUI, 'raw')
for area in ('ITC45', 'ITC4', 'IT'):
    v = pd.read_csv(os.path.join(VECCHIO, 'istat_RES_1_%s.csv' % area), dtype=str)
    n = pd.read_csv(os.path.join(RAW, 'cause_res1_dal2023_%s.csv' % area), dtype=str)
    assert list(v.columns) == list(n.columns), (v.columns, n.columns)
    chiave = [c for c in v.columns if c not in ('DATAFLOW', 'OBS_VALUE', 'OBS_STATUS') and not c.startswith('NOTE_')
              and c not in ('BASE_PER', 'UNIT_MEAS', 'UNIT_MULT')]
    a = v[v.TIME_PERIOD == '2023'].merge(n[n.TIME_PERIOD == '2023'], on=chiave, how='outer', suffixes=('_v', '_n'), indicator=True)
    solo = a[a._merge != 'both']
    both = a[a._merge == 'both']
    diversi = both[both.OBS_VALUE_v != both.OBS_VALUE_n]
    print(area, '2023: righe nei due scaricamenti', len(both), '| solo in uno', len(solo), '| valori diversi', len(diversi))
    if len(diversi):
        print(diversi[chiave + ['OBS_VALUE_v', 'OBS_VALUE_n']].head(10).to_string())
    unito = pd.concat([v[v.TIME_PERIOD.astype(int) < 2023], n[n.TIME_PERIOD.astype(int) >= 2023]], ignore_index=True)
    unito.to_csv(os.path.join(RAW, 'istat_RES_1_%s.csv' % area), index=False, encoding='utf-8')
    print(area, 'anni', unito.TIME_PERIOD.astype(int).min(), '-', unito.TIME_PERIOD.astype(int).max(), len(unito), 'righe')
shutil.copy(os.path.join(VECCHIO, 'demo_decessi_tassi_Milano.csv'), os.path.join(RAW, 'demo_decessi_tassi_Milano.csv'))
