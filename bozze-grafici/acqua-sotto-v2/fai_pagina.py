"""Monta bozze-grafici/acqua-sotto-v2/index.html da src/ (pagina.html, stile.css, tip.js, grafici.js)
e scrive il riassunto per chi non ha JavaScript, calcolato dal file dei dati.
Prima rifare i dati: python -I -X utf8 acqua-sotto/scripts/fai_dati.py
Uso: python -I -X utf8 bozze-grafici/acqua-sotto-v2/fai_pagina.py
Poi l'anteprima: python -I -X utf8 bozze-grafici/anteprima.py acqua-sotto"""
import json, os
Q = os.path.dirname(os.path.abspath(__file__))
S = lambda n: open(os.path.join(Q, 'src', n), encoding='utf-8').read()
J = json.load(open(os.path.join(Q, 'data', 'acqua.json'), encoding='utf-8'))
N = J['num']


def f0(v):
    return format(int(v + 0.5), ',').replace(',', '.')


top = sorted(J['nil'], key=lambda q: -q['pdc'])[:10]
tric = [s for s in J['sost'] if s['id'] == 'chcl3'][0]
righe = [
    ('t-mappa', '<strong>%s</strong> pozzi nel comune di Milano: il %s%% serve pompe di calore.' % (f0(N['pozzi']), f0(100 * N['pdc'] / N['pozzi']))),
    ('t-mappa', '<strong>%s</strong> pozzi per pompe di calore entro un chilometro dal Duomo.' % f0(N['km1'])),
    ('t-classifica', '<strong>%s</strong> pozzi per pompe di calore nel solo quartiere %s.' % (f0(top[0]['pdc']), top[0]['n'])),
    ('t-sezione', 'Profondità a metà: <strong>%s m</strong> per le pompe di calore, %s m per l’acquedotto.' % (f0(J['prof']['pdc']['mediana']), f0(J['prof']['acq']['mediana']))),
    ('t-sost', '<strong>%s%%</strong> delle analisi della falda (non del rubinetto) ha il cloroformio sopra il limite per le acque sotterranee.' % f0(100 * tric['so'] / tric['n'])),
    ('t-spie', 'In <strong>%d pozzi spia su %d</strong> il cloroformio ha superato il limite almeno una volta.' % (N['spie_chcl3'], N['spie'])),
]
tab = ''.join('<tr><td>%s</td><td>%s</td></tr>' % (q['n'].replace(' - ', '-'), f0(q['pdc'])) for q in top)
statico = ('<div class="statico"><ul>' + ''.join('<li><a href="#%s">%s</a></li>' % r for r in righe) + '</ul>'
           '<table><tr><th>Quartiere</th><th>Pozzi per pompe di calore</th></tr>' + tab + '</table>'
           '<p>I grafici richiedono JavaScript.</p></div>')
h = S('pagina.html')
for k, v in (('{{CSS}}', S('stile.css')), ('{{TIPJS}}', S('tip.js')), ('{{GRAFICI}}', S('grafici.js')), ('{{STATICO}}', statico)):
    h = h.replace(k, v)
open(os.path.join(Q, 'index.html'), 'w', encoding='utf-8', newline='\n').write(h)
print('index.html', len(h.encode('utf-8')), 'byte')
for r in righe:
    print(' -', r[1])
