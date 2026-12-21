"""Capitolo «Minuto per minuto» nella pagina Il derby di Milano (prototipo q01, giro dei capitoli «wow» del 10 dicembre 2026).
Fonte: it.wikipedia, «Derby di Milano» (CC BY-SA 4.0), gli stessi file della pagina: docs/derby/data/partite.json e marcatori.csv. Nessun file di dati nuovo:
righe, minuti, numeri dei titoli sono calcolati dalla pagina stessa.
Parte da docs/derby/index.html (sola lettura) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/derby/ e l'anteprima in docs/anteprima/fc-derby/.
Uso: python -I -X utf8 fai_derby.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
HTML = open(os.path.join(QUI, 'cap_derby.html'), encoding='utf-8').read()
JS = kit() + '\n' + open(os.path.join(QUI, 'cap_derby.js'), encoding='utf-8').read() + '\n'
CSS = ('.mmtab{display:flex;align-items:center;justify-content:center;gap:10px;background:var(--ink);color:#fff;padding:10px 8px;margin:10px 0 0;font-family:ui-monospace,Consolas,Menlo,monospace}'
       '.mmtab .nm{font-weight:700;letter-spacing:.08em;font-size:.95rem}'
       '.mmtab b{font-size:2rem;line-height:1;min-width:44px;text-align:center;padding:4px 0;color:#fff}'
       '#mm-si{background:var(--inter)}#mm-sm{background:var(--milan)}'
       '.mmtab .mn{font-size:1rem;color:#FFD500;min-width:48px;text-align:center}'
       '.mmsl{display:block;width:100%;margin:8px 0 0;accent-color:#0b0d12;height:34px}'
       '.mmctl{display:flex;flex-wrap:wrap;gap:8px;margin:.5em 0 .2em}'
       '.mmctl button{flex:1 1 140px;font:inherit;font-weight:700;min-height:44px;padding:6px 12px;border:2px solid var(--ink);background:#fff;color:var(--ink);border-radius:0;cursor:pointer}'
       '.mmctl button:disabled{opacity:.35;cursor:default}'
       '.mmctl button[aria-pressed=true]{background:var(--ink);color:#fff}'
       '#mm-lost{flex:1 1 100%}')
RISERVA = open(os.path.join(QUI, 'riserva_derby.txt'), encoding='utf-8').read().strip() if os.path.exists(os.path.join(QUI, 'riserva_derby.txt')) else ''
TJ = os.path.join(QUI, 'titoli_derby.json')
IDS = ('t-mm', 't-mm2')
T = json.load(open(TJ, encoding='utf-8')) if os.path.exists(TJ) else {k: 'x' for k in IDS}
h = leggi('derby')
h = sost(h, '</style><script src="../menu.js" defer>', CSS + '</style><script src="../menu.js" defer>')
# elenco per chi non ha JavaScript (dopo «Il risultato più frequente è 1-1»)
h = dopo(h, '<li><a href="#t-risultati">Il risultato più frequente è 1-1; solo 8 derby sono finiti con almeno quattro gol di scarto</a></li>', ''.join('<li><a href="#%s">%s</a></li>' % (k, T[k]) for k in IDS))
# capitolo, dopo «Quando si segna e come finiscono» e prima di «Chi ha segnato di più»
h = sost(h, '<!-- ============ 5 ============ -->', HTML + '<!-- ============ 5 ============ -->')
h = sost(h, 'draw(risultati);draw(carriere);', 'draw(risultati);draw(mmDraw);draw(mm1);draw(mm2);draw(carriere);')
h = sost(h, '/* ---------- in alto: i numeri ---------- */', JS + '/* ---------- in alto: i numeri ---------- */')
# limiti dei dati e metodo
h = sost(h, '<li>La squadra &ldquo;di casa&rdquo; &egrave; un&rsquo;etichetta del calendario, non sempre il campo (vedi la sezione sopra).</li>',
         '<li>La squadra &ldquo;di casa&rdquo; &egrave; un&rsquo;etichetta del calendario, non sempre il campo (vedi la sezione sopra).</li>\n'
         '<li><b>Minuto per minuto</b>: sono disegnati i 244 derby in cui si conosce il minuto di ogni gol. Restano fuori quelli del 6 febbraio 1910 e del 30 aprile 1911 (i marcatori sono scritti senza minuto) e quello di Champions del 12 aprile 2005 (sospeso e dato 0-3 a tavolino, con un solo gol scritto). I gol nel recupero contano al 45&deg; o al 90&deg;; l&rsquo;unico gol dei supplementari (27 dicembre 2017) conta al 90&deg;. Chi ha &laquo;segnato per primo&raquo; &egrave; chi ha il minuto pi&ugrave; basso; se due gol hanno lo stesso minuto vale l&rsquo;ordine scritto da Wikipedia. I minuti sono il pezzo meno controllato dei dati (vedi &laquo;Marcatori&raquo;): un gol spostato di un minuto pu&ograve; cambiare un colore, mai il risultato finale.</li>')
h = sost(h, '</ul>\n<h3>Quanto concordano</h3>',
         '<li><b>Minuto per minuto</b>: stessi file della pagina (partite.json e marcatori.csv), nessun dato nuovo. Per ogni derby si parte da 0-0; a ogni gol, nel suo minuto, il risultato cambia. Il colore di ogni minuto dice chi &egrave; avanti; i &laquo;100 minuti&raquo; sono i minuti di tutti i derby disegnati, ognuno contato per 90.</li>\n</ul>\n<h3>Quanto concordano</h3>')
if RISERVA:
    h = sost(h, '</style><!--/riserva-->', RISERVA + '</style><!--/riserva-->')
scrivi('derby', h)
