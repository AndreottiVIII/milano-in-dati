import pandas as pd, sys
R='C:/Users/davide/Desktop/ClaudeTower/milano-in-dati/istat_scarico_2026-12/raw/'
for f in ['183_285_DF_DICA_ASIAULP_1__4terr_015146.csv','183_285_DF_DICA_ASIAULP_7__4terr_015146.csv','183_285_DF_DICA_ASIAULP_3__4terr_015146.csv','183_285_DF_DICA_ASIAULP_2__4terr_015146.csv']:
    d=pd.read_csv(R+f,dtype=str)
    print('==',f,len(d))
    for c in ['REF_AREA','DATA_TYPE','PERS_EMPL_SIZE_CLASS','TIME_PERIOD','OBS_STATUS']:
        u=d[c].unique()
        print(c,len(u),list(u)[:40])
    print('ateco',d.ECON_ACTIVITY_NACE_2007.nunique(), list(d.ECON_ACTIVITY_NACE_2007.unique())[:40])
