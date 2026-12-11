"""Sostituzione del grafico «Ogni monopattino fa 2,1 noleggi al giorno» (#ch-punti, pallini collegati su due assi a salti di moltiplicazione)
nella pagina Monopattini, scooter e auto in condivisione (sharing), giro opus-5 del 11/12/2026, prototipo j06
(_idee/giro_2026-12-10/grafici-opus-5/prototipi/j06-quante-volte-esce-un-mezzo.html): quattro piccoli grafici uguali, uno per mezzo,
con una sola misura (noleggi al giorno per ogni mezzo in strada, 2020-2025), stessa scala da 0 a 4, riga tratteggiata a «un noleggio al giorno».
Parte dalla pagina pubblicata ATTUALE docs/sharing/index.html (SOLA LETTURA). Nessun dato nuovo: usa D.traccia e D.mezzi25 (docs/sharing/data/riepilogo.json).
Scrive bozze-grafici/fonti-dicembre/capitoli/sharing/index.html (da copiare in docs/sharing/index.html) e l'anteprima docs/anteprima/fc-sharing/.
Riprende da dove e' arrivato: riserva5_sharing.json (altezze misurate con opus5-e/misura_riserva.py) se esiste.
Uso: python -I -X utf8 fai_sharing.py"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'sharing'
JS = open(os.path.join(QUI, 'cap_sharing.js'), encoding='utf-8').read() + '\n'
h = leggi(PAG)
assert 'function punti(){' in h and 'class="pns"' not in h, 'la pagina pubblicata dovrebbe avere ancora il grafico a due assi'
# 1) la funzione punti() (e il suo commento) viene tolta e sostituita
a = h.index("/* ---------- 3. pallini collegati 2020 -> 2025 ---------- */")
b = h.index('/* ---------- 4. barre: chilometri ---------- */')
assert a < b and h.count('function punti(){') == 1
h = h[:a] + JS + '\n' + h[b:]
# 2) testi sopra il grafico: sottotitolo, legenda, descrizione
i = h.index('<p class="sub">Per ogni tipo di mezzo, dal 2020 (pallino vuoto)'); j = h.index('</p>', i) + 4
h = h[:i] + ('<p class="sub">Noleggi in un giorno medio per ogni mezzo in strada, dal 2020 al 2025. Stessa scala nei quattro grafici; la riga tratteggiata è «un noleggio al giorno». '
             'Sotto ogni grafico, quanti mezzi c’erano in strada. Tocca un punto per i numeri. Per le auto sono contate solo quelle libere.</p>') + h[j:]
i = h.index('<div class="lg"><span><i class="dot" style="background:#fff;border:2px solid var(--ink)"></i>2020</span>'); j = h.index('</div>', i) + 6
h = h[:i] + '<div class="lg"><span><i class="ln" style="background:none;height:0;border-radius:0;border-top:2px dashed var(--mut)"></i>un noleggio al giorno per mezzo</span></div>' + h[j:]
h = sost(h, 'aria-label="Pallini collegati: mezzi in strada e noleggi al giorno per tipo di mezzo, dal 2020 al 2025"',
         'aria-label="Quattro piccoli grafici a linea sulla stessa scala: noleggi al giorno per ogni mezzo in strada dal 2020 al 2025, per monopattini, auto libere, scooter e bici; i monopattini passano da 1,1 a 2,1"')
# 3) elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-punti">Ogni monopattino fa 2,1 noleggi al giorno, più del doppio di ogni bici (0,95): dal 2020 i monopattini sono 1,6 volte di più, i loro noleggi 3,0 volte</a></li>',
         '<li><a href="#t-punti">Un monopattino in condivisione esce 2,1 volte al giorno, quasi il doppio del 2020. Una bici, meno di una</a></li>')
# 4) stile dei quattro pannelli
CSS = ('.pns{display:grid;margin-bottom:8px}.pn{border-top:5px solid var(--c);padding-top:6px;min-width:0}.pn h4{margin:0;font-size:1rem;font-weight:750}'
       '.pn .pm{margin:2px 0 0;font-size:.82rem;line-height:1.3;color:var(--mut)}.pn .pm b{color:var(--ink)}.pn svg{margin-top:4px}\n')
h = sost(h, '</style><script src="../menu.js" defer>', CSS + '</style><script src="../menu.js" defer>')
# 5) spazio riservato (altezza misurata)
RJ = os.path.join(QUI, 'riserva5_sharing.json')
if os.path.exists(RJ):
    R_ = json.load(open(RJ, encoding='utf-8'))
    for k, w in (('375', 0), ('1000', 1)):
        for i_, v in R_[k].items():
            pat = re.compile(r'(#%s:not\(:has\(\*\)\)\{min-height:)\d+(px\})' % re.escape(i_))
            ms = list(pat.finditer(h))
            assert len(ms) == 2, (i_, len(ms))
            m = ms[w]; h = h[:m.start()] + m.group(1) + str(v) + m.group(2) + h[m.end():]
scrivi(PAG, h)
