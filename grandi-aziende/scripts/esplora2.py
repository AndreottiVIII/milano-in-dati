import pandas as pd, re
R='istat_scarico_2026-12/raw/'
d1=pd.read_csv(R+'DF_DIPS_SIR_IND_TERR_DRT_MUN_1__15terr_058091.csv',dtype=str)
d2=pd.read_csv(R+'DF_DIPS_SIR_IND_TERR_DRT_MUN_2__15terr_058091.csv',dtype=str)
print(d1.REF_AREA.unique(), d1.DATA_TYPE.unique(), d1.TIME_PERIOD.unique())
print(d2.REF_AREA.unique(), d2.DATA_TYPE.unique())
x=open('_idee/istat_esplorazione/altri/raw/CL_SIR_INDICATORS.xml',encoding='utf-8').read()
for t in sorted(set(d1.DATA_TYPE)|set(d2.DATA_TYPE)):
    m=re.search(r'<structure:Code[^>]*id="%s"[^>]*>(.*?)</structure:Code>'%t,x,re.S)
    if m:
        nm=re.findall(r'<common:Name xml:lang="it">(.*?)</common:Name>',m.group(1))
        print(t,'|',nm[:1])
    else: print(t,'?')
