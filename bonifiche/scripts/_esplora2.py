import csv,collections,re
def rd(f): return list(csv.DictReader(open('raw/'+f,encoding='utf-8')))
cm=rd('cm_bonifiche_comune_milano.csv')
c19=rd('regione_contaminati_milano_2019.csv'); b19=rd('regione_bonificati_milano_2019.csv')
ids={int(r['id_agisco']):('C',r) for r in c19}; ids.update({int(r['id_agisco']):('B',r) for r in b19})
suf={}
for r in cm:
    s=r['codicepratica']
    suf.setdefault(int(s[5:]) if s.startswith('15146') else None,[]).append(r)
hit=[k for k in suf if k in ids]
print(len(cm),len(suf),'suffissi in id_agisco:',len(hit))
for k in hit[:8]:
    print(k, suf[k][0]['denominazionesito'],'|',suf[k][0]['indirizzo'],'<->',ids[k][1]['denominazione'],'|',ids[k][1]['indirizzo'])
# normalizza nome indirizzo
def n(s): return re.sub(r'[^a-z0-9]','',s.lower())
addr19={}
for k,(t,r) in ids.items(): addr19.setdefault(n(r['indirizzo']),[]).append((t,r))
m=0
for r in cm:
    if n(r['indirizzo']) in addr19: m+=1
print('match per indirizzo esatto',m)
print(collections.Counter(len(r['codicepratica']) for r in cm))
# anni nei nomi?
print(sum(1 for r in cm if re.search(r'P\.?V\.?|distribut',r['denominazionesito'],re.I)))
