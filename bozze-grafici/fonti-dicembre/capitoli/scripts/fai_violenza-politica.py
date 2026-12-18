"""Pagina Violenza politica: le barre dei quartieri #ch-quart diventano una riga del tempo per quartiere (prototipo k12).
Parte da docs/violenza-politica/index.html (sola lettura) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/violenza-politica/.
Dati: gli stessi eventi già caricati dalla pagina (docs/violenza-politica/data/eventi.json, nil_quartieri.geojson); nessun file nuovo.
Uso: python -I -X utf8 fai_violenza-politica.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(QUI, 'cap_violenza-politica.js'), encoding='utf-8').read()
h = leggi('violenza-politica')
# 1. dalla riga «// quartieri» alla fine di mappa(): una chiamata a quartieri(S)
a = h.index("  // quartieri\n")
b = h.index("document.addEventListener('click',function(ev){\n  var el=ev.target.closest&&ev.target.closest('[data-ev]')")
assert h.count("  // quartieri\n") == 1 and a < b
corpo = h[a:b]
assert corpo.rstrip().endswith('}') and "$('t-quart').textContent" in corpo
h = h[:a] + "  quartieri(S);\n}\n" + JS + h[b:]
# 2. html
h = sost(h, '<p class="sub">Eventi con luogo preciso, per quartiere, con i filtri scelti sopra.</p>\n  <div class="ch" id="ch-quart" role="img" aria-label="Barre: quartieri con più eventi"></div>',
 '''<p class="sub">I quartieri con più eventi che hanno un luogo preciso, con i filtri scelti sopra, dal 1919 al 2019. Un pallino per evento, sull’anno in cui è successo; pieno se ci sono stati morti. Tocca un pallino.</p>
  <div class="lg"><span><i style="background:#1d64a8;border-radius:50%"></i>con morti</span><span><i style="background:#fff;border:2px solid #4f93cf;border-radius:50%"></i>senza morti</span><span><i style="background:#fff0b3"></i>1969-1984</span></div>
  <div class="ch" id="ch-quart" role="img" aria-label="Una riga del tempo per ciascuno dei quartieri con più eventi di violenza politica, dal 1919 al 2019: un pallino per evento, pieno se ci sono stati morti. La tabella sotto dà gli stessi dati."></div>
  <p class="note" id="nn-quart">I due periodi si vedono da soli: nel 1919-1922 gli scontri e gli assalti nelle vie del centro, negli anni Settanta le bombe e gli omicidi. In Duomo c’è piazza Fontana (1969, 17 morti). Buenos Aires · Porta Venezia ha meno eventi ma più morti (44): la strage del teatro Diana (1921, 21 morti) e quella di piazzale Loreto (1944, 15). Sono i conti su tutti gli eventi, senza filtri.</p>
  <details class="piu"><summary>Tabella dei dati</summary><div class="in"><div id="tb-quart"></div></div></details>''')
# 3. elenco per chi non ha JavaScript
h = sost(h, 'Il quartiere Duomo ha 12 eventi: più di ogni altro</a>', 'Il quartiere Duomo ha più eventi di violenza politica di ogni altro: 12, 6 nel 1919-20 e 6 tra il 1969 e il 1980</a>')
# 4. spazio riservato: 8 righe da 74 px
h = sost(h, '#ch-quart:not(:has(*)){min-height:274px}', '#ch-quart:not(:has(*)){min-height:634px}', 2)
scrivi('violenza-politica', h)
