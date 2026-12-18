"""CAPITOLO NUOVO nella pagina Quanto e' alta Milano (idea 2 di _idee/idee_2026-12-19: «L'ombra delle torri sui giardini», bozze 2A mappa con giorno e ora
e 2C calendario 365 giorni x quarti d'ora). Va tra «Le torri» e «Cosa e' cambiato dal 2012».
Dati NUOVI: docs/altezze/data/ombre_mappa.json, ombre_calendario.json, ombre/*.png (li fa ombre-capitolo/script/s05_esporta_sito.py).
Parte da docs/altezze/index.html (SOLA LETTURA) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/altezze/ e l'anteprima fc-altezze.
Si rilancia sempre da capo senza danni. Uso: python -I -X utf8 fai_altezze.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
PAG = 'altezze'
HTML = open(os.path.join(QUI, 'cap_altezze.html'), encoding='utf-8').read().rstrip('\n') + '\n\n'
JS = open(os.path.join(QUI, 'cap_altezze.js'), encoding='utf-8').read().rstrip('\n') + '\n'
# numeri dei titoli (ricalcolati qui per controllo; il titolo in pagina li ricalcola dagli stessi file)
M = json.load(open(os.path.join(_patch.R, 'docs', PAG, 'data', 'ombre_mappa.json'), encoding='utf-8'))
C = json.load(open(os.path.join(_patch.R, 'docs', PAG, 'data', 'ombre_calendario.json'), encoding='utf-8'))
assert M['tempi']['dic_10']['q']['Isola Pepe Verde'] == [97, 44], M['tempi']['dic_10']['q']['Isola Pepe Verde']
j = C['ore'].index(12.0); g = C['parchi']['Isola Pepe Verde']['giorni']
inv = [x for i, x in enumerate(g) if i < 90 or i >= 273]
a = round(sum(x[0][j] for x in inv) / len(inv)); b = round(sum(x[1][j] for x in inv) / len(inv))
assert (a, b) == (62, 21), (a, b)
assert [C['parchi'][n]['perse'] for n in ('Biblioteca degli Alberi', 'Isola Pepe Verde', 'Parco di CityLife')] == [576, 547, 151]
print('numeri titoli: 97/44 (21/12 ore 10); ottobre-marzo ore 12: %d/%d; ore perse 576/547/151' % (a, b))

CSS = ('.seg{display:flex;flex-wrap:wrap;gap:6px;margin:.6em 0 .3em}.seg button{font:inherit;font-weight:700;min-height:44px;padding:8px 14px;color:var(--ink);background:#fff;border:2px solid var(--ink);border-radius:4px;cursor:pointer}'
       '.seg button[aria-pressed=true]{background:var(--ink);color:#fff}.seg button:focus-visible,.ora input:focus-visible{outline:3px solid #0072BC;outline-offset:2px}'
       '.ora{display:flex;align-items:center;gap:10px;margin:.4em 0}.ora label{font-weight:700}.ora output{font-size:1.4rem;font-weight:800;min-width:64px}.ora input{flex:1;min-height:36px;accent-color:#0b0d12}'
       '.omm{position:relative;width:100%;aspect-ratio:1/1;background:#fff;border:1px solid var(--grid);margin:.3em 0 .5em}.omm img{position:absolute;left:0;top:0;width:100%;height:100%}.omm svg{position:absolute;left:0;top:0;width:100%;height:100%}'
       '.omc{margin:.5em 0 .3em}.omc:not(:has(*)){min-height:620px}.omc canvas{display:block;width:100%;cursor:crosshair}'
       '.tbw{overflow-x:auto;max-height:440px;overflow-y:auto;margin-top:.4em}.tb{border-collapse:collapse;width:100%;font-size:.82rem;line-height:1.3}.tb th,.tb td{padding:4px 6px;border-bottom:1px solid var(--grid);text-align:right}.tb th:first-child,.tb td:first-child{text-align:left}.tb thead th{font-weight:700}\n')
h = leggi(PAG)
assert 'id="t-om-mappa"' not in h, 'il capitolo e gia nella pagina'
h = sost(h, '</style><script src="../menu.js" defer></script>', CSS + '</style><script src="../menu.js" defer></script>')
# 1. capitolo: dopo «Le torri», prima di «Cosa e' cambiato dal 2012»
h = sost(h, '<h2 id="crescita">Cosa è cambiato dal 2012</h2>', HTML + '<h2 id="crescita">Cosa è cambiato dal 2012</h2>')
# 2. codice
h = sost(h, 'function limiti(){', JS + 'function limiti(){')
h = sost(h, 'selettore();limiti();metodo();', 'selettore();limiti();metodo();ombre();')
# 3. elenco per chi non ha JavaScript
h = sost(h, '<li><a href="#t-crescita">Il costruito è aumentato solo dell\'1,1%',
         '<li><a href="#t-om-mappa">Alle 10 del 21 dicembre il giardino di Isola Pepe Verde è all’ombra al 97%; senza le torri sarebbe al 44%</a></li><li><a href="#t-om-cal">Da ottobre a marzo, a mezzogiorno, Isola Pepe Verde è all’ombra per il 62%; senza le torri sarebbe il 21%. La Biblioteca degli Alberi perde 576 ore di sole all’anno, Isola Pepe Verde 547, CityLife 151</a></li>'
         '<li><a href="#t-crescita">Il costruito è aumentato solo dell\'1,1%')
# 4. limiti dei dati
VEC = "   '<b>Niente cause.</b>"
NUO = ("   '<b>Ombre: gli alberi non ci sono.</b> Nei giardini alberati l\\'ombra vera è molto di più; quella delle torri si aggiunge comunque. «Senza le torri» vuol dire senza le parti di edificio alte 60 metri o più: i loro basamenti restano. Gli edifici sono blocchi a tetto piatto, su celle di 5 metri: le ombre sono giuste a pochi metri.',\n"
       "   '<b>Ombre: il rilievo è del 2020.</b> Mancano la Torre Libeskind, Gioia 22 finita, la Torre Unipol e la Torre A2A: al Portello e a Porta Nuova l\\'ombra di oggi è un po\\' più grande. Giardini da OpenStreetMap (più grandi di 1.500 m², con un nome); i nomi sono quelli della mappa.',\n"
       "   '<b>Ombre: lo stesso errore corretto.</b> Anche per le ombre la parte di edificio vicino a piazzale Lodi è alta 17,85 metri e non 117,85 (vedi sopra); con l\\'errore nessun giardino cambierebbe davvero (due giardini vicini, Isabella d\\'Aragona e piazzale Libia, avrebbero 1-3 ore di sole perse invece di 0). Il Giardino Maria Teresa Agnesi resta tra i più ombreggiati perché ha un edificio di 83 metri a 10 metri di distanza, presente anche nel 2012.',\n"
       "   '<b>Niente cause.</b>")
h = sost(h, VEC, NUO)
scrivi(PAG, h)
