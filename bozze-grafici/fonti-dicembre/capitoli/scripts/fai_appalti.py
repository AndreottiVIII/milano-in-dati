"""SOSTITUZIONE nella pagina Appalti: «Il quadro: quattro controlli» (#ch-rc, quattro barre separate su scala doppia con il glossario sopra) diventa UN grafico:
quattro righe sullo stesso asse, pallino rosso di Milano con tutti i dati e freccia fino al valore senza il caso piu' pesante (prototipo j04, giro grafici-opus-5).
Nessun dato nuovo: usa riepilogo.json, gia' letto dalla pagina (stessa funzione controlli()). Nessun nome di impresa.
Parte da docs/appalti/index.html ATTUALE (sola lettura). Scrive bozze-grafici/fonti-dicembre/capitoli/appalti/index.html + l'anteprima docs/anteprima/fc-appalti/.
Uso: python -I -X utf8 fai_appalti.py"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'appalti'
HTML = open(os.path.join(QUI, 'cap_appalti.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_appalti.js'), encoding='utf-8').read()
RIS = os.path.join(QUI, 'riserva_appalti.txt')
h = leggi(PAG)
assert 'id="lg-rc"' not in h, 'il grafico nuovo e gia nella pagina'
# 1. il riquadro vecchio (titolo, sottotitolo, glossario, barre, fonte) -> riquadro nuovo
a = h.index('<div class="fig">\n  <h3 id="t-rc">'); b = h.index('\n<!-- ============ 1 senza gara')
assert 'ch-rc' in h[a:b] and h[a:b].count('<div class="fig"') == 1
h = h[:a] + HTML.rstrip('\n') + '\n' + h[b:]
# 2. frase di introduzione della sezione
h = sost(h, '<p class="note">Per ogni controllo si confronta Milano con l’atteso. <b>1× vuol dire «come l’atteso»</b>: più la barra si allunga oltre 1×, più il caso merita un’occhiata agli atti. Spesso, però, c’è un solo caso grande che spiega quasi tutto: il cerchio vuoto mostra il controllo senza quel caso.</p>',
         '<p class="note">Per ogni controllo si confronta Milano con l’atteso: <b>la riga nera è «come l’atteso»</b>. Più il pallino rosso sta a destra della riga, più il caso merita un’occhiata agli atti. Spesso, però, c’è un solo caso grande che spiega quasi tutto: il cerchio vuoto mostra il controllo senza quel caso.</p>')
# 3. elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-rc">Quattro controlli su Milano: due sembrano alti, ma togliendo un solo caso scendono vicino all’atteso o sotto</a></li>',
         '<li><a href="#t-rc">Due controlli su quattro mettono Milano nettamente sopra l’atteso. Togliendo un solo caso, tornano vicini o sotto</a></li>')
# 4. disegno: la funzione vecchia (barre) -> funzione nuova
a = h.index('/* ---------- i quattro controlli: barre su scala doppia a ogni tacca ---------- */'); b = h.index('/* ---------- tabella ---------- */')
assert 'function quadranti()' in h[a:b]
h = h[:a] + JS + '\n' + h[b:]
# 5. limiti e metodo
h = sost(h, "   '<b>Un’anomalia non è una prova.</b>", "   '<b>«Senza il caso più pesante» è una scelta nostra.</b> Nel grafico dei quattro controlli togliamo il caso che pesa di più (ARIA, i cinque enti più alti, un operatore della fibra ottica) per mostrare quanto il risultato dipende da lui. Non è un giudizio sul caso tolto: togliendone un altro i numeri cambierebbero, e per questo mostriamo sempre tutti e due i valori.',\n   '<b>Un’anomalia non è una prova.</b>")
ancora = "   'La <b>quota attesa</b> è la quota nazionale per lo stesso tipo di appalto, importo, procedura e tipo di ente, applicata agli affidamenti o ai lotti dell’ente o della città.',\n"
h = dopo(h, ancora, "   '<b>I quattro controlli.</b> Per ciascuno si divide la quota di Milano per quella attesa (per il PNRR, per la quota dell’Italia) e si disegna il risultato su un asse che raddoppia a ogni tacca. Il pallino vuoto rifà lo stesso conto togliendo un solo caso: ARIA per le gare con un solo offerente, i cinque enti con la quota più alta per la soglia, l’operatore della fibra ottica per il PNRR. I lavori dell’operatore sono contati sul totale dei lavori PNRR di Milano città.',\n")
# 6. spazio riservato (misurato)
if os.path.exists(RIS):
    r = open(RIS, encoding='utf-8').read()
    n = re.findall(r'#ch-rc:not\(:has\(\*\)\)\{min-height:(\d+)px\}#nt-rc:not\(:has\(\*\)\)\{min-height:(\d+)px\}', r); assert len(n) == 2
    it = iter(n)
    def rep(m):
        a_, b_ = next(it)
        return '#ch-rc:not(:has(*)){min-height:%spx}#nt-rc:not(:has(*)){min-height:%spx}' % (a_, b_)
    h, k = re.subn(r'#ch-rc:not\(:has\(\*\)\)\{min-height:\d+px\}', rep, h); assert k == 2
scrivi(PAG, h)
