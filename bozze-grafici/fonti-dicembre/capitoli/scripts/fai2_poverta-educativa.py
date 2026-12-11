"""Pagina Povertà educativa: SOSTITUZIONE del grafico a sette linee («Milano è ferma a 82,1 alunni su 100 a tempo pieno da dieci anni», #ch-tp)
con il prototipo j05 «Dal 2015 il tempo pieno è salito in 13 grandi città su 14. Non a Milano» (_idee/giro_2026-12-10/grafici-opus-5/prototipi/j05-*):
una freccia per città dal 2015/16 al 2024/25, Milano pallino rosso, Italia freccia nera. In più: le due mappe dei quartieri passano dal giallo-verde alla scala di blu del sito.
Dati: solo docs/poverta-educativa/data/dati.json (tp14: [citta, tot 2024, statali 2024, paritarie 2024, tot 2015, alunni]); nessun file nuovo.
Numeri del titolo bloccati con assert qui sotto (verificati anche sul CSV tempo_pieno_primaria_citta_serie.csv, righe «totale»).
Parte da docs/poverta-educativa/index.html (sola lettura), scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/poverta-educativa/ e l'anteprima docs/anteprima/fc-poverta-educativa/.
Uso: python -I -X utf8 fai2_poverta-educativa.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
QUI = os.path.dirname(os.path.abspath(__file__))
P = 'poverta-educativa'
HTML = open(os.path.join(QUI, 'cap2_poverta-educativa.html'), encoding='utf-8').read().strip() + '\n'
JS = open(os.path.join(QUI, 'cap2_poverta-educativa.js'), encoding='utf-8').read() + '\n'
RF = os.path.join(QUI, 'riserva2_poverta-educativa.txt')
RISERVA = open(RF, encoding='utf-8').read().strip() if os.path.exists(RF) else ''

# ---- i numeri del titolo, dai dati della pagina
D = json.load(open(os.path.join(_patch.R, 'docs', P, 'data', 'dati.json'), encoding='utf-8'))
cit = [r for r in D['tp14'] if r[0] != 'Italia']
sale = [r[0] for r in cit if r[1] - r[4] > 1]
mi = [r for r in cit if r[0] == 'Milano'][0]; fi = [r for r in cit if r[0] == 'Firenze'][0]
assert len(cit) == 14 and len(sale) == 13 and 'Milano' not in sale, (len(cit), sale)
assert (mi[4], mi[1]) == (82.2, 82.1) and fi[1] > mi[1] and round(mi[2]) == 97
TITOLO = 'Dal 2015 il tempo pieno è salito in 13 grandi città su 14. Non a Milano, ferma a 82 alunni su 100'

h = leggi(P)
assert 'frecceTP' not in h
# 1. il riquadro intero del vecchio grafico
i = h.index('<div class="fig">\n  <h3 id="t-tp"></h3>')
j = h.index('</div>\n', h.index('<p class="src">', i)) + len('</div>\n')
assert h[i:j].count('id="ch-tp"') == 1 and h[i:j].count('<div class="fig">') == 1
h = h[:i] + HTML + h[j:]
# 2. il disegno: via le sette linee, dentro le frecce
a = h.index('/* ---------- linee: tempo pieno nel tempo ---------- */')
b = h.index('/* ---------- pallini collegati ---------- */')
assert 'function lineTP()' in h[a:b] and 'TPC' in h[a:b]
h = h[:a] + JS + '\n' + h[b:]
h = sost(h, 'draw(lineTP);', 'draw(frecceTP);')
# 3. elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-tp">Milano è ferma a 82,1 alunni su 100 a tempo pieno da dieci anni, mentre l’Italia è passata da 34,1 a 42,5</a></li>',
         '<li><a href="#t-tp">%s</a></li>' % TITOLO)
# 4. le due mappe dei quartieri: dal giallo-verde alla scala di blu del sito
h = sost(h, "var RAMP=[{col:'#FFD500',txt:C.ink},{col:'#8DC63F',txt:C.ink},{col:'#00A651',txt:'#fff'},{col:'#00693E',txt:'#fff'}];",
         "var RAMP=[{col:'#cfe2f3',txt:C.ink},{col:'#8fbbe3',txt:C.ink},{col:'#1d64a8',txt:'#fff'},{col:'#0b3a6f',txt:'#fff'}];")
# 5. limiti dei dati: la freccia guarda solo due anni
h = sost(h, "non dice quante ore in più, né la qualità. Gli alunni sono contati nella scuola",
         "non dice quante ore in più, né la qualità. Le frecce confrontano solo il 2015/16 e il 2024/25: gli anni in mezzo non si vedono (a Milano il valore più alto è l’83,4% del 2018/19). Gli alunni sono contati nella scuola")
# 6. spazio riservato (il riquadro nuovo è più alto delle sette linee)
h = sost(h, '#ch-tp:not(:has(*)){min-height:300px}', '#ch-tp:not(:has(*)){min-height:443px}', 2)
if RISERVA:
    h = sost(h, '</style><!--/riserva-->', RISERVA + '</style><!--/riserva-->')
scrivi(P, h)
