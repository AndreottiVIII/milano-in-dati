"""Capitolo «Nove mesi dopo il lockdown» nella pagina Nascite e mamme (prototipo q07, giro dei capitoli «wow» del 10 dicembre 2026).
Fonte: ISTAT, bilancio demografico mensile dei comuni, comune di Milano (CC BY 4.0), file gia' nella pagina: docs/nascite/data/nati_mensili_2019_2026.json.
Nessun file di dati nuovo: i numeri dei titoli sono calcolati dalla pagina.
Versione corretta: dicembre 2020 (719 nati) e' il dicembre piu' vuoto del 2019-2022, ma il mese piu' vuoto dei quattro anni e' aprile 2022 (692).
Parte da docs/nascite/index.html (sola lettura) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/nascite/ e l'anteprima in docs/anteprima/fc-nascite/.
Uso: python -I -X utf8 fai_nascite.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
HTML = open(os.path.join(QUI, 'cap_nascite.html'), encoding='utf-8').read()
JS = kit() + '\n' + open(os.path.join(QUI, 'cap_nascite.js'), encoding='utf-8').read() + '\n'
CSS = ('.nmsel{margin:10px 0 0}.nmsel label{display:block;font-weight:750;font-size:.92rem;margin:0 0 4px}'
       '.nmsel select{width:100%;font:inherit;font-size:16px;min-height:44px;padding:8px 10px;border:2px solid var(--ink);border-radius:0;background:#fff;color:var(--ink)}'
       '.nmgg{margin:14px 0 0}.nmgg>b{display:block;font-size:1.05rem;line-height:1.25;margin:0 0 6px}')
RISERVA = open(os.path.join(QUI, 'riserva_nascite.txt'), encoding='utf-8').read().strip() if os.path.exists(os.path.join(QUI, 'riserva_nascite.txt')) else ''
TJ = os.path.join(QUI, 'titoli_nascite.json')
IDS = ('t-nm',)
T = json.load(open(TJ, encoding='utf-8')) if os.path.exists(TJ) else {k: 'x' for k in IDS}
h = leggi('nascite')
A, B = '</style>\n<script src="../menu.js" defer>', '</style><script src="../menu.js" defer>'
h = sost(h, A, CSS + A) if h.count(A) == 1 else sost(h, B, CSS + B)
# elenco per chi non ha JavaScript (dopo «Il 2026 finora»)
h = dopo(h, '<li><a href="#t-2026">Da gennaio ad agosto 2026 sono nati meno bambini che negli stessi mesi di ogni anno dal 2019</a></li>', ''.join('<li><a href="#%s">%s</a></li>' % (k, T[k]) for k in IDS))
# capitolo, dopo «Il 2026 finora» e prima di «Le mamme»
h = sost(h, '<!-- ============ 2 ============ -->', HTML + '<!-- ============ 2 ============ -->')
h = sost(h, 'draw(a2026);draw(eta);', 'draw(a2026);draw(nvDraw);draw(eta);')
h = sost(h, '/* ---------- mappa vera ---------- */', JS + '/* ---------- mappa vera ---------- */')
# limiti dei dati e metodo
h = sost(h, "  $('limiti-lista').innerHTML=L.map", """  nvPrep();
  L.push('<b>Nove mesi dopo il lockdown: un’associazione, non una prova.</b> Il capitolo confronta dicembre 2020 e gennaio 2021 con gli stessi mesi di un anno prima ('+f0(NV.ora)+' nati contro '+f0(NV.prima)+'). I nati calano ogni anno, e il mese con meno nati dei quattro anni dal 2019 al 2022 è '+nvNome(NV.min)+' ('+f0(NV.S[NV.min].n)+'), che non viene dopo nessun lockdown: non si può dire quanti dei '+f0(NV.meno)+' nati in meno siano dovuti al lockdown. Il grafico si ferma al 2022 per isolare il periodo; dal 2023 i nati scendono ancora. Un bambino nato a fine mese può essere contato nel mese dopo, perché i mesi sono quelli dei conti ISTAT dell’anagrafe.');
  $('limiti-lista').innerHTML=L.map""")
h = sost(h, "  $('metodo-lista').innerHTML=M.map", """  M.push('<b>Nove mesi dopo il lockdown:</b> gli stessi nati mensili ISTAT del capitolo «Il 2026 finora» (comune di Milano, dal 2019 al 2022). «Nove mesi dopo» marzo 2020 è dicembre 2020: il confronto usa dicembre più gennaio contro lo stesso bimestre dell’anno prima. I nati in un giorno sono i nati del mese divisi per i giorni del mese, arrotondati. Il calo che ci sarebbe stato comunque è il calo medio all’anno dei nati dal '+NV.Y0+' al '+NV.Y1+' ('+f1(NV.calo*100)+'%), applicato ai nati di dicembre e gennaio dell’anno prima.');
  $('metodo-lista').innerHTML=M.map""")
if RISERVA:
    h = sost(h, '</style><!--/riserva-->', RISERVA + '</style><!--/riserva-->')
scrivi('nascite', h)
