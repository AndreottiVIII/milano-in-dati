"""Tiene solo l'opzione A del grafico firma (scelta di Davide, 9/12/2026): toglie le opzioni B e C dalla bozza
bozze-grafici/felicita-v2/index.html, le loro chiamate e i riferimenti alla mappa (Wikidata, confini). Ogni pezzo deve esserci una volta sola."""
import os, re
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(R, 'bozze-grafici', 'felicita-v2', 'index.html')
h = open(F, encoding='utf-8').read()

def sost(h, a, b):
    assert h.count(a) == 1, (h.count(a), a[:80])
    return h.replace(a, b)

# HTML: etichetta "Opzione A" e blocchi B e C
h = sost(h, '<div class="opz">Opzione A</div>\n', '')
i = h.index('<div class="opz">Opzione B</div>'); j = h.index('<!-- ============ 2 ============ -->')
h = h[:i] + h[j:]
# disegno
h = sost(h, 'draw(optA);draw(optB);draw(optC);', 'draw(optA);')
# testi di B e C
for k in ("$('t-b')", "$('lg-b')", "$('nn-b')", "$('t-c')", "$('nn-c')"):
    m = re.search(r"\n  " + re.escape(k) + r"[^\n]*", h); assert m, k
    h = h[:m.start()] + h[m.end():]
# funzioni B e C (dal commento B fino al commento successivo dopo C)
i = h.index('/* ---------- Opzione B: 27 piccoli istogrammi ---------- */')
j = h.index('/* ----------', h.index('function optC(){'))
h = h[:i] + h[j:]
# dati della mappa non piu' usati
h = sost(h, "Promise.all([getJ(DATA+'felicita.json'),getJ(DATA+'italia.json')]).then(function(r){\n  D=r[0];IT=r[1];",
         "Promise.all([getJ(DATA+'felicita.json')]).then(function(r){\n  D=r[0];")
h = sost(h, ' Confini d’Italia: ISTAT, limiti amministrativi, semplificati, CC BY 4.0. Posizione delle città: Wikidata, CC0.', '')
m = re.search(r"\n    'Mappa: confini d’Italia[^\n]*", h); assert m
h = h[:m.start()] + h[m.end():]
for w in ('optB','optC','Wikidata',"'ch-b'","'ch-c'",'"ch-b"','"ch-c"'):
    assert w not in h, (w, h[h.find(w)-120:h.find(w)+60])
open(F, 'w', encoding='utf-8', newline='\n').write(h)
print('ok', len(h))
