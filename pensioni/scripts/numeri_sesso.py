import csv, collections, sys
NOM = {"ITC45":"Milano","ITE43":"Roma","ITC11":"Torino","ITF33":"Napoli","ITD55":"Bologna","ITE14":"Firenze","ITC33":"Genova","ITD35":"Venezia","ITF42":"Bari","ITG12":"Palermo","ITC4":"Lombardia","IT":"Italia"}
rows = list(csv.DictReader(open("raw/pens_sesso_12aree.csv", encoding="utf-8")))
print(len(rows), collections.Counter(r["SEX"] for r in rows), collections.Counter(r["TIME_PERIOD"] for r in rows))
d = {}
for r in rows:
    d[(r["REF_AREA"], r["DATA_TYPE"], r["MONTHLY_AMOUNT_CLASS"], r["SEX"], r["TIME_PERIOD"])] = float(r["OBS_VALUE"])
low = ["E_UN249_99","E250-499_99","E500-749_99","E750-999_99"]
for y in ("2022",):
  for a in NOM:
    out=[]
    for s in "129":
        tot = d[(a,"P_RSNU","TOTAL",s,y)]
        lo = sum(d[(a,"P_RSNU",c,s,y)] for c in low)/tot*100
        hi = d[(a,"P_RSNU","E_GE3000",s,y)]/tot*100
        am = d[(a,"AMEP_RS","TOTAL",s,y)]
        out.append("%s: n=%d <1000=%.1f >=3000=%.1f medio=%.0f"%(s,tot,lo,hi,am))
    print(NOM[a], " | ".join(out))
