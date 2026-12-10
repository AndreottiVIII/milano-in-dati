import csv,re,collections
PV = re.compile(r'\bP\.?\s?V\.?\b|distributor|stazione\s+di\s+servizio|impianto\s+(di\s+)?(distribuzione\s+)?carburant|\b(Esso|Q8|Tamoil|Agip|Shell|Total|TotalErg|IP|Api|Eni|Kuwait|Italiana\s+Petroli|ERG\s+Petroli)\b', re.I)
def rd(f): return list(csv.DictReader(open('raw/'+f,encoding='utf-8')))
rows=[r for r in rd('regione_contaminati_lombardia_2024.csv')+rd('regione_bonificati_lombardia_2024.csv') if r['comune']=='MILANO']
h=[r for r in rows if PV.search(r['denominazione_sito'])]
print(len(rows),len(h),collections.Counter(r['tipologia_attivita'] for r in h))
cm=rd('cm_bonifiche_comune_milano.csv')
m=collections.Counter()
for r in cm:
    for x in PV.finditer(r['denominazionesito']): m[x.group(0).lower()]+=1
print(m)
import random;random.seed(1)
for r in random.sample([r for r in cm if PV.search(r['denominazionesito'])],12): print(r['denominazionesito'])
print('--- non PV con parole carburante')
for r in cm:
    if not PV.search(r['denominazionesito']) and re.search(r'carbur|petrol|benzin',r['denominazionesito'],re.I): print(r['denominazionesito'])
