"""Ritocco del 11/12/2026 sulla pagina Il rumore di Milano (già pubblicata con la scala dei decibel): colori fuori dalla regola del sito.
 - grafico «Da dove viene il rumore»: giorno in arancio #F58220 -> giallo M3 #FFD500 (con un filo scuro attorno alle barre); notte resta blu M4.
 - grafico «Dal 2017 al 2021»: il verde «migliora» (giudizio a semaforo) -> blu M4 #0072BC; il testo «-7,4 punti» da verde scuro a blu scuro #0b3a6f;
   la frase «Verde: il rumore è calato» diventa «Le linee scendono: il rumore è calato».
 - la tinta --dayt (non usata) da arancio chiaro a giallo chiaro.
Il rosso #E30613 nei grafici è solo Milano (grafico delle città): nessun rosso fuori regola nei grafici. I riquadri in alto (5 colori del metrò poi arancio)
seguono le linee guida del sito e non si toccano.
Parte dalla pagina pubblicata ATTUALE docs/rumore/index.html (sola lettura). Si può rilanciare.
Uso: python -I -X utf8 fai2_rumore.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *

h = leggi('rumore')
assert '--day:#F58220;' in h, 'la pagina pubblicata non ha più l\'arancio del giorno: già ritoccata?'
h = sost(h, '--up:#00A651;     /* migliora: verde M2 */', '--up:#0072BC;     /* in calo: blu M4 */')
h = sost(h, '--day:#F58220;    /* giorno: arancio */', '--day:#FFD500;    /* giorno: giallo M3 */')
h = sost(h, '--dayt:#F9CBA0;', '--dayt:#FFF0A0;')
h = sost(h, 'nel 2017 e nel 2021. Verde: il rumore è calato.</p>', 'nel 2017 e nel 2021. Le linee scendono: il rumore è calato.</p>')
h = sost(h, 'font-size:12px;fill:#00803f;font-weight:700', 'font-size:12px;fill:#0b3a6f;font-weight:700')
# barre del giorno: giallo con un filo scuro (il giallo sottile su bianco si vede poco)
h = sost(h, "RC(0,y+20,Math.max(2,X(r.gp)),15,r.tot?C.day:C.day)", "RC(0,y+20,Math.max(2,X(r.gp)),15,C.day,' stroke=\"#8a7400\" stroke-width=\"1\"')")
scrivi('rumore', h)
