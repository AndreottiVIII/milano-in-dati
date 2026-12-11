"""SOSTITUZIONE nella pagina I turisti di Milano (turisti): il calendario mese x anno con 132 numeri (#ch-mesi, funzione heat per 'ch-mesi') diventa
«Ottobre è il mese con più turisti a Milano in 8 anni su 9»: un segmento per mese dal 2019 (cerchio vuoto) al 2025 (pallino pieno), con il 2024 (stesso conteggio del 2019)
come trattino, e sotto la striscia del mese più pieno di ogni anno (prototipo i10, giro grafici-opus-4). heat() resta, la usa il capitolo del paese (ch-pc).
Nessun dato nuovo: usa data/dati.json (mensile_tot). Parte da docs/turisti/index.html ATTUALE (sola lettura) e scrive la bozza
bozze-grafici/fonti-dicembre/capitoli/turisti/index.html + l'anteprima docs/anteprima/fc-turisti/.
Uso: python -I -X utf8 fai_turisti.py"""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'turisti'
HTML = open(os.path.join(QUI, 'cap_turisti.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_turisti.js'), encoding='utf-8').read()
RIS = os.path.join(QUI, 'riserva_turisti.txt')
h = leggi(PAG)
assert 'id="ch-picco"' not in h, 'la pagina pubblicata ha gia il capitolo nuovo'

# 0. numeri del titolo sui dati pubblicati
M = json.load(open(os.path.join(R, 'docs', 'turisti', 'data', 'dati.json'), encoding='utf-8'))['mensile_tot']
norm = [a for a in M if a not in ('2020', '2021')]
assert len(norm) == 9 and sum(M[a].index(max(M[a])) == 9 for a in norm) == 8 and M['2023'].index(max(M['2023'])) == 6

# 1. stile
h = sost(h, '.note{font-size:.88rem;', '.pkt{font-size:.95rem;font-weight:750;margin:1em 0 0;line-height:1.25}\n.pk{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:3px;margin-top:6px}\n.pk .c{background:var(--soft);padding:4px 3px;text-align:center;font-size:.82rem;line-height:1.25}\n.pk .c b{display:block;font-size:.8rem;color:var(--mut)}\n.pk .c.ott{background:#0b3a6f;color:#fff}\n.pk .c.ott b{color:#cfe2f3}\n.pk .c.cov{color:var(--axis)}\n@media(min-width:600px){.pk{grid-template-columns:repeat(11,minmax(0,1fr))}}\n.note{font-size:.88rem;')
# 2. riquadro
a = h.index('<div class="fig" id="c-mesi">'); b = h.index('<div class="fig" id="c-pict">')
assert 'ch-mesi' in h[a:b] and h[a:b].count('<div class="fig"') == 1
h = h[:a] + HTML + '\n' + h[b:]
# 3. elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-mesi">Il mese più pieno è ottobre in 8 anni su 9 (senza contare il Covid)</a></li>',
         '<li><a href="#t-mesi">Ottobre è il mese con più turisti a Milano in 8 anni su 9</a></li>')
# 4. disegno (heat() resta per il capitolo del paese)
a = h.index('function mesi(){'); b = h.index('/* ---------- 3. barre: turisti ogni 100 milanesi')
assert 'Il riquadro nero' in h[a:b]
h = h[:a] + JS + '\n' + h[b:]
# 5. metodo e limiti
h = sost(h, "<b>Calendario dei mesi.</b> Ogni casella è un mese, in milioni di notti; più scuro = più notti. I mesi hanno giorni diversi: non è corretto per questo.",
         "<b>Grafico dei mesi.</b> Per ogni mese le notti dei turisti nel comune di Milano, tutte le strutture, nel 2019, nel 2024 e nel 2025. Il mese più pieno di un anno è quello con più notti in tutto, senza pesare i giorni: ottobre ha 31 giorni, aprile 30, febbraio 28 o 29. I mesi hanno giorni diversi e non è corretto per questo.")
LIM = "   '<b>Ottobre primo, a volte per poco.</b> Nel 2019 ottobre supera aprile di circa 140 notti, e nel 2025 supera maggio di circa 300, su più di un milione e mezzo: un conteggio appena diverso potrebbe cambiare il primo posto. Il 2025 comprende gli affitti brevi privati, il 2019 e il 2024 no: il confronto tra i tre anni mescola crescita vera e metodo. Il mese più pieno non dice nulla sui giorni singoli (fiere, eventi).',\n"
h = prima_di(h, "   '<b>Le Olimpiadi invernali.</b>", LIM)
# 6. spazio riservato
if os.path.exists(RIS):
    r = open(RIS, encoding='utf-8').read()
    for i in ('ch-mesi', 'ch-picco'):
        n = re.findall(r'#%s:not\(:has\(\*\)\)\{min-height:(\d+)px\}' % i, r); assert len(n) == 2, i
        if i == 'ch-mesi':
            it = iter(n)
            h, k = re.subn(r'(#ch-mesi:not\(:has\(\*\)\)\{min-height:)\d+(px\})', lambda m: m.group(1) + next(it) + m.group(2), h); assert k == 2
        else:
            # ch-picco non c'era: si aggiunge accanto a ch-mesi nelle due regole (375 poi 600)
            parts = re.split(r'(#ch-mesi:not\(:has\(\*\)\)\{min-height:\d+px\})', h)
            assert len(parts) == 5
            h = parts[0] + parts[1] + '#ch-picco:not(:has(*)){min-height:%spx}' % n[0] + parts[2] + parts[3] + '#ch-picco:not(:has(*)){min-height:%spx}' % n[1] + parts[4]
scrivi(PAG, h)
