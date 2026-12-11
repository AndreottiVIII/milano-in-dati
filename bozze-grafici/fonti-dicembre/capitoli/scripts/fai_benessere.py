"""Pagina Il benessere di Milano: il grafico «profilo» (#ch-c: pallino di Milano contro la città di mezzo, verde se meglio e rosso se peggio)
diventa una striscia per tema con le 14 città metropolitane in blu e Milano in rosso, il posto a destra (prototipo j02 di opus-5).
Dati: nessun file nuovo, usa docs/benessere/data/v2_dati.json (chiave «citta»).
Parte da docs/benessere/index.html (sola lettura) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/benessere/. Si può rilanciare.
Uso: python -I -X utf8 fai_benessere.py"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
QUI = os.path.dirname(os.path.abspath(__file__))
HTML = open(os.path.join(QUI, 'cap_benessere.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_benessere.js'), encoding='utf-8').read()

# titolo calcolato dai dati (uguale a quello che scrive il JavaScript, per l'elenco di chi non ha JavaScript)
V = json.load(open(os.path.join(_patch.R, 'docs', 'benessere', 'data', 'v2_dati.json'), encoding='utf-8'))
C = V['citta']; nd = len(V['domini'])
rk = []
for i in range(nd):
    mi = [c['d'][i] for c in C if c['n'] == 'Milano'][0]
    rk.append(1 + sum(1 for c in C if c['d'][i] > mi))
pri = sum(r == 1 for r in rk); sec = sum(r == 2 for r in rk); amb = rk[V['domini'].index('Ambiente')]
assert pri == 0 and sec == 5 and amb == 13 and len(C) == 14 and nd == 11, (pri, sec, amb)
TITOLO = 'Milano non è mai la prima delle 14 grandi città: è seconda in %d temi su %d, e penultima per l’ambiente' % (sec, nd)

h = leggi('benessere')
# 1. testo, legenda e riquadro del grafico
a = h.index('  <p class="sub">Una riga per tema: più il pallino')
fine = 'tra le 14"></div>\n'
b = h.index(fine, a) + len(fine)
assert h.count('<p class="sub">Una riga per tema') == 1
h = h[:a] + HTML + h[b:]
# 2. il codice del grafico vecchio (optC) lascia il posto al nuovo
a = h.index('/* Profilo: un pallino per tema su assi orizzontali */')
b = h.index('function rankDom(di)')
h = h[:a] + JS + h[b:]
# 3. titolo
h = sost(h, "  $('t-firma').textContent='Il profilo di Milano: meglio in '+SHORT[bi].toLowerCase()+' ('+f0(mi0.d[bi])+' su 100), peggio in '+SHORT[wi].toLowerCase()+' ('+f0(mi0.d[wi])+')';",
         "  $('t-firma').textContent=bnTitolo(bnRighe());")
# 4. elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-firma">Il profilo di Milano: meglio in benessere economico (97 su 100), peggio in ambiente (30)</a></li>',
         '<li><a href="#t-firma">%s</a></li>' % TITOLO)
# 5. spazio tenuto libero (altezza del grafico: 26 + righe + 26)
h = sost(h, '#ch-c:not(:has(*)){min-height:538px}', '#ch-c:not(:has(*)){min-height:558px}')
h = sost(h, '#ch-c:not(:has(*)){min-height:406px}', '#ch-c:not(:has(*)){min-height:492px}')
scrivi('benessere', h)
print('titolo:', TITOLO)
