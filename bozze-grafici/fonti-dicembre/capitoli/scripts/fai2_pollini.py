"""Ritocco del 11/12/2026 sulla pagina Pollini (già pubblicata con la catena delle allergie): nel grafico «Le stagioni si stanno spostando?»
le barre «parte dopo» erano in arancio (#F58220, fuori dalla regola dei colori del sito): ora sono in viola M5 (#7B3FA0), come colore di categoria.
Parte dalla pagina pubblicata ATTUALE docs/pollini/index.html (sola lettura), non riapplica fai_pollini.py. Si può rilanciare.
Scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/pollini/ e l'anteprima docs/anteprima/fc-pollini/.
Uso: python -I -X utf8 fai2_pollini.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *

h = leggi('pollini')
assert '#F58220' in h.split('</style>')[0], 'la pagina pubblicata non ha più l\'arancio nel CSS: già ritoccata?'
# il colore delle barre «parte dopo» (variabile --tur, usata solo da legenda e barre del grafico g-prima)
assert h.count('var(--tur)') == 1 and h.count('C.tur') == 1
h = sost(h, '--tur:#F58220;    /* arancio della home */', '--tur:#7B3FA0;    /* M5 viola: «parte dopo» */')
scrivi('pollini', h)
