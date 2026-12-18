"""Pagina Acqua e fogne: lo schema a metropolitana del Lambro con tre caselle a semaforo per fermata (#ch-linea) esce; al suo posto il profilo del fiume
(stazioni da monte a valle, punteggio LIMeco, cinque classi come fasce blu/grigio/arancio). Anche #ch-prima (fasce dello stesso colore) perde il semaforo:
le cinque classi passano a una scala blu / grigio / arancio. Prototipo k07 (grafici-opus-6). Dati: nessun file nuovo (docs/fogne/data/riepilogo.json).
Parte da docs/fogne/index.html (sola lettura), scrive la bozza in capitoli/fogne/. Uso: python -I -X utf8 fai_fogne.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(QUI, 'cap_fogne.js'), encoding='utf-8').read()
h = leggi('fogne')
# altezze riservate
assert h.count('#ch-linea:not(:has(*)){min-height:528px}') == 2
h = h.replace('#ch-linea:not(:has(*)){min-height:528px}', '#ch-linea:not(:has(*)){min-height:330px}', 1)   # telefono
h = h.replace('#ch-linea:not(:has(*)){min-height:528px}', '#ch-linea:not(:has(*)){min-height:350px}', 1)   # schermo largo
# testo e tabella
h = sost(h, '<p class="sub">Come una linea del metrò verso il Po: ogni fermata è un prelievo di ARPA, le tre caselle il giudizio 2018, 2019 e 2020.</p>',
         '<p class="sub">Qualità dell’acqua nelle stazioni dell’ARPA, da monte a valle fino al Po (le distanze non sono in scala). Punteggio da 0 (pessimo) a 1 (ottimo), con le cinque classi sullo sfondo. Tocca una stazione.</p>')
h = sost(h, 'role="img" aria-label="Schema a fermate del Lambro e dei suoi affluenti con la classe di qualità di ogni punto"></div>',
         'role="img" aria-label="Profilo della qualità dell’acqua del Lambro da Lesmo al Po nel 2020 e nel 2013, con la Vettabbia e il Lambro Meridionale. I numeri sono anche nella tabella sotto."></div>')
h = sost(h, '<details class="piu"><summary>Di più su questo grafico</summary><div class="in"><p id="pp-linea"></p></div></details>',
         '<details class="piu"><summary>Di più su questo grafico</summary><div class="in"><p id="pp-linea"></p></div></details>\n  <details class="piu"><summary>Tabella dei dati</summary><div class="in"><table class="kt" id="tab-linea"></table><p>Classi LIMeco: elevato da 0,66; buono da 0,50; sufficiente da 0,33; scarso da 0,17; cattivo sotto.</p></div></details>')
h = sost(h, "ARPA Lombardia, «Acque superficiali (corsi d'acqua) - LIMeco», 2018-2020, e «Dati analitici corpi idrici fluviali», 2018-2021, dati.lombardia.it (CC0). Fiume in cui scarica ogni depuratore: Agenzia europea dell'ambiente (CC BY 4.0). Schema semplificato: le distanze non sono in scala.</p>",
         "ARPA Lombardia, «Acque superficiali (corsi d'acqua) - LIMeco», 2013 e 2018-2020, e «Dati analitici corpi idrici fluviali», 2018-2021, dati.lombardia.it (CC0). Fiume in cui scarica ogni depuratore: Agenzia europea dell'ambiente (CC BY 4.0). Il LIMeco somma ammonio, nitrati, fosforo e ossigeno: dice quanto il fiume è carico di scarichi, non quale scarico. Il Po a Somaglia non ha il dato 2013.</p>")
# programma: sostituisce la funzione linea()
i = h.index('/* ---------- 3. la linea del Lambro ---------- */'); j = h.index('/* ---------- 4. 2013 contro 2020 ---------- */')
h = h[:i] + JS + '\n' + h[j:]
# via il semaforo: le cinque classi diventano blu / grigio / arancio (restano usate dai punti di 2013 contro 2020)
h = sost(h, "var CLASSI=[{k:'ELEVATO',n:'elevato',c:'#0072BC',lo:0.66},{k:'BUONO',n:'buono',c:'#00A651',lo:0.50},{k:'SUFFICIENTE',n:'sufficiente',c:'#FFD500',lo:0.33},{k:'SCARSO',n:'scarso',c:'#F58220',lo:0.17},{k:'CATTIVO',n:'cattivo',c:'#E30613',lo:0}];",
         "var CLASSI=[{k:'ELEVATO',n:'elevato',c:'#4f93cf',lo:0.66},{k:'BUONO',n:'buono',c:'#8fbbe3',lo:0.50},{k:'SUFFICIENTE',n:'sufficiente',c:'#9aa1ad',lo:0.33},{k:'SCARSO',n:'scarso',c:'#F58220',lo:0.17},{k:'CATTIVO',n:'cattivo',c:'#bb5b08',lo:0}];")
h = sost(h, "fill=\"'+c.c+'\" fill-opacity=\".13\"/>';\n    var lab=c.n;", "fill=\"'+c.c+'\" fill-opacity=\".22\"/>';\n    var lab=c.n;")
# limiti e metodo
h = sost(h, "  L.push('<b>Valori tipici delle analisi.</b>", "  L.push('<b>Il profilo del Lambro non è in scala e mostra pochi punti.</b> Le cinque stazioni sul Lambro e i tre punti di Vettabbia e Lambro Meridionale sono quelli dell’ARPA: ordine da monte a valle e punteggio contano, le distanze no. Il Po a Somaglia non ha il dato 2013. I depuratori (Monza, Peschiera Borromeo, Nosedo, San Rocco) non sono disegnati: sono nel testo.');\n  L.push('<b>Valori tipici delle analisi.</b>")
h = sost(h, "L.push('<b>La linea del Lambro.</b> Classe di qualità (LIMeco) di ogni punto ARPA nel 2018, 2019 e 2020. Lo schema segue il percorso dell’acqua (Vettabbia e Lambro Meridionale finiscono nel Lambro, il Lambro nel Po) ma non le distanze.');",
         "L.push('<b>Il profilo del Lambro.</b> Punteggio LIMeco di ogni punto ARPA nel 2020 (linea) e nel 2013 (pallini vuoti), con 2018 e 2019 al tocco. Le stazioni seguono il percorso dell’acqua (Vettabbia e Lambro Meridionale finiscono nel Lambro, il Lambro nel Po) ma non le distanze. Classi: elevato da 0,66, buono da 0,50, sufficiente da 0,33, scarso da 0,17, cattivo sotto.');")
scrivi('fogne', h)
