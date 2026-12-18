"""Pagina Biblioteche: lo scaffale disegnato (#ch-scaffale, libri gialli e blu su una mensola) esce; al suo posto tre linee fatto 100 il 2013
(libri, DVD/CD/altro, totale). Prototipo k05 (grafici-opus-6). Dati: nessun file nuovo (docs/biblioteche/data/riepilogo.json).
Parte da docs/biblioteche/index.html (sola lettura), scrive la bozza in capitoli/biblioteche/. Uso: python -I -X utf8 fai_biblioteche.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(QUI, 'cap_biblioteche.js'), encoding='utf-8').read()
h = leggi('biblioteche')
assert h.count('#ch-scaffale:not(:has(*)){min-height:270px}') == 2
h = h.replace('#ch-scaffale:not(:has(*)){min-height:270px}', '#ch-scaffale:not(:has(*)){min-height:300px}', 1)   # telefono
h = h.replace('#ch-scaffale:not(:has(*)){min-height:270px}', '#ch-scaffale:not(:has(*)){min-height:330px}', 1)   # schermo largo
h = sost(h, '#nt-scaffale:not(:has(*)){min-height', '#tab-scaffale:not(:has(*)){min-height:0}#nt-scaffale:not(:has(*)){min-height', 2)
# testo sotto il titolo
h = sost(h, 'Un libro per ogni anno, alto quanto i prestiti dell’anno, in milioni. Il giallo è la parte di DVD, CD e simili. Tocca un libro per leggere i numeri.',
         'Prestiti nelle biblioteche del Comune, fatto 100 il 2013: ogni linea dice quanto resta di ciò che si prendeva allora. Tocca un anno per leggere i numeri.')
h = sost(h, 'role="img" aria-label="Scaffale: un libro per ogni anno dal 2013 al 2025, alto quanto i prestiti"></div>',
         'role="img" aria-label="Linee: prestiti delle biblioteche di Milano dal 2013 al 2025, fatto 100 il 2013: libri, DVD CD e altro, totale. I numeri sono anche nella tabella sotto."></div>')
h = sost(h, '<p class="note" id="nt-scaffale"></p>', '<p class="note" id="nt-scaffale"></p>\n  <details><summary>Tabella dei dati</summary><div class="in" style="overflow-x:auto"><table class="kt" id="tab-scaffale"></table></div></details>')
h = sost(h, 'Il 2020 è basso per le chiusure per Covid; per il 2024 e il 2025 il dettaglio per tipo non c’è.</p>',
         'Il 2020 è basso per le chiusure per Covid; per il 2024 e il 2025 il dettaglio per tipo non c’è, e le due linee si fermano al 2023.</p>')
# programma
i = h.index('/* ---------- 1. lo scaffale (grafico firma) ---------- */'); j = h.index('/* ---------- 1b. il calendario dei mesi ---------- */')
h = h[:i] + JS + '\n' + h[j:]
# limiti e metodo
h = sost(h, '<li><b>Il confronto con il 2019</b> parte', '<li><b>Fatto 100 il 2013, solo fino al 2023 per tipo.</b> Le linee dei libri e dei DVD e CD si fermano al 2023, ultimo anno completo nel dettaglio; il totale arriva al 2025. Libri e altro non sommano esattamente al totale (scarto di poche centinaia di prestiti l’anno, per gli annullamenti). «76 su 100» vuol dire il 76% dei prestiti del 2013, non un punteggio.</li>\n<li><b>Il confronto con il 2019</b> parte')
h = sost(h, 'Nello scaffale la parte di libri è la quota di libri del dettaglio applicata al totale mensile.', 'Nel grafico dei prestiti fatti 100 il 2013 ogni linea è l’anno diviso il 2013: libri e audiolibri, DVD, CD e altro dal dettaglio (fino al 2023), totale dal file mensile.')
scrivi('biblioteche', h)
