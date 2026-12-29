"""Corregge le sale aperte oggi (verifica del 29/12/2026, fonti in cinema-spariti/NOTE.md).

Corregge sul posto docs/cinema-spariti/data/cinema.json e ohm_cinema_anni.json; in serie.json solo il conto delle sale aperte.
Si lancia una volta sola dopo pagina_dati.py: se i file sono già corretti si ferma.
- toglie Casoretto (chiuso da circa trent'anni), aggiunge Merlata Bloom, Wanted Clan, Cineteca Milano MIC;
- Ariberto (solo OpenHistoricalMap): 'dubbio', non contato tra le aperte del 2026;
- porta nell'elenco l'anno di apertura che il grafico delle vite prende da OpenHistoricalMap ('ao').
Uso: python -X utf8 13_sale_aperte.py
"""
import json, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IN = os.path.join(R, 'docs', 'cinema-spariti', 'data')
OUT = IN
C = json.load(open(os.path.join(IN, 'cinema.json'), encoding='utf-8'))
O = json.load(open(os.path.join(IN, 'ohm_cinema_anni.json'), encoding='utf-8'))
if C['meta'].get('verifica_sale_aperte'):
    raise SystemExit('già corretti il ' + C['meta']['verifica_sale_aperte'])
CASO = 'OSM_n12425899066'
NUOVE = [
 dict(id='V_merlata', n='Notorious Merlata Bloom', ind='Via Gottlieb Wilhelm Daimler, centro commerciale Merlata Bloom', lat=45.51352, lon=9.09795, a=2023, sale=10, nota='Inaugurato il 15 novembre 2023.'),
 dict(id='V_wanted', n='Wanted Clan', ind='Via Tertulliano 68', lat=45.44799, lon=9.22162, a=2024, sale=None, nota='In via Tertulliano dal 24 ottobre 2024.'),
 dict(id='V_mic', n='Cineteca Milano MIC', ind='Viale Fulvio Testi 121', lat=45.51357, lon=9.20402, a=None, sale=None, nota='Sala del Museo Interattivo del Cinema.'),
]
# nessuna programmazione trovata a fine dicembre 2026
DA_CONFERMARE = {'OSM_n358878181', 'OSM_n1977225057', 'OSM_n1977225059', 'OSM_n5300438341', 'OSM_n11203335337', 'OSM_n12524091506'}
ALT = {'OSM_n714322674': 'oggi Cinelandia Milano Certosa', 'OSM_n268616396': 'oggi Notorious Cinemas Gloria'}

cin = [c for c in C['cinema'] if c['id'] != CASO]; assert len(cin) == len(C['cinema']) - 1
sale = [s for s in O['sale'] if s.get('id') != CASO]; assert len(sale) == len(O['sale']) - 1
anno_ohm = {s['id']: s['per'][0][0] for s in sale if s.get('oggi') and s.get('fd') == 'h' and s.get('id')}
visti = set()
for c in cin:
    if c['st'] != 'aperto': continue
    if c['id'] in anno_ohm: c['ao'] = anno_ohm[c['id']]; c['fo'] = c['fo'] + ['H']
    if c['id'] in DA_CONFERMARE: c['dc'] = 1; visti.add(c['id'])
    if c['id'] in ALT: c['alt'] = ALT[c['id']]
assert visti == DA_CONFERMARE and len(anno_ohm) == 8
for s in sale:
    if s['n'] == 'Ariberto': s['oggi'] = False; s['dubbio'] = 1
for v in NUOVE:
    c = dict(id=v['id'], n=v['n'], alt='', ind=v['ind'], lat=v['lat'], lon=v['lon'], pos='e', wd='', fo=['V'], st='aperto', per=[[v['a'], 2026]] if v['a'] else [], ac=0, cc=0, cosa='', nota=v['nota'], sale=v['sale'])
    if v['a']: c['a'] = v['a']
    cin.append(c)
    sale.append(dict(id=v['id'], n=v['n'], ind=v['ind'], lat=v['lat'], lon=v['lon'], pos='e', per=[[v['a'], None]] if v['a'] else [], oggi=True, fd='p'))
ap = [c for c in cin if c['st'] == 'aperto']; og = [s for s in sale if s.get('oggi')]
assert len(ap) == len(og) == 30, (len(ap), len(og))
C['cinema'] = cin; C['meta'].update(n_aperti=len(ap), verifica_sale_aperte='2026-12-29')
O['sale'] = sale
for k in ('anni', 'anni_pagina'):  # conti anno per anno: cambiano solo dal 2023 in poi
    for v in NUOVE:
        if v['a']:
            for y in range(v['a'], 2027): O[k][str(y)] += 1
O['anni']['2026'] -= 1  # Ariberto
O['stat'].update(sale=len(sale), dalla_pagina=len(cin), aperte_oggi_senza_anno=sum(1 for s in og if not s['per']))
json.dump(C, open(os.path.join(OUT, 'cinema.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
json.dump(O, open(os.path.join(OUT, 'ohm_cinema_anni.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
ps = os.path.join(OUT, 'serie.json'); t = open(ps, encoding='utf-8').read(); S = json.loads(t)
vecchio = '"aperti_oggi_totale": %d' % S['aperti_oggi_totale']
if vecchio not in t: vecchio = vecchio.replace(': ', ':')
assert t.count(vecchio) == 1
open(ps, 'w', encoding='utf-8', newline='').write(t.replace(vecchio, vecchio.replace(str(S['aperti_oggi_totale']), str(len(ap)))))
print('elenco', len(cin), 'aperte', len(ap), 'con anno', sum(1 for s in og if s['per']), 'senza', O['stat']['aperte_oggi_senza_anno'], 'mappa', len(sale))
