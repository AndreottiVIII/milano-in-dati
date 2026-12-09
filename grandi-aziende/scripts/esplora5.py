import pandas as pd
R='istat_scarico_2026-12/raw/'
d=pd.read_csv(R+'183_285_DF_DICA_ASIAULP_7__4terr_015146.csv',dtype={'REF_AREA':str,'ECON_ACTIVITY_NACE_2007':str})
d=d[(d.TIME_PERIOD==2024)&(d.DATA_TYPE=='LUEMPDAA')&(d.ECON_ACTIVITY_NACE_2007.str.len()==2)&(d.ECON_ACTIVITY_NACE_2007.str.isdigit())]
pd.set_option('display.width',250);pd.set_option('display.max_rows',300)
p=d.pivot_table(index=['ECON_ACTIVITY_NACE_2007'],columns=['REF_AREA','PERS_EMPL_SIZE_CLASS'],values='OBS_VALUE')
m=pd.DataFrame({'tot_mi':p[('015146','TOTAL')],'g_mi':p[('015146','W_GE250')],'tot_it':p[('IT','TOTAL')],'g_it':p[('IT','W_GE250')]})
m['q_mi']=m.g_mi/m.tot_mi*100;m['q_it']=m.g_it/m.tot_it*100;m['peso_mi_grandi']=m.g_mi/m.g_it*100;m['peso_mi_tot']=m.tot_mi/m.tot_it*100
print(m.sort_values('g_mi',ascending=False).head(30).round(1))
print(m.g_mi.sum(), m.tot_mi.sum())
l=pd.read_csv(R+'183_285_DF_DICA_ASIAULP_7__4terr_015146.csv',dtype={'REF_AREA':str,'ECON_ACTIVITY_NACE_2007':str})
l=l[(l.TIME_PERIOD==2024)&(l.DATA_TYPE=='LU')&(l.ECON_ACTIVITY_NACE_2007.str.len()==2)&(l.ECON_ACTIVITY_NACE_2007.str.isdigit())&(l.PERS_EMPL_SIZE_CLASS=='W_GE250')]
x=l.pivot_table(index='ECON_ACTIVITY_NACE_2007',columns='REF_AREA',values='OBS_VALUE')
print(x.sort_values('015146',ascending=False).head(20))
