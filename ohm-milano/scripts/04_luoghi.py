"""OHM mette un punto per ogni NOME che un cinema ha avuto (Abruzzi 1934-1968, poi Atlas 1969-1995 nello stesso palazzo).
Qui si raggruppano i punti OHM in «sale» (stesso posto: entro 35 m, periodi che non si sovrappongono troppo) e si abbinano alle sale della pagina.
Scrive ohm-milano/sale_confronto.json. Uso: python -I -X utf8 ohm-milano/scripts/04_luoghi.py"""
import json, os, re, math, unicodedata, collections
QUI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(QUI))
ohm = json.load(open(os.path.join(R, 'ohm-milano', 'raw', 'ohm_milano.json'), encoding='utf-8'))['elements']
pag = json.load(open(os.path.join(R, 'docs', 'cinema-spariti', 'data', 'cinema.json'), encoding='utf-8'))['cinema']
VIA = {'cinema', 'cine', 'cin', 'cineteatro', 'teatro', 'multisala', 'spazio', 'spaziocinema', 'sala', 'uci', 'cinemas', 'film', 'center', 'arena', 'il', 'la', 'lo', 'nuovo', 'supercinema', 'e', 'di', 'del', 'della', 'delle', 'milano', 'v', 'p', 'via', 'piazza', 'centro'}
def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return {x for x in re.findall(r'[a-z0-9]+', s) if x not in VIA and len(x) > 2}
def km(a, b, c, d): return 6371 * math.hypot(math.radians(c - a), math.radians(d - b) * math.cos(math.radians(a)))
def anno(v):
    m = re.match(r'(\d{4})', v or ''); return int(m.group(1)) if m else None
O = [{'id': e['id'], 'n': e['tags']['name'], 'lat': e['lat'], 'lon': e['lon'], 'a': anno(e['tags'].get('start_date')), 'c': anno(e['tags'].get('end_date'))}
     for e in ohm if e.get('tags', {}).get('amenity') == 'cinema']
# raggruppa (unione-trova) entro 35 m
par = list(range(len(O)))
def f(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for i in range(len(O)):
    for j in range(i + 1, len(O)):
        if km(O[i]['lat'], O[i]['lon'], O[j]['lat'], O[j]['lon']) < 0.035: par[f(i)] = f(j)
G = collections.defaultdict(list)
for i, o in enumerate(O): G[f(i)].append(o)
sale = []
for k, v in G.items():
    v.sort(key=lambda o: o['a'] or 0)
    sale.append({'nomi': [o['n'] for o in v], 'per': [[o['a'], o['c']] for o in v], 'lat': sum(o['lat'] for o in v) / len(v), 'lon': sum(o['lon'] for o in v) / len(v),
                 'a': min(o['a'] for o in v if o['a']), 'c': None if any(o['c'] is None for o in v) else max(o['c'] for o in v), 'ids': [o['id'] for o in v]})
print('punti OHM', len(O), '-> sale OHM', len(sale), ' sale con più nomi', sum(1 for s in sale if len(s['nomi']) > 1))
def anni_pag(p):
    per = p.get('per') or []
    return (per[0][0] if per else None), (per[-1][1] if per and p['st'] == 'chiuso' else None)
def sovrappone(a1, c1, a2, c2):
    if a1 is None or a2 is None: return True
    return a1 <= (c2 or 2030) + 3 and a2 <= (c1 or 2030) + 3
abb = []; presi = set()
for p in pag:
    if p.get('lat') is None: continue
    pa, pc = anni_pag(p); wp = norm(p['n'] + ' ' + (p.get('alt') or ''))
    lim = 0.09 if p.get('pos') == 'e' else 0.30
    best = None
    for si, s in enumerate(sale):
        d = km(p['lat'], p['lon'], s['lat'], s['lon'])
        nome = bool(wp & set().union(*[norm(n) for n in s['nomi']]))
        ok = (nome and d < 1.2) or (d < lim and sovrappone(pa, pc, s['a'], s['c']))
        if ok:
            sc = d - (0.5 if nome else 0)
            if best is None or sc < best[0]: best = (sc, si, d, nome)
    if best:
        _, si, d, nome = best; s = sale[si]; presi.add(si)
        abb.append({'pag': p['n'], 'pag_a': pa, 'pag_c': pc, 'pag_st': p['st'], 'ohm': ' / '.join(s['nomi']), 'ohm_a': s['a'], 'ohm_c': s['c'], 'km': round(d, 3), 'nome': nome})
solo_pag = [p for p in pag if p['n'] not in {a['pag'] for a in abb}]
solo_ohm = [s for i, s in enumerate(sale) if i not in presi]
da = [a['ohm_a'] - a['pag_a'] for a in abb if a['ohm_a'] and a['pag_a']]
dc = [a['ohm_c'] - a['pag_c'] for a in abb if a['ohm_c'] and a['pag_c']]
q = lambda v, k: round(sum(1 for x in v if abs(x) <= k) / len(v), 2)
out = {'punti_ohm': len(O), 'n_sale_ohm': len(sale), 'sale_pagina': len(pag), 'abbinate': len(abb), 'abbinate_per_nome': sum(a['nome'] for a in abb),
       'solo_pagina': len(solo_pag), 'solo_pagina_chiuse_con_anni': sum(1 for p in solo_pag if p['st'] == 'chiuso'), 'solo_pagina_aperte': sum(1 for p in solo_pag if p['st'] != 'chiuso'),
       'solo_ohm': len(solo_ohm), 'apertura_uguale': q(da, 0), 'apertura_entro_3': q(da, 3), 'chiusura_uguale': q(dc, 0), 'chiusura_entro_3': q(dc, 3), 'n_da': len(da), 'n_dc': len(dc),
       'solo_ohm_elenco': [(' / '.join(s['nomi']), s['a'], s['c']) for s in solo_ohm], 'solo_pagina_elenco': [(p['n'], *anni_pag(p)) for p in solo_pag],
       'diverse': [a for a in abb if (a['ohm_a'] and a['pag_a'] and abs(a['ohm_a'] - a['pag_a']) > 3) or (a['ohm_c'] and a['pag_c'] and abs(a['ohm_c'] - a['pag_c']) > 3)]}
json.dump({'sale_ohm': sale, **out}, open(os.path.join(R, 'ohm-milano', 'sale_confronto.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in out.items():
    print(k, len(v) if isinstance(v, list) else v)
print('DIVERSE:', '; '.join('%s [%s] %s-%s vs %s-%s' % (a['pag'], a['ohm'], a['pag_a'], a['pag_c'], a['ohm_a'], a['ohm_c']) for a in out['diverse']))
print('SOLO OHM:', '; '.join('%s %s-%s' % x for x in out['solo_ohm_elenco']))
