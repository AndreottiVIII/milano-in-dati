"""Ritocco del 11/12/2026 sulla pagina Età dei milanesi, capitolo «Milano e le altre città»: il titolo diceva «e Napoli ha raggiunto Milano» e la frase
sotto «Milano e Napoli sono le due grandi città con meno over 65, 22,4 su 100 entrambe» (soglia fissa di 0,1 punti, arrotondata a un decimale).
Verifica sui dati (docs/eta/data/citta_istat.json, ISTAT, ultimo anno 2024): Milano 22,3788 e Napoli 22,4332 over 65 ogni 100 residenti.
Quindi Milano è la grande città con MENO over 65 (22,38), Napoli è appena sopra (22,43), a 0,05 punti. Il testo ora CONFRONTA i due numeri:
  - Milano prima e Napoli seconda, a meno di 0,5 punti: «Milano è ormai la grande città con meno over 65, Napoli è a un passo»;
  - Napoli prima e Milano seconda, a meno di 0,5 punti: «Napoli ha ora meno over 65 di Milano»;
  - altrimenti nessuna aggiunta al titolo.
La frase sotto il grafico dice la prima e la seconda della classifica con due decimali. L'elenco per chi non ha JavaScript è calcolato con la stessa logica.
Parte dalla pagina pubblicata ATTUALE docs/eta/index.html (sola lettura). Si può rilanciare (si ferma se la pagina è già ritoccata).
Uso: python -I -X utf8 fai_eta.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch

# ---- stessa logica del JavaScript, sui dati veri (per l'elenco senza JavaScript e per fermarsi se i dati cambiano)
d = json.load(open(os.path.join(_patch.R, 'docs', 'eta', 'data', 'citta_istat.json'), encoding='utf-8'))
by = {t['n']: t for t in d['terr']}
e = len(d['anni']) - 1
MI, NA, IT = by['Milano'], by['Napoli'], by['Italia']
rk = sorted([t for t in d['terr'] if t['n'] != 'Italia'], key=lambda t: t['q65'][e])
gap = NA['q65'][e] - MI['q65'][e]
assert d['anni'][e] == 2024 and rk[0] is MI and rk[1] is NA and 0 < gap < 0.5, (d['anni'][e], rk[0]['n'], rk[1]['n'], gap)
assert abs(MI['q65'][e] - MI['q65'][0]) < 1 and IT['q65'][e] - IT['q65'][0] >= 2   # «fermi» e «crescono»
RESTO = 'Milano è ormai la grande città con meno over 65, Napoli è a un passo'
TITOLO_STATICO = 'Dal 2001 gli over 65 a Milano sono fermi, in Italia crescono: ' + RESTO

h = leggi('eta')
assert 'e Napoli ha raggiunto Milano' in h, 'la pagina pubblicata non ha più il titolo vecchio: già ritoccata?'
# ---- elenco per chi non ha JavaScript
h = sost(h, '<a href="#t-citta">Dal 2001 gli over 65 a Milano sono fermi, in Italia crescono: e Napoli ha raggiunto Milano</a>',
         '<a href="#t-citta">%s</a>' % TITOLO_STATICO)
# ---- titolo calcolato: il confronto tra le prime due della classifica
h = sost(h, "var e=n-1,pari=Math.abs(MI.q65[e]-NA.q65[e])<0.1;",
  "function f2(x){return (Math.round(x*100)/100).toFixed(2).replace('.',',')}\n"
  "  var e=n-1,rkc=CI.terr.filter(function(t){return t!==IT}).sort(function(p,q){return p.q65[e]-q.q65[e]}),gap=NA.q65[e]-MI.q65[e],\n"
  "      resto=(rkc[0]===MI&&rkc[1]===NA&&gap<0.5)?'Milano è ormai la grande città con meno over 65, Napoli è a un passo':(rkc[0]===NA&&rkc[1]===MI&&-gap<0.5)?'Napoli ha ora meno over 65 di Milano':'';")
h = sost(h, "(pari?': e Napoli ha raggiunto Milano':'')", "(resto?': '+resto:'')")
h = sost(h, "(pari?'. E Napoli ha raggiunto Milano':'')", "(resto?'. '+resto.charAt(0).toUpperCase()+resto.slice(1):'')")
# ---- frase sotto il grafico: prima e seconda della classifica, con due decimali
h = sost(h, "'Nel '+a1+' '+(pari?'Milano e Napoli sono le due grandi città con meno over 65, '+f1(MI.q65[e])+' su 100 entrambe.':'la grande città con meno over 65 è '+rk[0].n+'.')+",
         "'Nel '+a1+' la grande città con meno over 65 è '+rk[0].n+' ('+f2(rk[0].q65[e])+' su 100), seguita da '+rk[1].n+' ('+f2(rk[1].q65[e])+').'+")
assert 'pari' not in h.split('function citta()')[1].split('/* ----------')[0], 'resta un riferimento a «pari»'
scrivi('eta', h)
