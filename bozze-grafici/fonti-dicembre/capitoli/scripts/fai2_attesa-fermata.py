"""Pagina «Quanto aspetti alla fermata» (attesa-fermata): CAPITOLO NUOVO «I tram e i bus tagliati, 2016-2026» (idea 7 del 19/12/2026, bozze A+B+C
in _idee/idee_2026-12-19/fiumi-bus/bozze/bus_a|b|c): mappa dei 88 quartieri con la variazione dei passaggi di superficie, mappa ad aste fermata per fermata
con «cerca la tua fermata» e le fermate rimaste senza mezzi, corse per tipo di mezzo 2016-2019-2026, linea per linea 2016 contro 2026, tabella dei dati.
Il capitolo «Milano si sveglia» (fai_attesa-fermata.py) è GIÀ pubblicato e non viene riapplicato: si parte dalla pagina pubblicata ATTUALE.
Dati: NUOVO docs/attesa-fermata/data/bus_2016_2026.json (178 KB, da attesa-fermata/scripts/bus_tagliati_dati.py) + risveglio_forme.json (già pubblicato).
Prima di costruire è stata verificata la differenza con lo studio TRASPOL del Politecnico (bus urbani 2016: loro 16.778 corse, noi 10.288):
vedi _idee/idee_2026-12-19/fiumi-bus/script/b06_verifica_traspol.py e attesa-fermata/NOTE.md.
Scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/attesa-fermata/ e l'anteprima docs/anteprima/fc-attesa-fermata/.
Uso: python -I -X utf8 attesa-fermata/scripts/bus_tagliati_dati.py ; python -I -X utf8 fai2_attesa-fermata.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
P = 'attesa-fermata'
B = json.load(open(os.path.join(R, 'docs', P, 'data', 'bus_2016_2026.json'), encoding='utf-8'))
def it(n): return '{:,}'.format(int(round(n))).replace(',', '.')
def dec(x): return ('%.1f' % x).replace('.', ',')
def sg(p): r = round(p); return ('+' if r > 0 else '−' if r < 0 else '') + str(abs(r)) + '%'

# ---- numeri, ricalcolati dal file dati del sito ----
T = B['tot']; pct = 100 * (T['2026'] - T['2016']) / T['2016']
assert (T['2016'], T['2019'], T['2026']) == (487705, 483620, 409597) and round(pct, 1) == -16.0
meno = T['2016'] - T['2026']; assert meno == 78108
q = B['q']; calo = sum(1 for x in q if x['b'] < x['a']); assert (calo, len(q)) == (71, 88)
vuote = {p[4] for p in B['p'] if p[3] == 0}; assert len(vuote) == 29 and sum(1 for p in B['p'] if p[3] == 0) == 42
C = B['corse']; assert (C['2016']['bus'], C['2019']['bus'], C['2026']['bus']) == (10288, 10252, 8399)
L50 = [l for l in B['L'] if l[0] == '50' and l[1] == 'bus'][0]; assert (L50[2], L50[3]) == (351, 149)
assert 0.55 < 1 - L50[3] / L50[2] < 0.6   # «quasi sei corse su dieci»
m4 = B['m4']; assert m4['oltre_800m_M4'][2] == -13.1 and m4['entro_800m_M4'][2] == -26.6
tr = B['traspol']; assert tr['tabella1_2016']['bus'] == 16778 and tr['noi_2016_bus_giorno_intero'] == 12176
n16 = tr['noi_2016_lun_ven_6_21']; somma = n16['bus'] + n16['tram'] + n16['metro']; assert somma == 16743

T_A = 'In %d quartieri su %d passano meno tram e bus che nel 2016' % (calo, len(q))
T_B = '%d fermate di tram e bus del 2016 oggi non hanno più nessun mezzo entro 150 metri' % len(vuote)
T_M = 'I bus urbani facevano %s corse al giorno nel 2016, %s nel 2019, %s oggi: il taglio è arrivato dopo il 2019' % (it(C['2016']['bus']), it(C['2019']['bus']), it(C['2026']['bus']))
T_C = 'La linea 50 ha perso quasi sei corse su dieci: da %d a %d al giorno' % (L50[2], L50[3])

def elenco(ll):
    g = {'tram': [], 'bus': [], 'N': [], 'BdQ': [], 'bus_sub': []}
    for k in ll:
        n, m = k.split('|')
        g['N' if n.startswith('N') else 'BdQ' if n.startswith('BdQ') else m].append(n)
    et = {'tram': 'tram', 'bus': 'bus', 'N': 'notturni', 'BdQ': 'BdQ', 'bus_sub': 'suburbani'}
    return '; '.join(('%s %s' % (et[k], ', '.join(v))) if k != 'BdQ' else ', '.join(v) for k, v in g.items() if v)
SOLO16, SOLO26 = elenco(B['solo16']), elenco(B['solo26'])

HTML = open(os.path.join(QUI, 'cap2_%s.html' % P), encoding='utf-8').read()
for k, v in {'@@PCT@@': sg(pct), '@@MENO@@': it(meno), '@@LONTANO@@': sg(m4['oltre_800m_M4'][2]), '@@T_A@@': T_A, '@@T_B@@': T_B, '@@VUOTE@@': str(len(vuote)),
             '@@T_M@@': T_M, '@@T_C@@': T_C, '@@LONTANO_N@@': dec(-m4['oltre_800m_M4'][2]), '@@VICINO_N@@': dec(-m4['entro_800m_M4'][2]),
             '@@SOLO16@@': SOLO16, '@@SOLO26@@': SOLO26}.items():
    assert k in HTML, k
    HTML = HTML.replace(k, v)
assert '@@' not in HTML
JS = open(os.path.join(QUI, 'cap2_%s.js' % P), encoding='utf-8').read() + '\n'

CSS = """.bt-num{display:grid;grid-template-columns:repeat(3,1fr);border-top:3px solid var(--nero);border-bottom:1px solid var(--nero);margin:12px 0 6px}
.bt-num a{display:block;color:var(--nero);text-decoration:none;padding:10px 8px 10px 0;border-right:1px solid var(--riga)}
.bt-num a+a{padding-left:8px}.bt-num a:last-child{border-right:0}
.bt-num b{display:block;font-size:30px;line-height:1;letter-spacing:-.02em}
.bt-num span{display:block;font-size:13px;color:#333;margin-top:5px;line-height:1.25}
@media (max-width:420px){.bt-num b{font-size:26px}}
.bt-leg{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:13px;color:#333;margin:8px 0 6px;align-items:flex-end}
.bt-leg i{display:inline-block;width:14px;height:14px;vertical-align:-2px;margin-right:5px}
.bt-leg i.bt-asta{width:3px;height:20px;background:#d96a0b;vertical-align:0}
#bt-mappa-a svg,#bt-mappa-b svg{margin:4px auto 0;max-width:560px}
.scheda.bt-info{min-height:72px;margin:8px 0;border-left-color:#d96a0b}
#bt-sel{margin:0 0 6px;width:100%;max-width:340px}
.titolo.bt-t2{font-size:19px;margin:22px 0 4px}
.bt-riga{display:grid;grid-template-columns:minmax(0,11.5em) 1fr 3.2em;align-items:center;gap:6px;font-size:14px;margin:4px 0;cursor:pointer}
.bt-riga span:first-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bt-riga .n{text-align:right;font-variant-numeric:tabular-nums;font-weight:700}
.bt-riga.bt-sep{display:block;color:#555;margin-top:12px;cursor:default}
.bt-asse{position:relative;height:16px}
.bt-asse .z{position:absolute;left:50%;top:-3px;bottom:-3px;width:1px;background:var(--nero)}
.bt-asse .b{position:absolute;top:0;height:16px}
#bt-q{font:inherit;font-size:16px;width:100%;padding:9px 10px;border:2px solid var(--nero);border-radius:0;margin:6px 0 4px}
.bt-ris{list-style:none;margin:0;padding:0}
.bt-ris li{border-bottom:1px solid var(--riga);padding:9px 0;font-size:15px}
.bt-qn{font-size:13px;color:#555}
.bt-m{display:grid;grid-template-columns:40px 1fr;gap:3px 8px;align-items:center;font-size:13px;color:#333;margin:5px 0 3px}
.bt-bar{height:10px}
.bt-vuote{font-size:15px;padding-left:24px;margin:6px 0}
.bt-vuote li{margin:0 0 5px}
@media (min-width:700px){.bt-vuote{columns:2;column-gap:28px}.bt-vuote li{break-inside:avoid}}
.schede.bt-filtri{margin:12px 0 8px}
.schede.bt-filtri button{font-size:15px;padding:10px 2px;min-height:44px}
details.bt-tab{border-top:2px solid var(--nero);border-bottom:1px solid var(--nero);margin:28px 0 10px;padding:8px 0}
details.bt-tab summary{font-weight:700;cursor:pointer;font-size:17px;min-height:30px}
details.bt-tab table{font-size:14px}
details.bt-tab caption{text-align:left;font-weight:700;margin:14px 0 4px;font-size:15px}
"""
h = leggi(P)
# ---- 1. stile
h = sost(h, 'p.vai{font-size:16px;font-weight:700;margin:12px 0 0}\n</style>', 'p.vai{font-size:16px;font-weight:700;margin:12px 0 0}\n' + CSS + '</style>')
# ---- 2. elenco per chi non ha JavaScript e rimando in alto
STAT = ''.join('<li><a href="#%s">%s</a></li>' % (a, t) for a, t in (('t-bt-a', T_A), ('t-bt-b', T_B), ('t-bt-m', T_M), ('t-bt-c', T_C)))
h = sost(h, '<li><a href="#t-sv">Alle 3 di notte i mezzi pubblici fermano 966 volte in un’ora in tutta Milano. Alle 7, 32.798 volte</a></li></ol>',
         '<li><a href="#t-sv">Alle 3 di notte i mezzi pubblici fermano 966 volte in un’ora in tutta Milano. Alle 7, 32.798 volte</a></li>' + STAT + '</ol>')
h = sost(h, '<p class="vai"><a href="#sveglia">Prima, guarda come Milano si sveglia: quattro mappe dalle 3 alle 7 del mattino &darr;</a></p>',
         '<p class="vai"><a href="#sveglia">Prima, guarda come Milano si sveglia: quattro mappe dalle 3 alle 7 del mattino &darr;</a></p>\n'
         '  <p class="vai"><a href="#tagli">E i tram e i bus tagliati dal 2016: %s di passaggi alle fermate, quartiere per quartiere e fermata per fermata &darr;</a></p>' % sg(pct))
# ---- 3. il capitolo, dopo «Milano si sveglia» e prima dei limiti
h = sost(h, '<h2 id="limiti">Limiti dei dati</h2>', HTML + '\n<h2 id="limiti">Limiti dei dati</h2>')
# ---- 4. il codice: dopo svCarica(), e avvia() chiama btCarica()
h = sost(h, '  svCarica();\n}', '  svCarica();\n  btCarica();\n}')
h = sost(h, "fetch('data/fermate.json')", JS + "fetch('data/fermate.json')")
# ---- 5. limiti, file, fonti
LIM = [
 '<b>Tram e bus tagliati: orari, non corse vere.</b> Il confronto usa gli orari programmati di un martedì, un mercoledì e un giovedì di novembre (15-17/11/2016, 19-21/11/2019, 24-26/11/2026), la media dei tre giorni. Le corse saltate non ci sono: se nel 2026 ne saltano più che nel 2016, il taglio vero è più grande. Nel 2026 alcune linee hanno percorsi provvisori per i cantieri (tram 4, 7 e 16), nel 2016 per i lavori della M4 (54, 94, 175).',
 '<b>Tram e bus tagliati: cosa è un passaggio.</b> Un passaggio è un mezzo che si ferma a una fermata: un quartiere attraversato da molte linee ne ha tanti. Per quartiere si contano le fermate dentro il confine; quelle sul bordo possono finire nel quartiere accanto. Nella mappa ad aste ogni asta somma i passaggi di tutte le fermate entro 150 metri da una fermata del 2016, quindi aste vicine contano in parte gli stessi mezzi. Le 29 fermate «rimaste senza mezzi» sono 42 pali (spesso uno per verso di marcia).',
 '<b>Tram e bus tagliati: il metrò è a parte.</b> Dove è arrivata la M4 alcune linee di superficie sono state tolte o accorciate apposta. Per questo contiamo anche solo le fermate a più di 800 metri da una stazione M4: lì il calo è del %s%%, contro il %s%% vicino alla M4.' % (dec(-m4['oltre_800m_M4'][2]), dec(-m4['entro_800m_M4'][2])),
 '<b>Tram e bus tagliati: il 2019.</b> Nel file del 2019 due fermate su tre non hanno l’orario (lo hanno solo le fermate principali): i passaggi del 2019 sono contati sull’intera giornata, e le corse tra le 6 e le 21 con l’orario di partenza.',
 '<b>Tram e bus tagliati: il confronto con il Politecnico.</b> Il laboratorio TRASPOL del Politecnico di Milano (Beria e Battilocchi, dicembre 2024) ha fatto per primo questo confronto, con gli stessi orari del novembre 2016 e quelli del dicembre 2024. Per metrò, tram, filobus e bus suburbani i nostri conti del 2016 coincidono con i loro (scarti sotto lo 0,5%%), e così gli intervalli tra un mezzo e l’altro, linea per linea. Per i bus urbani la loro tabella riporta %s corse tra le 6 e le 21; noi ne contiamo %s. Nel file degli orari i bus urbani fanno %s corse in tutta la giornata, notte compresa: %s non può essere il conto dei soli bus urbani, ed è quasi uguale alla somma di bus urbani, tram e metrò (%s). Per questo il loro calo dei bus urbani (−15%%, 2016-2024) e il nostro (%s, 2016-2026) non si possono confrontare.' % (
     it(tr['tabella1_2016']['bus']), it(n16['bus']), it(tr['noi_2016_bus_giorno_intero']), it(tr['tabella1_2016']['bus']), it(somma), sg(100 * (C['2026']['bus'] - C['2016']['bus']) / C['2016']['bus'])),
]
h = sost(h, '  <li>Residenti per quartiere: anagrafe del Comune, fine 2025.', ''.join('  <li>%s</li>\n' % x for x in LIM) + '  <li>Residenti per quartiere: anagrafe del Comune, fine 2025.')
h = dopo(h, '(JSON, confini del Comune di Milano, CC BY)</li>',
         '\n  <li><a href="data/bus_2016_2026.json" download>I tram e i bus tagliati</a>: passaggi per quartiere e per fermata, corse per linea e per tipo di mezzo, 2016, 2019 e 2026 (JSON)</li>')
h = sost(h, 'Dati elaborati dal sito (conteggio delle partenze per ora e per quartiere).</p></footer>',
         'Dati elaborati dal sito (conteggio delle partenze per ora e per quartiere).</p>'
         '<p><b>I tram e i bus tagliati.</b> Orari AMAT/ATM in formato GTFS del 14 novembre 2016 (versione 109) e del 18 novembre 2019 (versione 206), dall’archivio pubblico di TransitFeeds/OpenMobilityData '
         '(scaricati da amat-mi.it; i file non riportano una licenza, oggi gli stessi orari sono pubblicati dal Comune con licenza CC BY 4.0), e del 26 ottobre 2026 (ds929, CC BY 4.0). '
         'Studio di riferimento: P. Beria, T. Battilocchi, «Rapporto indipendente sul trasporto pubblico a Milano. La rete di superficie di Milano 2016-2024», TRASPOL Report 1/2024, Politecnico di Milano.</p></footer>')
scrivi(P, h)
