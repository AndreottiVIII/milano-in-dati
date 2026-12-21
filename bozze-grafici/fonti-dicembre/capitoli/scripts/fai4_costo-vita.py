"""Capitolo «L'inflazione di Milano, mese per mese» + aggiornamento a novembre 2026 della pagina Quanto costa vivere (costo-vita), 18/12/2026.
I capitoli precedenti (pane dal 1605, affitto sul calendario, forbice casa-cibo) sono GIA' pubblicati: parte dalla pagina pubblicata ATTUALE
docs/costo-vita/index.html (SOLA LETTURA). Dati nuovi (file con nomi nuovi in docs/costo-vita/data/, creati da
_idee/corriere_2026-12-18/tre_notizie/inflazione/scripts/ e lavoro/scripts/build_paniere_v3.py):
  paniere_v3.json, prezzi_2005_oggi_ott2026.csv  (i sette prezzi, «oggi» = ottobre 2026: indice generale di Milano di ottobre; prezzi MIMIT di ottobre;
                                                  novembre non e' ancora uscito nell'Osservatorio)
  inflazione_mensile_nov2026.json, inflazione_milano_2019_2026.csv, inflazione_capitoli_nov2026.csv (Comune di Milano ds1499 e ds2976, CC BY, 16/12/2026)
Scrive bozze-grafici/fonti-dicembre/capitoli/costo-vita/index.html e l'anteprima docs/anteprima/fc-costo-vita/.
Dopo: python -I -X utf8 finitura_costo-vita.py (elenco statico e spazio riservato, misurati sulla pagina disegnata).
Uso: python -I -X utf8 fai4_costo-vita.py"""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'costo-vita'
LAV = os.path.join(R, '_idee', 'corriere_2026-12-18', 'tre_notizie', 'inflazione', 'data')
DD = os.path.join(R, 'docs', 'costo-vita', 'data')
for f in ('paniere_v3.json', 'prezzi_2005_oggi_ott2026.csv', 'inflazione_mensile_nov2026.json', 'inflazione_milano_2019_2026.csv', 'inflazione_capitoli_nov2026.csv'):
    shutil.copyfile(os.path.join(LAV, f), os.path.join(DD, f))   # nomi nuovi: non sovrascrive nulla di pubblicato
HTML = open(os.path.join(QUI, 'cap4_costo-vita.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap4_costo-vita.js'), encoding='utf-8').read() + '\n'
h = leggi(PAG)
assert 'id="t-cal"' in h and 'csForbice' in h, 'la pagina pubblicata dovrebbe avere gia i tre capitoli precedenti'
assert 'id="t-infl"' not in h and 'paniere_v2.json' in h, 'il capitolo e gia nella pagina'
P = json.load(open(os.path.join(DD, 'paniere_v3.json'), encoding='utf-8'))
assert P['oggi'] == 'ottobre 2026'
# --- stile
CSS = ('.hl>a.gr{grid-column:1/-1;border-top-width:8px}.hl>a.gr .n{font-size:3.4rem}.hl>a.gr p{font-size:1rem}'
       '.fig details.piu .sc{overflow-x:auto}.fig details.piu table{border-collapse:collapse;font-size:.78rem;font-variant-numeric:tabular-nums;width:100%;margin:.3em 0}'
       '.fig details.piu caption{text-align:left;font-weight:700;padding:4px 0}.fig details.piu th,.fig details.piu td{padding:3px 2px;border-bottom:1px solid var(--grid);text-align:right}'
       '.fig details.piu th:first-child,.fig details.piu td:first-child{text-align:left}\n')
h = sost(h, '</style><script src="../menu.js" defer></script>', CSS + '</style><script src="../menu.js" defer></script>')
# --- capitolo nuovo, in cima ai grafici
h = sost(h, '<!-- ============ 1 ============ -->', HTML + '<!-- ============ 1 ============ -->')
h = sost(h, '/* ---------- 1. SLOPE: prezzo di allora in euro di oggi -> prezzo di oggi ---------- */', JS + '/* ---------- 1. SLOPE: prezzo di allora in euro di oggi -> prezzo di oggi ---------- */')
# --- dati: paniere v3 + inflazione mensile
h = sost(h, "fetch(DATA+'paniere_v2.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error('dati');return r.json()}).then(function(d){\n  D=d;",
         "Promise.all(['paniere_v3.json','inflazione_mensile_nov2026.json'].map(function(f){return fetch(DATA+f,{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error('dati');return r.json()})})).then(function(a){\n  var d=a[0];INF=a[1];D=d;")
h = sost(h, "  highlights();\n  draw(cesta);", "  highlights();inflInit();draw(infl);draw(infl2);\n  draw(cesta);")
# --- il numero grande in alto
h = sost(h, "  var T=[\n    {c:'#E30613',h:'t-multi',n:'×'+fd(l26/100,1)",
         "  var zi=INF.tasso.length-1,pi=inPrima(),cs=INF.capitoli.filter(function(x){return x.cod==='04'})[0];\n"
         "  var T=[\n    {c:'#E30613',h:'t-infl',w:1,n:sd(INF.tasso[zi])+'%',u:'',p:'l’inflazione a Milano a '+inMese(INF.mesi[zi])+', in un anno: la più alta da '+inMese(INF.mesi[pi])+' ('+fd(INF.tasso[pi],1)+'%). Casa, acqua, luce e gas '+sg0(cs.tend_nov)+'%.'},\n"
         "    {c:'#E30613',h:'t-multi',n:'×'+fd(l26/100,1)")
h = sost(h, "return '<a href=\"#'+t.h+'\" style=\"--c:'+t.c+'\">", "return '<a href=\"#'+t.h+'\"'+(t.w?' class=\"gr\"':'')+' style=\"--c:'+t.c+'\">")
# --- «oggi» = ottobre 2026 per i prezzi in euro
h = sost(h, "p:'un espresso a settembre 2026. Nel 2021", "p:'un espresso a ottobre 2026. Nel 2021")
h = sost(h, "n:fd(D.benzina_set2026_litro,2),u:'€',p:'al litro la benzina self a settembre 2026: più del massimo del 2022 ('+fd(D.benzina_picco_2022_litro,2)+' €).'}",
         "n:fd(D.benzina_oggi_litro,2),u:'€',p:'al litro la benzina self a ottobre 2026: '+(D.benzina_oggi_litro>=D.benzina_picco_2022_litro?'più del':D.benzina_oggi_litro>=0.95*D.benzina_picco_2022_litro?'poco sotto il':'sotto il')+' massimo del 2022 ('+fd(D.benzina_picco_2022_litro,2)+' €).'}")
h = sost(h, "(p.anno===2026?'settembre 2026':p.anno)", "(p.anno===2026?'ottobre 2026':p.anno)")
h = sost(h, '«Oggi» = settembre 2026. Prima del 2021', '«Oggi» = ottobre 2026 (l’ultimo mese con i prezzi in euro). Prima del 2021')
h = sost(h, 'Prezzi di oggi: MIMIT (caffè, pane, pizza, settembre 2026), archivio carburanti MIMIT, ATM, OMI.', 'Prezzi di oggi: MIMIT (caffè, pane, pizza, benzina, ottobre 2026), ATM, OMI.')
h = sost(h, 'indice generale dei prezzi di Milano di settembre 2026 diviso quello di quell’anno', 'indice generale dei prezzi di Milano di ottobre 2026 diviso quello di quell’anno')
h = sost(h, 'Milano, gennaio 2021 – settembre 2026. Le', 'Milano, gennaio 2021 – ottobre 2026 (novembre non è ancora uscito). Le')
h = sost(h, '(prezzo alle 8, impianti del Comune di Milano), 2015–settembre 2026: licenza IODL 2.0, dichiarata nella pagina.', '(prezzo alle 8, impianti del Comune di Milano), 2015–settembre 2026: licenza IODL 2.0, dichiarata nella pagina. La benzina di ottobre 2026 viene dall’Osservatorio del Ministero.')
h = sost(h, 'l’ultimo mese (settembre 2026) è sopra la media del 2025.', 'l’ultimo mese (ottobre 2026) è sopra la media del 2025.')
h = sost(h, 'Controllo: la benzina dell’Osservatorio a settembre 2026 è 2,099 euro contro 2,108.',
         'Controllo: a settembre 2026 la benzina self dell’Osservatorio è 2,099 euro contro 2,108 dell’archivio. Ottobre 2026 non è ancora nell’archivio: per quel mese si usa il prezzo dell’Osservatorio (2,023 euro). In 61 mesi (2021–2026) i due prezzi mensili differiscono di solito dello 0,8% (scarto tipico).')
h = sost(h, '«Oggi» è settembre 2026, ultimo mese disponibile: un solo mese al posto di una media annua.', '«Oggi» è ottobre 2026, l’ultimo mese con i prezzi in euro dell’Osservatorio (novembre non è ancora uscito): un solo mese al posto di una media annua. L’inflazione di novembre 2026, in alto e nel primo capitolo, è invece un dato più recente.')
h = sost(h, "L’indice di settembre 2026 è l’indice generale del 2025 aggiornato con il rapporto tra settembre 2026 e la media 2025", "L’indice di ottobre 2026 è l’indice generale del 2025 aggiornato con il rapporto tra ottobre 2026 e la media 2025")
h = sost(h, 'indice generale di Milano di settembre 2026 ÷ indice generale di Milano di quell’anno', 'indice generale di Milano di ottobre 2026 ÷ indice generale di Milano di quell’anno')
h = sost(h, 'e il prezzo di settembre 2026; per la benzina le medie annue dell’archivio carburanti (2015–2025) e settembre 2026. Il prezzo di oggi è sempre quello di settembre 2026.',
         'e il prezzo di ottobre 2026; per la benzina le medie annue dell’archivio carburanti (2015–2025) e il prezzo di ottobre 2026 dell’Osservatorio. Il prezzo di oggi è sempre quello di ottobre 2026.')
h = sost(h, 'Il prezzo di oggi è quello di settembre 2026.', 'Il prezzo di oggi è quello di ottobre 2026.')
# --- file scaricabili
h = sost(h, '<li><a href="data/prezzi_2005_oggi.csv">I sette prezzi anno per anno</a>', '<li><a href="data/prezzi_2005_oggi_ott2026.csv">I sette prezzi anno per anno</a>')
h = sost(h, '<li><a href="data/paniere_v2.json">Tutti i numeri di questa pagina</a>', '<li><a href="data/paniere_v3.json">Tutti i numeri di questa pagina</a>')
h = sost(h, '<li><a href="data/indici_annui_2005_100.csv">',
         '<li><a href="data/inflazione_milano_2019_2026.csv">L’inflazione di Milano</a>, mese per mese, da gennaio 2019 a novembre 2026</li>\n'
         '<li><a href="data/inflazione_capitoli_nov2026.csv">I tredici capitoli di spesa</a>: indice e variazioni di novembre, ottobre e gennaio 2026</li>\n'
         '<li><a href="data/inflazione_mensile_nov2026.json">Gli stessi numeri</a>, nel formato letto dalla pagina</li>\n<li><a href="data/indici_annui_2005_100.csv">')
# --- fonti in fondo
h = sost(h, '<li><b>Prezzi per gruppo di spesa e area, dal 2015</b>',
         '<li><b>Inflazione di Milano, aggiornamento di dicembre 2026</b>: Comune di Milano, <a href="https://dati.comune.milano.it/dataset/ds1499-tasso-di-inflazione-mensile-serie-storica-dal-1971">tasso di inflazione mensile (ds1499)</a> e <a href="https://dati.comune.milano.it/dataset/ds2976-prezzi-al-consumo-indice-nic-variazioni-complessivi-per-divisione-dal-2026">indice NIC e variazioni per divisione dal 2026 (ds2976)</a>, su dati ISTAT, CC BY, aggiornati il 16 dicembre 2026. Italia: ISTAT, comunicato stampa «Prezzi al consumo, dati definitivi, novembre 2026», 16 dicembre 2026 (NIC +5,4% in novembre, +5,5% in ottobre). Letti il 18 dicembre 2026.</li>\n<li><b>Prezzi per gruppo di spesa e area, dal 2015</b>')
# --- limiti dei dati e come e' fatto
LIM = [
 '<b>L’inflazione è un confronto, non un prezzo.</b> «+4,9%» vuol dire che i prezzi di novembre 2026 sono il 4,9% sopra quelli di novembre 2025: non dice quanto costano le cose. Un mese solo non fa tendenza: a febbraio 2026 il tasso salta a +3,9% e a marzo torna a +1,8%.',
 '<b>L’indice di Milano è calcolato dall’ISTAT sui prezzi rilevati in città.</b> Il dato dell’Italia (+5,4% a novembre) è quello nazionale: non è calcolato sulle stesse rilevazioni, quindi il confronto con Milano è indicativo.',
 '<b>«Casa» sono bollette e affitti.</b> Il capitolo «abitazione, acqua, elettricità, gas e altri combustibili» misura i prezzi di affitti, acqua, luce, gas e delle altre spese per la casa. Non misura i mutui né i prezzi delle case. I grafici non dicono quanto pesa ogni capitolo sulla spesa di una famiglia.',
 '<b>Dal 2026 i capitoli sono tredici.</b> Da gennaio 2026 l’ISTAT usa una classificazione nuova (tredici capitoli, per esempio «informazione e comunicazione» e «servizi finanziari») e l’indice ha base 2025 = 100. Il grafico dei capitoli mostra solo novembre 2026 contro novembre 2025, calcolato dall’ISTAT.',
 '<b>I grafici casa-cibo sulle otto aree si fermano a dicembre 2025.</b> Usano un altro indice dell’ISTAT (famiglie di operai e impiegati, per provincia) e non sono stati aggiornati al 2026: per questo i loro numeri non cambiano con l’inflazione di novembre.',
]
h = prima_di(h, "  $('limiti-lista').innerHTML=", ''.join("  L.push('%s');\n" % x for x in LIM))
MET = ['<b>L’inflazione di Milano, mese per mese.</b> Il Comune pubblica, su dati ISTAT, il tasso di inflazione di ogni mese rispetto allo stesso mese dell’anno prima (ds1499). Il grafico va da gennaio 2019 a novembre 2026. Controllo: il tasso coincide con quello dei capitoli (ds2976) in tutti i mesi del 2026, e dal rapporto tra gli indici generali di Milano di novembre 2026 e novembre 2025 esce +4,9%. «La più alta da settembre 2023» vuol dire che da ottobre 2023 a ottobre 2026 nessun mese ha raggiunto il 4,9%.',
       '<b>I capitoli di spesa.</b> Sono i tredici capitoli della classificazione ISTAT usata dal 2026. I nomi sono accorciati (per esempio «Casa, acqua, luce e gas» per «Abitazione, acqua, elettricità, gas e altri combustibili»); i nomi interi sono nel tocco e nel file. «Sopra la media» vuol dire sopra l’inflazione generale di Milano.']
h = prima_di(h, "  $('metodo-lista').innerHTML=", ''.join("  L.push('%s');\n" % x for x in MET))
import re
resto = [m.start() for m in re.finditer('settembre 2026', h)]
print('«settembre 2026» rimasto', len(resto), [h[i-40:i+30] for i in resto])
scrivi(PAG, h)
