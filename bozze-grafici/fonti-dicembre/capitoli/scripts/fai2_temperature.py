"""Pagina Le temperature di Milano, secondo giro dei capitoli (21/12/2026): «L'ultimo giorno misurato a Brera», «Le risposte in breve», «Gli ultimi 20 inverni»
e la descrizione corretta (era troncata: «dal 1763 al.»).
Parte da docs/temperature/index.html (sola lettura, gia' con «Ogni anno, una linea») e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/temperature/
e l'anteprima in docs/anteprima/fc-temperature/.

Dati: nessun file nuovo per le risposte (si calcolano dai file gia' nella pagina: records, clima, annuale, mensile). «L'ultimo giorno misurato» e' l'ultimo giorno della serie della pagina (si aggiorna col giro mensile, 2 e 17); per scelta di Davide (21/12) niente aggiornamento quotidiano, ieri.json non si usa.
Testo statico delle risposte: dopo il primo giro, statico_risposte.py (Playwright) legge le risposte disegnate e scrive statico_risposte_temperature.json;
rilanciando questo programma le risposte stanno gia' scritte nell'HTML (le legge anche chi non ha JavaScript) e la pagina le rifa' uguali.

Perche' la descrizione era troncata: strumenti/sito.py descrizione() prende, come ultima risorsa, il sottotitolo del primo grafico, che contiene <span class="uav"></span>,
riempito solo dal JavaScript: nell'HTML letto da seo.py il testo finisce «dal 1763 al.» e taglia() chiude la frase li'. Rimedio: una meta description scritta a mano
(sito.descrizione() la rispetta e seo.py non la rifa'), e il numero scritto anche dentro lo span.
Uso: python -I -X utf8 fai2_temperature.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
def f(n): return open(os.path.join(QUI, n), encoding='utf-8').read()
HTML_IERI = f('cap2_temperature_ieri.html'); HTML_INV = f('cap2_temperature_inverni.html'); JS = f('cap2_temperature.js')
STAT = os.path.join(QUI, 'statico_risposte_temperature.json')
STAT = json.load(open(STAT, encoding='utf-8')) if os.path.exists(STAT) else {}
RIS = os.path.join(QUI, 'riserva2_temperature.txt')
RIS = open(RIS, encoding='utf-8').read().strip() if os.path.exists(RIS) else ''
DESC_VECCHIA = 'Quanto caldo e quanto freddo ha fatto a Milano, giorno per giorno, dal 1763 a oggi, misurato a Brera. Una striscia per ogni anno dal 1763 al.'
DESC = 'Temperature di Milano dal 1763, misurate a Brera: il giorno più freddo e il più caldo, la media degli ultimi 30 anni e l’ultimo giorno misurato.'
assert 120 <= len(DESC) <= 160, len(DESC)

CSS = ('.dom{display:grid;grid-template-columns:1fr;gap:10px;margin:12px 0 6px}@media(min-width:640px){.dom{grid-template-columns:1fr 1fr}}'
       '.dq{display:block;color:inherit;text-decoration:none;border-top:6px solid var(--c);background:var(--soft);padding:10px 12px 12px}'
       '.dq:hover,.dq:focus-visible{background:#e9ebef}'
       '.dq .q{font-size:1rem;line-height:1.25;font-weight:750;margin:0 0 6px}'
       '.dq .n{display:block;font-size:2.4rem;line-height:1;font-weight:800;letter-spacing:-.02em;margin:2px 0 4px}'
       '.dq .n small{font-size:1.05rem;font-weight:700;letter-spacing:0;margin-left:2px}'
       '.dq .d{display:block;font-weight:700;font-size:.95rem;margin:0 0 6px}'
       '.dq p{margin:0;font-size:.9rem;line-height:1.35;color:var(--ink2)}'
       '.dq .vai{display:block;margin-top:8px;font-size:.8rem;font-weight:700}'
       '#ieri-num .gd{font-size:1.4rem}.tri em{display:block;font-style:normal;font-size:.8rem;color:var(--ink2);margin-top:6px;line-height:1.3}'
       '.tri em .su{color:#9c4a00;font-weight:700}.tri em .giu{color:#005a96;font-weight:700}'
       'details.tb{margin:.6em 0 0}')
h = leggi('temperature')

# --- 1. descrizione corretta (4 posti: meta nel blocco seo, og, twitter, JSON-LD)
assert h.count(DESC_VECCHIA) == 4, h.count(DESC_VECCHIA)
h = sost(h, '<!--seo--><meta name="description" content="%s">' % DESC_VECCHIA, '<meta name="description" content="%s"><!--seo-->' % DESC)
h = sost(h, DESC_VECCHIA, DESC, 3)
h = sost(h, 'Una striscia per ogni anno dal 1763 al <span class="uav"></span>.', 'Una striscia per ogni anno dal 1763 al <span class="uav">2025</span>.')

# --- 2. stili
A, B = '</style>\n<script src="../menu.js" defer>', '</style><script src="../menu.js" defer>'
h = sost(h, A, CSS + A) if h.count(A) == 1 else sost(h, B, CSS + B)

# --- 3. blocchi: ultimo giorno + risposte (prima di «Un giorno a scelta»), inverni (prima di «Gelo e notti tropicali»)
if STAT.get('dom'):
    HTML_IERI = sost(HTML_IERI, '<div class="dom" id="dom"></div>', '<div class="dom" id="dom">%s</div>' % STAT['dom'])
h = sost(h, '<!-- ============ un giorno ============ -->', HTML_IERI + '<!-- ============ un giorno ============ -->')
h = sost(h, '<!-- ============ 4 ============ -->', HTML_INV + '<!-- ============ 4 ============ -->')

# --- 4. elenco per chi non ha JavaScript (il blocco statico lo rifa' strumenti/statico.py)
li = '<li><a href="#t-ieri">La minima e la massima dell’ultimo giorno, contro la media di quel giorno</a></li>'
if STAT.get('t_inverni'):
    li += '<li><a href="#t-inverni">%s</a></li>' % STAT['t_inverni']
h = sost(h, '<li><a href="#t-notti">Dagli anni Quaranta', li + '<li><a href="#t-notti">Dagli anni Quaranta')

# --- 5. codice
h = sost(h, '  highlights();\n  unGiorno();', '  highlights();\n  risposte();\n  ieri();\n  unGiorno();')
h = sost(h, 'draw(mesi);draw(notti);', 'draw(mesi);draw(inverni);draw(notti);')
h = sost(h, '/* ---------- 3. mese per mese: mappa di colori ---------- */', JS + '/* ---------- 3. mese per mese: mappa di colori ---------- */')

# --- 6. limiti dei dati, metodo, file
h = sost(h, "  $('limiti-lista').innerHTML=L.map", """  (function(){var E=D.records.giorni_estremi,fr=E.tmin_bassa[0];
  L.push('<b>L’ultimo giorno misurato.</b> È l’ultimo giorno della serie della pagina, che si aggiorna due volte al mese (il 2 e il 17): può avere alcuni giorni di ritardo, e la data è scritta sopra la tessera. Minima e massima sono prese dalle letture orarie del sensore di Brera (ARPA Lombardia) allo scoccare dell’ora, come per tutta la serie, e portano lo scarto mensile usato per cucire Brera alla serie storica: la massima vera è un po’ più alta. ARPA può rivedere un valore dopo qualche giorno e il giro mensile lo riscrive. La media di confronto è la media 1991-2020 dello stesso giorno del calendario.');
  L.push('<b>Giorno più freddo e più caldo.</b> Il giorno più freddo ('+dmese(fr.data)+') è quello con la minima più bassa; il controllo di qualità di NOAA segnala come strana la massima di quel giorno, non la minima, ma i dati dell’Ottocento possono avere errori di trascrizione. Il giorno più caldo è quello con la massima più alta (dal 1995 contata dalle letture orarie (la massima vera è un po’ più alta). Il sensore di Brera dal 2008 al 2016 segna circa 0,65 °C in più. I record valgono per Brera, non per tutta Milano: Linate o la periferia possono dare altri numeri.');
  L.push('<b>Ultimi 30 anni e ultimi 20 inverni.</b> «Ultimi 30 anni» sono i 30 anni interi fino al '+(AC-1)+', contro i 30 prima; l’anno in corso non entra. Un inverno è la media di dicembre, gennaio e febbraio e porta il nome dell’anno in cui finisce (l’inverno «2010» è dicembre 2009-febbraio 2010). Nel 2008-2016 il sensore segna un po’ troppo: l’inverno più freddo degli ultimi 20 anni cade in quegli anni, ma anche togliendo la differenza resta il più freddo.');})();
  $('limiti-lista').innerHTML=L.map""")
h = sost(h, "  $('metodo-lista').innerHTML=L.map", """  L.push('<b>Le risposte in breve.</b> Si calcolano dai file della pagina, quindi si aggiornano da sole: giorno più freddo e più caldo dal file dei record, mese più freddo dalle medie mensili, ultimi 30 anni dalle medie annuali (solo anni validi), ultimi 20 inverni dalle medie mensili di dicembre, gennaio e febbraio.');
  L.push('<b>L’ultimo giorno misurato.</b> È l’ultimo giorno della serie di questa pagina (la stessa del resto della pagina): la serie si aggiorna due volte al mese, il 2 e il 17, con le letture ARPA di Brera.');
  $('metodo-lista').innerHTML=L.map""")
if RIS:
    h = sost(h, '</style><!--/riserva-->', RIS + '</style><!--/riserva-->')
scrivi('temperature', h)
