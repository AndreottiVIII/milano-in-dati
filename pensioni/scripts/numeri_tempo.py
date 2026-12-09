import csv
NOM = {"ITC45":"Milano","ITE43":"Roma","ITC11":"Torino","ITF33":"Napoli","ITD55":"Bologna","ITE14":"Firenze","ITC33":"Genova","ITD35":"Venezia","ITF42":"Bari","ITG12":"Palermo","ITC4":"Lombardia","IT":"Italia"}
NIC = {2015:118.13,2016:117.98,2017:119.43,2018:120.79,2019:121.53,2020:121.36,2021:123.63,2022:133.77}  # Italia, 2005=100 (docs/costo-vita)
rows = list(csv.DictReader(open("raw/pens_sesso_12aree.csv", encoding="utf-8")))
d = {(r["REF_AREA"], r["DATA_TYPE"], r["MONTHLY_AMOUNT_CLASS"], r["SEX"], int(r["TIME_PERIOD"])): float(r["OBS_VALUE"]) for r in rows}
for a in NOM:
    n1,n2 = d[(a,"P_RSNU","TOTAL","1",2022)], d[(a,"P_RSNU","TOTAL","2",2022)]
    a1,a2 = d[(a,"AMEP_RS","TOTAL","1",2022)], d[(a,"AMEP_RS","TOTAL","2",2022)]
    money_w = n2*a2/(n1*a1+n2*a2)*100
    print("%-9s donne %.1f%% dei pensionati, %.1f%% dei soldi; rapporto medio D/U %.1f%%"%(NOM[a], n2/(n1+n2)*100, money_w, a2/a1*100))
print()
for a in NOM:
    v15=d[(a,"AMEP_RS","TOTAL","9",2015)]; v22=d[(a,"AMEP_RS","TOTAL","9",2022)]
    reale = v15*NIC[2022]/NIC[2015]
    print("%-9s medio 2015 %.0f -> 2022 %.0f (+%.1f%% nominale); 2015 in euro 2022: %.0f -> reale %+.1f%%"%(NOM[a],v15,v22,(v22/v15-1)*100,reale,(v22/reale-1)*100))
print()
def sopra(a,y,soglia,s="9"):
    tot=d[(a,"P_RSNU","TOTAL",s,y)]
    ge=d[(a,"P_RSNU","E_GE3000",s,y)]
    c=d[(a,"P_RSNU","E2500-2999_99",s,y)]; 
    # soglia tra 2500 e 3000
    return (ge + c*(3000-soglia)/500)/tot*100
for a in ("ITC45","ITE43","IT","ITF33"):
    print(NOM[a], [ (y, round(d[(a,"P_RSNU","E_GE3000","9",y)]/d[(a,"P_RSNU","TOTAL","9",y)]*100,1), round(sopra(a,y,3000*NIC[y]/NIC[2022]),1)) for y in range(2015,2023)])
