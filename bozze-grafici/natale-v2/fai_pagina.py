"""Monta bozze-grafici/natale-v2/index.html da src/ (pagina.html, stile.css, tip.js, grafici.js)
e scrive il riassunto per chi non ha JavaScript, calcolato dal file dei dati.
Prima rifare i dati: python -I -X utf8 natale/scripts/fai_dati.py
Uso: python -I -X utf8 bozze-grafici/natale-v2/fai_pagina.py"""
import json, os, html
Q = os.path.dirname(os.path.abspath(__file__))
S = lambda n: open(os.path.join(Q, 'src', n), encoding='utf-8').read()
J = json.load(open(os.path.join(Q, 'data', 'natale.json'), encoding='utf-8'))
# capitolo «Feste grigie»: dati del cielo (python -I -X utf8 sole/scripts/fai_dati.py), scritti dentro la pagina
CIELO = json.load(open(os.path.join(Q, 'data', 'cielo.json'), encoding='utf-8'))

from decimal import Decimal, ROUND_HALF_UP
def f1(v):  # come in pagina: mezzo grado arrotondato lontano da zero
    s = str(Decimal(repr(abs(v))).quantize(Decimal('0.1'), ROUND_HALF_UP)).replace('.', ',')
    return ('−' if v < 0 and s != '0,0' else '') + s
def med(t):
    return None if not t or t[0] is None or t[1] is None else (t[0] + t[1]) / 2

N25 = [(b['a'], b['t'][1][0], b['t'][1][1], med(b['t'][1])) for b in J['brera'] if med(b['t'][1]) is not None]
o = sorted(N25, key=lambda x: (x[3], x[0]))
fr, ca = o[0], o[-1]
a1 = J['meta']['brera_a']
def per(a0, b):
    xs = [x for x in N25 if a0 <= x[0] <= b]
    return sum(x[3] for x in xs) / len(xs)
ult, primo = per(a1 - 29, a1), per(a1 - 239, a1 - 210)
lin = [n for n in J['neve'] if n.get('l') and n['l'][1] is not None]
nev = [n['a'] for n in lin if n['l'][1] == 2]
ter = [n['a'] for n in lin if n['l'][1] == 1]
dopo = len([n for n in lin if n['a'] > nev[-1]])
el = lambda a: ', '.join(map(str, a[:-1])) + ' e ' + str(a[-1]) if len(a) > 1 else ''.join(map(str, a))
righe = [
    '<strong>%d</strong> Natali bianchi a Linate dal 1951, su %d con i dati: nevicava nel %s%s.' % (len(nev) + len(ter), len(lin), el(nev), ('; nel %s c’era neve per terra' % el(ter)) if ter else ''),
    '<strong>%d</strong>: l’ultima volta che ha nevicato a Natale; da allora %d Natali di fila senza neve.' % (nev[-1], dopo),
    '<strong>%s °C</strong>: la media del Natale più freddo, nel %d (minima %s, massima %s).' % (f1(fr[3]), fr[0], f1(fr[1]), f1(fr[2])),
    '<strong>%s °C</strong>: la media del Natale più caldo, nel %d (minima %s, massima %s).' % (f1(ca[3]), ca[0], f1(ca[1]), f1(ca[2])),
    '<strong>%s%s °C</strong>: il Natale di oggi (%d-%d) rispetto a due secoli fa (%d-%d), in media.' % ('+' if ult - primo > 0 else '', f1(ult - primo), a1 - 29, a1, a1 - 239, a1 - 210),
]
_na = [v[1] for _, v in CIELO['anni'] if v[1] >= 0]
righe.append('<strong>%d</strong> Natali con il cielo grigio su %d, dal %d; sereni %d.' % (sum(x < CIELO['soglie']['grigio'] for x in _na), len(_na), CIELO['anni'][0][0], sum(x >= CIELO['soglie']['sereno'] for x in _na)))
tab = ''.join('<tr><td>%d</td><td>%s</td><td>%s</td></tr>' % (a, f1(mn), f1(mx)) for a, mn, mx, m in N25[::-1][:30])
statico = ('<div class="statico"><ul>' + ''.join('<li>%s</li>' % r for r in righe) + '</ul>'
           '<table><tr><th>Anno</th><th>Minima del 25 dicembre (°C)</th><th>Massima</th></tr>' + tab + '</table>'
           '<p>I grafici richiedono JavaScript.</p></div>')
h = S('pagina.html')
for k, v in (('{{CSS}}', S('stile.css')), ('{{TIPJS}}', S('tip.js')), ('{{GRAFICI}}', S('grafici.js').replace('/*CIELO*/null', json.dumps(CIELO, separators=(',', ':')))), ('{{STATICO}}', statico)):
    h = h.replace(k, v)
open(os.path.join(Q, 'index.html'), 'w', encoding='utf-8').write(h)
print('index.html', len(h.encode('utf-8')), 'byte')
for r in righe:
    print(' -', r)
