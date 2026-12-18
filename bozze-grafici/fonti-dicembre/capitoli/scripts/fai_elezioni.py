"""Capitolo «Il seggio che vota come tutta Milano» nella pagina Le elezioni (idea 4 del 19/12/2026, bozze A mappa + seggi in fila, C gioco).
La sezione 1245 (via Gluck, quartiere Greco-Segnano) ha, in 16 elezioni 2001-2024, uno scarto medio dal voto di Milano di 3,89 punti, a pari merito
con la 1420 (Corvetto, 3,90). Mappa dei 1.187 seggi per somiglianza, seggi in fila, gioco «scrivi via e numero» che trova la sezione sul telefono.
Dati NUOVI: docs/elezioni/data/seggio_mappa.json e seggio_gioco.json (fatti da _idee/idee_2026-12-19/seggio/script/s05_dati_sito.py).
Parte da docs/elezioni/index.html ATTUALE (SOLA LETTURA), scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/elezioni/ e l'anteprima docs/anteprima/fc-elezioni/.
Uso: python -I -X utf8 fai_elezioni.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
QUI = os.path.dirname(os.path.abspath(__file__))
HTML = open(os.path.join(QUI, 'cap_elezioni.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap_elezioni.js'), encoding='utf-8').read() + '\n'
D = os.path.join(R, 'docs', 'elezioni', 'data')
M = json.load(open(os.path.join(D, 'seggio_mappa.json'), encoding='utf-8')); G = json.load(open(os.path.join(D, 'seggio_gioco.json'), encoding='utf-8'))
f1 = lambda x: ('%.1f' % x).replace('.', ',')
by = {s['s']: s for s in M['sez']}; t = M['tab']
# i numeri scritti nel testo devono essere quelli dei dati
assert M['N'] == 1187 and by[1245]['r'] == 1 and by[1420]['r'] == 2 and by[1245]['n'] == 'Greco - Segnano'
assert f1(by[1245]['d']) == '3,9' and f1(M['mediana']) == '8,1' and f1(by[82]['d']) == '22,2' and len(t['caso']) == 13
assert t['p1245']['quarto'] == 13 and t['p1245']['decimo'] == 10 and t['p1245']['elezioni'] == 16 and len(M['el']) == 16
assert '%.2f' % t['p1245']['media'] == '3.89' and '%.2f' % t['p1420']['media'] == '3.90' and round(t['p1420']['media'] - t['p1245']['media'], 3) == 0.004
assert [f1(x) for x in t['caso_zona']] == ['3,8', '4,4'] and t['liste']['s1245'] == 6 and t['liste']['ast1245'] == 129
assert M['el'][0] == 'Camera 2001' and M['el'][-1] == 'Europee 2024'
for need in ('3,9', '8,1', '22,2', '1.187', '3,89', '3,90'): assert need in HTML
TITOLO = 'Il seggio di via Gluck vota come tutta Milano: 3,9 punti di scarto in 16 elezioni, a pari merito con Corvetto'
assert TITOLO in HTML
FRASE = 'punti di scarto medio dal voto di Milano per il seggio di via Gluck (sezione 1245): in 16 elezioni, a pari merito con Corvetto. Il seggio tipico ne fa 8,1.'
CSS = ('.hl>a:nth-child(7){grid-column:1/-1}'
 '.sgn{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:.8em 0 .6em}@media(min-width:640px){.sgn{grid-template-columns:repeat(4,1fr)}}'
 '.sgn a{display:block;color:inherit;text-decoration:none;border-top:6px solid #1d64a8;background:var(--soft);padding:8px 10px 10px}.sgn a:hover,.sgn a:focus-visible{background:#e9ebef}'
 '.sgn b{display:block;font-size:2rem;line-height:1;font-weight:800;letter-spacing:-.02em;margin:2px 0 4px}.sgn span{display:block;font-size:.85rem;line-height:1.3;color:var(--ink2)}'
 '#ch-segmap{aspect-ratio:1020/914;max-height:640px;margin:0 auto}#sgmap{display:block;width:100%;height:auto;max-height:640px}'
 '#sgmap path.s{stroke:#fff;stroke-width:.6;cursor:pointer;vector-effect:non-scaling-stroke}#sgmap path.s.sel{stroke:#000;stroke-width:2.6}#sgmap path{shape-rendering:geometricPrecision}'
 '#seg-info{min-height:2.9em}#ch-segstrip{min-height:230px}'
 '.sgw{position:relative;display:block;min-width:0}.sgs{position:absolute;left:0;top:100%;z-index:8;background:#fff;border:2px solid var(--ink);border-top:0;display:none;min-width:230px;max-width:calc(100vw - 32px)}'
 '.sgs button{display:block;width:100%;text-align:left;font:inherit;font-size:1rem;color:var(--ink);padding:10px;min-height:44px;border:0;border-top:1px solid var(--grid);background:#fff;cursor:pointer}.sgs button:hover{background:var(--soft)}'
 '.sgb{font:inherit;font-weight:800;font-size:1rem;height:44px;padding:0 18px;border:0;border-radius:0;background:var(--ink);color:#fff;cursor:pointer}.sgb:focus-visible,.sge button:focus-visible{outline:3px solid #0072BC;outline-offset:2px}'
 '#sg-res{margin-top:.8em;scroll-margin-top:110px}.sgc{background:#FFD500;color:#000;padding:12px 14px}.sgc .t{margin:0 0 2px;font-size:.92rem;font-weight:700}'
 '.sgc .n{font-size:3.6rem;font-weight:800;line-height:.95;letter-spacing:-.03em}.sgc .n small{font-size:1rem;font-weight:700;letter-spacing:0;margin-left:6px}.sgc p{margin:.5em 0 0;font-size:.95rem;line-height:1.35}.sgc a{color:#000}'
 '.sgh{font-size:1rem;font-weight:750;margin:1.3em 0 .2em}.sge{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px}'
 '.sge h5{margin:0 0 4px;font-size:.85rem;font-weight:750;text-transform:uppercase;letter-spacing:.04em;border-bottom:2px solid var(--ink);padding-bottom:3px}'
 '.sge button{display:block;width:100%;text-align:left;font:inherit;font-size:.88rem;color:var(--ink);background:none;border:0;border-bottom:1px solid var(--grid);padding:8px 0;min-height:44px;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
 '.sge button b{display:inline-block;min-width:34px}')
h = leggi('elezioni')
h = sost(h, '</style><script src="../menu.js" defer>', CSS + '</style><script src="../menu.js" defer>')
# testo statico per Google e per chi non ha JavaScript: un numero in più e un capitolo in più
h = prima_di(h, '</ul><ol><li><a href="#t-a">', '<li><a href="#t-seg"><strong>3,9</strong> %s</a></li>' % FRASE)
h = prima_di(h, '</ol></div><!--/statico-->', '<li><a href="#t-seg">%s</a></li><li><a href="#t-segs">1.187 seggi in fila: il seggio tipico si scosta di 8,1 punti, quello di Brera di 22,2</a></li><li><a href="#t-segg">E il tuo seggio? Scrivi la via e il numero</a></li>' % TITOLO)
# settimo numero grande in alto
h = sost(h, "ognuna ha il suo risultato.'});", "ognuna ha il suo risultato.'});\n  T.push({c:'#1d64a8',h:'t-seg',n:'3,9',p:'%s'});" % FRASE)
# il capitolo, dopo «Il voto dove abiti», prima del fondo
h = prima_di(h, '<!-- ============ in fondo ============ -->', HTML)
h = prima_di(h, 'S.tokA=0;\n\n})();', JS)
h = sost(h, '  luogoInit();\n', '  luogoInit();\n  seggioInit();\n')
# fondo: limiti, parole, metodo, file
h = sost(h, '</ul></div></details>\n<details id="parole">', '''<li><b>Il seggio più vicino a Milano è un pari merito.</b> La sezione 1245 (via Gluck) ha uno scarto medio di 3,892 punti e la 1420 (Corvetto) di 3,896: la differenza, 0,004 punti, è molto più piccola di qualsiasi errore di misura. La 1245 è messa avanti perché dal 2001 ha sempre le stesse strade (almeno il 73% dei civici in comune con il 2020 già nel 2001, oltre l'85% dal 2008), mentre la 1420 nel 2024 ha cambiato metà dei civici. Contando le liste una per una, invece delle famiglie, la prima è la 736 (via Sacchini, NoLo) e la 1245 è sesta. La 1245 è a cavallo di due quartieri: il 60% dei civici è in Greco-Segnano, il resto in Stazione Centrale-Ponte Seveso.</li>
<li><b>Lo scarto non conta chi non vota.</b> Guarda solo i voti validi, divisi in 7-8 famiglie di partiti (le stesse della pagina). Se si conta anche l'astensione come categoria in più, la 1245 scende al 129° posto: vota come Milano ma un po' meno di Milano.</li>
<li><b>Una parte della somiglianza è caso.</b> Un seggio ha circa 540 voti validi: anche un gruppo di elettori estratto a sorte da tutta Milano si scosterebbe di 3,8 punti in media. Solo 13 seggi su 1.187 sono dentro questo margine (il 95° percentile di 1.000 estrazioni a sorte, elezione per elezione).</li>
<li><b>Le forme delle sezioni sulla mappa sono ricostruite.</b> Il Comune non pubblica i confini delle sezioni: le zone sono disegnate attorno ai numeri civici di ogni sezione (stradario 2024) e sono approssimate. Il quartiere indicato è quello in cui cade la maggior parte dei civici.</li>
<li><b>Quali seggi.</b> Sono 1.187: le sezioni presenti in almeno 15 delle 16 elezioni dal 2001 al 2024 (Camera, europee e comunali) con almeno 150 voti validi. Sono escluse ospedali, carceri e sezioni nate dopo il 2001; prima del 2001 le sezioni erano 2.160 con altri numeri. Politiche 2018 e 2022: dati ufficiosi.</li>
<li><b>Il gioco usa lo stradario delle Europee 2024.</b> Se hai cambiato casa o la sezione ha cambiato strade, negli anni passati potevi votare altrove. Se il numero civico non è nello stradario, si prende il più vicino della stessa via.</li>
</ul></div></details>
<details id="parole">''')
h = sost(h, '</dl></div></details>\n<details id="metodo">', '<dt>Scarto dal voto di Milano</dt><dd>Quanti voti su 100 una sezione dovrebbe spostare tra le famiglie di partiti per votare esattamente come tutta la città. Zero vuol dire stessa identica distribuzione. È la metà della somma delle differenze, in punti, tra le quote della sezione e quelle di Milano.</dd>\n</dl></div></details>\n<details id="metodo">')
h = prima_di(h, '<p><b>Grafici.</b> Fasce per anno:', '<p><b>Il seggio che vota come Milano.</b> Per ogni elezione (Camera 2001, 2006, 2008, 2013, 2018, 2022; Europee 2004, 2009, 2014, 2019, 2024; Comunali 2001, 2006, 2011, 2016, 2021) si confrontano le quote delle famiglie politiche di ogni sezione con quelle di Milano nello stesso giorno: lo scarto è la metà della somma delle differenze. Poi si fa la media delle 16 elezioni. Per sapere quanto è caso, per ogni sezione si sono estratti 1.000 gruppi a sorte di elettori milanesi della stessa dimensione, elezione per elezione. Le forme sono celle disegnate attorno ai numeri civici di ogni sezione. I programmi sono nella cartella <code>elezioni/</code> del progetto.</p>\n')
h = sost(h, '<li><a href="data/sezione_nil.csv">Quanta parte di ogni sezione cade in ogni quartiere</a> (tabella)</li>', '<li><a href="data/sezione_nil.csv">Quanta parte di ogni sezione cade in ogni quartiere</a> (tabella)</li>\n<li><a href="data/seggio_mappa.json">Lo scarto dal voto di Milano di 1.187 sezioni, con le forme per la mappa</a> (dati)</li>\n<li><a href="data/seggio_gioco.json">Stradario 2024 (via, civici, sezione) e scarti per elezione di ogni sezione</a> (dati)</li>')
h = sost(h, '#hl:not(:has(*)){min-height:616px}', '#hl:not(:has(*)){min-height:800px}')
h = sost(h, '#hl:not(:has(*)){min-height:357px}', '#hl:not(:has(*)){min-height:504px}')
scrivi('elezioni', h)
