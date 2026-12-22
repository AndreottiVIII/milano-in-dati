"""Monta bozze-grafici/caldaie-v2/index.html da src/ (pagina.html, stile.css, tip.js, grafici.js)
e scrive il riassunto per chi non ha JavaScript, calcolato dal file dei dati.
Prima rifare i dati: python -I -X utf8 caldaie/scripts/fai_dati.py
Uso: python -I -X utf8 bozze-grafici/caldaie-v2/fai_pagina.py
Poi l'anteprima: python -I -X utf8 bozze-grafici/anteprima.py caldaie"""
import json, os
Q = os.path.dirname(os.path.abspath(__file__))
S = lambda n: open(os.path.join(Q, 'src', n), encoding='utf-8').read()
J = json.load(open(os.path.join(Q, 'data', 'caldaie.json'), encoding='utf-8'))
N = J['num']
# capitolo sul clima: gradi giorno (python -I -X utf8 caldaie/scripts/fai_gradi.py), scritti dentro la pagina
GRADI = json.load(open(os.path.join(Q, 'data', 'gradi.json'), encoding='utf-8'))


def f0(v):
    return format(round(v), ',').replace(',', '.')


def f1(v):
    return ('%.1f' % v).replace('.', ',')


cond = {a: 100 * c / n for a, n, c in J['cond']}
pompe = dict(J['pompe'])
senza = sum(q['tlr'] == 0 for q in J['nil'])
gq = sorted(J['nil'], key=lambda q: (-q['gasolio'], -q['gasolio_2024']))
righe = [
    ('t-cond', '<strong>%s%%</strong> delle caldaie installate nel 2024 è a condensazione; nel 2015 era il %s%%.' % (f1(cond[2024]), f0(cond[2015]))),
    ('t-eta', '<strong>%s</strong> caldaie installate prima del 2000 hanno un controllo dal 2022 in poi.' % f0(N['prima_2000_recenti'])),
    ('t-pompe', '<strong>%s</strong> pompe di calore grandi (almeno 12 kW) installate nel 2024 per scaldare; nel 2005 erano %s.' % (f0(pompe[2024]), f0(pompe[2005]))),
    ('t-rete', '<strong>%s</strong> sottostazioni del teleriscaldamento registrate; %d quartieri su %d non ne hanno nessuna.' % (f0(N['tlr']), senza, len(J['nil']))),
    ('t-punti', '<strong>%s</strong> caldaie a gasolio registrate; %s hanno un controllo dal 2024.' % (f0(N['gasolio']), f0(N['gasolio_dal_2024']))),
    ('t-classifica', '<strong>%d</strong> caldaie a gasolio registrate nel quartiere %s, il primo; poi %s (%d) e %s (%d).' % (gq[0]['gasolio'], gq[0]['n'], gq[1]['n'], gq[1]['gasolio'], gq[2]['n'], gq[2]['gasolio'])),
]
righe.append(('t-gradi', 'Caldo da raffrescare: <strong>%s</strong> contro 100 negli anni Ottanta; freddo da scaldare: %s.' % tuple(f0(100 * GRADI['oggi'][k] / GRADI['base'][k]) for k in ('cdd', 'hdd'))))
tab = ''.join('<tr><td>%s</td><td>%d</td><td>%d</td></tr>' % (q['n'], q['gasolio'], q['gasolio_2024']) for q in gq[:10])
statico = ('<div class="statico"><ul>' + ''.join('<li><a href="#%s">%s</a></li>' % r for r in righe) + '</ul>'
           '<table><tr><th>Quartiere</th><th>Caldaie a gasolio registrate</th><th>Con un controllo dal 2024</th></tr>' + tab + '</table>'
           '<p>I grafici richiedono JavaScript.</p></div>')
h = S('pagina.html')
for k, v in (('{{CSS}}', S('stile.css')), ('{{TIPJS}}', S('tip.js')), ('{{GRAFICI}}', S('grafici.js').replace('/*GRADI*/null', json.dumps(GRADI, separators=(',', ':')))), ('{{STATICO}}', statico)):
    h = h.replace(k, v)
open(os.path.join(Q, 'index.html'), 'w', encoding='utf-8', newline='\n').write(h)
print('index.html', len(h.encode('utf-8')), 'byte')
for r in righe:
    print(' -', r[1])
