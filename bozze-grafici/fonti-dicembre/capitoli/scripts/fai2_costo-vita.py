"""Capitolo «L'affitto sul calendario» nella pagina Quanto costa vivere (costo-vita), giro wow-2 (10/12/2026).
Il capitolo del pane dal 1605 e' GIA' pubblicato (fai_costo-vita.py): questo programma parte dalla pagina pubblicata ATTUALE docs/costo-vita/index.html
(SOLA LETTURA) e non riapplica il vecchio. Nessun dato nuovo: usa D.affitto_lavoro, gia' letto dalla pagina (docs/costo-vita/data/paniere_v2.json,
che viene da affitto_vs_reddito.csv: affitto stimato OMI per 60 m2, Agenzia delle Entrate CC BY 4.0; reddito mediano dei milanesi che dichiarano,
Ministero dell'Economia via Comune di Milano CC BY, mediana calcolata da noi). Giorni di lavoro = ore di lavoro per un affitto / 8.
Scrive bozze-grafici/fonti-dicembre/capitoli/costo-vita/index.html (da copiare in docs/costo-vita/index.html) e l'anteprima docs/anteprima/fc-costo-vita/.
Uso: python -I -X utf8 fai2_costo-vita.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'costo-vita'
HTML = open(os.path.join(QUI, 'cap2_costo-vita.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap2_costo-vita.js'), encoding='utf-8').read() + '\n'
RIS = os.path.join(QUI, 'riserva2_costo-vita.txt')
RISERVA = open(RIS, encoding='utf-8').read().strip() if os.path.exists(RIS) else ''
TJ = os.path.join(QUI, 'titoli2_costo-vita.json')
T = json.load(open(TJ, encoding='utf-8')) if os.path.exists(TJ) else {'t-cal': 'x'}
h = leggi(PAG)
assert 'id="t-sv1"' in h, 'la pagina pubblicata dovrebbe avere gia il capitolo del pane'
assert 'id="t-cal"' not in h, 'il capitolo dell affitto e gia nella pagina'
CSS = ('.pick.cl output{min-width:3.4ch}.cl2{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:.5em 0 .6em}'
       '.cl1{min-width:0}.clt{font-weight:800;font-size:.95rem;margin:0 0 6px;line-height:1.2}'
       '.clg{display:grid;grid-template-columns:repeat(5,1fr);gap:3px}'
       '.clg .w{font-size:12px;line-height:14px;font-weight:700;color:var(--mut);text-align:center}'
       '.clg .d{aspect-ratio:1;border:1.5px solid #6b7380;background:#fff;font-size:12px;line-height:1;font-weight:700;padding:3px 0 0 3px;min-width:0}'
       '.clg.vuoto .d{border-style:dashed;border-color:#b6bcc6;color:var(--mut)}'
       '.cln{margin:8px 0 0;font-size:1rem;line-height:1.1}.cln b{font-size:2rem;font-weight:800;letter-spacing:-.01em}.clc.clm{margin-top:8px;font-size:.9rem}'
       '.clc{margin:2px 0 0;font-size:.85rem;color:var(--mut);line-height:1.25}'
       '.clris{background:var(--soft);border-left:6px solid var(--ink);padding:10px 12px;margin:12px 0;font-size:.92rem;line-height:1.4;min-height:5em}'
       '.clris p{margin:.5em 0 0}'
       '.cl-in{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:12px 0 0;align-items:end}'
       '.cl-in label{display:block;font-weight:750;font-size:.9rem;margin:0 0 4px;line-height:1.25}'
       '.cl-in input{width:100%;font:inherit;font-size:16px;padding:11px 12px;border:2px solid var(--ink);border-radius:0;background:#fff;color:var(--ink)}'
       '.cl-in input:focus{outline:3px solid #0072BC;outline-offset:1px}'
       '.lg i.cl-b{background:#4f93cf;border-radius:0}.lg i.cl-x{background:#0b3a6f;border-radius:0}\n')
h = sost(h, '</style><script src="../menu.js" defer></script>', CSS + '</style><script src="../menu.js" defer></script>')
# elenco per chi non ha JavaScript: dopo «Un mese d'affitto valeva...»
h = prima_di(h, '<li><a href="#t-cs1">', '<li><a href="#t-cal">%s</a></li>' % T['t-cal'])
# capitolo: dopo la linea delle ore, prima di «La casa è salita più che altrove»
h = sost(h, '<!-- ============ la casa e le altre città ============ -->', HTML + '<!-- ============ la casa e le altre città ============ -->')
h = sost(h, '/* ---------- 6. SCEGLI UNA VOCE ---------- */', JS + '/* ---------- 6. SCEGLI UNA VOCE ---------- */')
h = sost(h, 'draw(cesta);draw(multi);draw(dumb);draw(ore);', 'draw(cesta);draw(multi);draw(dumb);draw(ore);calInit();')
LIM = [
 '<b>Il calendario è un conto illustrativo.</b> Un giorno di lavoro sono 8 ore e un mese 173 ore, cioè 21,6 giorni: il calendario ne disegna 22, dal lunedì al venerdì, con la casella a metà quando il conto finisce a metà giornata. Ferie, festivi, part-time e straordinari cambiano i giorni veri.',
 '<b>Il milanese tipo non esiste.</b> È il reddito dichiarato di chi sta a metà classifica dei contribuenti milanesi, prima delle tasse, e l’affitto di 60 m² è una stima per la zona di mezzo (Agenzia delle Entrate), non un contratto vero. Gli affitti dei contratti nuovi sono di solito più alti.',
 '<b>Lordo e netto.</b> Il milanese tipo è lordo. Chi scrive il proprio stipendio netto ottiene più giorni di quelli del confronto, anche se paga lo stesso affitto: per un confronto giusto serve lo stipendio lordo.',
 '<b>I tuoi numeri restano nel tuo telefono.</b> Il calcolo si fa dentro la pagina: affitto e stipendio non vengono inviati né salvati da nessuna parte.',
]
h = prima_di(h, "  $('limiti-lista').innerHTML=", ''.join("  L.push('%s');\n" % x for x in LIM))
MET = ['<b>L’affitto sul calendario.</b> Giorni di lavoro = ore di lavoro per un mese d’affitto ÷ 8, dove le ore sono affitto ÷ reddito mensile × 173 (stessa serie del grafico delle ore). Per i tuoi numeri: affitto ÷ stipendio × 173 ÷ 8. Il confronto del calendario di sinistra è l’anno con meno ore di tutta la serie; quello di destra è il milanese tipo dell’anno scelto.']
h = prima_di(h, "  $('metodo-lista').innerHTML=", ''.join("  L.push('%s');\n" % x for x in MET))
if RISERVA:
    h = sost(h, '</style><!--/riserva-->', RISERVA + '</style><!--/riserva-->')
scrivi(PAG, h)
