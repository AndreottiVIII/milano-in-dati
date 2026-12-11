"""SOSTITUZIONE nella pagina Eta' dei palazzi (palazzi), giro opus-5 del 11/12/2026, prototipo j11 «Negli anni Sessanta a Milano nascevano 17 mila case l'anno»
(_idee/giro_2026-12-10/grafici-opus-5/prototipi/j11-*): i due grafici di fila in nove colori viola-verde-giallo (#ch-cento, barre «su 100», e #ch-boom, colonne
larghe quanto le epoche) diventano UN grafico in due piani con lo stesso asse degli anni (palazzi sopra, case sotto), in un solo blu, boom 1946-1970 in blu scuro.
Parte da docs/palazzi/index.html ATTUALE (SOLA LETTURA); la funzione asseCase() resta perche' serve alla scheda del quartiere.
Nessun dato nuovo: usa D.citta di docs/palazzi/data/riepilogo.json (per_epoca, abitazioni_per_epoca).
Scrive bozze-grafici/fonti-dicembre/capitoli/palazzi/index.html (da copiare in docs/palazzi/index.html) e l'anteprima docs/anteprima/fc-palazzi/.
Si rilancia sempre da capo. Uso: python -I -X utf8 fai_palazzi.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
PAG = 'palazzi'
HTML = open(os.path.join(QUI, 'cap_palazzi.html'), encoding='utf-8').read().rstrip('\n') + '\n'
JS = open(os.path.join(QUI, 'cap_palazzi.js'), encoding='utf-8').read()

# --- numeri del titolo ricalcolati dai file di dati
Rj = json.load(open(os.path.join(_patch.R, 'docs', PAG, 'data', 'riepilogo.json'), encoding='utf-8'))['citta']
pe, ab = Rj['per_epoca'], Rj['abitazioni_per_epoca']
yrs = [27, 15, 10, 10, 10, 10, 5, 6]
c60, c30, c90 = ab[3] / 10, ab[1] / 27, ab[6] / 10
assert round(c60) == 17163 and round(c60 / c30, 1) == 4.8 and round(c60 / c90, 1) == 11.7 and Rj['edifici_4670_pct'] == 47.6
assert round(ab[3] / pe[3], 1) == 20.1 and round(ab[1] / pe[1], 1) == 9.6 and round(pe[3] / 10) == 855
def f0(x): return '{:,}'.format(round(x)).replace(',', '.')
print('numeri:', f0(c60), round(c60 / c30, 2), round(c60 / c90, 2), Rj['edifici_4670_pct'], round(ab[3] / pe[3], 1), round(ab[1] / pe[1], 1))
TITOLO = 'Negli anni Sessanta a Milano nascevano 17 mila case l’anno: quasi cinque volte più che tra le due guerre, più di dieci volte più che negli anni Novanta'

h = leggi(PAG)
assert 'id="t-piani"' not in h, 'il grafico nuovo e gia nella pagina'
# 1) HTML: i due riquadri vecchi (#t-cento e #t-boom) diventano uno
a = h.index('<div class="fig">\n  <h3 id="t-cento"></h3>')
b = h.index('<h2 id="quartieri">')
assert a < b and h[a:b].count('<div class="fig">') == 2
h = h[:a] + HTML + '\n' + h[b:]
# 2) codice: centoCase() e boom() tolte, piani() al loro posto
a = h.index('function centoCase(){')
b = h.index('/* ---------- 3. i 100 palazzi del tuo quartiere ---------- */')
assert a < b and h.count('function centoCase(){') == 1 and h.count('function boom(){') == 1
h = h[:a] + JS + h[b:]
h = sost(h, 'draw(centoCase);draw(boom);', 'draw(piani);')
# 3) numeri grandi in alto: il secondo diventa le case (stesso grafico)
h = sost(h, "e=c.per_epoca,rate=e[3]/10,dopo90=Math.max(e[6]/10,e[7]/5,e[8]/6),", "ab=c.abitazioni_per_epoca,")
h = sost(h, "{c:C.mi,h:'t-cento',", "{c:C.mi,h:'t-piani',")
h = sost(h, "{c:C.m3,h:'t-boom',n:f0(rate),p:'palazzi costruiti ogni anno tra il 1961 e il 1970. Dopo il 1990, meno di '+f0(Math.ceil(dopo90/10)*10)+' all’anno.'},",
            "{c:C.m3,h:'t-piani',n:f0(ab[3]/10),p:'case costruite ogni anno tra il 1961 e il 1970. Negli anni Novanta: '+f0(ab[6]/10)+'.'},")
# 4) elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-cento"><strong>47,6%</strong>', '<li><a href="#t-piani"><strong>47,6%</strong>')
h = sost(h, '<li><a href="#t-boom"><strong>855</strong> palazzi costruiti ogni anno tra il 1961 e il 1970. Dopo il 1990, meno di 130 all’anno.</a></li>',
            '<li><a href="#t-piani"><strong>%s</strong> case costruite ogni anno tra il 1961 e il 1970. Negli anni Novanta: %s.</a></li>' % (f0(c60), f0(ab[6] / 10)))
h = sost(h, '<li><a href="#t-cento">Quasi metà dei palazzi di Milano è stata costruita nei 25 anni dopo la guerra</a></li><li><a href="#t-boom">Negli anni Sessanta si costruiva più che mai; dopo il 1990, meno di 130 palazzi all’anno</a></li>',
            '<li><a href="#t-piani">%s</a></li>' % TITOLO)
# 5) limiti dei dati e come e' fatto
LIM = "   '<b>Palazzi e case all’anno.</b> Il censimento conta solo ciò che nel 2011 era ancora in piedi: i palazzi demoliti prima non ci sono, e le epoche più lontane risultano sottostimate. La media all’anno dà lo stesso peso a ogni anno dell’epoca, anche se si è costruito di più all’inizio o alla fine. Le case per palazzo sono un nostro conto, case occupate diviso palazzi residenziali della stessa epoca: le case vuote non sono contate.',\n"
h = prima_di(h, "   '<b>L’epoca è quella scritta nel censimento.</b>", LIM)
h = sost(h, "'<b>Quanti palazzi all’anno.</b> Palazzi dell’epoca divisi per gli anni dell’epoca (27, 15, 10, 10, 10, 10, 5 e 6). L’epoca «dopo il 2005» arriva fino al 2011, anno del censimento.',",
            "'<b>Palazzi e case all’anno.</b> Palazzi (e case occupate) dell’epoca divisi per gli anni dell’epoca (27, 15, 10, 10, 10, 10, 5 e 6). L’epoca «dopo il 2005» arriva fino al 2011, anno del censimento; «prima del 1919» non ha una durata e non è nelle colonne. Le case per palazzo sono le case occupate di un’epoca divise per i palazzi residenziali della stessa epoca.',")
# 6) spazio riservato: i due riquadri vecchi escono, entra quello nuovo (altezza = quella dell'SVG: b2+44 con b2=176+196)
n_vecchi = h.count('#ch-cento:not(:has(*)){min-height:308px}#ch-boom:not(:has(*)){min-height:250px}')
assert n_vecchi == 2, n_vecchi
h = h.replace('#ch-cento:not(:has(*)){min-height:308px}#ch-boom:not(:has(*)){min-height:250px}', '#ch-piani:not(:has(*)){min-height:416px}')
assert 'ch-cento' not in h and 'ch-boom' not in h and 't-cento' not in h and 't-boom' not in h
scrivi(PAG, h)
print(TITOLO)
