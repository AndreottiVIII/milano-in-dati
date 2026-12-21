"""Pagina Impianti sportivi (sport), capitolo nuovo «Quanto si usano le piscine» (fonti 21/12/2026: Milanosport 2010-2019, bozze A+B+C).
Mette dopo «Chi li gestisce» (e prima di «Il tuo quartiere») tre grafici: A classifica dei centri con selettore dell'anno,
B pioggia d'estate contro ingressi alle piscine all'aperto (+ la Cozzi al coperto), C frecce 2010->2019 centro per centro.
Dati NUOVI (sport/piscine_dati.py): docs/sport/data/piscine_uso.json e piscine_pioggia.json.
Parte da docs/sport/index.html ATTUALE (SOLA LETTURA); scrive la bozza capitoli/sport/index.html e l'anteprima docs/anteprima/fc-sport/.
Uso: python -I -X utf8 fai_sport.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'sport'
HTML = open(os.path.join(QUI, 'cap_sport.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_sport.js'), encoding='utf-8').read()
h = leggi(PAG)
assert 'id="g-pu"' not in h and 'piscine_uso.json' not in h, 'il capitolo e gia nella pagina'

# --- controllo dei numeri sui dati nuovi (i testi li ripetono)
D = os.path.join(R, 'docs', 'sport', 'data')
U = json.load(open(os.path.join(D, 'piscine_uso.json'), encoding='utf-8'))
PPd = json.load(open(os.path.join(D, 'piscine_pioggia.json'), encoding='utf-8'))['estati']
imp = U['impianti']; tot = U['totali']
assert tot['2019'] == [890229, 716415] and imp['COZZI']['2019'] == [125652, 131299] and round(100 * 125652 / 890229) == 14 and 7 * 125652 > 890229 * .99 - 1e4
E = {e['anno']: e for e in PPd}
ra = lambda y: E[y]['romano'] + E[y]['argelati']
assert E[2014]['giorni_pioggia'] == 31 and round(E[2014]['mm']) == 409
assert sorted(e['giorni_pioggia'] for e in PPd if e['anno'] != 2014) == [11, 13, 14, 14, 15, 18, 19, 19, 23]
assert (ra(2013), ra(2014)) == (112115, 58977) and round(100 * (1 - ra(2014) / ra(2013))) == 47
assert E[2014]['cozzi'] == max(e['cozzi'] for e in PPd) == 138251
R5 = [(k, v['2010'][0], v['2019'][0]) for k, v in imp.items() if '2010' in v and '2019' in v and v['2010'][0] >= 5000 and v['2019'][0] >= 5000]
assert len(R5) == 19 and sum(1 for k, a, b in R5 if b < a) == 15
a0 = sum(a for k, a, b in R5); b0 = sum(b for k, a, b in R5)
assert (a0, b0) == (966927, 857383) and round(100 * (b0 / a0 - 1)) == -11
pc = {k: round(100 * (b / a - 1)) for k, a, b in R5}
assert pc['SUZZANI'] == 71 and pc['CARELLA'] == -62

def it(x):
    return '{:,}'.format(int(round(x))).replace(',', '.')
def nome(k):
    return {'QUARTO CAGNINO': 'Quarto Cagnino', 'DE MARCHI': 'De Marchi', 'CAMBINI FOSSATI': 'Cambini Fossati', "SANT'ABBONDIO": 'Sant’Abbondio', 'XXV APRILE': 'XXV Aprile', 'CAPPELLI SFORZA': 'Cappelli Sforza', 'ALLIANZ CLOUD': 'Allianz Cloud'}.get(k, k.capitalize())
CAP = '<caption class="m" style="text-align:left;font-size:.8rem;color:var(--mut);padding:0 0 4px">%s</caption>'
# --- tabelle (anche per chi non ha JavaScript)
def griglia(ix, tit):
    t = '<table class="kt">' + CAP % tit + '<tr><th>Centro</th>' + ''.join('<th>%d</th>' % a for a in U['anni']) + '</tr>'
    for k in sorted(imp, key=lambda k: -sum(v[ix] for v in imp[k].values())):
        t += '<tr><td>%s</td>' % nome(k) + ''.join('<td>%s</td>' % (it(imp[k][str(a)][ix]) if str(a) in imp[k] else '–') for a in U['anni']) + '</tr>'
    t += '<tr class="tot"><td>Totale</td>' + ''.join('<td>%s</td>' % it(tot[str(a)][ix]) for a in U['anni']) + '</tr></table>'
    return t
TAB_PU = ('<div class="tw">' + griglia(0, 'Ingressi del pubblico per centro e anno. «–»: il centro non compare nel file di quell’anno o ha zero presenze.') + '</div>'
          '<div class="tw">' + griglia(1, 'Presenze ai corsi per centro e anno. Nel 2019 Mincio, Solari e Sant’Abbondio sono a un decimo del 2018: vedi i limiti dei dati.') + '</div>')
t = '<table class="kt">' + CAP % 'Una riga per estate (1 giugno - 31 agosto). Giorno di pioggia: almeno 1 mm a Milano Brera. Temperatura: media delle massime di giugno, luglio e agosto.' + '<tr><th>Estate</th><th>Giorni di pioggia</th><th>Pioggia (mm)</th><th>Max media (°C)</th><th>Romano</th><th>Argelati</th><th>Romano + Argelati</th><th>Cozzi (coperta)</th></tr>'
for e in PPd:
    t += '<tr><td>%d</td><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (e['anno'], e['giorni_pioggia'], ('%.1f' % e['mm']).replace('.', ','), ('%.1f' % e['tmax']).replace('.', ','), it(e['romano']), it(e['argelati']), it(ra(e['anno'])), it(e['cozzi']))
TAB_PP = '<div class="tw">' + t + '</table></div>'
t = '<table class="kt">' + CAP % 'Ingressi del pubblico, centri con almeno 5.000 ingressi sia nel 2010 sia nel 2019, dal calo più forte alla crescita più forte.' + '<tr><th>Centro</th><th>2010</th><th>2019</th><th>Variazione</th></tr>'
for k, a, b in sorted(R5, key=lambda r: r[2] / r[1]):
    p = round(100 * (b / a - 1)); t += '<tr><td>%s</td><td>%s</td><td>%s</td><td>%s%d%%</td></tr>' % (nome(k), it(a), it(b), '+' if p > 0 else ('−' if p < 0 else ''), abs(p))
t += '<tr class="tot"><td>Insieme</td><td>%s</td><td>%s</td><td>−11%%</td></tr></table>' % (it(a0), it(b0))
TAB_PF = '<div class="tw">' + t + '</div>'
HTML = HTML.replace('{{TAB_PU}}', TAB_PU).replace('{{TAB_PP}}', TAB_PP).replace('{{TAB_PF}}', TAB_PF)

# --- 1. il capitolo, tra «Chi li gestisce» e «Il tuo quartiere»
h = prima_di(h, '<!-- ============ 4 ============ -->', HTML)
# --- 2. disegno e dati
h = prima_di(h, '/* ---------- 4. quadretti: chi li gestisce ---------- */', JS)
h = sost(h, 'draw(persone);draw(striscia);draw(raggiungere);draw(mappe);draw(gestione);', 'draw(persone);draw(striscia);draw(raggiungere);draw(mappe);draw(gestione);piscineDati();')
# --- 3. stile
CSS = ('.tw{overflow-x:auto}.hl.mu{grid-template-columns:1fr 1fr}.hl.mu>a:last-child:nth-child(odd){grid-column:auto}\n'
       '.ann{display:grid;grid-template-columns:repeat(5,1fr);gap:6px;margin:.5em 0 .6em}@media(min-width:640px){.ann{grid-template-columns:repeat(10,1fr)}}\n'
       '.ann button{font:inherit;font-weight:700;font-size:.9rem;min-height:44px;border:2px solid var(--ink);background:#fff;color:var(--ink);cursor:pointer;border-radius:0}\n'
       '.ann button[aria-pressed=true]{background:var(--ink);color:#fff}.ann button:focus-visible{outline:3px solid var(--mi);outline-offset:1px}\n'
       'details.piu{border-bottom:0;margin:.8em 0 0}details.piu summary{font-size:.95rem;padding:8px 0;min-height:44px}.tw{overflow-x:auto;margin:.2em 0 .8em}.tw table.kt{min-width:560px}\n')
# il CSS va nello <style> principale: il blocco <!--riserva--> lo rifa riserva_spazio.py e cancellerebbe tutto
h = prima_di(h, '</style>\n<script src="../menu.js" defer>', CSS)
# --- 4. per chi non ha JavaScript e indice dei titoli
h = prima_di(h, '<li><a href="#tuo"><strong>36 su 75</strong>',
  '<li><a href="#t-pu"><strong>14%</strong> degli ingressi del pubblico nei centri sportivi Milanosport, nel 2019, è alla sola piscina Cozzi (125.652 su 890.229).</a></li>'
  '<li><a href="#t-pp"><strong>−47%</strong> ingressi alle piscine all’aperto Romano e Argelati dal 2013 al 2014, l’estate con 31 giorni di pioggia.</a></li>'
  '<li><a href="#t-pf"><strong>−11%</strong> ingressi del pubblico dal 2010 al 2019 negli stessi 19 centri; la piscina Suzzani +71%, la Carella −62%.</a></li>')
h = prima_di(h, '<li><a href="#t-gest"><strong>', '')  # solo controllo: il segno esiste
i = h.index('</ol></div><!--/statico-->')
h = h[:i] + ('<li><a href="#t-pu">Nel 2019 la piscina Cozzi fa da sola un ingresso del pubblico su sette in tutti i centri sportivi Milanosport</a></li>'
             '<li><a href="#t-pp">Nell’estate più piovosa del decennio, il 2014, le piscine all’aperto Romano e Argelati hanno perso quasi metà degli ingressi</a></li>'
             '<li><a href="#t-pf">Dal 2010 al 2019 gli ingressi del pubblico calano in 15 centri Milanosport su 19; la piscina Suzzani cresce del 71%</a></li>') + h[i:]
# --- 5. parole, file, fonti, metodo, limiti
h = prima_di(h, '<dt>Mediana</dt>',
  '<dt>Ingressi del pubblico</dt><dd>Chi entra in un centro Milanosport con il biglietto, per il nuoto libero o l’uso libero dell’impianto (la voce «pubblico presenze» del Comune). Non comprende i corsi, le società sportive, le scuole e gli ingressi gratuiti.</dd>\n'
  '<dt>Presenze ai corsi</dt><dd>Le volte in cui un iscritto a un corso (nuoto, ginnastica e simili) entra nel centro. Una persona iscritta a un corso settimanale conta una presenza a lezione.</dd>\n')
h = prima_di(h, '<li><a href="data/riepilogo.json">',
  '<li><a href="data/piscine_uso.json">Ingressi del pubblico e presenze ai corsi per centro Milanosport e per anno, 2010-2019</a></li>\n'
  '<li><a href="data/piscine_pioggia.json">Estati 2010-2019: giorni di pioggia, millimetri, temperatura e ingressi alle piscine all’aperto e alla Cozzi</a></li>\n')
h = prima_di(h, '<tr><td>Comune di Milano, impianti gestiti da Milanosport nel 2019, solo per controllare i nomi</td>',
  '<tr><td>Comune di Milano, impianti sportivi gestiti da Milanosport, ingressi e presenze 2010&ndash;2019 (dieci file, uno per anno)</td><td>CC BY</td><td>2010&ndash;2019</td><td>21/12/2026</td></tr>\n'
  '<tr><td>ARPA Lombardia, pioggia giornaliera di Milano Brera (come nella pagina Quanto piove) e temperature (come nella pagina Le temperature)</td><td>CC0</td><td>2010&ndash;2019</td><td>gi&agrave; nel sito</td></tr>\n')
h = sost(h, 'che il Comune ha in elenco.</li>', 'che il Comune ha in elenco.</li><li><b>Quanto si usano le piscine.</b> Dati: i dieci file del Comune sugli impianti gestiti da Milanosport, uno per anno, in tre formati diversi (2010-2012, 2013-2015, 2016-2019); un programma li porta a un formato solo e controlla che la somma dei centri sia il totale del Comune. Le estati vanno dal 1 giugno al 31 agosto; un giorno di pioggia è un giorno con almeno 1 mm a Milano Brera, come nella pagina Quanto piove. La correlazione tra giorni di pioggia e ingressi alle piscine all’aperto (Romano e Argelati) nelle dieci estati è −0,85: è un indice di quanto le due serie vanno insieme, non una prova di causa. Nelle frecce entrano i centri con almeno 5.000 ingressi del pubblico sia nel 2010 sia nel 2019. I programmi sono nella cartella <code>sport/</code> del repository.</li>')
LIM = ('<li><b>Ingressi Milanosport, solo fino al 2019.</b> Il Comune ha pubblicato un file per anno dal 2010 al 2019: dopo non ci sono dati, e il Covid non è nei numeri. «Ingressi del pubblico» è la voce «pubblico presenze»: società sportive, scuole e ingressi gratuiti sono a parte e qui non sono sommati. Tre formati diversi tra 2010-2012, 2013-2015 e 2016-2019, con il punto delle migliaia in alcuni anni: li ha uniformati un programma.</li>'
       '<li><b>Corsi del 2019 sospetti.</b> Nel 2019 le presenze ai corsi di Mincio (6.023 contro 55.112 nel 2018), Solari (6.526 contro 61.498) e Sant’Abbondio (4.446 contro 44.445) sono circa un decimo dell’anno prima, mentre gli ingressi del pubblico restano quasi uguali: può essere un errore del file o un cambio di come si contano i corsi, il file non lo spiega. Il totale delle presenze ai corsi del 2019 (716.415) ne risente.</li>'
       '<li><b>Centri che entrano ed escono.</b> Alcuni escono dalla gestione Milanosport (Crespi, XXV Aprile, Bonacossa), altri chiudono per lavori (lo Scarioni nel 2019); la Solari nel 2015 ha solo 7.775 ingressi, e il file non dice perché. Le frecce 2010-2019 escludono i centri con meno di 5.000 ingressi in uno dei due anni. Un calo forte (la Carella ha metà degli ingressi del 2018) può voler dire lavori, orari ridotti o altro.</li>'
       '<li><b>Pioggia e piscine all’aperto.</b> Dieci estati sono poche: il legame con la pioggia è forte (correlazione −0,85) ma è una descrizione. Contano anche il caldo (il 2014 è stata anche l’estate più fresca: 27,8 °C di massima media), le chiusure per lavori e i prezzi. Romano e Argelati aprono solo d’estate, quindi gli ingressi di tutto l’anno sono quelli dell’estate; la Cozzi, coperta, è aperta tutto l’anno. Lo Scarioni, terza piscina all’aperto, è escluso dal grafico perché nel 2019 era chiuso; con lo Scarioni il calo dal 2013 al 2014 è del 49%. La pioggia è quella di una sola stazione (Brera).</li>')
h = sost(h, '</ul><p>Altre pagine sullo stesso tema', LIM + '</ul><p>Altre pagine sullo stesso tema')
h = sost(h, '<a href="../quartiere/">Il tuo quartiere</a>.</p></div></details>', '<a href="../quartiere/">Il tuo quartiere</a>, <a href="../pioggia/">Quanto piove</a>.</p></div></details>')
scrivi(PAG, h)
