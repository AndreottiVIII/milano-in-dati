"""Capitolo «La banca sotto casa» nella pagina I negozi di Milano (negozi), 21/12/2026 (bozze A + B di _idee/fonti_2026-12-21/bozze/soldi-sport; la C, confronto tra aree, e' vietata).
Tre grafici tra «Aprono piu' negozi di quanti ne chiudono» e «I mercati»: A calo % degli sportelli bancari per citta' 2021-2026 (Milano -16,2%, 111 sportelli),
B1 Milano e Italia fatto 100 il 2021 (con il buco senza dati dichiarato), B2 sportelli persi al mese (2,2 -> 3,3 -> 0,2). Piu' due numeri grandi in alto.
FONTE SOLO DA CITARE (Fondazione Fiba di First Cisl, Osservatorio sulla desertificazione bancaria, su dati Banca d'Italia; nessuna licenza di riuso): i numeri stanno dentro il
capitolo (BK), NESSUN file nuovo in docs/negozi/data/ e nessuna tabella scaricabile; la «tabella dei dati» mostra solo i numeri gia' nei grafici.
Dati: _idee/fonti_2026-12-21/bozze/soldi-sport/data/banche.json (programma script/banche.py, che controlla ogni numero nel testo dei PDF).
Parte da docs/negozi/index.html ATTUALE (SOLA LETTURA). Scrive la bozza capitoli/negozi/index.html e l'anteprima docs/anteprima/fc-negozi/.
Uso: python -I -X utf8 fai_negozi.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'negozi'
HTML = open(os.path.join(QUI, 'cap_negozi.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_negozi.js'), encoding='utf-8').read() + '\n'
h = leggi(PAG)
assert 'id="sportelli"' not in h and 'id="mercati"' in h

B = json.load(open(os.path.join(R, '_idee', 'fonti_2026-12-21', 'bozze', 'soldi-sport', 'data', 'banche.json'), encoding='utf-8'))
citta = [['Italia' if c['citta'] == 'ITALIA' else c['citta'], c['fine_2021'], c['giugno_2026']] for c in B['citta']]
serie = [[d, m, i] for d, m, i in B['serie_milano']]
# controlli sui numeri dei titoli
C = {c[0]: c for c in citta}
assert len(citta) == 15 and C['Milano'][1:] == [685, 574] and C['Italia'][1:] == [21647, 19016] and C['Padova'][1:] == [130, 109] and C['Roma'][1:] == [986, 847]
pc = {k: 100 * (v[2] - v[1]) / v[1] for k, v in C.items()}
assert round(pc['Milano'], 1) == -16.2 and round(pc['Italia'], 1) == -12.2 and '%.2f' % pc['Milano'] == '-16.20' and '%.2f' % pc['Padova'] == '-16.15'
assert min(pc, key=pc.get) == 'Milano' and sorted(pc, key=pc.get)[1] == 'Padova'
assert max(C[k][1] - C[k][2] for k in C if k != 'Italia') == 139 and C['Roma'][1] - C['Roma'][2] == 139 and C['Milano'][1] - C['Milano'][2] == 111
assert serie == [['2021-12-31', 685, 21647], ['2025-09-30', 585, 19388], ['2025-12-31', 575, 19140], ['2026-06-30', 574, 19016]]
rit = [(serie[i - 1][1] - serie[i][1]) / ((int(serie[i][0][:4]) - int(serie[i - 1][0][:4])) * 12 + int(serie[i][0][5:7]) - int(serie[i - 1][0][5:7])) for i in range(1, 4)]
assert [round(x, 1) for x in rit] == [2.2, 3.3, 0.2], rit
JS = JS.replace('{{BK}}', json.dumps({'citta': citta, 'serie': serie}, ensure_ascii=False, separators=(',', ':')))

# --- stile (nello style principale)
CSS = ('.spb{margin:.2em 0 .5em;font-size:.95rem;color:var(--ink2);line-height:1.15}.spb b{font-size:2.6rem;font-weight:800;letter-spacing:-.02em;color:var(--ink)}.spb .mi{display:block;font-weight:800;color:var(--mi);font-size:.95rem;margin-bottom:2px}.spb .fr{font-size:1.6rem}.spb small{display:block;font-size:.85rem;color:var(--mut);margin-top:2px}\n'
       '.fig details.piu .sc{overflow-x:auto}.fig details.piu table{border-collapse:collapse;font-size:.8rem;font-variant-numeric:tabular-nums;width:100%;margin:.3em 0}.fig details.piu caption{text-align:left;font-weight:700;padding:4px 0}'
       '.fig details.piu th,.fig details.piu td{padding:4px 3px;border-bottom:1px solid var(--grid);text-align:right}.fig details.piu th:first-child,.fig details.piu td:first-child{text-align:left}\n')
h = sost(h, '</style><script src="../menu.js" defer>', CSS + '</style><script src="../menu.js" defer>')
# --- capitolo e disegno
h = sost(h, '<h2 id="mercati">I mercati</h2>', HTML + '<h2 id="mercati">I mercati</h2>')
h = sost(h, 'function limiti(){', JS + 'function limiti(){')
h = sost(h, 'draw(s2018);draw(giorni);', 'draw(s2018);spInit();draw(spA);draw(spB);draw(spC);draw(giorni);')
# --- due numeri grandi in alto, prima di quello dei mercati
h = sost(h, "    {c:'#F58220',h:'t-mercati',",
         "    {c:'#E30613',h:'t-sp1',n:f1(spP(spMil())),u:'%',p:'sportelli bancari a Milano dal 2021 ('+f0(spMil()[1]-spMil()[2])+' in meno, da '+f0(spMil()[1])+' a '+f0(spMil()[2])+'): il calo più forte tra le grandi città insieme a Padova.'},\n"
         "    {c:'#FFD500',h:'t-sp2',n:sg0(BK.serie[3][1]-BK.serie[2][1]),u:'',p:'sportello bancario a Milano nel primo semestre 2026, da '+f0(BK.serie[2][1])+' a '+f0(BK.serie[3][1])+': il calo quasi si ferma.'},\n"
         "    {c:'#F58220',h:'t-mercati',")
# --- per chi non ha JavaScript
h = dopo(h, "<li><a href=\"#t-2018\"><strong>+683</strong> negozi in più avviati che cessati nel 2018: 1.521 contro 838. È l'unico anno disponibile.</a></li>",
         '<li><a href="#t-sp1"><strong>−16,2%</strong> sportelli bancari a Milano dal 2021 (111 in meno, da 685 a 574): il calo più forte tra le grandi città insieme a Padova.</a></li>'
         '<li><a href="#t-sp2"><strong>−1</strong> sportello bancario a Milano nel primo semestre 2026, da 575 a 574: il calo quasi si ferma.</a></li>')
h = prima_di(h, '<li><a href="#t-giorni">Il sabato',
         '<li><a href="#t-sp1">Milano ha perso 111 sportelli bancari dal 2021: −16,2%, il calo più forte tra le grandi città insieme a Padova</a></li>'
         '<li><a href="#t-sp2">Nel primo semestre 2026 a Milano gli sportelli bancari sono scesi di uno solo: da 575 a 574</a></li>'
         '<li><a href="#t-sp3">A Milano chiudevano in media 2,2 sportelli al mese fino a settembre 2025; nel primo semestre 2026 0,2 al mese</a></li>')
# --- parole, limiti, metodo, fonti
h = prima_di(h, '<dt>Banco (o posteggio)</dt>', '<dt>Sportello bancario</dt><dd>Una filiale o agenzia di banca aperta al pubblico. Nei numeri del capitolo «La banca sotto casa» sono quelli che conta la Banca d’Italia.</dd>\n')
LIM = [
 '<b>Sportelli bancari: una fonte sindacale, non un dato aperto.</b> I numeri vengono dai rapporti dell’Osservatorio sulla desertificazione bancaria della Fondazione Fiba di First Cisl, che elabora dati della Banca d’Italia. Non c’è una licenza di riuso: citiamo i numeri e non ripubblichiamo le tabelle. La base dati della Banca d’Italia non si può leggere con un programma (risponde «Risorsa protetta»): per questo manca la serie anno per anno.',
 '<b>Nessun numero per città tra il 2022 e il 2024.</b> I rapporti letti confrontano sempre con la fine del 2021: tra fine 2021 e settembre 2025 non ci sono punti intermedi, e «2,2 sportelli al mese» è una media su quasi quattro anni.',
 '<b>Saldo, non chiusure.</b> Gli sportelli persi sono il saldo tra aperture e chiusure. Le quattordici città sono scelte dagli autori del rapporto. Un semestre fermo (da 575 a 574) non è una tendenza.',
 '<b>Sportelli non vuol dire servizio.</b> Uno sportello chiuso può diventare un’area self o un servizio online: il capitolo non dice se i milanesi siano serviti peggio o meglio.',
]
h = prima_di(h, "  $('limiti-lista').innerHTML=L_", ''.join("  L_.push('%s');\n" % x.replace("'", "\\'") for x in LIM))
MET = ['<b>La banca sotto casa.</b> Dai tre rapporti First Cisl (dati al 30 settembre 2025, al 31 dicembre 2025 e al 30 giugno 2026) si leggono le tabelle «Andamento della diminuzione degli sportelli nelle principali città», sempre a confronto con il 31 dicembre 2021; un programma controlla ogni numero nel testo dei PDF. La percentuale è calcolata da noi sul numero di sportelli. Milano e Italia a fine 2021 (685 e 21.647) sono la base 100 del grafico a linee. Il ritmo al mese è gli sportelli persi divisi per i mesi tra un rapporto e il successivo. Programma: <code>negozi/scripts/banche_sportelli.py</code>.']
h = prima_di(h, "  $('metodo-lista').innerHTML=L_", ''.join("  L_.push('%s');\n" % x.replace("'", "\\'") for x in MET))
h = prima_di(h, '<p>Programmi e note: <a href="https://github.com/AndreottiVIII/milano-in-dati">',
  '<p><b>Sportelli bancari.</b> Fondazione Fiba di First Cisl, <i>Osservatorio sulla desertificazione bancaria</i>, rapporti con dati della Banca d’Italia al 30 settembre 2025, al 31 dicembre 2025 e al 30 giugno 2026 (letti il 21 dicembre 2026): sono citati solo i numeri, la fonte non dichiara una licenza di riuso.</p>\n')
scrivi(PAG, h)
