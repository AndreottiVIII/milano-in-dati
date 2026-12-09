import pandas as pd
R='istat_scarico_2026-12/raw/'
a=pd.concat([pd.read_csv(R+'DF_DIPS_SIR_IND_TERR_DRT_MUN_1__4terr_015146.csv',dtype=str),pd.read_csv(R+'DF_DIPS_SIR_IND_TERR_DRT_MUN_1__15terr_058091.csv',dtype=str)])
a['v']=a.OBS_VALUE.astype(float)
print(a.REF_AREA.unique())
b=pd.concat([pd.read_csv(R+'DF_DIPS_SIR_IND_TERR_DRT_MUN_2__4terr_015146.csv',dtype=str),pd.read_csv(R+'DF_DIPS_SIR_IND_TERR_DRT_MUN_2__15terr_058091.csv',dtype=str)])
b['v']=b.OBS_VALUE.astype(float)
# stessi?
m=a.merge(b,on=['REF_AREA','DATA_TYPE','TIME_PERIOD'],suffixes=('1','2'))
print(len(a),len(b),len(m),(m.v1-m.v2).abs().max())
pd.set_option('display.width',250);pd.set_option('display.max_rows',300);pd.set_option('display.max_columns',30)
t=a[a.TIME_PERIOD=='2020'].drop_duplicates(['REF_AREA','DATA_TYPE']).pivot(index='DATA_TYPE',columns='REF_AREA',values='v')
print(t)
print(a.NOTE_REF_AREA.unique())
