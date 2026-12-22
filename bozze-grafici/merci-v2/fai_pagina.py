"""Monta bozze-grafici/merci-v2/index.html da src/ (pagina.html, stile.css, tip.js, grafici.js)
e scrive il riassunto per chi non ha JavaScript, calcolato dal file dei dati.
Prima rifare i dati: python -I -X utf8 merci/scripts/fai_dati.py
Uso: python -I -X utf8 bozze-grafici/merci-v2/fai_pagina.py
Poi l'anteprima: python -I -X utf8 bozze-grafici/anteprima.py merci"""
import json, os
Q = os.path.dirname(os.path.abspath(__file__))
S = lambda n: open(os.path.join(Q, 'src', n), encoding='utf-8').read()
D = json.load(open(os.path.join(Q, 'data', 'merci.json'), encoding='utf-8'))


def f0(v):
    return format(round(v), ',').replace(',', '.')


def f1(v):
    return ('%.1f' % v).replace('.', ',')


rif = [t for t in D['tipi'] if t['n'].startswith('rifiuti')][0]
righe = [
    ('t-mappa', '<strong>%s</strong> furgoni e camion entrano a Milano in un giorno feriale del 2016.' % f0(D['tot'])),
    ('t-mucchi', '<strong>%s%%</strong> parte da una zona a meno di 40 km dal centro (2016).' % f0(100 * D['entro40'] / D['tot'])),
    ('t-classi', '<strong>%s%%</strong> sono furgoni fino a 3,5 tonnellate (2016).' % f0(100 * D['classi'][0] / D['tot'])),
    ('t-cosa', '<strong>%s milioni di tonnellate</strong> di rifiuti e materie da riciclo scaricate in un anno in provincia (media 2023-2025).' % f1(rif['m'] / 1000)),
    ('t-forbice', '<strong>%s milioni di tonnellate</strong> scaricate dai camion in provincia di Milano nel 2025.' % f1(D['sca'][-1] / 1000)),
    ('t-europa', '<strong>%dª</strong> provincia d’Europa su %s per merci scaricate nel 2025.' % (D['eu_posto'], f0(D['eu_n']))),
]
tab = ''.join('<tr><td>%dª %s</td><td>%s</td></tr>' % (r[0], r[1], f1(r[2] / 1000)) for r in D['eu'])
statico = ('<div class="statico"><ul>' + ''.join('<li><a href="#%s">%s</a></li>' % r for r in righe) + '</ul>'
           '<table><tr><th>Provincia</th><th>Milioni di t scaricate, 2025</th></tr>' + tab + '</table>'
           '<p>I grafici richiedono JavaScript.</p></div>')
h = S('pagina.html')
for k, v in (('{{CSS}}', S('stile.css')), ('{{TIPJS}}', S('tip.js')), ('{{GRAFICI}}', S('grafici.js')), ('{{STATICO}}', statico)):
    h = h.replace(k, v)
open(os.path.join(Q, 'index.html'), 'w', encoding='utf-8', newline='\n').write(h)
print('index.html', len(h.encode('utf-8')), 'byte')
for r in righe:
    print(' -', r[1])
