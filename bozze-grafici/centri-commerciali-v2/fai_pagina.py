"""Monta bozze-grafici/centri-commerciali-v2/index.html da src/ (pagina.html, stile.css, tip.js, grafici.js)
e scrive il riassunto per chi non ha JavaScript, calcolato dal file dei dati.
Prima rifare i dati: python -I -X utf8 centri-commerciali/scripts/fai_dati.py
Uso: python -I -X utf8 bozze-grafici/centri-commerciali-v2/fai_pagina.py"""
import json, os, html
Q = os.path.dirname(os.path.abspath(__file__))
S = lambda n: open(os.path.join(Q, 'src', n), encoding='utf-8').read()
J = json.load(open(os.path.join(Q, 'data', 'centri.json'), encoding='utf-8'))
M, E = J['meta'], html.escape
n = lambda v: '{:,}'.format(v).replace(',', '.')
d = lambda v: ('%.1f' % v).replace('.', ',')
righe = [
    '<strong>%s volte</strong>: i metri quadri dei grandi negozi aperti fuori Milano (%s) rispetto a quelli in città (%s).' % (d(M['rapporto']), n(M['ap_fuori']), n(M['ap_milano'])),
    '<strong>%s%%</strong> dei metri quadri aperti sta tra 5 e 15 km dal Duomo.' % d(M['quota_5_15']),
    '<strong>%d</strong> strutture dell’elenco regionale mai aperte.' % M['n_carta'],
    '<strong>%s m²</strong> autorizzati e mai aperti, su %s.' % (n(M['mq_carta']), n(M['mq_tot'])),
]
tab = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (E(s['nome']), E(s['comune']), n(s['mq']), 'mai aperta' if s['stato'] == 'carta' else s['stato'])
              for s in J['strutture'][:20])
statico = ('<div class="statico"><ul>' + ''.join('<li>%s</li>' % r for r in righe) + '</ul>'
           '<table><tr><th>Le venti più grandi</th><th>Comune</th><th>m²</th><th>Stato</th></tr>' + tab + '</table>'
           '<p>I grafici richiedono JavaScript.</p></div>')
h = S('pagina.html')
for k, v in (('{{CSS}}', S('stile.css')), ('{{TIPJS}}', S('tip.js')), ('{{GRAFICI}}', S('grafici.js')), ('{{STATICO}}', statico),
             ('{{N_OSM}}', str(M['n_osm'])), ('{{N_TOT}}', str(M['n_tot'])), ('{{N_MANO}}', str(M['n_tot'] - M['n_osm'])),
             ('{{RAP}}', d(M['rapporto'])), ('{{RAP_D}}', d(M['rapporto_con_dubbie'])), ('{{Q}}', d(M['quota_5_15'])), ('{{Q_D}}', d(M['quota_5_15_con_dubbie']))):
    h = h.replace(k, v)
assert '{{' not in h.split('<script')[0], 'segnaposto rimasto'
open(os.path.join(Q, 'index.html'), 'w', encoding='utf-8').write(h)
print('index.html', len(h.encode('utf-8')), 'byte')
