"""Quanti anni passano tra la morte di una persona e la via che porta il suo nome (capitolo «La fila per una via» della pagina Donne nelle vie).
Parte da docs/vie/data/strade_classificate_arricchite_v2.csv (OpenStreetMap ODbL, Wikidata CC0, registro dei numeri civici del Comune di Milano CC BY) e
scrive due file NUOVI, piccoli, in docs/vie/data/: vie_attese.json (usato dalla pagina) e vie_attese.csv (tabella da scaricare).
Si tengono solo le vie a una persona (uomo o donna) riconosciuta con certezza, morta dal 1900 in poi, con la data intera di intitolazione
(niente segnaposto del 1° gennaio) e con la data dopo la morte. Dei morti il file ha l'anno, non il giorno: l'attesa e' in anni di calendario.
Uso: python -I -X utf8 donne-nelle-vie/scripts/16_attese.py   (dalla radice del progetto)"""
import csv, json, statistics, collections, os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(R, 'docs', 'vie', 'data', 'strade_classificate_arricchite_v2.csv')
OUT = os.path.join(R, 'docs', 'vie', 'data')
righe = []
for r in csv.DictReader(open(SRC, encoding='utf-8-sig')):
    if r['categoria'] not in ('uomo', 'donna') or not r['morte'] or not r['data_intitolazione']: continue
    if r['confidenza'] != 'sicuro': continue
    d = r['data_intitolazione']
    try: anno, morte = int(d[:4]), int(r['morte'])
    except ValueError: continue
    if d.endswith('0101') or morte < 1900 or anno - morte < 0: continue
    tipo = r['nome'].split(' ')[0].upper()
    pers = (r['persona'] or '').split('|')[0].strip() or r['nome'].split(' ', 1)[1].title()
    righe.append([pers, morte, anno, anno - morte, tipo, 'd' if r['categoria'] == 'donna' else 'u'])
righe.sort(key=lambda x: (x[3], x[2], x[0]))
att = [x[3] for x in righe]
don = [x[3] for x in righe if x[5] == 'd']
dati = {'n': len(righe), 'mediana': statistics.median(att), 'donne': len(don), 'mediana_donne': statistics.median(don),
        'campi': ['persona', 'anno_morte', 'anno_intitolazione', 'anni_di_attesa', 'tipo', 'sesso (u/d)'], 'r': righe}
json.dump(dati, open(os.path.join(OUT, 'vie_attese.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'vie_attese.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['persona', 'tipo_di_via', 'sesso', 'anno_morte', 'anno_intitolazione', 'anni_di_attesa'])
    for p, m, a, t, tp, s in righe: w.writerow([p, tp.lower(), 'donna' if s == 'd' else 'uomo', m, a, t])
print('vie', len(righe), 'mediana', dati['mediana'], 'donne', len(don), 'mediana donne', dati['mediana_donne'], 'oltre 62 anni', sum(1 for a in att if a > 62), 'max', max(att),
      'peso json', os.path.getsize(os.path.join(OUT, 'vie_attese.json')), 'csv', os.path.getsize(os.path.join(OUT, 'vie_attese.csv')))
