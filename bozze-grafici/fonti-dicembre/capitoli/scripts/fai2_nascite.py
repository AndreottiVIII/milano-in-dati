"""Pagina Nascite e mamme (nascite), secondo capitolo nuovo: «I gemelli a Milano dal 1979» (fonti 21/12/2026, bozze A + C).
Dopo «Le mamme» e prima di «Dentro e fuori dal matrimonio» mette 4 grafici: A la curva dei parti gemellari o plurimi ogni 1.000 parti 1979-2024, A2 la media per decennio,
C i parti con tre o piu' bambini anno per anno (zero nel 2023-24), C2 «ogni quanti parti ce n'e' uno gemellare».
Dati: nascite/gemelli_dati.py scrive docs/nascite/data/gemelli_milano.json e gemelli_milano.csv (Comune di Milano ds72, CC BY, scaricato il 21/12/2026).
Parte da docs/nascite/index.html ATTUALE (SOLA LETTURA: contiene gia' i dati ISTAT 2025 e il capitolo «Nove mesi dopo il lockdown»); scrive la bozza capitoli/nascite/index.html e l'anteprima docs/anteprima/fc-nascite/.
Uso: python -I -X utf8 fai2_nascite.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'nascite'
HTML = open(os.path.join(QUI, 'cap2_nascite.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap2_nascite.js'), encoding='utf-8').read()
h = leggi(PAG)
assert 'id="g-ge1"' not in h and 'gemelli_milano.json' not in h, 'il capitolo e gia nella pagina'

# --- controllo dei numeri sui dati nuovi (i testi li ripetono)
G = json.load(open(os.path.join(R, 'docs', 'nascite', 'data', 'gemelli_milano.json'), encoding='utf-8'))
A = {a['anno']: a for a in G['anni']}
pl = lambda a: a['gemellari'] + a['trigemini_o_piu']
assert (A[1979]['uno_ogni'], A[2014]['uno_ogni'], A[2019]['uno_ogni'], A[2024]['uno_ogni']) == (109, 45, 65, 66)
assert max(A.values(), key=lambda a: a['per_mille'])['anno'] == 2014
assert [round(A[y]['per_mille'], 1) for y in (1979, 2014, 2024)] == [9.2, 22.4, 15.1]
assert round(A[2014]['per_mille'] / A[1979]['per_mille'], 1) == 2.4 and round(100 * (1 - A[2024]['per_mille'] / A[2014]['per_mille'])) == 33
D = {d['da']: d for d in G['decenni']}
assert [round(D[k]['per_mille'], 1) for k in (1980, 1990, 2000, 2010, 2020)] == [10.2, 12.4, 16.8, 19.3, 16.2]
assert round(D[2010]['per_mille']) == 19 and round(D[1980]['per_mille']) == 10 and round(D[2020]['per_mille']) == 16 and 1.8 < D[2010]['per_mille'] / D[1980]['per_mille'] < 2
assert sum(a['trigemini_o_piu'] for a in A.values()) == 260 and A[2011]['trigemini_o_piu'] == 14 == max(a['trigemini_o_piu'] for a in A.values())
assert [y for y in A if A[y]['trigemini_o_piu'] == 0] == [2023, 2024] and min(A[y]['trigemini_o_piu'] for y in A if y < 2023) == 2
assert A[2024]['parti'] == 9059 and A[1979]['parti'] == 20042 and pl(A[2024]) == 137
casi = [pl(a) for a in A.values()]

def fi(x, d=1):
    return ('%.*f' % (d, x)).replace('.', ',')
def it(x):
    return '{:,}'.format(int(round(x))).replace(',', '.')
CAP = '<caption class="m" style="text-align:left;font-size:.8rem;color:var(--mut);padding:0 0 4px">%s</caption>'
# --- tabelle (anche per chi non ha JavaScript)
t = '<table class="kt">' + CAP % 'Parti avvenuti a Milano, un anno per riga. «Plurimi» = gemellari più trigemini o di ordine superiore.' + '<tr><th>Anno</th><th>Parti in tutto</th><th>Gemellari</th><th>Trigemini o più</th><th>Plurimi ogni 1.000 parti</th><th>Uno ogni (parti)</th></tr>'
for y in sorted(A):
    a = A[y]
    t += '<tr><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%d</td></tr>' % (y, it(a['parti']), it(a['gemellari']), it(a['trigemini_o_piu']), fi(a['per_mille']), a['uno_ogni'])
TAB_GE1 = '<div class="tw">' + t + '</table></div>'
t = '<table class="kt">' + CAP % 'Media di ogni decennio: parti gemellari o plurimi diviso parti, per 1.000.' + '<tr><th>Periodo</th><th>Anni</th><th>Plurimi ogni 1.000 parti</th><th>Trigemini o più</th></tr>'
for d in G['decenni']:
    t += '<tr><td>%d-%d</td><td>%d</td><td>%s</td><td>%s</td></tr>' % (d['da'], d['a'], d['anni'], fi(d['per_mille']), it(d['trigemini_o_piu']))
TAB_GE2 = '<div class="tw">' + t + '</table></div>'
t = '<table class="kt">' + CAP % 'Parti con tre o più bambini. Una riga per decennio, una colonna per l’ultima cifra dell’anno (il 1979 è nella riga 1970). In tutto, dal 1979 al 2024, sono 260.' + '<tr><th>Decennio</th>' + ''.join('<th>%d</th>' % c for c in range(10)) + '</tr>'
for d0 in range(1970, 2030, 10):
    t += '<tr><td>%d</td>' % d0 + ''.join('<td>%s</td>' % (str(A[d0 + c]['trigemini_o_piu']) if (d0 + c) in A else '–') for c in range(10)) + '</tr>'
TAB_GE3 = '<div class="tw">' + t + '</table></div>'
t = '<table class="kt">' + CAP % 'Ogni quanti parti ce n’è uno gemellare o plurimo.' + '<tr><th>Anno</th><th>Gemellari o plurimi</th><th>Parti in tutto</th><th>Uno ogni</th><th>Ogni 1.000 parti</th></tr>'
for y in (1979, 1989, 1999, 2009, 2014, 2019, 2024):
    a = A[y]
    t += '<tr><td>%d</td><td>%s</td><td>%s</td><td>%d</td><td>%s</td></tr>' % (y, it(pl(a)), it(a['parti']), a['uno_ogni'], fi(a['per_mille']))
TAB_GE4 = '<div class="tw">' + t + '</table></div>'
HTML = HTML.replace('{{TAB_GE1}}', TAB_GE1).replace('{{TAB_GE2}}', TAB_GE2).replace('{{TAB_GE3}}', TAB_GE3).replace('{{TAB_GE4}}', TAB_GE4)
assert '{{' not in HTML

# --- 1. introduzione e riga delle fonti in alto
h = sost(h, 'dal 2003 a oggi. Scrivi il tuo quartiere e vedi dove sei.</p>', 'dal 2003 a oggi, e quanti sono i parti gemellari dal 1979. Scrivi il tuo quartiere e vedi dove sei.</p>')
h = sost(h, 'Donne in età da figli e residenti: anagrafe del Comune.</p>', 'Donne in età da figli e residenti: anagrafe del Comune. Parti gemellari: Comune di Milano (CC BY), dal 1979.</p>')
# --- 2. elenco per chi non ha JavaScript (prima di «Dentro e fuori dal matrimonio»)
h = prima_di(h, '<li><a href="#t-sposi">I nati da genitori',
  '<li><a href="#t-ge1">I parti gemellari o plurimi a Milano sono più che raddoppiati dal 1979 al 2014, da 9,2 a 22,4 ogni 1.000 parti; da allora sono calati di un terzo</a></li>'
  '<li><a href="#t-ge2">Negli anni 2010-19 i parti gemellari o plurimi erano in media 19 ogni 1.000, quasi il doppio degli anni Ottanta (10); dal 2020 sono 16</a></li>'
  '<li><a href="#t-ge3">I parti con tre o più bambini sono stati 14 nel 2011 e nessuno nel 2023 e nel 2024: prima non era mai passato un anno senza</a></li>'
  '<li><a href="#t-ge4">Un parto su 45 era gemellare o plurimo nel 2014, uno su 109 nel 1979, uno su 66 nel 2024</a></li>')
# --- 3. il capitolo, dopo «Le mamme» e prima di «Dentro e fuori dal matrimonio»
h = sost(h, '<!-- ============ 2b: sposati o no ============ -->', HTML + '<!-- ============ 2b: sposati o no ============ -->')
# --- 4. disegno e dati
h = sost(h, '/* ---------- mappa vera ---------- */', JS + '/* ---------- mappa vera ---------- */')
h = sost(h, 'draw(bolle);draw(mappa);', 'draw(bolle);draw(mappa);gemDati();')
# --- 5. stile (nello <style> principale, non nel blocco riserva)
CSS = ('.tw{overflow-x:auto;margin:.2em 0 .8em}\n'
       'table.kt{border-collapse:collapse;width:100%;font-size:.88rem;margin:.6em 0 0}\n'
       'table.kt caption{caption-side:top;text-align:left;font-size:.85rem;color:var(--mut);padding-bottom:2px}\n'
       'table.kt th,table.kt td{padding:4px 4px;border-bottom:1px solid var(--grid);text-align:right;font-variant-numeric:tabular-nums}\n'
       'table.kt th{color:var(--mut);font-weight:600;font-size:.8rem}\n'
       'table.kt th:first-child,table.kt td:first-child{text-align:left}\n'
       'table.kt tr.tot td{font-weight:700;border-bottom:0}\n'
       '.tw table.kt{min-width:440px}\n'
       '.hl.mu{grid-template-columns:1fr 1fr}.hl.mu>a:last-child:nth-child(n){grid-column:auto}\n')
A_, B_ = '</style>\n<script src="../menu.js" defer>', '</style><script src="../menu.js" defer>'
h = sost(h, A_, CSS + A_) if h.count(A_) == 1 else sost(h, B_, CSS + B_)
# --- 6. parole, file, fonti, metodo, limiti
h = prima_di(h, '<dt>Provincia di Milano</dt>',
  '<dt>Parto gemellare e parto plurimo</dt><dd>Gemellare: un parto con due bambini. Plurimo: con due o più. Il Comune conta a parte i parti con tre bambini o più (trigemini e oltre).</dd>\n'
  '<dt>Parti avvenuti a Milano</dt><dd>I parti che si fanno negli ospedali e nelle cliniche della città, anche di mamme che abitano fuori. Non sono i bambini nati da mamme che abitano a Milano, come nel resto della pagina.</dd>\n')
h = prima_di(h, '<li><a href="data/riepilogo.json">', '<li><a href="data/gemelli_milano.csv">Parti gemellari e trigemini a Milano</a>, un anno per riga, 1979-2024 (punto e virgola come separatore; <a href="data/gemelli_milano.json">la stessa tabella in JSON</a>)</li>\n')
h = prima_di(h, '<p>Programmi e note: <a',
  '<p><b>Parti gemellari.</b> Comune di Milano, «Popolazione: nascite da parti gemellari a Milano (1979-2024)» (ds72), dal portale <a href="https://dati.comune.milano.it/dataset/ds72_popolazione_nascite_parti_gemellari">dati.comune.milano.it</a>, licenza Creative Commons CC BY, scaricato il 21 dicembre 2026.</p>\n')
LIM = ("  L.push('<b>Gemelli: sono i parti avvenuti a Milano, non i bambini di mamme milanesi.</b> Il Comune conta la «popolazione presente»: i parti degli ospedali e delle cliniche della città, anche di mamme che abitano fuori. Le gravidanze con più bambini sono più delicate e finiscono spesso nei grandi ospedali: la quota di gemelli potrebbe essere più alta che tra le sole milanesi, ma i dati non lo dicono. Il resto della pagina conta i nati da mamme residenti.');\n"
       "  L.push('<b>Gemelli: il 1997 e il 1998.</b> I parti contati scendono di colpo, da '+f0(16070)+' nel 1996 a '+f0(13236)+' nel 1997 e '+f0(10524)+' nel 1998, e restano bassi: una spiegazione possibile è un cambio nel modo di registrare le nascite, ma non l’abbiamo verificata. Il numero di parti gemellari ogni 1.000 parti resta confrontabile, i numeri assoluti no.');\n"
       "  L.push('<b>Gemelli: pochi casi in un anno.</b> I parti gemellari o plurimi sono tra %d e %d all’anno e i trigemini tra 0 e 14: da un anno all’altro la linea oscilla anche per caso. Due anni senza parti con tre o più bambini (2023 e 2024) non sono ancora una tendenza.');\n" % (min(casi), max(casi)) +
       "  L.push('<b>Gemelli: le cause non sono nei dati.</b> Le spiegazioni più citate sono l’età più alta delle mamme e la procreazione assistita, che per anni ha trasferito più embrioni insieme. Il file del Comune non dice nulla su questo: qui non sono misurate e non si può dire quanto pesi ciascuna.');\n"
       "  L.push('<b>Gemelli: trigemini e oltre sono insieme.</b> Il Comune mette nello stesso gruppo i parti di tre bambini e quelli di quattro o più.');\n")
h = prima_di(h, "  $('limiti-lista').innerHTML=L.map", LIM)
MET = ("  M.push('<b>Gemelli.</b> Dal dataset ds72 del Comune di Milano (scaricato il 21 dicembre 2026) per ogni anno dal 1979 al 2024: parti semplici, gemellari, trigemini o di ordine superiore, parti in tutto. I parti plurimi ogni 1.000 parti sono (gemellari + trigemini o più) diviso i parti in tutto, per 1.000, ricalcolati: coincidono con il campo del Comune in tutti i 46 anni (scarto massimo 0,1). «Uno ogni N» è i parti diviso i parti gemellari o plurimi, arrotondato. La media di un decennio è la somma dei parti plurimi diviso la somma dei parti di quegli anni; il 1979 non è in nessun decennio e il 2020-24 sono cinque anni.');\n")
h = prima_di(h, "  $('metodo-lista').innerHTML=M.map", MET)
scrivi(PAG, h)
