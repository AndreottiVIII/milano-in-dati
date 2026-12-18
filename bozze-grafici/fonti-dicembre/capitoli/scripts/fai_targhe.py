"""Pagina Targhe: il diagramma di Venn con tre cerchi (#ch-eu) esce; al suo posto un grafico UpSet (una colonna per ogni combinazione di fonti,
sotto la griglia che dice quali fonti). Prototipo k06 (grafici-opus-6). Dati: nessun file nuovo (docs/targhe/data/pagina.json, campo fonte).
Parte da docs/targhe/index.html (sola lettura), scrive la bozza in capitoli/targhe/. Uso: python -I -X utf8 fai_targhe.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(QUI, 'cap_targhe.js'), encoding='utf-8').read()
h = leggi('targhe')
# altezze riservate: legenda sopra, grafico 4 righe di griglia
assert h.count('#ch-eu:not(:has(*)){min-height:193px}') == 1 and h.count('#ch-eu:not(:has(*)){min-height:404px}') == 1
h = h.replace('#ch-eu:not(:has(*)){min-height:193px}', '#ch-eu:not(:has(*)){min-height:314px}')
h = h.replace('#ch-eu:not(:has(*)){min-height:404px}', '#ch-eu:not(:has(*)){min-height:314px}')
h = sost(h, '#nt-eu:not(:has(*)){min-height:61px}', '#nt-eu:not(:has(*)){min-height:180px}')
h = sost(h, '#nt-eu:not(:has(*)){min-height:44px}', '#nt-eu:not(:has(*)){min-height:130px}')
h = sost(h, "<p class=\"sub\">Le targhe trovate da ciascuna fonte: l'area di ogni cerchio è il numero di targhe, e dove i cerchi si sovrappongono la stessa targa è in due fonti.</p>",
         "<p class=\"sub\">Targhe e lapidi di Milano trovate in quattro elenchi. Ogni colonna è una combinazione di fonti: quante targhe stanno in quelle fonti e in nessun’altra. Sotto, i pallini neri dicono quali fonti. Tocca una colonna.</p>")
h = sost(h, '<div class="ch" id="ch-eu" role="img" aria-label="Cerchi sovrapposti: targhe trovate da Pietre della Memoria, OpenStreetMap e Wikidata"></div>\n  <div class="lg" id="lg-eu"></div>\n  <ol class="notes" id="nt-eu"></ol>',
         '<div class="lg" id="lg-eu"></div>\n  <div class="ch" id="ch-eu" role="img" aria-label="Targhe di Milano per combinazione di fonti: Pietre della Memoria, OpenStreetMap, Wikidata, Wikimedia Commons. I numeri sono anche nella tabella sotto."></div>\n  <ol class="notes" id="nt-eu"></ol>\n  <details><summary>Tabella dei dati</summary><div class="in"><table class="kt" id="tab-eu"></table></div></details>')
h = sost(h, '(CC0). La stessa targa in due fonti è unita', '(CC0), Wikimedia Commons. La stessa targa in due fonti è unita')
h = sost(h, ' Le <span id="eu-com"></span> targhe che vengono solo da Wikimedia Commons non sono disegnate.</p>', '</p>')
i = h.index('/* ---------- cerchi: quante ne vediamo ---------- */'); j = h.index('/* ---------- in fondo ---------- */')
h = h[:i] + JS + '\n' + h[j:]
# limiti: la stima è un ordine di grandezza
h = sost(h, '<li><b>Doppioni:</b>', '<li><b>Le stime del totale sono ordini di grandezza.</b> Il metodo «cattura e ricattura» presume che le fonti cerchino a caso e che ogni targa abbia la stessa probabilità di essere trovata; non è vero (Pietre della Memoria racconta soprattutto guerra e Resistenza, OpenStreetMap le targhe più visibili). Le due stime della pagina, circa 1.300 (Pietre della Memoria e OpenStreetMap) e circa 1.800 (OpenStreetMap e Wikidata), dicono «più di mille», non un numero preciso.</li>\n<li><b>Doppioni:</b>')
scrivi('targhe', h)
