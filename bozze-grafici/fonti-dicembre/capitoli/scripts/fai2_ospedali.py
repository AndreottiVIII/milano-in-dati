"""Pagina Gli ospedali di Milano (ospedali), secondo capitolo nuovo: «Gli screening del colon e del seno» (fonti 21/12/2026, bozze A + C, titolo sul colon).
Mette, prima di «Gli studi clinici», 4 grafici: A classifica delle 8 ATS lombarde (colon e mammografia, 2023), A2 il colon anno per anno 2016-2023 con Milano ultima dal 2017,
C persone da invitare, invitate e che hanno fatto l'esame (barre da zero, stessa scala), C2 colon donne e uomini per ATS.
Dati: ospedali/screening_dati.py scrive docs/ospedali/data/screening_mammografia_ats.json (CC0) e ospedali/pulito/screening_colon_grafico.json.
LICENZA DEL COLON: la scheda b7vr-pcbr non indica licenza (riletta il 21/12/2026) -> i numeri del colon sono SOLO CITATI: stanno nello script della pagina (quelli dei grafici),
nessun file scaricabile; i limiti dei dati lo dicono. La mammografia e' CC0 e ha il suo file.
Parte da docs/ospedali/index.html ATTUALE (SOLA LETTURA: contiene gia' il capitolo degli studi clinici); scrive la bozza capitoli/ospedali/index.html e l'anteprima docs/anteprima/fc-ospedali/.
Uso: python -I -X utf8 fai2_ospedali.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'ospedali'
HTML = open(os.path.join(QUI, 'cap2_ospedali.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap2_ospedali.js'), encoding='utf-8').read()
h = leggi(PAG)
assert 'id="g-sr1"' not in h and 'screening_mammografia_ats.json' not in h, 'il capitolo e gia nella pagina'

# --- numeri dei dati (i testi li ripetono): controllo
COL = json.load(open(os.path.join(R, 'ospedali', 'pulito', 'screening_colon_grafico.json'), encoding='utf-8'))
MAM = json.load(open(os.path.join(R, 'docs', 'ospedali', 'data', 'screening_mammografia_ats.json'), encoding='utf-8'))
A = COL['ades2023']; B = {e: v['2023'] for e, v in MAM['ats'].items()}
cm = COL['milano_conti']['2023']; mm = MAM['milano_conti']['2023']
assert round(A['Milano']) == 35 and round(A['Montagna']) == 66 and round(A['Lombardia']) == 43
assert [COL['pos'][str(a)] for a in range(2016, 2024)] == [7, 8, 8, 8, 8, 8, 8, 8]
assert sorted(A, key=lambda e: A[e])[0] == 'Milano'
assert cm['invitati'] - cm['esami'] == 292916 and round(100 * 292916 / cm['invitati']) == 65 and cm['esami'] == 157312 and cm['bersaglio'] == 492502
assert mm == {'esami': 118336, 'invitati': 202450, 'bersaglio': 211392} and round(B['Milano']) == 58 and round(B['Brianza']) == 83 and round(100 * 84114 / 202450) == 42
assert MAM['posizione_milano_su_8']['2023'] == 7 and sorted(B, key=lambda e: B[e])[0] == 'Insubria'
S = COL['sessi2023']
assert round(S['Milano'][0]) == 40 and round(S['Milano'][1]) == 32 and all(d > u for d, u in S.values())
assert sorted((u, e) for e, (d, u) in S.items() if e != 'Lombardia')[0][1] == 'Milano' and sorted((d, e) for e, (d, u) in S.items() if e != 'Lombardia')[1][1] == 'Milano'
assert COL['milano_conti']['2020']['invitati'] == 66633 and COL['milano_conti']['2019']['invitati'] == 450087
al = COL['altre']
assert round(al['2023'][0] - COL['milano']['2023'], 1) == 0.5 and round(al['2017'][0] - COL['milano']['2017'], 1) == 1.1

def fi(x, d=1):
    return ('%.*f' % (d, x)).replace('.', ',')
def it(x):
    return '{:,}'.format(int(round(x))).replace(',', '.')
CAP = '<caption class="m" style="text-align:left;font-size:.8rem;color:var(--mut);padding:0 0 4px">%s</caption>'
ATS_ORD = lambda v: sorted((e for e in v if e != 'Lombardia'), key=lambda e: -v[e])
# --- tabelle (anche per chi non ha JavaScript): solo i numeri che stanno nei grafici
t = '<table class="kt">' + CAP % 'Su 100 persone di 50-69 anni invitate nel 2023, quante hanno fatto l’esame. Colon: numeri citati dal dataset regionale (licenza non indicata). Mammografia: CC0, file da scaricare.' + '<tr><th>ATS</th><th>Colon (%)</th><th>Mammografia (%)</th></tr>'
for e in ATS_ORD(A) + ['Lombardia']:
    t += '<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % ('Lombardia' if e == 'Lombardia' else e, fi(A[e]), fi(B[e]))
TAB_SR1 = '<div class="tw">' + t + '</table></div>'
t = '<table class="kt">' + CAP % 'Test del colon, persone di 50-69 anni, per 100 invitate. «Altre 7 ATS»: la più bassa e la più alta di ogni anno, Milano esclusa.' + '<tr><th>Anno</th><th>ATS di Milano</th><th>Lombardia</th><th>Altre 7 ATS: più bassa</th><th>Altre 7 ATS: più alta</th><th>Posto di Milano su 8</th></tr>'
for a in range(2016, 2024):
    k = str(a); x = al[k]
    t += '<tr><td>%d</td><td>%s</td><td>%s</td><td>%s (%s)</td><td>%s (%s)</td><td>%dª</td></tr>' % (a, fi(COL['milano'][k]), fi(COL['lombardia'][k]), fi(x[0]), x[1], fi(x[2]), x[3], COL['pos'][k])
TAB_SR2 = '<div class="tw">' + t + '</table></div>'
t = '<table class="kt">' + CAP % 'ATS di Milano, 2023, persone di 50-69 anni.' + '<tr><th></th><th>Test del colon</th><th>Mammografia</th></tr>'
for nome, k in (('Da invitare nell’anno', 'bersaglio'), ('Invitate', 'invitati'), ('Hanno fatto l’esame', 'esami')):
    t += '<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (nome, it(cm[k]), it(mm[k]))
t += '<tr class="tot"><td>Non l’hanno fatto</td><td>%s</td><td>%s</td></tr>' % (it(cm['invitati'] - cm['esami']), it(mm['invitati'] - mm['esami']))
TAB_SR3 = '<div class="tw">' + t + '</table></div>'
t = '<table class="kt">' + CAP % 'Test del colon, 2023, per 100 persone invitate (tutte le età invitate). Le ATS sono in ordine per gli uomini.' + '<tr><th>ATS</th><th>Donne (%)</th><th>Uomini (%)</th><th>Differenza (punti)</th></tr>'
for e in sorted((e for e in S if e != 'Lombardia'), key=lambda e: -S[e][1]) + ['Lombardia']:
    d, u = S[e]
    t += '<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (e, fi(d), fi(u), fi(d - u))
TAB_SR4 = '<div class="tw">' + t + '</table></div>'
HTML = HTML.replace('{{TAB_SR1}}', TAB_SR1).replace('{{TAB_SR2}}', TAB_SR2).replace('{{TAB_SR3}}', TAB_SR3).replace('{{TAB_SR4}}', TAB_SR4)
JS = JS.replace('__SCOL__', json.dumps({k: COL[k] for k in ('anni', 'ades2023', 'milano', 'lombardia', 'altre', 'pos', 'milano_conti', 'sessi2023')}, ensure_ascii=False, separators=(',', ':')))
assert '{{' not in HTML and '__SCOL__' not in JS

# --- 1. introduzione e riga delle fonti in alto
h = sost(h, 'quanti ricoveri in psichiatria sono obbligatori e dove si fanno gli studi clinici sui farmaci.', 'quanti ricoveri in psichiatria sono obbligatori, quante persone invitate fanno gli screening dei tumori e dove si fanno gli studi clinici sui farmaci.')
h = sost(h, 'Studi clinici: ClinicalTrials.gov (National Library of Medicine, Stati Uniti), scaricato il 10 dicembre 2026. I posti letto', 'Screening: Regione Lombardia, Osservatorio epidemiologico, 2016-2023. Studi clinici: ClinicalTrials.gov (National Library of Medicine, Stati Uniti), scaricato il 10 dicembre 2026. I posti letto')
# --- 2. elenco per chi non ha JavaScript (prima degli studi clinici)
h = prima_di(h, '<li><a href="#t-sc1">',
  '<li><a href="#t-sr1">Test del colon: l’ATS di Milano è l’ultima delle otto ATS lombarde, con 35 persone invitate su 100 che lo fanno; per la mammografia è la settima su otto, con 58 donne su 100</a></li>'
  '<li><a href="#t-sr2">Dal 2017 al 2023 l’ATS di Milano è l’ultima della Lombardia per il test del colon, sette anni di fila</a></li>'
  '<li><a href="#t-sr3">Nel 2023 nell’ATS di Milano 293 mila persone invitate al test del colon non l’hanno fatto: 65 ogni 100</a></li>'
  '<li><a href="#t-sr4">Nel test del colon le donne rispondono più degli uomini in tutte le ATS; a Milano il 40% contro il 32%</a></li>')
# --- 3. il capitolo, prima degli studi clinici
h = sost(h, '<!-- ============ 7 gli studi clinici ============ -->', HTML + '<!-- ============ 7 gli studi clinici ============ -->')
# --- 4. disegno e dati
h = prima_di(h, '/* ---------- 7. gli studi clinici ---------- */', JS)
h = sost(h, 'draw(scGruppi);draw(scPagano);', 'draw(scGruppi);draw(scPagano);srDati();')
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
h = prima_di(h, '<dt>Studio clinico</dt>',
  '<dt>Screening</dt><dd>Un esame gratuito offerto a tutte le persone di una certa età, anche in buona salute, per trovare presto un tumore. La Regione invita per lettera.</dd>\n'
  '<dt>ATS</dt><dd>Agenzia di tutela della salute: l’ente regionale che organizza la sanità di un territorio. In Lombardia sono otto. Quella di Milano comprende la città, l’area metropolitana e la provincia di Lodi.</dd>\n'
  '<dt>Test del colon (sangue occulto)</dt><dd>Un esame fatto a casa su un campione di feci: cerca tracce di sangue che non si vedono. Se è positivo si fa una colonscopia.</dd>\n'
  '<dt>Mammografia</dt><dd>La radiografia del seno, offerta alle donne di 50-69 anni ogni due anni.</dd>\n'
  '<dt>Adesione</dt><dd>Su 100 persone invitate, quante hanno fatto l’esame.</dd>\n'
  '<dt>Popolazione bersaglio</dt><dd>Le persone che lo screening deve invitare in un anno. Per un esame che si ripete ogni due anni, non sono tutte quelle dell’età giusta.</dd>\n')
h = prima_di(h, '<li><a href="data/studi_clinici_anni_citta.csv">', '<li><a href="data/screening_mammografia_ats.json">Screening mammografico per ATS</a>, adesione 2016-2023 e numeri dell’ATS di Milano (licenza CC0). Il test del colon non ha un file: vedi i limiti dei dati</li>\n')
h = prima_di(h, '<p><b>Studi clinici.</b> ClinicalTrials.gov, National Library',
  '<p><b>Screening.</b> Regione Lombardia, Osservatorio epidemiologico (DG Welfare), portale <a href="https://www.dati.lombardia.it/">dati.lombardia.it</a>: «Screening Mammografico» (<a href="https://www.dati.lombardia.it/d/mh7d-5xj6">mh7d-5xj6</a>), licenza Creative Commons CC0 1.0; «Dataset_Screening_Colorettale» (<a href="https://www.dati.lombardia.it/d/b7vr-pcbr">b7vr-pcbr</a>), la cui scheda non indica una licenza: per questo ne citiamo i numeri senza ripubblicare il file. Scaricati il 21 dicembre 2026 dall’interfaccia pubblica del portale.</p>\n')
LIM = ("  L.push('<b>Screening: l’ATS di Milano non è il Comune.</b> Comprende la città, l’area metropolitana e la provincia di Lodi, circa 3,5 milioni di abitanti. Il dato della sola città, o di un quartiere, non è pubblicato.');\n"
       "  L.push('<b>Screening: conta solo quello pubblico.</b> Chi fa la mammografia o la colonscopia per conto suo, dal medico privato o con un’assicurazione, risulta tra chi «non l’ha fatto». A Milano il privato potrebbe pesare più che altrove, ma i dati non lo dicono, e non spiegano perché l’ATS di Milano sia ultima per il colon.');\n"
       "  L.push('<b>Screening: cosa vuol dire «adesione».</b> Sono le persone che hanno fatto l’esame diviso quelle invitate nello stesso anno: chi riceve la lettera a dicembre può fare l’esame a gennaio, e finire nel conto dell’anno dopo. La popolazione «da invitare nell’anno» è la popolazione bersaglio del file: non sono tutte le persone di 50-69 anni, perché l’esame si ripete ogni due anni.');\n"
       "  L.push('<b>Screening: i posti in fondo alla classifica sono vicini.</b> Nel 2023 l’ATS di Milano è al %s%% e l’ATS di Pavia al %s%%; nel 2017 erano al %s%% e al %s%%. Milano è ultima in tutti e sette gli anni, ma due volte il distacco dal penultimo posto è di circa un punto o meno. Le persone invitate sono centinaia di migliaia, quindi non è un effetto dei pochi casi; ma una distanza così piccola va letta con cautela.');\n" % (fi(COL['milano']['2023']), fi(al['2023'][0]), fi(COL['milano']['2017']), fi(al['2017'][0])) +
       "  L.push('<b>Screening: le età.</b> Il test del colon dal 2021 invita fino a 74 anni: per confrontare gli anni i grafici usano sempre le età 50-69, sommando le classi di cinque anni (50-54, 55-59, 60-64 e 65-69). Solo il grafico di donne e uomini usa tutte le età invitate, perché il file divide per sesso soltanto così. La mammografia è offerta alle donne.');\n"
       "  L.push('<b>Screening: il 2020 e il Covid.</b> Nel 2020 gli inviti si sono quasi fermati: a Milano 66.633 persone invitate al test del colon, contro 450.087 nel 2019. L’adesione di quell’anno riguarda poche persone e non va letta come una tendenza.');\n"
       "  L.push('<b>Screening: la licenza del colon.</b> La scheda del dataset del colon (<a href=\"https://www.dati.lombardia.it/d/b7vr-pcbr\">b7vr-pcbr</a>) sul portale dati.lombardia.it non indica licenza né attribuzione. Per questo i suoi numeri sono nei grafici e nel testo come citazione della fonte, e non c’è un file da scaricare. La scheda della mammografia dichiara la licenza CC0: per quella c’è il file.');\n"
       "  L.push('<b>Screening: mancano altri esami.</b> Lo screening del collo dell’utero (Pap test e test HPV) non è tra i dati aperti della Regione che abbiamo trovato, e non è nella pagina.');\n")
h = prima_di(h, "  L.push('<b>Studi clinici: l’archivio non li ha tutti.</b>", LIM)
MET = ("  L.push('<b>Screening.</b> Dal portale dati.lombardia.it (Regione Lombardia, Osservatorio epidemiologico) abbiamo scaricato il 21 dicembre 2026, con l’interfaccia pubblica e una richiesta al secondo, le righe per ATS, anno, classe di età e, per il colon, sesso: persone invitate, persone che hanno fatto l’esame, popolazione bersaglio. Le persone di 50-69 anni sono la somma delle quattro classi di cinque anni; l’adesione è gli esami diviso gli invitati, ricalcolata da numeratore e denominatore (per la mammografia coincide con la riga «Totale 50-69» del portale). Il posto di Milano è tra le otto ATS, senza la Lombardia.');\n")
h = prima_di(h, "  L.push('<b>Studi clinici.</b> Dall’interfaccia ufficiale", MET)
scrivi(PAG, h)
