"""SOSTITUZIONE nella pagina Tasse: «Quanto incassa il Comune» (#ch-monete, una barra divisa al 100% in quattro colori con un cursore sugli anni) diventa
quattro linee, una per tassa, per abitante e in euro di oggi, con il 2015 = 100 (prototipo j09, giro grafici-opus-5).
Nessun dato nuovo: usa riepilogo.json (milano.tributi, abitanti, foi), gia' letto dalla pagina. Colori delle tasse: quelli della pagina.
Parte da docs/tasse/index.html ATTUALE (sola lettura). Scrive bozze-grafici/fonti-dicembre/capitoli/tasse/index.html + l'anteprima docs/anteprima/fc-tasse/.
Uso: python -I -X utf8 fai_tasse.py"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'tasse'
HTML = open(os.path.join(QUI, 'cap_tasse.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_tasse.js'), encoding='utf-8').read()
RIS = os.path.join(QUI, 'riserva_tasse.txt')
h = leggi(PAG)
assert 'function tasseReali' not in h, 'il grafico nuovo e gia nella pagina'
# 1. il riquadro vecchio (titolo, cursore, barra, legenda, nota, «di piu», fonte) -> riquadro nuovo
a = h.index('<div class="fig">\n  <h3 id="t-monete">'); b = h.index('\n<!-- ============ 2 ============ -->')
assert 'ch-monete' in h[a:b] and h[a:b].count('<div class="fig"') == 1
h = h[:a] + HTML.rstrip('\n') + '\n' + h[b:]
# 2. elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-monete">Nel 2025 la prima tassa del Comune è l’IMU, più di metà del totale; poi viene la TARI</a></li>',
         '<li><a href="#t-monete">Contando l’inflazione, le tasse del Comune per abitante sono scese del 9% dal 2015. Solo quella di soggiorno, pagata dai turisti, è più che raddoppiata</a></li>')
# 3. disegno: la funzione vecchia (barra divisa e cursore) -> funzione nuova
a = h.index('/* ---------- 1. barra divisa ---------- */'); b = h.index('/* ---------- 2. quanto paghi tu ---------- */')
assert 'function monete()' in h[a:b] and 'function bindYear()' in h[a:b]
h = h[:a] + JS + '\n' + h[b:]
h = sost(h, '  monete();bindYear();\n', '  draw(tasseReali);\n')
h = sost(h, 'RD.forEach(function(f){f()});monete()},150)', 'RD.forEach(function(f){f()})},150)')
# 4. stile: via il cursore, la barra e la legenda (non servono piu')
for riga in ['.sl{display:flex;align-items:center;gap:10px;margin:.4em 0 .2em}\n', '.sl label{font-weight:700;font-size:.95rem}\n', '.sl input[type=range]{flex:1;min-width:0;height:36px;accent-color:var(--mi)}\n',
             '.sl output{font-weight:800;font-size:1.3rem;min-width:3.2em;text-align:right;font-variant-numeric:tabular-nums}\n', '.slt{display:flex;justify-content:space-between;font-size:.8rem;color:var(--mut);margin:-4px 0 6px}\n',
             '.coinwrap{display:block}\n', '.coinwrap>.leg{margin-top:12px}\n', '.leg .r{display:flex;align-items:center;gap:10px;padding:7px 0;border-bottom:1px solid var(--grid);font-size:.92rem;line-height:1.25}\n',
             '.leg .r:last-child{border-bottom:0}\n', '.leg .r .co{flex:0 0 22px;height:22px;border-radius:3px}\n', '.leg .r .tx{flex:1;min-width:0}\n',
             '.leg .r .nn{font-weight:800;font-size:1.25rem;font-variant-numeric:tabular-nums;min-width:2.2em;text-align:right}\n', '.leg .r .xs{display:block;font-size:.82rem;color:var(--mut)}\n']:
    h = sost(h, riga, '')
h = sost(h, '/* cursore sugli anni */' + chr(10), '')
# 5. limiti e metodo
h = sost(h, "  L.push('<b>Abitanti.</b>", "  L.push('<b>Le tasse per abitante sono un conto nostro.</b> Dividiamo gli importi messi a bilancio per i residenti, ma una parte delle tasse la pagano turisti, imprese e proprietari di seconde case che non risiedono a Milano: «per abitante» non vuol dire «per ogni milanese che paga». I residenti sono passati da 1.339.812 (2015) a 1.365.698 (2025), +1,9%: senza dividere per gli abitanti, il totale in euro di oggi sarebbe sceso del 7%. L’indice dell’addizionale (112 nel 2025) poggia su importi a bilancio tondi, che sembrano stime.');\n  L.push('<b>Abitanti.</b>")
h = sost(h, "  L.push('<b>La barra divisa.</b> Per ogni anno si prendono le tasse messe a bilancio (IMU, TASI, TARI, addizionale, soggiorno) e si calcola la quota di ciascuna sul totale. Le percentuali scritte sono arrotondate in modo che la somma faccia 100. Il recupero dell’evasione non c’è.');",
         "  L.push('<b>Le quattro linee.</b> Per ogni anno si prendono le tasse messe a bilancio (casa = IMU più TASI, TARI, addizionale, soggiorno), si dividono per i residenti al 1° gennaio e si riportano a prezzi del 2025 con l’indice FOI. Poi ogni linea è divisa per il suo valore del 2015 e moltiplicata per 100. Il totale è la somma delle quattro tasse per abitante. Il recupero dell’evasione non c’è.');")
# 6. spazio riservato (misurato): via le vecchie regole di legenda e nota, grafico e nota nuovi
h = re.sub(r'#nt-monete:not\(:has\(\*\)\)\{min-height:\d+px\}', '', h)
h, k = re.subn(r'#leg-monete:not\(:has\(\*\)\)\{min-height:\d+px\}', '', h); assert k == 2
if os.path.exists(RIS):
    r = open(RIS, encoding='utf-8').read()
    n = re.findall(r'#ch-monete:not\(:has\(\*\)\)\{min-height:(\d+)px\}#nt-monete:not\(:has\(\*\)\)\{min-height:(\d+)px\}', r); assert len(n) == 2
    it = iter(n)
    def rep(m):
        a_, b_ = next(it)
        return '#ch-monete:not(:has(*)){min-height:%spx}#nt-monete:not(:has(*)){min-height:%spx}' % (a_, b_)
    h, k = re.subn(r'#ch-monete:not\(:has\(\*\)\)\{min-height:\d+px\}', rep, h); assert k == 2
scrivi(PAG, h)
