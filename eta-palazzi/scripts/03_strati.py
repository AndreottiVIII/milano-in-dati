"""Punti per la mappa «Milano a strati» della pagina eta-palazzi (11/12/2026).
Legge i file gia' pubblicati docs/eta-palazzi/data/m1.json ... m9.json (sagome del Database Topografico 2020 del Comune di Milano, CC BY 4.0, con l'epoca
dagli attestati CENED+2 della Regione Lombardia, CC0) e riassume ogni edificio con un'epoca certa (codici '0'..'6', non la stima) in un punto:
centro dei vertici e lato di un quadrato con la stessa area a terra (formula del laccio). Scrive docs/eta-palazzi/data/strati_punti.json (nome nuovo, ~150 KB):
  u = 10 (le coordinate sono in decametri, stesso riferimento dei file m*.json e di contesto.json: metri dal punto x0,y0)
  p = sette liste (una per fascia di epoca) di terne x, y, lato
  duomo, box = riferimenti. Si puo' rilanciare quando si vuole: riscrive lo stesso file.
Uso: python -I -X utf8 eta-palazzi/scripts/03_strati.py   (dalla radice del progetto)"""
import json, os, math
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = os.path.join(R, 'docs', 'eta-palazzi', 'data')
riep = json.load(open(os.path.join(D, 'riepilogo.json'), encoding='utf-8'))
ctx = json.load(open(os.path.join(D, 'contesto.json'), encoding='utf-8'))
per = [[] for _ in range(7)]
for m in range(1, 10):
    M = json.load(open(os.path.join(D, 'm%d.json' % m), encoding='utf-8'))
    assert (M['x0'], M['y0']) == (ctx['x0'], ctx['y0']), 'riferimento diverso nel municipio %d' % m
    for g, e in zip(M['g'], M['e']):
        if e not in '0123456': continue
        r = g[0]; x, y = r[0], r[1]; vs = [(x, y)]
        for i in range(2, len(r) - 1, 2):
            x += r[i]; y += r[i + 1]; vs.append((x, y))
        a = 0
        for (x1, y1), (x2, y2) in zip(vs, vs[1:] + vs[:1]): a += x1 * y2 - x2 * y1
        cx = sum(v[0] for v in vs) / len(vs); cy = sum(v[1] for v in vs) / len(vs)
        per[int(e)].append((round(cx / 10), round(cy / 10), max(3, round(math.sqrt(abs(a) / 2)))))
n = [len(l) for l in per]
assert n == riep['edifici']['per_fascia'], (n, riep['edifici']['per_fascia'])
xs = [t[0] for l in per for t in l]; ys = [t[1] for l in per for t in l]
out = {'u': 10, 'n': n, 'duomo': ctx['duomo'], 'box': [min(xs), max(xs), min(ys), max(ys)],
       'p': [[v for t in sorted(l) for v in t] for l in per]}
f = os.path.join(D, 'strati_punti.json')
open(f, 'w', encoding='utf-8', newline='\n').write(json.dumps(out, separators=(',', ':')))
print(n, sum(n), out['box'], 'duomo', ctx['duomo'], '%d KB' % (os.path.getsize(f) // 1024))
