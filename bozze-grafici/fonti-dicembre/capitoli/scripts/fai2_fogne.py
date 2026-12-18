"""Capitolo «I fiumi sotto l'asfalto» nella pagina Acqua e fogne (idea 6 del 19/12/2026, tre bozze: mappa con cursore dell'anno,
curva e calendario delle date, una striscia per corso d'acqua). Dati: docs/fogne/data/fiumi_coperti.json e fiumi_cronologia.csv, creati da
fogne-depurazione/scripts/fiumi_dati_sito.py (che parte da _idee/idee_2026-12-19/fiumi-bus). Il Seveso a nord di viale Zara (1953-1975) ha l'anno di
fine ipotizzato e così è scritto ovunque. Il grafico del profilo del Lambro (fai_fogne.py, già pubblicato) non viene toccato.
Parte da docs/fogne/index.html ATTUALE (SOLA LETTURA), scrive la bozza in capitoli/fogne/ e l'anteprima docs/anteprima/fc-fogne/.
Uso: python -I -X utf8 fai2_fogne.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(R, 'docs', 'fogne', 'data', 'fiumi_coperti.json'), encoding='utf-8'))
def it(x, n=1): return ('%.*f' % (n, x)).replace('.', ',')
# ---- numeri, ricalcolati dai dati ----
Y, YI = {}, {}
for r in D['righe']:
    if not r['km']: continue
    n = r['a'] - r['da'] + 1
    o = YI if r['ip'] else Y
    for y in range(r['da'], r['a'] + 1): o[y] = o.get(y, 0) + r['km'] / n
som = lambda o, a, b: sum(o.get(y, 0) for y in range(a, b + 1))
t29 = som(Y, 1929, 1939) + som(YI, 1929, 1939)
b_no = som(Y, 1950, 1971); b_si = b_no + som(YI, 1950, 1971)
dat = sum(Y.values()) + sum(YI.values())
cop, sco = D['tot']['coperti'], D['tot']['scoperti']; pct = 100 * cop / (cop + sco)
assert round(t29, 1) == 11.7 and round(b_si, 1) == 19.2 and 16.0 < b_no < 16.2 and round(dat, 1) == 31.6 and round(pct, 1) == 40.5
assert round(cop) == 121 and round(cop + sco) == 299
senza_km = sum(1 for r in D['righe'] if not r['km']); assert senza_km == 7
barre = {b['n']: b for b in D['barre']}
ol = sum(x['km'] for x in barre['Olona']['parti']); assert round(ol) == 9
dar = 2.19   # km di «Olona - Ramo Darsena» in OSM (data/fiumi_km_osm.csv della cartella di lavoro)
b_no_ol = b_no - dar
assert b_no_ol > t29 and round(b_no_ol) == 14
KM_BOOM, KM_BOOM_NO, KM_29 = str(round(b_si)), str(round(b_no)), str(round(t29))
T_MAPPA = 'Quattro chilometri d’acqua su dieci, a Milano, scorrono sotto l’asfalto: %s km coperti su %s' % (str(round(cop)), str(round(cop + sco)))
T_CURVA = 'Negli anni del boom Milano ha coperto più acqua che quando chiuse i Navigli: da %s a %s km nel 1950-71, contro %s km nel 1929-39' % (KM_BOOM_NO, KM_BOOM, KM_29)
T_CAL = 'Quindici interventi in 140 anni, e per %d non abbiamo trovato quanti chilometri erano' % senza_km
T_FIUMI = 'L’Olona attraversa Milano per %d km e non si vede mai: coperta tra il 1935 e il 1970' % round(ol)
NOTA_CURVA = ('Il Seveso a nord di viale Zara (%s km) è coperto «dopo il Piano regolatore del 1953»: la fonte non scrive l’anno di fine, il 1975 è una nostra ipotesi. '
              'Senza di lui il 1950-71 vale %s km, contro i %s del 1929-39; le due curve sono la stessa cosa con e senza questo tratto.') % (it(sum(YI.values())), it(b_no), it(t29))
def sw(c, t, extra=''): return '<span><i class="ln" style="background:%s%s"></i>%s</span>' % (c, extra, t)
LEG = ('<span><i class="ln" style="background:#4f93cf"></i>a cielo aperto</span><span><i class="ln" style="background:#8f3f00"></i>coperto 1929-1939</span>'
       '<span><i class="ln" style="background:#F58220"></i>coperto dal 1950</span><span><i class="ln" style="background:none;border-top:3px dashed #F58220;height:0"></i>tratteggio: lavori in corso, o fine ipotizzata</span>'
       '<span><i class="ln" style="background:#8a8a8a"></i>coperto, data non trovata</span>')
HTML = open(os.path.join(QUI, 'cap2_fogne.html'), encoding='utf-8').read()
for k, v in {'@@T_MAPPA@@': T_MAPPA, '@@T_CURVA@@': T_CURVA, '@@T_CAL@@': T_CAL, '@@T_FIUMI@@': T_FIUMI, '@@KM_TOT@@': str(round(cop + sco)), '@@KM_COP@@': str(round(cop)),
             '@@KM_DAT@@': it(dat), '@@KM_BOOM@@': KM_BOOM, '@@KM_BOOM_NO@@': KM_BOOM_NO, '@@NOTA_CURVA@@': NOTA_CURVA, '@@LEGENDA@@': LEG}.items():
    assert k in HTML, k
    HTML = HTML.replace(k, v)
assert '@@' not in HTML
JS = open(os.path.join(QUI, 'cap2_fogne.js'), encoding='utf-8').read() + '\n'
CSS = ('.hl>a:nth-child(7){grid-column:1/-1}'
       '.fi-anno{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin:.5em 0 0}.fi-anno b{font-size:2.4rem;line-height:1;letter-spacing:-.02em}.fi-anno span{font-size:.92rem;color:var(--ink2)}'
       '.fi-r{width:100%;margin:8px 0 0;height:32px;accent-color:#0b0d12}.fi-tacche{display:flex;justify-content:space-between;font-size:.8rem;color:var(--mut)}'
       '.fi-salti{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}.fi-salti button{font:inherit;font-size:.92rem;font-weight:700;min-height:44px;min-width:56px;border:2px solid var(--ink);background:#fff;color:var(--ink);cursor:pointer;padding:4px 10px}'
       '.fi-salti button[aria-pressed="true"]{background:var(--ink);color:#fff}'
       '#ch-fi-mappa svg text,#ch-fi-curva svg text,#ch-fi-cal svg text{paint-order:stroke;stroke:#fff;stroke-width:3px;stroke-linejoin:round}'
       '.fi-f{margin:14px 0 4px}.fi-t{display:flex;justify-content:space-between;align-items:baseline;gap:8px;flex-wrap:wrap}.fi-t b{font-size:1rem}.fi-t span{font-size:.85rem;color:var(--ink2)}'
       '.fi-s{display:flex;gap:2px;height:22px;margin:5px 0 3px}.fi-s div{height:22px;min-width:3px;cursor:pointer}.fi-q{font-size:.85rem;color:var(--ink2);line-height:1.3}'
       '.fi-sc{display:flex;justify-content:space-between;font-size:.8rem;color:var(--mut);border-top:1px solid var(--ink);padding-top:3px;margin-top:10px}')
h = leggi('fogne')
h = sost(h, '</style><script src="../menu.js" defer>', CSS + '</style><script src="../menu.js" defer>')
# testo statico (chi non ha JavaScript)
FRASE = 'dei corsi d’acqua dentro Milano scorre sotto l’asfalto (%s km coperti su %s, secondo OpenStreetMap).' % (str(round(cop)), str(round(cop + sco)))
h = prima_di(h, '</ul><ol><li><a href="#t-flusso">', '<li><a href="#t-fi-mappa"><strong>%s%%</strong> %s</a></li>' % (it(pct), FRASE))
SEV = 'Le piene forti del Seveso, oltre 1,5 metri, sono meno frequenti dopo il 2014, ma non spariscono</a></li>'
h = dopo(h, SEV, '<li><a href="#t-fi-mappa">%s</a></li><li><a href="#t-fi-curva">%s</a></li><li><a href="#t-fi-cal">%s</a></li><li><a href="#t-fi-fiumi">%s</a></li>' % (T_MAPPA, T_CURVA, T_CAL, T_FIUMI))
# settimo numero grande (a tutta larghezza, come nella pagina del metrò)
h = sost(h, "+' m sotto il livello del 2010.'}\n  ];",
         "+' m sotto il livello del 2010.'},\n    {c:'#00A19A',h:'t-fi-mappa',n:'%s',u:'%%',p:'%s'}\n  ];" % (it(pct), FRASE))
h = prima_di(h, '<!-- ============ 3b. droghe ============ -->', HTML)
h = prima_di(h, '/* ---------- 3b. le droghe nelle acque di scarico ---------- */', JS)
h = sost(h, 'limiti();metodo();', 'fiInit();limiti();metodo();')
# limiti, metodo, parole, file, fonti
LIM = [
 '<b>Fiumi coperti: le date coprono circa un quarto dell’acqua coperta.</b> OpenStreetMap vede nel comune %s km di corsi d’acqua coperti (su %s): con data e lunghezza ne abbiamo %s. Per Garbogera, Merlata, gran parte della Vettabbia e del Redefossi verso corso Lodi e per le rogge minori non abbiamo trovato nessuna data. Il confronto tra anni Trenta e anni del boom vale solo per i tratti datati. Il Comune dichiara %s km tombinati su 516 di reticolo minore (cifra riportata dai giornali): OpenStreetMap ne vede meno.' % (it(cop), it(cop + sco), it(dat), '184'),
 '<b>Fiumi coperti: il Seveso a nord di viale Zara è un’ipotesi.</b> La fonte dice «dopo il Piano regolatore del 1953» senza anno di fine: il 1975 è una nostra ipotesi e quei %s km sono disegnati e contati a parte (tratteggio). Senza di loro il 1950-71 vale %s km, ancora più dei %s del 1929-39.' % (it(sum(YI.values())), it(b_no), it(t29)),
 '<b>Fiumi coperti: la Vettabbia del 1929 ha una sola fonte</b> (la didascalia di una foto di Lombardia Beni Culturali). OpenStreetMap chiama «Vettabbia» anche i canali sotto il centro: abbiamo preso solo il tratto fino a via Bazzi (0,7 km).',
 '<b>Fiumi coperti: i lavori lunghi sono divisi in parti uguali.</b> Per un intervento di più anni (Olona 1950-70, Pudiga 1955-67, Martesana 1960-71) sappiamo gli estremi ma non quale tratto è stato chiuso in quale anno: i km sono distribuiti in modo uniforme tra gli anni, e sulla mappa i tratti sono tratteggiati finché i lavori durano. Il tratto dell’Olona coperto nel 1935 non si distingue dagli altri in OpenStreetMap: se fosse dentro i 9,1 km del 1950-70, il 1950-71 scenderebbe al massimo di 2,2 km (restano comunque %s km senza il Seveso a nord, contro %s).' % (it(b_no_ol, 0), it(t29, 1)),
 '<b>Fiumi coperti: le linee sono quelle di oggi.</b> Il disegno è il percorso attuale di OpenStreetMap: un tratto che un tempo seguiva un altro percorso qui ha quello di oggi, e la Cerchia dei Navigli (6,5 km, interrata nel 1929-30, dalla fonte scritta) non è disegnata. Il Seveso a Milano è lungo quasi 9 km per Wikipedia e OpenStreetMap ne disegna 5,3, perché sotto il centro il suo corso si confonde con Martesana e Redefossi. Chi vuole le date vere di ogni roggia deve confrontare le carte tecniche comunali storiche (1930, 1946, 1956, 1965): è un lavoro che qui non abbiamo fatto.',
]
LIM = ''.join("  L.push('%s');\n" % x.replace("'", "\\'") for x in LIM)
h = sost(h, "  L.push('<b>Valori tipici delle analisi.</b>", LIM + "  L.push('<b>Valori tipici delle analisi.</b>")
MET = ("  L.push('<b>I fiumi coperti.</b> I chilometri vengono da OpenStreetMap (estratto della Lombardia): ogni corso d’acqua è ritagliato dentro i confini dei 88 quartieri e misurato nel sistema UTM 32N; «coperto» è il tratto con tag di tunnel o canale sotterraneo. "
       "Le date sono 15 righe scritte a mano dopo aver letto le fonti, ciascuna con il suo link (file della cronologia). I km di una riga sono quelli dei tratti coperti di oggi con quel nome (per il Seveso e la Vettabbia ritagliati per latitudine), tranne la Cerchia, dalla fonte scritta. "
       "Per i lavori di più anni i km sono divisi in parti uguali tra gli anni. Programma: fogne-depurazione/scripts/fiumi_dati_sito.py.');\n")
h = sost(h, "  $('metodo-lista').innerHTML=", MET + "  $('metodo-lista').innerHTML=")
h = prima_di(h, '<dt>Residui nelle acque</dt>', "<dt>Coperto e interrato</dt><dd>«Coperto» vuol dire che l’acqua scorre ancora, ma sotto una soletta o in un tubo (Olona, Seveso). «Interrato» vuol dire che il canale è stato riempito e l’acqua non c’è più (la Cerchia dei Navigli).</dd>\n<dt>Reticolo minore</dt><dd>L’insieme delle rogge e dei canali piccoli, che non sono i grandi fiumi.</dd>\n")
h = dopo(h, '<li><a href="data/seveso_giorni_sopra_1m.csv">Le piene del Seveso</a>: i giorni sopra 1 metro, 2013-2024</li>',
         '\n<li><a href="data/fiumi_cronologia.csv">La cronologia delle coperture</a>: 15 righe con gli anni, i km, la fonte e il link</li>\n<li><a href="data/fiumi_coperti.json">I corsi d’acqua coperti e aperti</a>: forma dei tratti con il periodo, usata dalla mappa e dalle strisce</li>')
h = prima_di(h, '<p><b>Altimetria.</b>', '<p><b>Fiumi coperti.</b> Corsi d’acqua: OpenStreetMap, estratto Geofabrik, ODbL. Date: Wikipedia in italiano (voci Navigli di Milano, Cerchia dei Navigli, Seveso, Olona, Cavo Redefossi, Vettabbia, Fontanili di Milano, Laghetto di Santo Stefano), CC BY-SA 4.0; Politecnico di Milano (re.public.polimi.it, 11311/1031431); Lombardia Beni Culturali, scheda IMM-3a060-0003972; OpenHistoricalMap, CC0. Confini dei quartieri: Comune di Milano, CC BY 4.0.</p>\n')
scrivi('fogne', h)
