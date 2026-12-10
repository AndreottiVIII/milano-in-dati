"""Dati del capitolo «Con gli stessi soldi, che casa compri?» (pagina prezzi-case).
Scrive file NUOVI in docs/prezzi-case/data/:
  metri_quadri.json   le 42 zone con il prezzo al m² (primo semestre 2026), il valore di mezzo tra le zone, i limiti del cursore
  metri_quadri.csv    stessa cosa in tabella, con i metri quadri che si comprano con 250.000 euro (per scaricare)
Legge solo file già pubblicati dal sito (sola lettura):
  docs/prezzi-case/data/zone_ultimo_semestre.csv   (Agenzia delle Entrate, Osservatorio del Mercato Immobiliare, CC BY 4.0: abitazioni civili, valore di mezzo tra minimo e massimo)
  docs/prezzi-case/data/pagina_v2.json             (nomi brevi delle zone; serie della città: il valore di mezzo tra le 42 zone)
Non scarica nulla, si può rilanciare quando si vuole.
Metodo: metri quadri = euro / (euro al m²). Il «valore di mezzo» tra le zone è la mediana non pesata delle 42 zone, come nella pagina.
Uso: python -I -X utf8 20_metri_quadri.py"""
import csv, json, os, statistics
QUI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(QUI))
D = os.path.join(R, 'docs', 'prezzi-case', 'data')
righe = list(csv.DictReader(open(os.path.join(D, 'zone_ultimo_semestre.csv'), encoding='utf-8-sig')))
pv = json.load(open(os.path.join(D, 'pagina_v2.json'), encoding='utf-8'))
breve = {z['z']: z['breve'] for z in pv['zone']}
short = lambda n: n.replace('Centro Storico - ', 'Centro · ')
zone = []
for r in righe:
    zone.append(dict(zona=r['zona'], nome=r['nome'], breve=short(breve[r['zona']]), fascia=r['fascia'],
                     p=int(float(r['compr_centro'])), min=int(float(r['compr_min'])), max=int(float(r['compr_max']))))
assert len(zone) == 42, len(zone)
med = statistics.median(z['p'] for z in zone)
assert med == pv['citta']['nom'][-1], (med, pv['citta']['nom'][-1])        # lo stesso «valore di mezzo» della pagina
assert pv['citta']['s'][-1] == '2026/1'
cara = max(zone, key=lambda z: z['p']); poco = min(zone, key=lambda z: z['p'])
CIFRE = dict(min=100000, max=600000, passo=10000, iniziale=250000)
out = dict(meta=dict(semestre='2026/1', unita='euro al m²', fonte='Agenzia delle Entrate, Osservatorio del Mercato Immobiliare, abitazioni civili, valore di mezzo tra minimo e massimo',
                     letto_m=[1.6, 2.0], cifra=CIFRE, zona_iniziale='D12',
                     nota='metri quadri = euro / (euro al m²); le stanze sono quadrate solo per disegnarle'),
           mediana=int(med), zone=zone)
json.dump(out, open(os.path.join(D, 'metri_quadri.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(D, 'metri_quadri.csv'), 'w', encoding='utf-8', newline='\n') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['zona', 'nome', 'fascia', 'euro_al_mq_minimo', 'euro_al_mq_massimo', 'euro_al_mq_valore_di_mezzo', 'mq_con_100000_euro', 'mq_con_250000_euro', 'mq_con_600000_euro'])
    for z in sorted(zone, key=lambda z: -z['p']):
        w.writerow([z['zona'], z['nome'], z['fascia'], z['min'], z['max'], z['p']] + ['%.1f' % (c / z['p']) for c in (100000, 250000, 600000)])
print('zone', len(zone), 'mediana', med, 'più cara', cara['breve'], cara['p'], 'meno cara', poco['breve'], poco['p'], 'rapporto', round(cara['p'] / poco['p'], 2))
for c in (100000, 250000, 600000):
    print(c, 'euro:', round(c / cara['p'], 1), 'm² nella più cara,', round(c / med, 1), 'nella tipica,', round(c / poco['p'], 1), 'nella meno cara')
print('byte json', os.path.getsize(os.path.join(D, 'metri_quadri.json')))
