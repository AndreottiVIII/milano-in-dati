import csv,collections,re
def rd(f): return list(csv.DictReader(open('raw/'+f,encoding='utf-8')))
cm=rd('cm_bonifiche_citta_metropolitana.csv')
print(len(cm), collections.Counter(r['comune'] for r in cm).most_common(15))
rc=rd('regione_contaminati_lombardia_2024.csv'); rb=rd('regione_bonificati_lombardia_2024.csv')
print('contaminati prov',collections.Counter(r['provincia'] for r in rc))
print('bonificati prov',collections.Counter(r['provincia'] for r in rb))
mi=[r for r in rc if r['provincia']=='MILANO']; mb=[r for r in rb if r['provincia']=='MILANO']
print(len(mi),len(mb))
print(collections.Counter(r['comune'] for r in mi).most_common(8))
print(collections.Counter(r['comune'] for r in mb).most_common(8))
print(collections.Counter(r['tipologia_attivita'] for r in mi).most_common(20))
print(collections.Counter(r['tipologia_attivita'] for r in mb).most_common(20))
print(collections.Counter(r['note'] for r in mi).most_common(10))
m19c=rd('regione_contaminati_milano_2019.csv'); m19b=rd('regione_bonificati_milano_2019.csv')
print(len(m19c),len(m19b)); print(collections.Counter(r['comune'] for r in m19c+m19b))
print([r['cod_agisco'] for r in mi if r['comune']=='MILANO'][:10])
# codici
print(collections.Counter(len(r['codicepratica']) for r in cm), [r['codicepratica'] for r in cm[:15]])
