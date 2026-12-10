import csv,re
P1 = re.compile(r'\bP\.?\s?V\.?\b|distributor|stazione\s+di\s+servizio|impianto\s+(di\s+)?(distribuzione\s+)?carburant',re.I)
P2 = re.compile(r'\b(Esso|Q8|Tamoil|Agip|Shell|Total|TotalErg|IP|Api|Eni|Kuwait|Italiana\s+Petroli|ERG\s+Petroli)\b', re.I)
for r in csv.DictReader(open('raw/cm_bonifiche_comune_milano.csv',encoding='utf-8')):
    n=r['denominazionesito']
    if P2.search(n) and not P1.search(n): print(n)
