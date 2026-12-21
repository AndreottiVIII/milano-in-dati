# -*- coding: utf-8 -*-
"""Capitolo «Quanto si usano le piscine» della pagina sport: scrive i due file dati nuovi.
Entrata: _idee/fonti_2026-12-21/bozze/comune/dati/milanosport.json (ingressi per centro e anno 2010-2019, fatto da s01/s04 sui dataset
 del Comune ds713, ds714, ds715, ds293, ds483, ds482, ds481, ds480, ds292, ds1491, CC BY) e i dati di pioggia e temperatura GIA' nel sito
 (docs/pioggia/data/anni/<anno>.json = pioggia giornaliera di Milano Brera, ARPA Lombardia; docs/temperature/data/mensile.json).
Giorno di pioggia = almeno 1,0 mm, come nella pagina «Quanto piove». Estate = 1 giugno - 31 agosto.
Uscita: docs/sport/data/piscine_uso.json e docs/sport/data/piscine_pioggia.json (ciascuno molto sotto 2 MB).
Uso: python -I -X utf8 sport/piscine_dati.py   (riparte da zero ogni volta, e' veloce)"""
import os, json, datetime
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ms = json.load(open(os.path.join(R, '_idee', 'fonti_2026-12-21', 'bozze', 'comune', 'dati', 'milanosport.json'), encoding='utf-8'))
tm = json.load(open(os.path.join(R, 'docs', 'temperature', 'data', 'mensile.json'), encoding='utf-8'))
tmax = {(r[0], r[1]): r[4] for r in tm['righe']}
anni = list(range(2010, 2020))
imp = {}
for k, v in ms['impianti'].items():
    d = {a: [x['pubblico'], x['corsi']] for a, x in v.items() if x['pubblico'] + x['corsi'] > 0}
    if d: imp[k] = d
tot = {str(a): [sum(v.get(str(a), [0, 0])[0] for v in imp.values()), sum(v.get(str(a), [0, 0])[1] for v in imp.values())] for a in anni}
for a in anni:  # controllo: la somma dei centri e' il totale del Comune
    t = ms['totali'][str(a)]; assert tot[str(a)] == [t['pubblico'], t['corsi']], a
uso = {'fonte': 'Comune di Milano, impianti sportivi gestiti da Milanosport 2010-2019 (ds713, ds714, ds715, ds293, ds483, ds482, ds481, ds480, ds292, ds1491), CC BY. Ogni valore: [ingressi del pubblico, presenze ai corsi] in un anno.',
       'anni': anni, 'impianti': imp, 'totali': tot}
json.dump(uso, open(os.path.join(R, 'docs', 'sport', 'data', 'piscine_uso.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
out = []
for a in anni:
    v = json.load(open(os.path.join(R, 'docs', 'pioggia', 'data', 'anni', '%d.json' % a), encoding='utf-8'))['v']
    g0 = (datetime.date(a, 6, 1) - datetime.date(a, 1, 1)).days; g1 = (datetime.date(a, 8, 31) - datetime.date(a, 1, 1)).days
    est = [x for x in v[g0:g1 + 1] if x is not None]; assert len(est) == 92, (a, len(est))
    s = str(a)
    out.append({'anno': a, 'giorni_pioggia': sum(1 for x in est if x >= 1.0), 'mm': round(sum(est), 1),
                'tmax': round(sum(tmax[(a, m)] for m in (6, 7, 8)) / 3, 1),
                'romano': imp['ROMANO'][s][0], 'argelati': imp['ARGELATI'][s][0], 'cozzi': imp['COZZI'][s][0]})
json.dump({'fonte': 'Ingressi: Comune di Milano (CC BY). Pioggia: ARPA Lombardia, stazione Milano Brera, come nella pagina Quanto piove (giorno di pioggia = almeno 1 mm). Temperatura: media delle massime di giugno, luglio e agosto, come nella pagina Temperature. Estate = 1 giugno - 31 agosto.',
           'estati': out}, open(os.path.join(R, 'docs', 'sport', 'data', 'piscine_pioggia.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
x = [o['giorni_pioggia'] for o in out]; y = [o['romano'] + o['argelati'] for o in out]
mx, my = sum(x) / 10, sum(y) / 10
r = sum((p - mx) * (q - my) for p, q in zip(x, y)) / (sum((p - mx) ** 2 for p in x) * sum((q - my) ** 2 for q in y)) ** .5
print('pearson', round(r, 2)); [print(o) for o in out]
for f in ('piscine_uso.json', 'piscine_pioggia.json'): print(f, os.path.getsize(os.path.join(R, 'docs', 'sport', 'data', f)), 'byte')
