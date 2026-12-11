"""SOSTITUZIONE nella pagina Le scuole di domani (scuole-domani): le file di banchi disegnati #ch-banchi (un banco = 500 alunni) diventano
«Infanzia, elementari e medie: nel 2034 ognuna avrà circa un quarto di alunni in meno del suo anno migliore» (prototipo i11, giro grafici-opus-4):
tre linee, una per ordine, ognuna misurata sul suo anno migliore = 100, scenario tratteggiato e fascia nascite in calo/in risalita.
Il cursore degli anni e il pulsante «guarda gli anni passare» restano: ora muovono una riga verticale sul grafico e cambiano la tabella sotto.
Dati: nessun file nuovo, usa D.citta e D.gia_nati di docs/scuole-domani/data/riepilogo.json (Comune di Milano, ANASCO e anagrafe, CC BY).
Parte da docs/scuole-domani/index.html ATTUALE (sola lettura) e scrive la bozza bozze-grafici/fonti-dicembre/capitoli/scuole-domani/index.html + l'anteprima docs/anteprima/fc-scuole-domani/.
Uso: python -I -X utf8 fai_scuole-domani.py   (dopo misura_g.py si rilancia per mettere lo spazio riservato)"""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
PAG = 'scuole-domani'
HTML = open(os.path.join(QUI, 'cap_scuole-domani.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_scuole-domani.js'), encoding='utf-8').read()
RIS = os.path.join(QUI, 'riserva_scuole-domani.txt')
# controllo dei numeri del titolo sui dati pubblicati
R = json.load(open(os.path.join(_patch.R, 'docs', PAG, 'data', 'riepilogo.json'), encoding='utf-8'))
cit = R['citta']; perd = []
for k in ('infanzia', 'primaria', 'sec1'):
    s = cit[k]['passato'] + cit[k]['centrale']; perd.append(100 - cit[k]['centrale'][-1] / max(s) * 100)
assert all(22 <= x <= 28 for x in perd), perd  # «circa un quarto»
h = leggi(PAG)
assert 'id="nt-picco"' not in h, 'la pagina pubblicata ha gia il grafico nuovo'
# 1. stile: via i blocchi dei banchi (usati solo da questo grafico); la tabella e il cursore usano le classi della pagina
a = h.index('/* blocchi dei banchi */'); b = h.index('.sl{margin:8px 0 0')
assert '.blk' in h[a:b] and h[a:b].count('\n') == 6
h = h[:a] + h[b:]
# 2. il riquadro vecchio -> riquadro nuovo
a = h.index('<div class="fig">\n  <h3 id="t-banchi"></h3>'); b = h.index('<div class="fig">\n  <h3 id="t-punti"></h3>')
assert 'ch-banchi' in h[a:b] and h[a:b].count('<div class="fig"') == 1
h = h[:a] + HTML + '\n' + h[b:]
# 3. disegno: la funzione dei banchi cade, ma deskPath serve ancora al grafico delle singole scuole
a = h.index('/* ---------- 1. i banchi che si svuotano (firma) ---------- */'); b = h.index('/* ---------- 2. pallini collegati ---------- */')
vecchio = h[a:b]
assert 'function banchi()' in vecchio and vecchio.count('function ') == 2
da = vecchio.index('function deskPath'); db = vecchio.index('function banchi()')
h = h[:a] + JS + '/* banco: serve al grafico delle singole scuole */\n' + vecchio[da:db] + h[b:]
assert h.count('deskPath(') == 2
h = sost(h, 'draw(banchi);draw(punti);', 'draw(picco);draw(punti);')
h = sost(h, "$('anno').addEventListener('input',function(){stop();yIdx=+this.value;banchi()});",
         "$('anno').addEventListener('input',function(){stop();yIdx=+this.value;picco()});\n  $('ch-banchi').addEventListener('click',pickAnno);")
h = sost(h, "yIdx=0;$('anno').value=0;banchi();", "yIdx=0;$('anno').value=0;picco();")
h = sost(h, "yIdx++;$('anno').value=yIdx;banchi()}", "yIdx++;$('anno').value=yIdx;picco()}")
assert 'banchi()' not in h
# 4. elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-banchi">Nel 2034 le scuole di Milano avranno 20.100 alunni in meno di oggi</a></li>',
         '<li><a href="#t-banchi">Infanzia, elementari e medie: nel 2034 ognuna avrà circa un quarto di alunni in meno del suo anno migliore</a></li>')
# 5. limiti e metodo
LIM = ('<b>«Anno migliore» è il più alto tra il 2009/10 e il 2034/35.</b> Prima del 2009 non abbiamo gli alunni: il vero massimo di un ordine potrebbe essere più indietro. Misurare ogni ordine sul suo massimo mette sulla stessa scala tre grandezze molto diverse (le elementari sono il doppio dell’infanzia): i numeri veri sono nelle etichette a destra e nella tabella sotto il cursore.',
       '<b>La fascia del grafico sull’andamento è quella delle nascite, non quella d’errore.</b> Mostra solo cosa cambia se nascono meno o più bambini; la fascia d’errore del metodo, misurata sul passato, è più larga: vedi qui sotto la prova sul passato. Per le medie non c’è fascia: i ragazzi del 2034 sono già nati.')
h = prima_di(h, "  $('limiti-lista').innerHTML=", ''.join("  L.push('%s');\n" % x for x in LIM))
MET = '<b>Anno migliore = 100.</b> Per ogni ordine si prende il massimo degli alunni tra il 2009/10 e il 2034/35 (scenario centrale) e si divide ogni anno per quel numero. Nella tabella sotto il cursore, «sul 2024» è la variazione rispetto al 2024/25.'
h = sost(h, "  $('metodo-lista').innerHTML=L.map", "  L.push('%s');\n  $('metodo-lista').innerHTML=L.map" % MET)
# 6. spazio riservato: altezze misurate da misura_g.py
if os.path.exists(RIS):
    r = open(RIS, encoding='utf-8').read()
    n = re.findall(r'#ch-banchi:not\(:has\(\*\)\)\{min-height:(\d+)px\}#nt-banchi:not\(:has\(\*\)\)\{min-height:(\d+)px\}#nt-picco:not\(:has\(\*\)\)\{min-height:(\d+)px\}', r)
    assert len(n) == 2
    it = iter(n)
    def rim(m):
        x = next(it); return '#ch-banchi:not(:has(*)){min-height:%spx}#nt-banchi:not(:has(*)){min-height:%spx}#nt-picco:not(:has(*)){min-height:%spx}' % x
    h, k = re.subn(r'#ch-banchi:not\(:has\(\*\)\)\{min-height:\d+px\}#nt-banchi:not\(:has\(\*\)\)\{min-height:\d+px\}', rim, h)
    assert k == 2
scrivi(PAG, h)
