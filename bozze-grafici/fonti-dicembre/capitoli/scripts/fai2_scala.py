"""Pagina La Scala (scala), capitolo nuovo «Da fabbrica di opere nuove a museo» (idea 1, bozze B diagonali + C archi, 19/12/2026).
Mette nella pagina due grafici, dopo il capitolo «Che cosa si dà»:
  B  l'eta' dell'opera in scena (un punto per produzione, mediana per decennio, tre opere di repertorio);
  C  gli archi delle serate d'apertura (dalla prima rappresentazione all'apertura).
Dati NUOVI (scritti da scala/museo_dati.py): docs/scala/data/museo_eta.json e docs/scala/data/museo_aperture.json (Wikidata CC0 + cartellone gia' pubblicato).
Parte da docs/scala/index.html ATTUALE (SOLA LETTURA); scrive la bozza capitoli/scala/index.html e l'anteprima docs/anteprima/fc-scala/.
Le altezze riservate (riserva2_scala.json) sono misurate da misura2_scala.py, se esiste.
Uso: python -I -X utf8 fai2_scala.py"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'scala'
HTML = open(os.path.join(QUI, 'cap2_scala.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap2_scala.js'), encoding='utf-8').read()
h = leggi(PAG)
assert 'id="g-me"' not in h and 'museo_eta.json' not in h, 'il capitolo e gia nella pagina'
assert "function orologio" not in h and 'id="g-sip"' in h

# --- controllo dei numeri sui dati nuovi (i testi qui sotto li ripetono)
D = os.path.join(R, 'docs', 'scala', 'data')
E = json.load(open(os.path.join(D, 'museo_eta.json'), encoding='utf-8'))
AP = json.load(open(os.path.join(D, 'museo_aperture.json'), encoding='utf-8'))['aperture']
dec = {d[0]: d for d in E['decenni']}
assert len(E['punti']) == 3032
def quota(a, b):
    v = sum(dec[k][2] for k in dec if a <= k <= b); m = sum(dec[k][3] for k in dec if a <= k <= b); return round(100 * v / (v + m)), v, m
assert quota(1770, 1840) == (93, 982, 78) and quota(2000, 2020) == (3, 14, 387)
assert dec[1830][6] == 2 and round(dec[2020][6]) == 162
pre = [a for a in AP if a[0] <= 1850]
assert round(100 * sum(1 for a in pre if a[0] - a[1] <= 1) / len(pre)) == 77
a7 = [a for a in AP if a[5] == 'a']
import statistics
assert len(a7) == 75 and statistics.median([a[0] - a[1] for a in a7]) == 128 and not any(a[4] == 'v' for a in a7)
assert max((a for a in AP if a[4] == 'v'), key=lambda a: a[0])[:3] == [1929, 1927, 'La campana sommersa']
o26 = [a for a in AP if a[0] == 2026][0]; assert o26[2] == 'Otello' and o26[0] - o26[1] == 139 and len(AP) == 221

# --- le due tabelle (anche per chi non ha JavaScript)
def it(x, d=0):
    if x is None: return '–'
    s = ('%.*f' % (d, x)).replace('.', ',')
    if d == 0:
        s = '{:,}'.format(int(round(x))).replace(',', '.')
    return s
def lab(k): return '%d–%02d' % (k, (k + 9) % 100) if k < 2020 else '2020–26'
tb = '<table class="t"><caption class="m" style="text-align:left;font-size:.8rem;color:var(--mut);padding:0 0 4px">Una riga per decennio. «Compositore vivo»: sulle produzioni con compositore datato.</caption><tr><th>Decennio</th><th class="r">Produzioni</th><th class="r">Compositore vivo</th><th class="r">Età tipica (anni)</th><th class="r">Con età nota</th></tr>'
for k in sorted(dec):
    d = dec[k]; tb += '<tr><td>%s</td><td class="r">%s</td><td class="r">%s</td><td class="r">%s</td><td class="r">%s</td></tr>' % (
        lab(k), it(d[1]), (it(d[5], 1) + '%') if d[5] is not None else '–', it(d[6], 1 if d[6] is not None and d[6] != int(d[6]) else 0) if d[6] is not None else '–', it(d[7]))
TAB_ME = tb + '</table>'
rows = {}
for a in AP:
    rows.setdefault(a[0] // 10 * 10, []).append(a)
tb = '<table class="t"><caption class="m" style="text-align:left;font-size:.8rem;color:var(--mut);padding:0 0 4px">Una riga per decennio: le serate d’apertura con anno della prima rappresentazione noto. «Opera nuova»: prima rappresentazione nell’anno o nell’anno prima.</caption><tr><th>Decennio</th><th class="r">Aperture</th><th class="r">Opera nuova</th><th class="r">Età tipica (anni)</th><th class="r">Compositore vivo</th></tr>'
for k in sorted(rows):
    r = rows[k]; es = [a[0] - a[1] for a in r]; med = statistics.median(es)
    tb += '<tr><td>%s</td><td class="r">%d</td><td class="r">%d</td><td class="r">%s</td><td class="r">%d</td></tr>' % (
        lab(k), len(r), sum(1 for e in es if e <= 1), it(med, 0 if med == int(med) else 1), sum(1 for a in r if a[4] == 'v'))
TAB_MA = tb + '</table>'
HTML = HTML.replace('{{TAB_ME}}', TAB_ME).replace('{{TAB_MA}}', TAB_MA)

# --- 1. il capitolo, tra «Che cosa si dà» e «A che ora»
h = prima_di(h, '<!-- ============ 3 ============ -->', HTML)
# --- 2. dati e disegno
h = sost(h, "getJ('data/concerti_decenni.json')]).then(function(r){", "getJ('data/concerti_decenni.json'),getJ('data/museo_eta.json'),getJ('data/museo_aperture.json')]).then(function(r){")
h = sost(h, 'FON=r[5];CDEC=r[6];', 'FON=r[5];CDEC=r[6];ME=r[7];MA=r[8];')
h = sost(h, 'var RD=[],rie,GF,SD,DIR,COV,FON,CDEC;', 'var RD=[],rie,GF,SD,DIR,COV,FON,CDEC,ME,MA;')
h = sost(h, 'draw(conc);draw(sip);', 'draw(conc);draw(museoEta);draw(museoApe);draw(sip);')
h = prima_di(h, '/* ---------- direttori: cerchi per decennio ---------- */', JS + '\n')
# --- 3. stile: le quattro tessere in due colonne anche su schermi larghi
h = sost(h, '.hl .vai{', '.hl.mu{grid-template-columns:1fr 1fr;margin-top:12px}\n.hl .vai{')
# --- 4. per chi non ha JavaScript (elenco in cima) e indice dei titoli
h = prima_di(h, '<li><a href="#g-prezzo"><strong>300 €</strong>',
             '<li><a href="#g-me"><strong>162 anni</strong> l’età tipica dell’opera in scena alla Scala nel 2020-2026. Negli anni 1830 erano 2.</a></li><li><a href="#g-ma"><strong>77%</strong> delle aperture di stagione fino al 1850 era un’opera nuova; dal 1951 l’opera del 7 dicembre ha in mediana 128 anni e nessuna era di un compositore vivo.</a></li>')
h = prima_di(h, '<li><a href="#t-sip">',
             '<li><a href="#t-me">L’opera tipica in scena alla Scala oggi ha 162 anni. Negli anni Trenta dell’Ottocento ne aveva 2</a></li><li><a href="#t-ma">Fino al 1850 la stagione della Scala si apriva con un’opera nuova. Il 7 dicembre 2026 con un Otello di 139 anni</a></li>')
# --- 5. parole, file, limiti
h = prima_di(h, '<dt>Posto unico di platea</dt>',
             '<dt>Produzione</dt><dd>Un titolo d’opera in cartellone in un anno, qualunque sia il numero di recite. Nel capitolo sul museo si contano le produzioni, non le serate.</dd>\n<dt>Età dell’opera</dt><dd>Gli anni passati tra la prima rappresentazione assoluta e la messa in scena alla Scala. «Età tipica» è la mediana, cioè il valore di mezzo.</dd>\n')
h = sost(h, '<li><a href="data/prime.json">Prime assolute</a></li>',
         '<li><a href="data/prime.json">Prime assolute</a></li>\n<li><a href="data/museo_eta.json">Età delle opere in scena, una riga per produzione (Wikidata CC0)</a></li>\n<li><a href="data/museo_aperture.json">Serate d’apertura con anno della prima rappresentazione</a></li>')
LIM = ("   '<b>Opere nuove e opere vecchie.</b> Si conta la produzione (un titolo in un anno), non le serate: le recite esistono solo dal 1944. Pesando per recite la tendenza è la stessa; il 14,7% del 2020-26 pesato per recite è un falso segnale, perché le recite si fermano al 2023 e pesa un’opera per ragazzi molto replicata. Dal 1882 al 1942 il cartellone viene da libri e cronologie, con meno titoli per anno: le quote di quel periodo ballano di più.',\n"
       "   '<b>Compositori e date.</b> Anni di nascita, morte e prima rappresentazione vengono da Wikidata (CC0), abbinati al cartellone per cognome e titolo da un programma, dopo la correzione dei refusi più evidenti. 3.475 produzioni su 3.806 hanno il compositore con le date; 331 no (autore assente, nome storpiato o compositore minore che Wikidata non conosce): stanno quasi tutte prima del 1850 e sono quasi certamente autori vivi, quindi la quota vera dell’Ottocento è un po’ più alta, non più bassa. Restano pochi errori su nomi molto corti.',\n"
       "   '<b>L’età dell’opera.</b> Calcolata per 3.032 produzioni: per le altre l’opera non è stata trovata su Wikidata col titolo del cartellone (titoli tradotti o storpiati). Per le versioni rivedute (Don Carlo, Boris) vale la prima rappresentazione della prima versione; se manca la data della prima si usa l’anno di composizione o di pubblicazione. Si usa la mediana del decennio perché poche opere antichissime (Monteverdi, oltre 400 anni) sposterebbero la media. Un punto è una produzione: due titoli dello stesso anno sono due punti.',\n"
       "   '<b>Le serate d’apertura.</b> 221 aperture con l’anno della prima noto, dal 1778 al 2026; mancano le stagioni 1917-1920 (teatro chiuso) e il 2020 era un gala televisivo senza opera. Prima del 1951 l’apertura è quella della stagione di Carnevale o d’autunno, non sempre il 7 dicembre.',\n")
h = prima_di(h, "   '<b>Errori possibili nelle cronologie storiche.</b>", LIM)
# --- 6. spazio riservato (misurato), se c'e'
RJ = os.path.join(QUI, 'riserva2_scala.json')
if os.path.exists(RJ):
    r = json.load(open(RJ, encoding='utf-8'))
    for k, med in (('375', '@media (max-width:599px){'), ('1000', '@media (min-width:600px){')):
        rr = ''.join('#%s:not(:has(*)){min-height:%dpx}' % (i, v) for i, v in r[k].items())
        h = sost(h, med + '#hl:not(:has(*))', med + rr + '#hl:not(:has(*))')
scrivi(PAG, h)
