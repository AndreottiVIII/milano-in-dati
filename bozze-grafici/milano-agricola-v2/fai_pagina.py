"""Monta bozze-grafici/milano-agricola-v2/index.html da src/ (pagina.html, stile.css, tip.js, grafici.js)
e scrive il riassunto per chi non ha JavaScript, calcolato dal file dei dati.
Prima rifare i dati: python -I -X utf8 milano-agricola/scripts/prepara.py
Uso: python -I -X utf8 bozze-grafici/milano-agricola-v2/fai_pagina.py"""
import json, os, html

Q = os.path.dirname(os.path.abspath(__file__))


def S(n):
    with open(os.path.join(Q, 'src', n), encoding='utf-8') as f:
        return f.read()


with open(os.path.join(Q, 'data', 'agricola.json'), encoding='utf-8') as f:
    J = json.load(f)


def f0(v):
    return format(int(round(v)), ',d').replace(',', '.')


anno, I, L = J['anni'][-1], J['istat'], J['comuni']['lista']
sc = next(c for c in L if c['n'] == 'San Colombano al Lambro')
k24, k23 = I['anni'].index(2024), I['anni'].index(2023)
righe = [
    '<strong>%s ettari</strong> di riso dentro il comune di Milano nel %d.' % (f0(J['riso_mi'][-1]), anno),
    '<strong>%s metri quadri</strong> di vigna dichiarata dentro il comune.' % f0(J['vigna']['m2']),
    '<strong>%d°</strong> posto di Milano tra i %d comuni del riso della città metropolitana.' % (J['comuni']['posto_milano'], J['comuni']['con_riso']),
    '<strong>%d%%</strong> delle vigne della città metropolitana sta a San Colombano al Lambro.' % round(100 * sc['v'] / J['vite_cm'][-1]),
    '<strong>%d%%</strong> di ettari di vigna dal %d al %d.' % (round(100 * (J['vite_cm'][-1] / J['vite_cm'][0] - 1)), J['anni'][0], anno),
    '<strong>%d%%</strong> l’uva da vino raccolta nel 2024 rispetto al 2023 (ISTAT).' % round(100 * (I['uva_q'][k24] / I['uva_q'][k23] - 1)),
]
tab = ''.join('<tr><td>%d</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (a, f0(J['riso_cm'][i]), f0(J['riso_mi'][i]), f0(J['vite_cm'][i]))
              for i, a in enumerate(J['anni']))
statico = ('<div class="statico"><ul>' + ''.join('<li>%s</li>' % r for r in righe) + '</ul>'
           '<table><tr><th>Anno</th><th>Riso, città metropolitana (ettari)</th><th>Riso a Milano</th><th>Vigne, città metropolitana</th></tr>' + tab + '</table>'
           '<p>I grafici richiedono JavaScript.</p></div>')
h = S('pagina.html')
for k, v in (('{{CSS}}', S('stile.css')), ('{{TIPJS}}', S('tip.js')), ('{{GRAFICI}}', S('grafici.js')), ('{{STATICO}}', statico)):
    h = h.replace(k, v)
with open(os.path.join(Q, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(h)
print('index.html', len(h.encode('utf-8')), 'byte')
for r in righe:
    print(' -', r)
