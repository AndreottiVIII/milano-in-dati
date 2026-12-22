"""Monta bozze-grafici/sole-v2/index.html da src/ (pagina.html, stile.css, tip.js, grafici.js)
e scrive il riassunto per chi non ha JavaScript, calcolato dal file dei dati.
Prima rifare i dati: python -I -X utf8 sole/scripts/fai_dati.py
Uso: python -I -X utf8 bozze-grafici/sole-v2/fai_pagina.py
Poi l'anteprima: python -I -X utf8 bozze-grafici/anteprima.py sole"""
import json, os
Q = os.path.dirname(os.path.abspath(__file__))
S = lambda n: open(os.path.join(Q, 'src', n), encoding='utf-8').read()
J = json.load(open(os.path.join(Q, 'data', 'sole.json'), encoding='utf-8'))
N = J['num']


def f0(v):
    return format(round(v), ',').replace(',', '.')


def f1(v):
    return ('%.1f' % v).replace('.', ',')


dic, lug = J['mesi'][11], J['mesi'][6]
nat = [f for f in J['feste'] if (f['m'], f['g']) == (12, 25)][0]
righe = [
    ('t-cal', '<strong>%d</strong> giorni sereni e <strong>%d</strong> grigi in un anno, in media dal %d al %d.' % (N['sereni'], N['grigi'], J['primo'], J['ultimo'])),
    ('t-luce', 'A dicembre arrivano a terra <strong>%s</strong> kWh per metro quadro al giorno, a luglio %s.' % (f1(dic['kwh']), f1(lug['kwh']))),
    ('t-feste', 'A Natale il cielo è stato grigio <strong>%d volte su %d</strong>, sereno %d.' % (nat['grigi'], nat['n'], nat['sereni'])),
    ('t-mesi', 'A novembre <strong>%s</strong> giorni su 100 sono grigi, a luglio meno di uno.' % f0(J['mesi'][10]['g'])),
]
tab = ''.join('<tr><td>%d</td><td>%d</td><td>%d</td></tr>' % (x['a'], x['s'], x['g']) for x in J['anni'][::-1])
statico = ('<div class="statico"><ul>' + ''.join('<li><a href="#%s">%s</a></li>' % r for r in righe) + '</ul>'
           '<table><tr><th>Anno</th><th>Giorni sereni</th><th>Giorni grigi</th></tr>' + tab + '</table>'
           '<p>I grafici e la ricerca del giorno richiedono JavaScript.</p></div>')
h = S('pagina.html')
for k, v in (('{{CSS}}', S('stile.css')), ('{{TIPJS}}', S('tip.js')), ('{{GRAFICI}}', S('grafici.js')), ('{{STATICO}}', statico)):
    h = h.replace(k, v)
open(os.path.join(Q, 'index.html'), 'w', encoding='utf-8', newline='\n').write(h)
print('index.html', len(h.encode('utf-8')), 'byte')
for r in righe:
    print(' -', r[1])
