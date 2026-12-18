"""Frecce su un asse (k10) al posto dei quadrati annidati #ch-pesi e del cursore degli anni, nella pagina Economia.
Dati: nessun file nuovo, usa docs/economia/data/riepilogo.json (pesi, quota, per_occupato), Eurostat riuso libero con citazione.
Il salto del PIL 2007-2008 (nota 1 della pagina) e' mostrato: tratteggio 2000-2008 e pallino 1 (il prototipo lo ignorava).
Parte da docs/economia/index.html (sola lettura) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/economia/.
Uso: python -I -X utf8 fai_economia.py"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
QUI = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(QUI, 'cap_economia.js'), encoding='utf-8').read()
RISERVA = open(os.path.join(QUI, 'riserva_economia.txt'), encoding='utf-8').read().strip() if os.path.exists(os.path.join(QUI, 'riserva_economia.txt')) else ''
d = json.load(open(os.path.join(_patch.R, 'docs', 'economia', 'data', 'riepilogo.json'), encoding='utf-8'))
p = d['pesi']['2023']
assert (p['abitanti'], p['occupati'], p['pil']) == (5.49, 8.16, 10.76) and round(d['quota']['quota'][0], 2) == 8.76 and round(d['quota']['quota'][8], 2) == 9.56
def f1(x): return ('%.1f' % x).replace('.', ',')
def il(s): return 'l’' if re.match(r'^(8|11|18)', s) else 'il '
TITOLO = 'Milano ha %s%s%% degli abitanti d’Italia, ma %s%s%% degli occupati e %s%s%% del PIL' % (il(f1(p['abitanti'])), f1(p['abitanti']), il(f1(p['occupati'])), f1(p['occupati']), il(f1(p['pil'])), f1(p['pil']))
h = leggi('economia')
h = sost(h, '<li><a href="#t-pesi">La quota di Milano sul PIL italiano è quasi il doppio di quella sugli abitanti</a></li>', '<li><a href="#t-pesi">%s</a></li>' % TITOLO)
vecchio = h[h.index('  <p class="sub">Il quadrato grande è tutta l\'Italia'):h.index('  <p class="note" id="nn-pesi"></p>')]
assert 'say-pesi' in vecchio and 'in-pesi' in vecchio and vecchio.count('<div class="ch" id="ch-pesi"') == 1
nuovo = ('  <p class="sub">Quota della città metropolitana di Milano sul totale dell’Italia. Il pallino bianco è il 2000, la tacca il 2008, il pallino rosso il 2023. Tocca una riga.</p>\n'
         '  <div class="lg" id="lg-pesi"></div>\n'
         '  <div class="ch" id="ch-pesi" role="img" aria-label="Frecce su un asse"></div>\n')
h = h.replace(vecchio, nuovo)
h = sost(h, '<p id="pp-pesi"></p></div></details>\n  <p class="src">Fonte: Eurostat, popolazione, occupati e PIL per provincia (licenza: riuso libero con citazione). Gli occupati sono contati dove si lavora, non dove si abita.</p>',
 '<p id="pp-pesi"></p></div></details>\n  <p class="src">Fonte: Eurostat, popolazione, occupati e PIL per provincia (licenza: riuso libero con citazione). Gli occupati sono contati dove si lavora, non dove si abita.</p>\n'
 '  <details style="margin-top:.4em"><summary style="font-weight:700;padding:8px 0;min-height:44px">Tabella dei dati</summary><div class="in"><div style="max-height:380px;overflow:auto"><table class="tb" id="tab-pesi"></table></div></div></details>')
a0 = h.index('function pesi(){'); b0 = h.index("$('in-pesi').addEventListener('input',function(){SEL.pesi=+this.value;pesi()});\n")
h = h[:a0] + JS.rstrip('\n') + '\n' + h[b0 + len("$('in-pesi').addEventListener('input',function(){SEL.pesi=+this.value;pesi()});\n"):]
assert 'in-pesi' not in h and 'yr-pesi' not in h and 'say-pesi' not in h
CSS = ('.ch svg g[tabindex]:focus{outline:none}.ch svg g[tabindex]:focus-visible{outline:2px solid #0b0d12;outline-offset:2px}'
       'table.tb{border-collapse:collapse;width:100%;font-size:.88rem;margin:.4em 0 0}table.tb th,table.tb td{padding:4px 4px;border-bottom:1px solid var(--grid);text-align:right;font-variant-numeric:tabular-nums}'
       'table.tb th{color:var(--mut);font-weight:600;font-size:.8rem}table.tb th:first-child,table.tb td:first-child{text-align:left}')
h = sost(h, '.tip{position:absolute', CSS + '.tip{position:absolute')
if RISERVA:
    h = sost(h, '</style><!--/riserva-->', RISERVA + '</style><!--/riserva-->')
scrivi('economia', h)
