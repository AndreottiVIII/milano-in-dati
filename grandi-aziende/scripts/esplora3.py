import pandas as pd
R='istat_scarico_2026-12/raw/'
d=pd.read_csv(R+'183_285_DF_DICA_ASIAULP_7__4terr_015146.csv',dtype={'REF_AREA':str,'ECON_ACTIVITY_NACE_2007':str})
d=d[['REF_AREA','DATA_TYPE','ECON_ACTIVITY_NACE_2007','PERS_EMPL_SIZE_CLASS','TIME_PERIOD','OBS_VALUE']]
t=d[(d.ECON_ACTIVITY_NACE_2007=='0010')&(d.TIME_PERIOD==2024)]
print(t.pivot_table(index=['REF_AREA','DATA_TYPE'],columns='PERS_EMPL_SIZE_CLASS',values='OBS_VALUE'))
# settori Milano 2024 addetti
m=d[(d.REF_AREA=='015146')&(d.TIME_PERIOD==2024)&(d.DATA_TYPE=='LUEMPDAA')]
p=m.pivot_table(index='ECON_ACTIVITY_NACE_2007',columns='PERS_EMPL_SIZE_CLASS',values='OBS_VALUE')
p['q250']=p.W_GE250/p.TOTAL*100
pd.set_option('display.width',200); pd.set_option('display.max_rows',200)
print(p.sort_values('TOTAL',ascending=False).head(40))
print(d.OBS_VALUE.isna().sum())
