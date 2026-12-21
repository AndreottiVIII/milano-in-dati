"""Pagina «Neve e nebbia» (neve-e-nebbia): dati portati a oggi + riquadro «L'ultima nevicata a Milano» + «Quando nevica» + capitolo sul gennaio 1985
+ giorni di gelo + due tabelle (decenni, inverni freddi) + titoli e testi per le ricerche su Google. (21/12/2026)
Parte da docs/neve-e-nebbia/index.html (SOLA LETTURA). Scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/neve-e-nebbia/ (index.html + data/)
e l'anteprima in docs/anteprima/fc-neve-e-nebbia/ (index.html + data/, il JavaScript legge i dati NUOVI dall'anteprima, non quelli pubblicati).
Dati nuovi: neve-e-nebbia/agg_2026-12-21/uscita/*.json (rifatti da neve-e-nebbia/scripts/estendi_dati.py, dati_extra.py, aggiorna_ultima_nevicata.py).
Uso: python -I -X utf8 fai_neve-e-nebbia.py"""
import os, sys, json, shutil, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import leggi, sost, dopo, prima_di
import _patch
R = _patch.R
QUI = os.path.dirname(os.path.abspath(__file__))
P = 'neve-e-nebbia'
UT = os.path.join(R, 'neve-e-nebbia', 'agg_2026-12-21', 'uscita')
FRAG = open(os.path.join(QUI, 'cap_neve-e-nebbia.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_neve-e-nebbia.js'), encoding='utf-8').read()
frag = {}
for blocco in FRAG.split('<!--@')[1:]:
    nome, testo = blocco.split('-->', 1)
    frag[nome] = testo.strip('\n') + '\n'
J = lambda n: json.load(open(os.path.join(UT, n), encoding='utf-8'))
INV, ANN, DEC, MET, ULT, N85, MES = J('inverni.json'), J('anni.json'), J('decenni.json'), J('meta.json'), J('ultima_nevicata.json'), J('nevicata_1985.json'), J('mesi.json')
TIT = {}
TF = os.path.join(QUI, 'titoli_neve-e-nebbia.json')
if os.path.exists(TF):
    TIT = json.load(open(TF, encoding='utf-8'))
RF = os.path.join(QUI, 'riserva_neve-e-nebbia.txt')
RISERVA = open(RF, encoding='utf-8').read().strip() if os.path.exists(RF) else ''


def f1(x):
    return ('%.1f' % x).replace('.', ',')


def f0(x):
    return '{:,}'.format(int(round(x))).replace(',', '.')


# ---------- numeri asseriti (i controlli di sempre)
LI = {r['w']: r for r in INV['inverni']['LINATE']}
assert LI[2026]['n'] == 0 and LI[2026]['c'] == 1 and LI[1986]['n'] == 21, 'inverno 2026 o 1986'
d70 = [x for x in DEC['inverni']['LINATE']['n'] if x['d'] == 1970][0]
assert d70['m'] == 10.5
assert ULT['LINATE']['ultima']['data'] == '2024-11-21' and ULT['LINATE']['vera']['data'] == '2021-12-08', ULT['LINATE']
assert N85['brera']['minima'] == -9.4 and N85['brera']['gen_rank_dal_1950'] == 1 and N85['brera']['gen_rank_dal_1900'] == 4 and N85['brera']['serie_gelo'] == 9
assert N85['brera']['gelo_dal_2013'] == 0 and N85['brera']['gelo_dal_1986_max'] == 5 and N85['brera']['giorni_max_sotto_zero'] == 10
assert MES['LINATE']['mesi']['10']['n'] + MES['LINATE']['mesi']['4']['n'] == 7        # «a ottobre e ad aprile ha nevicato in 7 giorni in tutto»
assert ULT['record']['giorni'] == 685

h = leggi(P)

# ---------- 1. testa: titolo, descrizioni, lead
TITOLO = 'Neve e nebbia a Milano: da quanto non nevica e l&#x27;ultima nevicata · Milano in dati'
h = sost(h, '<title>Milano in dati · Neve e nebbia</title>', '<title>%s</title>' % TITOLO.replace('&#x27;', "'"))
h = sost(h, 'content="Neve e nebbia a Milano · Milano in dati"', 'content="%s"' % TITOLO, 2)
DESC_V = 'Quante volte nevica e quanto spesso c&#x27;è nebbia a Milano, dagli anni Cinquanta a oggi, secondo gli aeroporti di Linate e di Malpensa.'
DESC_N = 'Da quanto non nevica a Milano? L&#x27;ultima nevicata, quella del 1985 e i giorni di neve e di nebbia dagli anni Cinquanta a oggi, da Linate e Malpensa.'
h = sost(h, DESC_V, DESC_N, 3)
h = sost(h, "\"description\":\"Quante volte nevica e quanto spesso c'è nebbia a Milano, dagli anni Cinquanta a oggi, secondo gli aeroporti di Linate e di Malpensa.\"",
         "\"description\":\"%s\"" % DESC_N.replace('&#x27;', "'"))
h = sost(h, '"temporalCoverage":"1952/2025","dateModified":"2026-12-08"', '"temporalCoverage":"1952/2026","dateModified":"2026-12-21"')
h = sost(h, '<p class="lead">Quante volte nevica e quanto spesso c\'è nebbia a Milano, dagli anni Cinquanta a oggi, secondo gli aeroporti di Linate e di Malpensa.</p>',
         '<p class="lead">Da quanto non nevica a Milano? Quando fu l\'ultima nevicata, quanta neve cadde nel gennaio 1985, quanti giorni di neve e di nebbia ci sono in un inverno dagli anni Cinquanta a oggi, secondo gli aeroporti di Linate e di Malpensa.</p>')

# ---------- 2. stile
CSS = """.ult-g{display:grid;grid-template-columns:1fr;gap:10px;margin:.7em 0}
@media(min-width:560px){.ult-g{grid-template-columns:1fr 1fr}}
.ult-c{background:var(--soft);border-top:6px solid var(--c);padding:10px 12px 12px;min-width:0}
.ult-q{display:block;font-size:.9rem;font-weight:700;color:var(--ink2)}
.ult-n{display:block;font-size:clamp(2.4rem,11vw,3.2rem);line-height:1;font-weight:800;letter-spacing:-.02em;margin:4px 0 6px}
.ult-n small{font-size:1.05rem;font-weight:700;letter-spacing:0}
.ult-t{display:block;font-size:.9rem;line-height:1.3;color:var(--ink2)}
table.tg{width:100%;border-collapse:collapse;font-size:.85rem;margin:.3em 0 0}
table.tg th,table.tg td{padding:5px 4px;border-bottom:1px solid var(--grid);text-align:right;vertical-align:bottom}
table.tg th:first-child,table.tg td:first-child{text-align:left}
table.tg.nw td:first-child{white-space:nowrap}
table.tg th{font-weight:700;color:var(--ink2)}
table.tg tr.ev td{font-weight:700;background:#eaf3fb}
.ch svg .halo{paint-order:stroke;stroke:#fff;stroke-width:3px;stroke-linejoin:round}
"""
h = sost(h, '</style><script src="../menu.js" defer></script><!--riserva-->', CSS + '</style><script src="../menu.js" defer></script><!--riserva-->')
h = sost(h, '@media(min-width:640px){.hl{grid-template-columns:1fr 1fr 1fr}}', '@media(min-width:640px){.hl{grid-template-columns:repeat(4,1fr)}}')

# ---------- 3. blocchi nuovi
h = sost(h, '<p class="lead" style="font-size:.92rem">Sul freddo: <a href="../temperature/">Temperature</a>. Sull\'acqua che cade: <a href="../pioggia/">Pioggia</a>.</p>\n',
         '<p class="lead" style="font-size:.92rem">Sul freddo: <a href="../temperature/">Temperature</a>. Sull\'acqua che cade: <a href="../pioggia/">Pioggia</a>.</p>\n\n' + frag['ultima'] + '\n')
h = sost(h, '<div class="fig" id="ricordare">', frag['quando'] + '\n<div class="fig" id="ricordare">')
h = sost(h, '<!-- ============ NEBBIA ============ -->', frag['1985'] + '\n<!-- ============ NEBBIA ============ -->')


def tab(cols, righe, cl='tg nw'):
    t = '<div style="overflow-x:auto"><table class="%s"><thead><tr>%s</tr></thead><tbody>' % (cl, ''.join('<th>%s</th>' % c for c in cols))
    for r in righe:
        t += '<tr>%s</tr>' % ''.join('<td>%s</td>' % c for c in r)
    return t + '</tbody></table></div>'


NOMEDEC = {1950: 'Anni 50', 1960: 'Anni 60', 1970: 'Anni 70', 1980: 'Anni 80', 1990: 'Anni 90', 2000: 'Anni 2000', 2010: 'Anni 2010', 2020: 'Anni 2020*'}
def dm(blocco, st, k, d):
    x = [q for q in DEC[blocco][st][k] if q['d'] == d]
    return x[0] if x else None
righe = []
for d in sorted(NOMEDEC):
    c = []
    for blocco, st, k in (('anni', 'LINATE', 'v'), ('anni', 'MALPENSA', 'v'), ('inverni', 'LINATE', 'n'), ('inverni', 'MALPENSA', 'n')):
        x = dm(blocco, st, k, d)
        c.append('–' if not x else (f0(x['m']) if blocco == 'anni' else f1(x['m'])))
    righe.append([NOMEDEC[d]] + c)
v60, v80, v20 = dm('anni', 'LINATE', 'v', 1960)['m'], dm('anni', 'LINATE', 'v', 1980)['m'], dm('anni', 'LINATE', 'v', 2020)['m']
T_DEC = 'Nebbia a Milano: %s giorni all\'anno negli anni Sessanta, %s negli anni Ottanta, %s negli anni Venti' % (f0(v60), f0(v80), f0(v20))
tab_dec = tab(['Decennio', 'Nebbia Linate', 'Nebbia Malpensa', 'Neve Linate', 'Neve Malpensa'], righe)
etich = lambda w: '%d-%s' % (w - 1, str(w)[2:])
fr = [r for r in INV['inverni']['LINATE'] if r['c'] and r['t'] is not None and r['w'] >= 2007]
fr.sort(key=lambda r: r['t'])
top = fr[:8]
T_FREDDI = 'L\'inverno più freddo degli ultimi vent\'anni a Milano è il %s: %s °C di media a Brera e %d giorni di neve a Linate' % (etich(top[0]['w']), f1(top[0]['t']), top[0]['n'])
tab_fr = tab(['Inverno', 'Temperatura media nov-mar (Brera)', 'Giorni di neve a Linate'], [[etich(r['w']), f1(r['t']) + ' °C', str(r['n'])] for r in top])
h = sost(h, '<!-- ============ FREDDO ============ -->', frag['tabelle'].split('<!--@freddi-->')[0].replace('__T_DEC__', T_DEC).replace('__TAB_DEC__', tab_dec) + '\n<!-- ============ FREDDO ============ -->')
fre = frag['freddi']
h = sost(h, '<!-- ============ INFANZIA ============ -->', fre.replace('__T_FREDDI__', T_FREDDI).replace('__TAB_FREDDI__', tab_fr) + '\n<!-- ============ INFANZIA ============ -->')

# ---------- 4. testi che cambiano per i dati nuovi
h = sost(h, 'Ogni colonna è un inverno (da novembre a marzo) a Linate, dal 1952 al 2025;', 'Ogni colonna è un inverno (da novembre a marzo) a Linate, dal 1952 al 2026;')
h = sost(h, "Gli anni Venti sono 5 anni di nebbia (2020-2024) e 6 inverni (2020-2025).", "Gli anni Venti sono 6 anni di nebbia (2020-2025) e 7 inverni (2020-2026).")
h = sost(h, "Il confronto è con chi è nato nel 2015, l'ultimo anno di nascita con dieci inverni nei dati.", "Il confronto è con chi è nato nel 2016, l'ultimo anno di nascita con dieci inverni nei dati.")
h = sost(h, '<span><i class="hat"></i>anni con pochi dati</span></div>\n  <div class="ch" id="ch-nebbia"', '<span><i class="hat"></i>anni con pochi dati o in corso</span></div>\n  <div class="ch" id="ch-nebbia"')

# ---------- 5. limiti, parole, metodo, file, fonti
LIM = ("<li><b>Dopo il 24 agosto 2025 la fonte è un'altra.</b> L'archivio NOAA, che alimenta la pagina, non è più aggiornato da quel giorno (nemmeno per le altre stazioni del mondo che abbiamo provato). "
       "I giorni successivi si contano dai rapporti METAR degli aeroporti raccolti dall'Iowa Environmental Mesonet. Sugli anni 2011-2025, dove le due fonti si sovrappongono, la nebbia coincide entro 0-3 giorni all'anno; "
       "la neve è quella letta nel testo del rapporto, anche mista a pioggia, e in media dà circa mezzo giorno in più a inverno del codice usato prima. Per l'inverno 2026 Linate ha 0 giorni di neve con entrambe le definizioni. Non ci sono più i dati del riassunto giornaliero NOAA per il 2025-26.</li>\n"
       "<li><b>L'ultima nevicata.</b> Si guarda Linate. Un giorno con neve è un giorno (ora di Greenwich) con almeno un rapporto con neve in atto, anche mista a pioggia; una nevicata «vera» ha neve in almeno 6 ore del giorno. Le soglie sono nostre. Il conteggio si aggiorna il 2 e il 17 di ogni mese: dopo una nevicata può restare indietro fino a due settimane. "
       "Il periodo senza neve più lungo vale per gli anni con dati quasi completi dal 1952: nel 1988-90 Linate osservava solo ogni 3 ore e prima del 1964 i dati hanno buchi.</li>\n"
       "<li><b>Gennaio 1985: i centimetri.</b> ARPA Lombardia scrive «circa 90 cm» a Milano senza dire quale stazione; altre ricostruzioni danno 70-80 cm in centro o 74,5 in tre giorni. Per le altre grandi nevicate non abbiamo una fonte pubblica solida sui centimetri, quindi il confronto è in giorni di neve e in gradi. "
       "Le temperature di Brera di gennaio 1985 coincidono con quelle indicate da ARPA (minima −9,4 °C l'11 gennaio, media −0,6 °C).</li>\n")
h = sost(h, '<li><b>Sono i due aeroporti, non il centro di Milano.</b>', LIM + '<li><b>Sono i due aeroporti, non il centro di Milano.</b>')
h = sost(h, "<dt>Giorno di neve</dt><dd>", "<dt>Nevicata vera</dt><dd>Un giorno in cui, a Linate, la neve sta cadendo in almeno 6 ore diverse. Una soglia nostra, per distinguere una nevicata da qualche fiocco.</dd>\n<dt>Giorno di ghiaccio</dt><dd>Un giorno in cui la temperatura massima resta sotto zero: gelo tutto il giorno.</dd>\n<dt>Giorno di neve</dt><dd>")
h = sost(h, '<li>Dati scaricati il <b id="m-scarico"></b>; ultimo giorno con dati: <b id="m-ultimo"></b>. Il 2025 è quindi incompleto e il 2026 non c\'è.</li>',
         '<li>Dati NOAA scaricati il <b id="m-scarico"></b>: arrivano fino al <b id="m-noaa"></b>, poi l\'archivio si ferma. Dal 25 agosto 2025 ai giorni nostri si usano i rapporti METAR di Linate e di Malpensa dell\'Iowa Environmental Mesonet; ultimo giorno con dati: <b id="m-ultimo"></b>. Il 2026 è un anno ancora in corso (a righe nel grafico della nebbia); l\'inverno 2027, cominciato a novembre, non è nei grafici.</li>\n'
         '<li>L\'«ultima nevicata» si aggiorna due volte al mese, il 2 e il 17, dai rapporti METAR: dopo una nevicata il conteggio può restare indietro fino a due settimane. I giorni passati li conta il tuo browser contro la data di oggi.</li>')
h = sost(h, '<li><a href="data/meta.json">Periodi dubbi, inverni esclusi, stazioni</a></li>',
         '<li><a href="data/meta.json">Periodi dubbi, inverni esclusi, stazioni</a></li>\n<li><a href="data/ultima_nevicata.json">Ultima nevicata</a>: giorni con neve a Linate e a Malpensa dal 2011 (aggiornato il 2 e il 17 di ogni mese)</li>\n<li><a href="data/nevicata_1985.json">Gennaio 1985</a>: giorno per giorno, giorni di ghiaccio per anno, grandi nevicate</li>\n<li><a href="data/mesi.json">Giorni di neve per mese</a></li>')
h = sost(h, 'Temperatura: pagina <a href="../temperature/">Temperature</a>.', 'Rapporti METAR dal 25 agosto 2025: <a href="https://mesonet.agron.iastate.edu/">Iowa Environmental Mesonet</a>. Neve del 1985: <a href="https://www.arpalombardia.it/agenda/notizie/2025/quarant-anni-fa-la-storica-nevicata-del-1985-evento-oggi-poco-probabile/">ARPA Lombardia</a> e <a href="https://www.ilpost.it/2025/01/13/grande-nevicata-1985-italia/">Il Post</a>. Temperatura: pagina <a href="../temperature/">Temperature</a>.')

# ---------- 6. codice
h = sost(h, "Promise.all([J('data/meta.json'),J('data/inverni.json'),J('data/anni.json'),J('data/decenni.json'),J('data/ricordi.json'),J('../hinterland/data/comuni.geojson')]).then(function(a){\n  MET=a[0];INV=a[1].inverni;CORR=a[1].correlazione;ANN=a[2];DEC=a[3];RIC=a[4];GEO=a[5];",
         "function J0(u){return J(u).catch(function(){return null})}\nPromise.all([J('data/meta.json'),J('data/inverni.json'),J('data/anni.json'),J('data/decenni.json'),J('data/ricordi.json'),J('../hinterland/data/comuni.geojson'),J0('data/ultima_nevicata.json'),J0('data/nevicata_1985.json'),J0('data/mesi.json')]).then(function(a){\n  MET=a[0];INV=a[1].inverni;CORR=a[1].correlazione;ANN=a[2];DEC=a[3];RIC=a[4];GEO=a[5];ULT=a[6];N85=a[7];MES=a[8];")
h = sost(h, "  $('m-scarico').textContent=fd(MET.scaricato);$('m-ultimo').textContent=fd(MET.ultimo_giorno);",
         "  $('m-scarico').textContent=fd(MET.scaricato);$('m-ultimo').textContent=fd(MET.ultimo_giorno);$('m-noaa').textContent=fd(MET.noaa_ultimo_giorno);INF_OGGI=LI[LI.length-1].w-10;")
h = sost(h, "function disegna(){neve();serie();nebbia();mappa();confronto();freddo();infanzia()}", "function disegna(){neve();serie();nebbia();mappa();confronto();freddo();infanzia();extra()}")
# neve(): ultimo inverno dai dati, nota dei zeri
h = sost(h, "var W=width('ch-neve'),ML=26,MR=6,y0=1952,y1=2025,n=y1-y0+1", "var W=width('ch-neve'),ML=26,MR=6,y0=1952,y1=LI[LI.length-1].w,n=y1-y0+1")
h = sost(h, "    'Nessun giorno di neve nel 1990 e nel 2025 (colonne vuote).',",
         "    'Nessun giorno di neve negli inverni '+(function(z){return z.slice(0,-1).join(', ')+' e '+z[z.length-1]})(LI.filter(function(x){return x.c&&x.n===0}).map(function(x){return x.w}))+' (colonne vuote).',")
h = sost(h, "s+=T(ML,12,'giorni di neve in un inverno',{c:'m'});", "s+=T(ML,12,'giorni di neve',{c:'m'});")   # a 375 px la scritta toccava l'etichetta «1986: 21»
# nebbia(): ultimo anno dai dati, anno in corso
h = sost(h, "var W=width('ch-nebbia'),H=250,yc=118,ML=6,MR=60,y0=1951,y1=2025;", "var W=width('ch-nebbia'),H=250,yc=118,ML=6,MR=60,y0=1951,y1=ANN.LINATE[ANN.LINATE.length-1].y;")
h = sost(h, "(a.c?'':'<br>pochi dati: valore da prendere con cautela')", "(a.c?'':(a.inc?'<br>anno in corso, dati fino al '+fd(MET.ultimo_giorno):'<br>pochi dati: valore da prendere con cautela'))")
# scegli(): ultimo inverno dai dati
h = sost(h, "var dl='';for(var yy=1952;yy<=2025;yy++)dl+='<option value=\"'+yy+'\">';$('u-anni').innerHTML=dl;", "var UW=LI[LI.length-1].w,dl='';for(var yy=1952;yy<=UW;yy++)dl+='<option value=\"'+yy+'\">';$('u-anni').innerHTML=dl;")
h = sost(h, "[2013,'2013'],[2025,'2025']];", "[2013,'2013'],[2025,'2025'],[2026,'2026, di nuovo niente neve']];")
h = sost(h, "$('u-succ').disabled=w>=2025;", "$('u-succ').disabled=w>=UW;")
h = sost(h, "if(v>=1952&&v<=2025){sel=v;draw()}", "if(v>=1952&&v<=UW){sel=v;draw()}")
h = sost(h, "sel=Math.max(1952,Math.min(2025,v));draw()", "sel=Math.max(1952,Math.min(UW,v));draw()")
h = sost(h, "if(sel<2025){sel++;draw()}", "if(sel<UW){sel++;draw()}")
# le tessere in alto
h = sost(h, "  $('hl').innerHTML=items.map(", "  if(MES){var tt=0,iv=0;[10,11,12,1,2,3,4].forEach(function(m){var q=MES.LINATE.mesi[m].n;tt+=q;if(m===12||m===1||m===2)iv+=q});items.push({c:INK,h:'nevicata-1985',n:'90',u:' cm',p:'di neve a Milano nel gennaio 1985, secondo ARPA Lombardia: la «nevicata del secolo»'});items.push({c:FOG,h:'quando',n:Math.round(iv/tt*100)+'%',p:'dei giorni di neve cadono tra dicembre e febbraio: gennaio è il mese più nevoso'})}\n  $('hl').innerHTML=items.map(")
h = sost(h, "  draw();\n}\n})();\n</script>", "  draw();\n}\n" + JS + "\n})();\n</script>")
assert h.count('INF_OGGI') >= 3

# ---------- 7. spazio riservato per i blocchi nuovi
if RISERVA:
    h = sost(h, '</style><!--/riserva-->', RISERVA + '</style><!--/riserva-->')

# ---------- 8. testo per chi non ha JavaScript
STAT_OPEN, STAT_CLOSE = '<!--statico--><div class="statico">', '</div><!--/statico-->'
if TIT:
    i = h.index(STAT_OPEN); j = h.index(STAT_CLOSE) + len(STAT_CLOSE)
    st = STAT_OPEN
    if TIT.get('ultima'):
        st += '<p><a href="#ultima">%s</a></p>' % TIT['ultima']
    st += '<ul>' + ''.join('<li><a href="#%s"><strong>%s</strong> %s</a></li>' % (x['h'], x['n'], x['p']) for x in TIT['hl']) + '</ul>'
    st += '<ol>' + ''.join('<li><a href="#%s">%s</a></li>' % (x['id'], x['t']) for x in TIT['titoli']) + '</ol>' + STAT_CLOSE
    h = h[:i] + st + h[j:]

# ---------- scrittura: bozza + anteprima (con i dati nuovi)
bozza = os.path.join(R, 'bozze-grafici', 'fonti-dicembre', 'capitoli', P)
os.makedirs(os.path.join(bozza, 'data'), exist_ok=True)
open(os.path.join(bozza, 'index.html'), 'w', encoding='utf-8', newline='\n').write(h)
for f in ('inverni.json', 'anni.json', 'decenni.json', 'ricordi.json', 'meta.json', 'ultima_nevicata.json', 'nevicata_1985.json', 'mesi.json'):
    shutil.copy2(os.path.join(UT, f), os.path.join(bozza, 'data', f))
out = os.path.join(R, 'docs', 'anteprima', 'fc-' + P)
os.makedirs(os.path.join(out, 'data'), exist_ok=True)
for f in os.listdir(os.path.join(bozza, 'data')):
    shutil.copy2(os.path.join(bozza, 'data', f), os.path.join(out, 'data', f))
a = h
TESTA = '<base href="../../%s/"><meta name="robots" content="noindex,nofollow">' % P
STRISCIA = ('<div style="background:#FFD500;color:#000;font:600 14px/1.3 system-ui,Arial,sans-serif;padding:8px 16px;text-align:center">'
            'Anteprima: questa versione non è ancora pubblicata. <a href="../../%s/" style="color:#000">Pagina attuale</a></div>' % P)
SCRIPT = """<script>
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;
  var id=a.getAttribute('href').slice(1),el=id&&document.getElementById(id);if(!el)return;
  e.preventDefault();el.scrollIntoView({behavior:'smooth'});history.replaceState(null,'',location.pathname+'#'+id)},true);
</script>"""
a = a.replace("J('data/", "J('../anteprima/fc-%s/data/" % P).replace("J0('data/", "J0('../anteprima/fc-%s/data/" % P)
i = a.index('<head>') + len('<head>'); a = a[:i] + TESTA + a[i:]
j = a.index('<body'); j = a.index('>', j) + 1; a = a[:j] + STRISCIA + a[j:]
k = a.rindex('</body>'); a = a[:k] + SCRIPT + a[k:]
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8', newline='\n').write(a)
print('bozza:', os.path.join(bozza, 'index.html'), len(h.encode('utf-8')) // 1024, 'KB')
print('anteprima: http://localhost:8823/anteprima/fc-%s/' % P)
