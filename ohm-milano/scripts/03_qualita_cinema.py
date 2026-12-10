"""Qualità dei cinema di OpenHistoricalMap: confronto con l'elenco della pagina Cinema spariti (docs/cinema-spariti/data/cinema.json)
e con le stime della stampa (serie.json). Scrive ohm-milano/qualita_cinema.json e stampa un riassunto.
Abbinamento: nome «ripulito» uguale (o contenuto) ed entro 1,5 km, oppure il più vicino entro 120 m con anni compatibili.
Uso: python -I -X utf8 ohm-milano/scripts/03_qualita_cinema.py"""
import json, os, re, math, unicodedata, collections
QUI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(QUI))
ohm = json.load(open(os.path.join(R, 'ohm-milano', 'raw', 'ohm_milano.json'), encoding='utf-8'))['elements']
pag = json.load(open(os.path.join(R, 'docs', 'cinema-spariti', 'data', 'cinema.json'), encoding='utf-8'))['cinema']
serie = json.load(open(os.path.join(R, 'docs', 'cinema-spariti', 'data', 'serie.json'), encoding='utf-8'))
VIA = {'cinema', 'cine', 'cineteatro', 'teatro', 'multisala', 'spazio', 'spaziocinema', 'sala', 'uci', 'cinemas', 'film', 'center', 'arena', 'il', 'la', 'lo', 'nuovo', 'super', 'supercinema', 'cinematografo', 'e', 'di', 'del', 'milano'}
def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    w = [x for x in re.findall(r'[a-z0-9]+', s) if x not in VIA]
    return w
def km(a, b, c, d):
    return 6371 * math.hypot(math.radians(c - a), math.radians(d - b) * math.cos(math.radians(a)))
def anno(v):
    m = re.match(r'(\d{4})', v or ''); return int(m.group(1)) if m else None
O = []
for e in ohm:
    t = e.get('tags', {})
    if t.get('amenity') != 'cinema': continue
    sd, ed = t.get('start_date'), t.get('end_date')
    vago_a = 'start_date:edtf' in t and ('/' in t['start_date:edtf'] or '~' in t['start_date:edtf'] or '?' in t['start_date:edtf'] or '..' in t['start_date:edtf'])
    vago_c = 'end_date:edtf' in t and ('/' in t['end_date:edtf'] or '~' in t['end_date:edtf'] or '?' in t['end_date:edtf'] or '..' in t['end_date:edtf'])
    O.append({'id': e['id'], 'n': t['name'], 'lat': e['lat'], 'lon': e['lon'], 'a': anno(sd), 'c': anno(ed), 'sd': sd, 'ed': ed,
              'prec_a': len(sd or ''), 'prec_c': len(ed or ''), 'vago_a': vago_a, 'vago_c': vago_c,
              'edtf_a': t.get('start_date:edtf'), 'edtf_c': t.get('end_date:edtf'), 'fonte': t.get('source:url') or t.get('start_date:source') or t.get('source') or ''})
P = []
for x in pag:
    per = x.get('per') or []
    P.append({'id': x['id'], 'n': x['n'], 'lat': x.get('lat'), 'lon': x.get('lon'), 'st': x['st'], 'a': per[0][0] if per else None,
              'c': (per[-1][1] if per and x['st'] == 'chiuso' else None), 'per': per, 'pos': x.get('pos')})
# abbinamento
usati = {}; abb = []
for p in P:
    if p['lat'] is None: continue
    wp = norm(p['n']); best = None
    for o in O:
        wo = norm(o['n'])
        if not wo or not wp: continue
        nome_ok = (wo == wp) or (' '.join(wo) in ' '.join(wp)) or (' '.join(wp) in ' '.join(wo))
        d = km(p['lat'], p['lon'], o['lat'], o['lon'])
        if nome_ok and d < 1.5:
            if best is None or d < best[1]: best = (o, d, 'nome')
    if best is None:
        for o in O:
            d = km(p['lat'], p['lon'], o['lat'], o['lon'])
            if d < 0.12 and p['a'] and o['a'] and abs(p['a'] - o['a']) <= 15:
                if best is None or d < best[1]: best = (o, d, 'posto')
    if best:
        o, d, how = best
        abb.append({'pag': p['id'], 'pag_n': p['n'], 'ohm': o['id'], 'ohm_n': o['n'], 'km': round(d, 3), 'come': how,
                    'pag_a': p['a'], 'ohm_a': o['a'], 'pag_c': p['c'], 'ohm_c': o['c'], 'pag_st': p['st']})
        usati.setdefault(o['id'], []).append(p['id'])
pag_ab = {a['pag'] for a in abb}
solo_pag = [p for p in P if p['id'] not in pag_ab]
solo_ohm = [o for o in O if o['id'] not in usati]
def aperti(lista, y):
    return sum(1 for o in lista if o['a'] and o['a'] <= y and (o['c'] is None or o['c'] > y))
anni = list(range(1900, 2027))
serie_ohm = [aperti(O, y) for y in anni]
# pagina: chiuse (con date) + aperte con anno noto
serie_pag = [aperti([p for p in P if p['a']], y) for y in anni]
da = [a['ohm_a'] - a['pag_a'] for a in abb if a['ohm_a'] and a['pag_a']]
dc = [a['ohm_c'] - a['pag_c'] for a in abb if a['ohm_c'] and a['pag_c']]
def quota(v, k): return sum(1 for x in v if abs(x) <= k) / len(v) if v else None
out = {
    'ohm_cinema': len(O), 'ohm_con_chiusura': sum(1 for o in O if o['c']), 'ohm_aperti_oggi': sum(1 for o in O if not o['c']),
    'ohm_inizio_solo_anno': sum(1 for o in O if o['prec_a'] == 4), 'ohm_inizio_mese': sum(1 for o in O if o['prec_a'] == 7), 'ohm_inizio_giorno': sum(1 for o in O if o['prec_a'] == 10),
    'ohm_inizio_vago': sum(1 for o in O if o['vago_a']), 'ohm_fine_vaga': sum(1 for o in O if o['vago_c']),
    'ohm_fonti': collections.Counter(re.sub(r'^https?://(www\.)?([^/]+).*$', r'\2', o['fonte']) if o['fonte'] else '(nessuna)' for o in O).most_common(8),
    'pagina_cinema': len(P), 'pagina_chiusi': sum(1 for p in P if p['st'] == 'chiuso'), 'pagina_aperti': sum(1 for p in P if p['st'] != 'chiuso'),
    'abbinati': len(abb), 'abbinati_per_nome': sum(1 for a in abb if a['come'] == 'nome'), 'ohm_doppi': sum(1 for v in usati.values() if len(v) > 1),
    'abbinati_chiusi_pagina': sum(1 for a in abb if a['pag_st'] == 'chiuso'),
    'solo_pagina': len(solo_pag), 'solo_pagina_chiusi': sum(1 for p in solo_pag if p['st'] == 'chiuso'), 'solo_ohm': len(solo_ohm),
    'diff_apertura_n': len(da), 'diff_apertura_entro_0': quota(da, 0), 'diff_apertura_entro_2': quota(da, 2), 'diff_apertura_oltre_5': sum(1 for x in da if abs(x) > 5),
    'diff_chiusura_n': len(dc), 'diff_chiusura_entro_0': quota(dc, 0), 'diff_chiusura_entro_2': quota(dc, 2), 'diff_chiusura_oltre_5': sum(1 for x in dc if abs(x) > 5),
    'aperti_per_anno': {str(y): {'ohm': serie_ohm[i], 'pagina': serie_pag[i]} for i, y in enumerate(anni) if y % 10 == 0 or y in (2017, 2026)},
    'stampa': serie['stampa'],
    'solo_pagina_elenco': [(p['n'], p['a'], p['c'], p['st']) for p in solo_pag],
    'solo_ohm_elenco': [(o['n'], o['a'], o['c']) for o in solo_ohm],
    'differenze_grandi': [a for a in abb if (a['ohm_a'] and a['pag_a'] and abs(a['ohm_a'] - a['pag_a']) > 5) or (a['ohm_c'] and a['pag_c'] and abs(a['ohm_c'] - a['pag_c']) > 5)],
}
json.dump(out, open(os.path.join(R, 'ohm-milano', 'qualita_cinema.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in out.items():
    if k.endswith('elenco') or k == 'differenze_grandi': print(k, len(v)); continue
    print(k, v)
