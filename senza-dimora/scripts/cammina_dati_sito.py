"""Dati per il capitolo «La città per chi cammina» della pagina Senza dimora (21/12/2026).
Parte dai riepiloghi già calcolati in _idee/fonti_2026-12-21/bozze/comune/ (dati/cammina.json, dati/cammina_punti.json,
bozze/nil_contorni.js: i minuti a piedi vengono da script/s03_cammina_conti.py, che usa il grafo pedonale e i civici della pagina
«La città dei 15 minuti») e scrive UN file piccolo per il sito: docs/senza-dimora/data/cammina.json.
Fonti: Comune di Milano, bagni ds630, vedovelle ds502, panchine ds2748, cestini ds3036 (CC BY); strade OpenStreetMap (ODbL).
Uso: python -I -X utf8 cammina_dati_sito.py   (riparte da zero ogni volta: è veloce)"""
import json, os, re
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = os.path.join(R, '_idee', 'fonti_2026-12-21', 'bozze', 'comune')
d = json.load(open(os.path.join(B, 'dati', 'cammina.json'), encoding='utf-8'))
p = json.load(open(os.path.join(B, 'dati', 'cammina_punti.json'), encoding='utf-8'))
t = open(os.path.join(B, 'bozze', 'nil_contorni.js'), encoding='utf-8').read()
cont = json.loads(t[t.index('=') + 1:].strip().rstrip(';'))
cont = {q['i']: q['p'] for q in cont}
# --- controlli sui numeri che finiscono nei titoli
c = d['conteggi']
assert c['bagni'] == 210 and c['bagni_per_tipo'] == {'mobile / marzo - ottobre': 89, 'mobile / annuale': 66, 'fisso / permanente': 55}
assert len(p['bagni']) == 210 and len(p['vedovelle']) == 724
ci = d['citta']
assert round(100 * ci['bagno_estate']['oltre15']) == 13 and round(100 * ci['bagno_inverno']['oltre15']) == 27
tipi = {}
for b in p['bagni']: tipi[b[2]] = tipi.get(b[2], 0) + 1
assert tipi == {0: 55, 1: 66, 2: 89}, tipi   # 0 fisso, 1 mobile tutto l'anno, 2 mobile marzo-ottobre
nil = []
for q in d['nil']:
    r = dict(q); r['p'] = [[[round(x, 4), round(y, 4)] for x, y in anello] for anello in cont[q['i']]]
    nil.append(r)
senza = [q for q in d['nil'] if q['bagni_inv'] == 0 and q['ab'] >= 3000]
assert len(senza) == 29 and sum(q['ab'] for q in senza) == 502143
out = {
    'fonte': d['fonte'], 'residenti': d['residenti_stimati'],
    'conteggi': {k: c[k] for k in ('bagni', 'bagni_per_tipo', 'vedovelle', 'panchine', 'panchine_km', 'panchine_commemorative', 'cestini')},
    'citta': ci,
    'curve': {k: v[:31] for k, v in d['curve'].items()},
    'nil': nil,
    'bagni': [[round(a, 4), round(b, 4), k] for a, b, k in p['bagni']],
    'vedovelle': [[round(a, 4), round(b, 4)] for a, b in p['vedovelle']],
}
dest = os.path.join(R, 'docs', 'senza-dimora', 'data', 'cammina.json')
s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
open(dest, 'w', encoding='utf-8', newline='\n').write(s)
print(dest, len(s.encode('utf-8')) // 1024, 'KB')
