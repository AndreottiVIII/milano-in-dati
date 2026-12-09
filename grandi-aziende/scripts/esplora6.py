import pandas as pd
d=pd.read_csv('grandi-aziende/raw/ASIAULP_7_tutti_2024.csv',dtype={'REF_AREA':str,'ECON_ACTIVITY_NACE_2007':str})
print(len(d), d.REF_AREA.nunique(), d.TIME_PERIOD.unique(), d.ECON_ACTIVITY_NACE_2007.unique())
import json
g=json.load(open('docs/hinterland/data/comuni.geojson',encoding='utf-8'))
ids={f['properties']['i']:f['properties']['n'] for f in g['features']}
x=d[d.REF_AREA.isin(ids)]
print(x.REF_AREA.nunique(), 'di', len(ids))
mis=[ (i,n) for i,n in ids.items() if i not in set(x.REF_AREA)]
print('mancanti',mis)
p=x.pivot_table(index='REF_AREA',columns=['DATA_TYPE','PERS_EMPL_SIZE_CLASS'],values='OBS_VALUE')
print(p.head(10))
print(p.isna().sum())
p2=p['LUEMPDAA']; p2['q']=p2.W_GE250/p2.TOTAL*100
p2['n']=[ids[i] for i in p2.index]
print(p2.sort_values('W_GE250',ascending=False).head(25))
print(d.OBS_STATUS.value_counts(dropna=False))
