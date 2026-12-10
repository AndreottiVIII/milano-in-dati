import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _dati import *
df = carica()
print(len(df)); print(df.groupby('year').size())
print(df.groupby(['year','datasetKey']).size().unstack(fill_value=0).loc[:, df.datasetKey.value_counts().index[:8]])
print(df.coordinateUncertaintyInMeters.describe(), (df.coordinateUncertaintyInMeters>1000).sum(), df.coordinateUncertaintyInMeters.isna().sum())
print(df.kingdom.value_counts()); print(df['class'].value_counts().head(12))
print(df.obs.notna().mean(), df.groupby('year').obs.nunique())
print(df.speciesKey.nunique(), df.speciesKey.isna().sum())
