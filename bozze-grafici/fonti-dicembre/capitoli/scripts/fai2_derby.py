"""Capitolo «San Siro, lo stadio più pieno d'Italia» nella pagina Il derby di Milano (derby), 21/12/2026 (bozze B + C di _idee/fonti_2026-12-21/bozze/soldi-sport).
Tre grafici dopo «Chi ha segnato di più» e prima di «Cerca un giocatore o un derby»: B Milan e Inter stagione per stagione dal 1991-92 (distacco 69 nel 2025-26),
C1 classifica degli spalti 2025-26 (x2,4 la media), C2 striscia di chi ha avuto lo stadio piu' pieno dal 1962-63. Piu' due numeri grandi in alto.
Il Milan resta ROSSO (eccezione voluta da Davide) e l'Inter blu, come gia' nella pagina (--milan, --inter).
FONTE SOLO DA CITARE (european-football-statistics.co.uk, nessuna licenza): i numeri stanno dentro il capitolo (SS), NESSUN file nuovo in docs/derby/data/ e nessuna
tabella scaricabile; la «tabella dei dati» mostra solo i numeri gia' nei grafici. Dati: _idee/fonti_2026-12-21/bozze/soldi-sport/data/stadio.json (programma script/stadio.py).
Parte da docs/derby/index.html ATTUALE (SOLA LETTURA; ha gia' il capitolo «Minuto per minuto»). Scrive la bozza capitoli/derby/index.html e l'anteprima docs/anteprima/fc-derby/.
Uso: python -I -X utf8 fai2_derby.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
PAG = 'derby'
HTML = open(os.path.join(QUI, 'cap2_derby.html'), encoding='utf-8').read()
JS = open(os.path.join(QUI, 'cap2_derby.js'), encoding='utf-8').read() + '\n'
h = leggi(PAG)
assert 'id="mm-tab"' in h and 'id="spalti"' not in h, 'pagina attesa: con «Minuto per minuto» e senza questo capitolo'

# --- dati e controlli
D = json.load(open(os.path.join(R, '_idee', 'fonti_2026-12-21', 'bozze', 'soldi-sport', 'data', 'stadio.json'), encoding='utf-8'))
S = D['stagioni']
COD = {'AC Milan': 'M', 'FC Internazionale Milano': 'I', 'SSC Napoli': 'N', 'AS Roma': 'R'}
assert len(S) == 62
NOME = {'Genoa C & FC': 'Genoa', 'Bologna FC 1909': 'Bologna', 'US Lecce': 'Lecce', 'Udinese Calcio': 'Udinese', 'Hellas Verona FC': 'Hellas Verona', 'Atalanta BC': 'Atalanta',
        'ACF Fiorentina': 'Fiorentina', 'Torino FC 1906': 'Torino', 'Parma Calcio': 'Parma', 'Cagliari Calcio': 'Cagliari', 'US Sassuolo Calcio': 'Sassuolo', 'US Cremonese': 'Cremonese',
        'Como 1907': 'Como', 'Pisa SC': 'Pisa', 'Juventus FC': 'Juventus', 'SS Lazio': 'Lazio', 'AS Roma': 'Roma', 'SSC Napoli': 'Napoli', 'AC Milan': 'Milan', 'FC Internazionale Milano': 'Inter'}
def stag(fine):
    return '%d-%02d' % (fine - 1, fine % 100)
por = {s['fine']: s for s in S}
COVID = {2021, 2022}
b = []; p = []
for fine in range(1963, 2027):
    if fine in COVID:
        p.append([stag(fine), None, None])
        if fine >= 1992: b.append([stag(fine), None, None, None])
        continue
    s = por[fine]
    assert s['stagione'] == stag(fine), (s['stagione'], stag(fine))
    p.append([s['stagione'], COD[s['primo']], s['primo_media']])
    if fine >= 1992: b.append([s['stagione'], s['milan'], s['inter'], s['serie_a']])
cl = [c for c in D['club'] if c['stagione'] == '2025-26']
cl.sort(key=lambda c: c['pos'])
r = [[NOME[c['club']], c['media'], COD.get(c['club'], '') if COD.get(c['club']) in ('M', 'I') else ''] for c in cl]
SSD = {'b': b, 'p': p, 'r': r, 'media': por[2026]['serie_a']}
# controlli sui numeri dei titoli
ok = [x for x in b if x[1] is not None]
assert len(ok) == 33 and len(b) == 35 and len(p) == 64 and sum(1 for x in p if x[1]) == 62
assert por[2026]['milan'] == 73374 and por[2026]['inter'] == 73305 and SSD['media'] == 30739 and len(r) == 20
assert round(73374 / 30739, 1) == 2.4
tutte = sorted((abs(s['milan'] - s['inter']), s['stagione']) for s in S if s['milan'] and s['inter'])
assert tutte[:2] == [(43, '1967-68'), (69, '2025-26')], tutte[:3]       # «il distacco piu' piccolo dal 1967-68»
assert sum(1 for x in ok if x[1] > x[2]) == 14 and sum(1 for x in ok if x[1] < x[2]) == 19
assert max(ok, key=lambda x: abs(x[1] - x[2]))[0] == '1992-93' and max(abs(x[1] - x[2]) for x in ok) == 30704
cur = best = 0
for x in ok:
    cur = cur + 1 if x[1] < x[2] else 0; best = max(best, cur)
assert best == 10
from collections import Counter
cnt = Counter(x[1] for x in p if x[1]); assert dict(cnt) == {'I': 20, 'N': 21, 'M': 19, 'R': 2}, cnt
coda = [x for x in p if x[1] and int(x[0][:4]) >= 1988]; assert len(coda) == 36 and sum(1 for x in coda if x[1] in 'MI') == 34
assert [x[0] for x in p if x[1] == 'N' and int(x[0][:4]) >= 1973 and int(x[0][:4]) <= 1987].__len__() == 15
assert max(x[2] for x in p if x[1] == 'N') == 77597 and [x[0] for x in p if x[2] == 77597] == ['1984-85']
JS = JS.replace('{{SS}}', json.dumps(SSD, ensure_ascii=False, separators=(',', ':')))

# --- stile (nello style principale)
CSS = '.hl>a[href="#t-ss1"] .n,.hl>a[href="#t-ss2"] .n{white-space:nowrap}\n'
h = sost(h, '</style><script src="../menu.js" defer>', CSS + '</style><script src="../menu.js" defer>')
# --- capitolo: dopo «Chi ha segnato di più», prima di «Cerca un giocatore o un derby»
h = sost(h, '<!-- ============ 6 ============ -->', HTML + '<!-- ============ 6 ============ -->')
h = sost(h, '/* ---------- in alto: i numeri ---------- */', JS + '/* ---------- in alto: i numeri ---------- */')
h = sost(h, 'draw(mm2);draw(carriere);', 'draw(mm2);draw(carriere);ssInit();draw(ssB);draw(ssC);draw(ssD);')
# --- due numeri grandi in alto
h = sost(h, "+s2.name+', '+s2.g.length+'.'}\n  ];",
         "+s2.name+', '+s2.g.length+'.'},\n"
         "    {c:'#D9001B',h:'t-ss1',n:f0(Math.abs(ssGap(ssB1()))),u:'',p:'spettatori di differenza a partita tra Milan e Inter nel '+ssB1()[0]+' ('+f0(ssB1()[1])+' contro '+f0(ssB1()[2])+'): il distacco più piccolo dal 1967-68.'},\n"
         "    {c:'#1544A0',h:'t-ss2',n:'×'+f1(SS.r[0][1]/SS.media),u:'',p:'gli spettatori di San Siro rispetto alla media della serie A: '+f0(SS.r[0][1])+' a partita per il Milan nel 2025-26, contro '+f0(SS.media)+'.'}\n  ];")
# --- per chi non ha JavaScript
h = dopo(h, 'Poi Giuseppe Meazza, 13.</a></li>',
         '<li><a href="#t-ss1"><strong>69</strong> spettatori di differenza a partita tra Milan e Inter nel 2025-26 (73.374 contro 73.305): il distacco più piccolo dal 1967-68.</a></li>'
         '<li><a href="#t-ss2"><strong>×2,4</strong> gli spettatori di San Siro rispetto alla media della serie A: 73.374 a partita per il Milan nel 2025-26, contro 30.739.</a></li>')
h = prima_di(h, '<li><a href="#t-giocatore">',
         '<li><a href="#t-ss1">Nel 2025-26 tra Milan e Inter ci sono 69 spettatori di differenza a partita: il distacco più piccolo dal 1967-68</a></li>'
         '<li><a href="#t-ss2">A San Siro vengono 2,4 volte gli spettatori della media di serie A</a></li>'
         '<li><a href="#t-ss3">Chi ha avuto lo stadio più pieno, anno per anno: dal 1988-89 una squadra milanese in 34 stagioni su 36</a></li>')
# --- parole, limiti, metodo, fonti
h = prima_di(h, '<dt>Autogol</dt>', '<dt>Media spettatori</dt><dd>Gli spettatori di tutte le partite giocate in casa in campionato, divisi per il numero di partite. Comprende biglietti e abbonamenti.</dd>\n')
h = prima_di(h, '</ul><h3>Marcatori</h3>',
  '<li><b>San Siro, spettatori</b>: i numeri vengono da european-football-statistics.co.uk, un sito privato senza licenza dichiarata, quindi li citiamo e non ripubblichiamo la sua tabella (nessun file scaricabile). Sono le medie a partita in casa del solo campionato di serie A. Non è una fonte ufficiale, anche se per l&rsquo;Inter il 2023-24 (72.838) coincide con quello dichiarato dal club. Mancano il 2020-21 e il 2021-22 (Covid): le pagine non ci sono. Fino agli anni Novanta le medie mescolano in modo diverso biglietti e abbonati. Una differenza di 69 spettatori su 73.000 sta dentro l&rsquo;errore di conteggio: va letta come un pari, non come una vittoria del Milan. Il confronto con la media della serie A premia lo stadio pi&ugrave; grande.</li>\n')
h = prima_di(h, '</ul>\n<h3>Quanto concordano</h3>',
  '<li><b>San Siro, spettatori</b>: una pagina d&rsquo;archivio del sito per ogni stagione dal 1962-63 al 2025-26, lette il 21 dicembre 2026 una ogni 4 secondi (il sito non ha robots.txt). Per ogni stagione si prendono la media spettatori di ogni squadra e la media della serie A; il distacco &egrave; la differenza tra Milan e Inter. &laquo;Pi&ugrave; piccolo dal 1967-68&raquo; vuol dire che dal 1968-69 al 2024-25 nessuna stagione ha un distacco sotto i 69 (nel 1967-68 era 43). Chi ha lo stadio pi&ugrave; pieno &egrave; la squadra con la media pi&ugrave; alta. Programma: <code>derby/scripts/stadio_spettatori.py</code>.</li>\n')
h = prima_di(h, '<p>Programmi e note: <a href="https://github.com/AndreottiVIII/milano-in-dati">',
  '<p><b>San Siro, spettatori.</b> <a href="https://www.european-football-statistics.co.uk/attn/aveita.htm">european-football-statistics.co.uk</a>, &laquo;Attendances Italy&raquo;, pagine lette il 21 dicembre 2026. Sito privato senza licenza dichiarata: sono solo citati i numeri.</p>\n')
scrivi(PAG, h)
