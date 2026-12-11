"""Sostituzione del grafico «Chi c'è al momento del voto» (#ch-pres, 59 barre una sotto l'altra) nella pagina In aula (aula),
giro opus-5 del 11/12/2026, prototipo j01 (_idee/giro_2026-12-10/grafici-opus-5/prototipi/j01-presenti-in-aula.html):
uno sciame di pallini, uno per consigliere, su un solo asse 0-100, in due righe (eletti con Sala in blu, opposizione in arancio, i colori della pagina), con la mediana.
Parte dalla pagina pubblicata ATTUALE docs/aula/index.html (SOLA LETTURA). Nessun dato nuovo: usa CO e RP, gia' caricati (docs/aula/data/aula.json, chiavi cons e rp).
Il nome si trova toccando un pallino (riquadro) e, da li', il bottone «Apri la sua scheda» riempie la ricerca gia' presente nella pagina («Il tuo consigliere»).
Scrive bozze-grafici/fonti-dicembre/capitoli/aula/index.html (da copiare in docs/aula/index.html) e l'anteprima docs/anteprima/fc-aula/.
Riprende da dove e' arrivato: riserva5_aula.json (altezze misurate con strumenti.py altezze) se esiste.
Uso: python -I -X utf8 fai_aula.py"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'aula'
JS = open(os.path.join(QUI, 'cap_aula.js'), encoding='utf-8').read() + '\n'
h = leggi(PAG)
assert "function presenze(){" in h and 'var CERCA_' not in h, 'la pagina pubblicata dovrebbe avere ancora le 59 barre'
# 1) la funzione presenze() (e il suo commento) viene tolta e sostituita
a = h.index("/* ---------- 1. presenze al voto: barre ---------- */")
b = h.index('/* ---------- 2. voti diversi dal gruppo ---------- */')
assert a < b and h.count('function presenze(){') == 1
h = h[:a] + JS + '\n' + h[b:]
# 2) ricerca gia' presente: il bottone del pallino la riempie
h = sost(h, "  q.value='Monguzzi';vai();q.value='';", "  CERCA_=function(c){q.value=c.cg;carta(c);$('sugg').innerHTML=''};\n  q.value='Monguzzi';vai();q.value='';")
# 3) testi sopra il grafico
h = sost(h, 'Per ogni consigliere, su 100 votazioni mentre era in carica, quante volte era in aula. Tratteggio: la mediana, il consigliere tipo che sta a metà.',
         'Un pallino per consigliere: su 100 votazioni mentre era in carica, quante volte era in aula. La riga nera è la mediana, il consigliere tipo che sta a metà del suo gruppo. Tocca un pallino per il nome e i numeri.')
h = sost(h, '<div class="ch" id="ch-pres" role="img" aria-label="Barre: per ogni consigliere comunale, la quota di votazioni sulle delibere in cui era in aula, dal 2021 al 2026"></div>',
         '<div class="ch" id="ch-pres" role="img" aria-label="Sciame di pallini: per ogni consigliere comunale, la quota di votazioni sulle delibere in cui era in aula dal 2021 al 2026; mediana 83 su 100 per gli eletti con Sala, 37 per l’opposizione"></div>\n'
         '  <p class="note sc" id="sc-pres" hidden></p>')
# 4) elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-pres">Al voto delle delibere gli eletti con Sala sono in aula molto più spesso dell’opposizione</a></li>',
         '<li><a href="#t-pres">Al voto delle delibere il consigliere tipo eletto con Sala è in aula 83 volte su 100, quello di opposizione 37</a></li>')
# 5) stile del bottone sotto il grafico
CSS = '.note.sc{border-left:5px solid var(--ink);background:var(--soft);padding:8px 10px}.note.sc button.piu{margin:8px 0 0;min-height:44px}\n'
h = sost(h, '</style>\n<script src="../menu.js" defer>', CSS + '</style>\n<script src="../menu.js" defer>')
# 6) spazio riservato: si aggiorna l'altezza del riquadro del grafico (misurata)
RJ = os.path.join(QUI, 'riserva5_aula.json')
if os.path.exists(RJ):
    R_ = json.load(open(RJ, encoding='utf-8'))
    for k, w in (('375', 0), ('1000', 1)):
        for i, v in R_[k].items():
            pat = re.compile(r'(#%s:not\(:has\(\*\)\)\{min-height:)\d+(px\})' % re.escape(i))
            ms = list(pat.finditer(h))
            assert len(ms) == 2, (i, len(ms))
            m = ms[w]; h = h[:m.start()] + m.group(1) + str(v) + m.group(2) + h[m.end():]
scrivi(PAG, h)
