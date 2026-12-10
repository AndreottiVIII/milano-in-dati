import csv,collections,re
def rd(f): return list(csv.DictReader(open('raw/'+f,encoding='utf-8')))
c19=rd('regione_contaminati_milano_2019.csv'); b19=rd('regione_bonificati_milano_2019.csv')
c23=[r for r in rd('regione_contaminati_lombardia_2024.csv') if r['comune']=='MILANO']
b23=[r for r in rd('regione_bonificati_lombardia_2024.csv') if r['comune']=='MILANO']
def n(s): return re.sub(r'[^a-z0-9]','',(s or '').lower())
def key(den,ind): return n(den)+'|'+n(ind)
d={}
for t,L,fd,fi in (('C19',c19,'denominazione','indirizzo'),('B19',b19,'denominazione','indirizzo'),('C23',c23,'denominazione_sito','indirizzo'),('B23',b23,'denominazione_sito','indirizzo')):
    d[t]={key(r[fd],r[fi]):r for r in L}
    print(t,len(L),len(d[t]))
for a in ('C19','B19'):
    for b in ('C23','B23'):
        print(a,'->',b,len(set(d[a])&set(d[b])))
# id: AGISCO code
print(collections.Counter(r['cod_agisco'][:5] for r in c23).most_common(5))
print(sorted(r['cod_agisco'] for r in c23)[:5], sorted(r['cod_agisco'] for r in b23)[-5:])
print(len(set(r['cod_agisco'] for r in c23)&set(r['cod_agisco'] for r in b23)))
# duplicati di codice
print(len(set(r['cod_agisco'] for r in c23)), len(c23))
# id_agisco numerico vs suffisso cod
print([r['id_agisco'] for r in c19[:10]])
print(collections.Counter(r['note'] for r in c19))
