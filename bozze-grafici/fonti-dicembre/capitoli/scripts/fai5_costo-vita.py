"""Capitolo «Il pieno, pompa per pompa» nella pagina Quanto costa vivere (costo-vita), 21/12/2026 (bozze A + C di _idee/fonti_2026-12-21/bozze/soldi-sport).
Mette tre grafici dopo «Chi è salito più dei prezzi»: A mappa dei 210 distributori del 20/12/2026 (si possono nominare: marca e via), C1 prezzo comune + fascia
8 pompe su 10 + pompa piu' cara dal 2015, C2 forbice in centesimi (+22 -> +76 e 18 -> 15). Piu' due numeri grandi in alto.
Parte dalla pagina PUBBLICATA ATTUALE docs/costo-vita/index.html (SOLA LETTURA; ha gia' i capitoli fino a fai4: inflazione mese per mese).
Dati NUOVI (programma: costo-vita/scripts/benzina_pieno_dati.py): docs/costo-vita/data/benzina_pieno.json, benzina_pompe_2026-12-20.csv, benzina_forbice_mensile_2015_2026.csv.
Scrive bozze-grafici/fonti-dicembre/capitoli/costo-vita/index.html e l'anteprima docs/anteprima/fc-costo-vita/.
Uso: python -I -X utf8 fai5_costo-vita.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'costo-vita'
DD = os.path.join(R, 'docs', 'costo-vita', 'data')
HTML = open(os.path.join(QUI, 'cap5_costo-vita.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap5_costo-vita.js'), encoding='utf-8').read() + '\n'
h = leggi(PAG)
assert 'id="t-infl"' in h and 'id="pieno"' not in h and 'benzina_pieno.json' not in h, 'pagina attesa: con fai4 e senza questo capitolo'
for f in ('benzina_pieno.json', 'benzina_pompe_2026-12-20.csv', 'benzina_forbice_mensile_2015_2026.csv'):
    assert os.path.getsize(os.path.join(DD, f)) < 2 * 1024 * 1024, f
P = json.load(open(os.path.join(DD, 'benzina_pieno.json'), encoding='utf-8'))
mn, mx = P['pompe'][0], P['pompe'][-1]
assert (mn[4], mx[4], P['n'], P['mediana']) == (1.769, 2.129, 210, 1.869) and P['litri'] == 40 and round(P['litri'] * (mx[4] - mn[4])) == 14
def anno(y):
    L = [m for m in P['mensile'] if m[0].startswith(y)]
    return (100 * sum(m[6] - m[4] for m in L) / len(L), 100 * sum(m[5] - m[3] for m in L) / len(L))
a15, a25 = anno('2015'), anno('2025')
assert [round(v) for v in a15 + a25] == [22, 18, 76, 15]

# --- stile: nello style principale (il blocco <!--riserva--> lo rifa riserva_spazio.py e cancellerebbe tutto)
CSS = ('.pcard{border-left:8px solid var(--c,#0b0d12);background:var(--soft);padding:8px 12px;margin:.6em 0;min-height:84px;font-size:.92rem;line-height:1.35}.pcard b{font-weight:800}\n'
       '.pm2{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:.5em 0}.pm2 h4{font-size:.9rem;margin:0 0 4px;font-weight:800}.pm2 ol{list-style:none;margin:0;padding:0}.pm2 li{margin:0 0 4px}\n'
       '.pm2 button{font:inherit;font-size:.82rem;line-height:1.25;text-align:left;width:100%;min-height:44px;padding:6px 8px;border:1px solid var(--grid);border-left:5px solid var(--c);background:#fff;color:var(--ink);cursor:pointer;border-radius:0}\n'
       '.pm2 button[aria-pressed=true]{background:var(--soft);border-color:var(--ink)}.pm2 button:focus-visible{outline:3px solid var(--mi);outline-offset:1px}\n')
h = sost(h, '</style><script src="../menu.js" defer></script>', CSS + '</style><script src="../menu.js" defer></script>')
# --- il capitolo: dopo «Chi è salito più dei prezzi», prima di «L'affitto e le ore di lavoro»
h = sost(h, '<!-- ============ 4 ============ -->', HTML + '<!-- ============ 4 ============ -->')
h = sost(h, '/* ---------- 1. SLOPE: prezzo di allora in euro di oggi -> prezzo di oggi ---------- */', JS + '/* ---------- 1. SLOPE: prezzo di allora in euro di oggi -> prezzo di oggi ---------- */')
# --- dati e disegno
h = sost(h, "Promise.all(['paniere_v3.json','inflazione_mensile_nov2026.json'].map(", "Promise.all(['paniere_v3.json','inflazione_mensile_nov2026.json','benzina_pieno.json'].map(")
h = sost(h, 'var d=a[0];INF=a[1];D=d;', 'var d=a[0];INF=a[1];PZ=a[2];D=d;')
h = sost(h, "  highlights();inflInit();draw(infl);draw(infl2);", "  highlights();inflInit();pzInit();draw(infl);draw(infl2);draw(pzMappa);draw(pzLinee);draw(pzForbice);")
# --- due numeri grandi in alto, dopo quello della benzina
h = sost(h, "    {c:'#7B3FA0',h:'t-ore'",
         "    {c:'#F58220',h:'t-pm',n:f0(PZ.litri*(PZ.pompe[PZ.pompe.length-1][4]-PZ.pompe[0][4])),u:'€',p:'di differenza su un pieno da '+PZ.litri+' litri tra la benzina self più economica e la più cara di Milano, il 20 dicembre 2026 ('+fd(PZ.pompe[0][4],3)+' e '+fd(PZ.pompe[PZ.pompe.length-1][4],3)+' € al litro).'},\n"
         "    {c:'#1d64a8',h:'t-pf',n:'+'+f0(pzAnno('2025').mm),u:'cent',p:'la pompa più cara di Milano sopra il prezzo comune, in media nel 2025; nel 2015 erano +'+f0(pzAnno('2015').mm)+'. Le altre pompe si sono avvicinate tra loro.'},\n"
         "    {c:'#7B3FA0',h:'t-ore'")
# --- per chi non ha JavaScript
T1 = 'Il pieno di benzina più economico di Milano costa 14 euro meno del più caro'
T2 = 'La pompa più cara di Milano chiede 76 centesimi al litro più del prezzo comune: nel 2015 erano 22'
T3 = 'Il centro si stringe, da 18 a 15 centesimi; la punta si allunga, da +22 a +76'
h = dopo(h, 'al litro la benzina self a ottobre 2026: poco sotto il massimo del 2022 (2,05 €).</a></li>',
         '<li><a href="#t-pm"><strong>14 €</strong> di differenza su un pieno da 40 litri tra la benzina self più economica e la più cara di Milano, il 20 dicembre 2026 (1,769 e 2,129 € al litro).</a></li>'
         '<li><a href="#t-pf"><strong>+76 cent</strong> la pompa più cara di Milano sopra il prezzo comune, in media nel 2025; nel 2015 erano +22. Le altre pompe si sono avvicinate tra loro.</a></li>')
h = dopo(h, '<li><a href="#t-dumb">13 voci su 18 sono salite più dei prezzi: dalla luce (+160%) al telefono (−39%)</a></li>',
         '<li><a href="#t-pm">%s</a></li><li><a href="#t-pf">%s</a></li><li><a href="#t-pf2">%s</a></li>' % (T1, T2, T3))
# --- parole, file, fonti
h = prima_di(h, '<dt>Moggio, brenta, libbra</dt>',
  '<dt>Prezzo comune</dt><dd>La mediana dei prezzi: metà dei distributori costa meno, metà costa di più. È il prezzo «normale» a cui confrontare una pompa.</dd>\n'
  '<dt>Fascia delle pompe «normali»</dt><dd>La distanza tra il prezzo del distributore che sta al 10° posto su 100 (partendo dal più economico) e quello al 90°: dentro ci stanno 8 distributori su 10.</dd>\n'
  '<dt>Prezzo alle 8</dt><dd>Il prezzo che un distributore ha comunicato al Ministero e che vale alle 8 del mattino di quel giorno.</dd>\n')
h = prima_di(h, '<li><a href="data/carburanti_milano_mensile.csv">Benzina e gasolio self</a>',
  '<li><a href="data/benzina_pompe_2026-12-20.csv">I distributori di Milano il 20 dicembre 2026</a>: marca, indirizzo, coordinate e prezzi di benzina e gasolio, self e servito</li>\n'
  '<li><a href="data/benzina_forbice_mensile_2015_2026.csv">La benzina self pompa per pompa, mese per mese</a>: minimo, prezzo comune, fascia 8 su 10, massimo e pompe care, da gennaio 2015 a settembre 2026</li>\n'
  '<li><a href="data/benzina_pieno.json">Gli stessi numeri e i confini dei Municipi</a>, nel formato letto dal capitolo «Il pieno, pompa per pompa»</li>\n')
h = sost(h, 'La benzina di ottobre 2026 viene dall’Osservatorio del Ministero.</li>',
         'La benzina di ottobre 2026 viene dall’Osservatorio del Ministero. Il capitolo «Il pieno, pompa per pompa» usa i file del Ministero «prezzo alle 8» e «anagrafica degli impianti» del 20 dicembre 2026 e l’archivio dei prezzi giorno per giorno dal 2015 a settembre 2026, distributore per distributore (<a href="https://www.mimit.gov.it/it/open-data/elenco-dataset/carburanti-prezzi-praticati-e-anagrafica-degli-impianti">file del giorno</a>, <a href="https://www.mimit.gov.it/index.php/it/open-data/elenco-dataset/carburanti-archivio-prezzi">archivio</a>), licenza IODL 2.0. Confini dei Municipi: Comune di Milano, CC BY.</li>')
# --- limiti dei dati e come e' fatto
LIM = [
 '<b>Pieno, pompa per pompa: prezzi comunicati, non pagati.</b> Sono i prezzi che i gestori comunicano al Ministero e che valgono alle 8 del mattino: un cambio fatto dopo le 8 compare il giorno dopo. Teniamo solo i prezzi comunicati da non più di 30 giorni e tra 0,8 e 4 euro al litro. Il 20 dicembre 2026 i distributori del Comune sono 217 e 210 hanno un prezzo recente della benzina self.',
 '<b>La mappa è di un solo giorno.</b> Il 20 dicembre 2026 è una fotografia: per dire quale pompa conviene davvero servono molti giorni. Il centro ha pochi distributori (16 entro 2 km dal Duomo): un paio di prezzi bastano a spostare la mediana. Il pieno è di 40 litri (un’ipotesi nostra), come nel primo capitolo della pagina: con 40 litri la differenza tra la pompa più economica e la più cara è di 14 euro.',
 '<b>«La pompa più cara» è un solo distributore per giorno.</b> La linea arancio è nervosa e dipende da pochi casi: per questo il capitolo mostra anche la fascia di 8 pompe su 10 e, nella tabella, quante pompe stanno oltre 20 centesimi sopra il prezzo comune. Un prezzo molto alto può anche essere un errore di comunicazione del gestore.',
 '<b>Nel 2015 comunicavano meno pompe.</b> In media 172 al giorno, contro 210 nel 2025: una parte del confronto tra i due anni viene anche da qui. L’archivio arriva al 30 settembre 2026; per ottobre-dicembre c’è solo il file del 20 dicembre, e a dicembre la pompa più cara non era più fuori scala. Nell’archivio mancano 19 giorni su 4.291, per lo più per intestazioni rotte nei file del Ministero.',
 '<b>Prezzi liberi.</b> I gestori fissano il prezzo che vogliono: un prezzo alto non è un abuso e il capitolo non dice che una pompa sbagli. Marca e via sono quelle del file del Ministero; non pubblichiamo il nome del gestore. Sono contati tutti gli impianti del Comune, anche quelli sulla Tangenziale Ovest.',
 '<b>Solo benzina self.</b> Servito e gasolio sono nella scheda e nella tabella del 20 dicembre, ma mappa e serie dal 2015 sono sulla benzina self.',
]
h = prima_di(h, "  $('limiti-lista').innerHTML=", ''.join("  L.push('%s');\n" % x.replace("'", "\\'") for x in LIM))
MET = ['<b>Il pieno, pompa per pompa.</b> La mappa è il file «prezzo alle 8» del 20 dicembre 2026 per i distributori che l’anagrafica del Ministero colloca nel Comune di Milano. Il prezzo comune è la mediana dei 210 prezzi della benzina self (1,869 €); i colori dicono di quanto un distributore sta sopra o sotto. Il cerchio è di 2 km dal Duomo. La serie parte dall’archivio giornaliero 2015-2026: per ogni giorno si calcolano minimo, 10° percentile, mediana, 90° percentile e massimo su tutte le pompe con un prezzo recente, e il grafico è la media dei giorni di ogni mese. Il 2015 e il 2025 sono la media dei dodici mesi. Controllo: la mediana mensile coincide con la media mensile di Milano usata più su in questa pagina, con uno scarto medio di 0,2 centesimi su 141 mesi (massimo 4). Il programma è <code>costo-vita/scripts/benzina_pieno_dati.py</code>.']
h = prima_di(h, "  $('metodo-lista').innerHTML=", ''.join("  L.push('%s');\n" % x.replace("'", "\\'") for x in MET))
scrivi(PAG, h)
