"""Capitolo «La città per chi cammina» nella pagina Senza dimora (fonti del 21/12/2026: bagni, vedovelle, panchine, cestini del Comune).
Tre bozze fuse: A (curve estate/inverno + «entro 5 minuti»), B (mappa mese per mese), C (il tuo quartiere).
Dati: docs/senza-dimora/data/cammina.json, fatto da senza-dimora/scripts/cammina_dati_sito.py.
Parte da docs/senza-dimora/index.html ATTUALE (SOLA LETTURA), scrive la bozza in capitoli/senza-dimora/ e l'anteprima docs/anteprima/fc-senza-dimora/.
Uso: python -I -X utf8 fai_cammina.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(R, 'docs', 'senza-dimora', 'data', 'cammina.json'), encoding='utf-8'))
def it(x, n=0):
    r = ('%.*f' % (n, x)).replace('.', ',')
    return r
def mig(n): return '{:,}'.format(int(n)).replace(',', '.')
c, ci, cu = D['conteggi'], D['citta'], D['curve']
pt = c['bagni_per_tipo']; N, FISSI, ANN, STAG = c['bagni'], pt['fisso / permanente'], pt['mobile / annuale'], pt['mobile / marzo - ottobre']
assert (N, FISSI, ANN, STAG) == (210, 55, 66, 89) and N - STAG == 121
o_e, o_i = round(100 * ci['bagno_estate']['oltre15']), round(100 * ci['bagno_inverno']['oltre15'])
assert (o_e, o_i) == (13, 27)
e15, i15 = round(100 * cu['bagno_estate'][15]), round(100 * cu['bagno_inverno'][15])
assert (e15, i15) == (87, 73) and abs((100 - o_e) - e15) <= 1
b5, i5, e5 = round(100 * ci['panchina']['entro5']), round(100 * ci['bagno_inverno']['entro5']), round(100 * ci['bagno_estate']['entro5'])
assert (b5, i5, e5) == (94, 12, 15)
nil = D['nil']; ok = [q for q in nil if q['ab'] >= 3000]
senza = [q for q in ok if q['bagni_inv'] == 0]
sen_ab = sum(q['ab'] for q in senza); assert (len(senza), sen_ab) == (29, 502143)
top = [q['n'].split(' - ')[0] for q in sorted(senza, key=lambda q: -q['ab'])[:4]]
aff = [q for q in nil if q['n'] == 'Affori'][0]
a_e, a_i = round(aff['m_bagno_est']), round(aff['m_bagno_inv']); assert (aff['bagni'], a_e, a_i) == (7, 7, 24) and aff['bagni_inv'] == 0
# bagni mobili dentro un parco: 131 su 155 (s03 del 21/12: dato del Comune, campo «ubicazione»); non è nel file del sito, quindi lo scriviamo come numero della fonte
PARCO, MOBILI = 131, ANN + STAG; assert MOBILI == 155
T_CURVE = 'D’inverno, quando servono di più, chiudono %d bagni pubblici su %d: i milanesi a più di un quarto d’ora a piedi dal più vicino raddoppiano, dal %d%% al %d%%' % (STAG, N, o_e, o_i)
T_CINQUE = 'Entro cinque minuti a piedi da casa c’è una panchina nel verde per il %d%% dei milanesi, un bagno pubblico per il %d%% d’inverno' % (b5, i5)
T_MAPPA = 'Su %d bagni pubblici del Comune solo %d sono fissi: %d sono mobili e aperti solo da marzo a ottobre' % (N, FISSI, STAG)
T_QUART = 'Ad Affori d’inverno il bagno pubblico più vicino passa da %d a %d minuti a piedi: cerca il tuo quartiere' % (a_e, a_i)
SENZA = ('D’inverno %d quartieri con almeno 3.000 abitanti non hanno nessun bagno pubblico aperto dentro i loro confini: ci vivono %s persone. I più popolosi sono %s.' % (len(senza), mig(sen_ab), ', '.join(top[:3]) + ' e ' + top[3]))
HTML = open(os.path.join(QUI, 'cap_cammina.html'), encoding='utf-8').read()
for k, v in {'@@T_CURVE@@': T_CURVE, '@@T_CINQUE@@': T_CINQUE, '@@T_MAPPA@@': T_MAPPA, '@@T_QUARTIERI@@': T_QUART, '@@E15@@': '%d%%' % e15, '@@I15@@': '%d%%' % i15,
             '@@PAN@@': mig(c['panchine']), '@@PANKM@@': str(round(c['panchine_km'])), '@@COMM@@': str(c['panchine_commemorative']),
             '@@PARCO@@': str(PARCO), '@@MOBILI@@': str(MOBILI), '@@N_FISSI@@': str(FISSI), '@@N_ANN@@': str(ANN), '@@N_STAG@@': str(STAG), '@@N_VED@@': str(c['vedovelle']),
             '@@N_BAGNI@@': str(N), '@@SENZA@@': SENZA}.items():
    assert k in HTML, k
    HTML = HTML.replace(k, v)
assert '@@' not in HTML
JS = open(os.path.join(QUI, 'cap_cammina.js'), encoding='utf-8').read() + '\n'
CSS = ('.cm-sc{overflow-x:auto}.kt{border-collapse:collapse;width:100%;font-size:.85rem}.kt th,.kt td{padding:5px 6px;border-bottom:1px solid var(--grid);text-align:right;vertical-align:top}.kt th:first-child,.kt td:first-child{text-align:left}'
       '.cm-mesi{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;margin:.5em 0}.cm-mesi button{font:inherit;font-size:.92rem;font-weight:700;min-height:44px;border:2px solid var(--ink);background:#fff;color:var(--ink);cursor:pointer;padding:4px 2px;border-radius:4px}'
       '.cm-mesi button.inv{border-color:var(--m4)}.cm-mesi button[aria-pressed="true"]{background:var(--ink);color:#fff}.cm-mesi button.inv[aria-pressed="true"]{background:var(--m4);border-color:var(--m4)}'
       '.cm-stato{display:flex;align-items:center;gap:12px;margin:.4em 0 .6em}.cm-stato b{font-size:2.4rem;line-height:1;letter-spacing:-.02em}.cm-stato span{font-size:.92rem;color:var(--ink2);line-height:1.3}'
       '.cm-ved{display:flex;align-items:center;gap:8px;min-height:44px;font-size:.92rem;font-weight:600}.cm-ved input{width:22px;height:22px;accent-color:#0b0d12}'
       '#ch-cm-curve svg text,#ch-cm-mappa svg text{paint-order:stroke;stroke:#fff;stroke-width:3px;stroke-linejoin:round}'
       '.cm-tab{border-collapse:separate;border-spacing:2px;width:100%;font-size:.88rem;table-layout:fixed}.cm-tab th{font-weight:700;text-align:center;padding:4px 2px;font-size:.8rem;color:var(--ink2);line-height:1.15}'
       '.cm-tab th:first-child,.cm-tab tbody th{text-align:left;width:34%;padding:6px 4px 6px 0}.cm-tab tbody th{font-weight:600;font-size:.88rem;line-height:1.15;overflow-wrap:anywhere}.cm-tab td{text-align:center;font-weight:700;padding:8px 2px}'
       '.cm-tab tr.ev th{font-weight:800;border-left:4px solid var(--mi);padding-left:6px}')
h = leggi('senza-dimora')
h = sost(h, '</style><script src="../menu.js" defer>', CSS + '</style><script src="../menu.js" defer>')
# testo di apertura
h = sost(h, 'E quante persone hanno la residenza in un campo o in una struttura di accoglienza.</p>',
         'E quante persone hanno la residenza in un campo o in una struttura di accoglienza. In fondo, un capitolo sulla città per chi cammina: dove sono i bagni pubblici, le fontanelle e le panchine.</p>')
# chi non ha JavaScript
H8 = 'bagni pubblici su %d chiudono da novembre a febbraio: i milanesi a più di un quarto d’ora a piedi dal più vicino passano dal %d%% al %d%%.' % (N, o_e, o_i)
h = sost(h, '</ul><ol><li><a href="#t-serie">1.225 iscritti', '<li><a href="#t-cm-curve"><strong>%d</strong> %s</a></li></ul><ol><li><a href="#t-serie">1.225 iscritti' % (STAG, H8))
h = sost(h, '</ol></div><!--/statico-->', '<li><a href="#t-cm-curve">%s</a></li><li><a href="#t-cm-cinque">%s</a></li><li><a href="#t-cm-mappa">%s</a></li><li><a href="#t-cm-quartieri">%s</a></li></ol></div><!--/statico-->' % (T_CURVE, T_CINQUE, T_MAPPA, T_QUART))
# ottavo numero grande
h = sost(h, "+'% nel resto di Milano.'}\n  ];",
         "+'% nel resto di Milano.'},\n    {c:'#1d64a8',h:'t-cm-curve',n:'" + str(STAG) + "',u:'',p:'" + H8 + "'}\n  ];")
# capitolo: dopo «Fuori da una casa», prima del fondo
h = prima_di(h, '<div class="fondo">', HTML.lstrip('\n') + '\n')
h = prima_di(h, '/* ---------- in fondo ---------- */', JS)
h = sost(h, 'draw(fuori);\n  limiti();', 'draw(fuori);cmInit();\n  limiti();') if 'draw(fuori);\n  limiti();' in h else sost(h, 'draw(fuori);', 'draw(fuori);cmInit();')
# limiti, metodo, file, fonti
LIM = [
 '<b>Cammina: i servizi sono quelli del Comune, non tutti quelli che esistono.</b> Contano i bagni pubblici del Comune (%d), le vedovelle (%d), le panchine e i cestini dei parchi e dei giardini. Non ci sono i bagni dei bar, delle stazioni, dei centri commerciali o delle strutture di accoglienza, né le panchine di piazze, fermate e marciapiedi: «entro 5 minuti da una panchina» vuol dire in realtà «entro 5 minuti da un giardino con panchine», e i cestini valgono lo stesso.' % (N, c['vedovelle']),
 '<b>Cammina: il file dei bagni non dice orari, prezzo né accessibilità.</b> «Fisso / permanente», «mobile / annuale» e «mobile / marzo - ottobre» sono le parole del Comune: non sappiamo a che ora apra ogni bagno, se sia gratuito, se si entri in carrozzina, né se sia aperto oggi. Il file delle vedovelle (aggiornato il 20 dicembre 2026) non dice quali funzionano. I mesi di chiusura sono dedotti dal tipo («solo marzo-ottobre»): non è un calendario ufficiale mese per mese.',
 '<b>Cammina: i minuti sono una stima per i residenti, non per chi vive in strada.</b> Sono minuti a piedi lungo le strade (OpenStreetMap) a 4,5 km all’ora, dalla porta di casa (numeri civici residenziali), pesando ogni quartiere per i suoi residenti del 2025: lo stesso metodo della pagina «La città dei 15 minuti». Chi vive in strada parte da altri posti, cammina più piano o più in fretta, e può non poter entrare in un bagno o in un parco: questi numeri non dicono dove le persone senza dimora trovano davvero un servizio.',
 '<b>Cammina: nei quartieri il numero è quello di chi sta a metà classifica.</b> Per ogni quartiere si dà la mediana dei residenti; chi abita ai margini può stare più lontano. Il bagno più vicino può stare nel quartiere accanto: il calcolo lo conta, e infatti un quartiere senza bagni aperti d’inverno (%d con almeno 3.000 abitanti) ha comunque dei minuti a piedi finiti. Sono esclusi i quartieri con meno di 3.000 abitanti.' % len(senza),
]
MET = [
 '<b>La città per chi cammina.</b> Bagni (ds630), vedovelle (ds502), panchine (ds2748) e cestini (ds3036) vengono dal portale dei dati del Comune (CC BY). Per ogni civico residenziale si cerca il servizio più vicino sulla rete delle strade a piedi di OpenStreetMap (4,5 km/h); i minuti si pesano sui residenti 2025 del quartiere. I bagni «mobile / marzo - ottobre» sono tolti per i mesi da novembre a febbraio. Un programma (<code>senza-dimora/scripts/cammina_dati_sito.py</code>, sui conti di <code>s03_cammina_conti.py</code>) ricalcola e controlla i numeri dei titoli.',
]
def js_list(L): return ',\n   ' + ',\n   '.join(json.dumps(x, ensure_ascii=False) for x in L)
h = prima_di(h, "   '<b>Solo conteggi.</b>", '   ' + ',\n   '.join(json.dumps(x, ensure_ascii=False) for x in LIM) + ',\n')
h = sost(h, "   '<b>Pagina costruita da un programma</b>", '   ' + ',\n   '.join(json.dumps(x, ensure_ascii=False) for x in MET) + ",\n   '<b>Pagina costruita da un programma</b>")
h = sost(h, '<li><a href="data/riepilogo.json">Tutti i numeri di questa pagina</a></li>', '<li><a href="data/cammina.json">Bagni, vedovelle e minuti a piedi per quartiere (capitolo «La città per chi cammina»)</a></li>\n<li><a href="data/riepilogo.json">Tutti i numeri di questa pagina</a></li>')
h = sost(h, '<p>Programmi e note: ', '<p><b>La città per chi cammina.</b> Comune di Milano, portale dati: <a href="https://dati.comune.milano.it/dataset/ds630-servizi-igienici-pubblici">servizi igienici pubblici (ds630)</a>, <a href="https://dati.comune.milano.it/dataset/ds502_vedovelle-fontanelle-nel-comune-di-milano">vedovelle (ds502)</a>, <a href="https://dati.comune.milano.it/dataset/ds2748_territorio-localizzazione-delle-panchine">panchine (ds2748)</a> e cestini (ds3036), licenza CC BY; quartieri e residenti 2025: Comune di Milano (CC BY). Strade: © OpenStreetMap, ODbL. Dati scaricati il 20 dicembre 2026.</p>\n<p>Programmi e note: ')
scrivi('senza-dimora', h)
