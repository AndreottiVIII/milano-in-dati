"""Pagina Cinque per mille, sezione «Euro per firma»: il grafico a 621 punti su due assi (#ch-firma) diventa un istogramma a fasce di 10 euro,
con la media italiana e la metà degli enti milanesi (prototipo j07 di opus-5). I numeri grandi in alto e il «Di più» restano come nella pagina pubblicata.
Dati: nessun file nuovo, usa docs/cinque-per-mille/data/grafici.json (firma, firma_stat) e riepilogo.json (serie).
Parte da docs/cinque-per-mille/index.html (sola lettura) e scrive la bozza in bozze-grafici/fonti-dicembre/capitoli/cinque-per-mille/. Si può rilanciare.
Uso: python -I -X utf8 fai_cinque-per-mille.py"""
import os, sys, json, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _patch import *
import _patch
QUI = os.path.dirname(os.path.abspath(__file__))
JS = open(os.path.join(QUI, 'cap_cinque-per-mille.js'), encoding='utf-8').read()
D = os.path.join(_patch.R, 'docs', 'cinque-per-mille', 'data')
G = json.load(open(os.path.join(D, 'grafici.json'), encoding='utf-8')); R = json.load(open(os.path.join(D, 'riepilogo.json'), encoding='utf-8'))
A1 = str(R['ultimo']); p = G['firma'][A1]['punti']; v = [x[1] for x in p]; avg = R['serie'][-1]['italia']['euro_firma']
med = st.median(v); fs = G['firma_stat'][A1]
assert len(p) == fs['n'] == 621 and round(med, 0) == 47 and fs['mediana'] == 47.0 and sum(x > 100 for x in v) == fs['sopra_100'] == 45
assert sum(x >= 100 for x in v) == 45, 'la fascia 100-110 deve cominciare da un valore sopra 100'
assert sum(x > avg for x in v) == 538 and round(avg + 1e-9, 1) == 33.5 and sorted(x for x in v if x > 250) == [932.9, 1004.9]
def f1(x): return ('%.1f' % (int(x * 10 + .5) / 10.0)).replace('.', ',')
TITOLO = 'Per metà degli enti milanesi una firma vale più di %d euro. La media italiana è %s' % (round(med), f1(avg))


h = leggi('cinque-per-mille')
# 1. testo di introduzione e legenda: il riquadro del grafico resta (#ch-firma)
h = sost(h, '<p class="sub">Ogni punto è un ente milanese con almeno 100 firme: firme in orizzontale (a salti di dieci), euro per firma in verticale. Tocca un punto.</p>',
         '<p class="sub">Quanti enti con sede a Milano (con almeno 100 firme: %d nel %s) ricevono ogni fascia di euro per firma. Più la colonna è alta, più enti stanno in quella fascia. In blu scuro gli enti oltre 100 euro a firma. Tocca una colonna.</p>' % (fs['n'], A1))
h = sost(h, 'aria-label="Grafico a punti: firme ricevute ed euro per firma degli enti con sede a Milano"',
         'aria-label="Istogramma: quanti enti con sede a Milano per ogni fascia di euro per firma, con la media italiana e la metà degli enti milanesi"')
# 2. codice del grafico vecchio
a = h.index('/* ---------- 4. euro per firma: punti ---------- */')
b = h.index('/* ---------- 5a. soldi per anno e per gruppo: colonne ---------- */')
h = h[:a] + JS + h[b:]
# 4. elenco per chi non ha JavaScript (solo il titolo del grafico)
h = sost(h, '<li><a href="#t-firma">Una firma per la EY Foundation vale in media 1.005 euro, per la Fondazione KPMG Italia 933</a></li>', '<li><a href="#t-firma">%s</a></li>' % TITOLO)
# 5. limiti dei dati: la R
h = sost(h, 'nel grafico degli euro per firma sono cerchi vuoti e non entrano nella classifica di chi sale e chi scende',
         'nel grafico degli euro per firma contano come gli altri enti (il riquadro al tocco dice quanti sono in ogni fascia) e non entrano nella classifica di chi sale e chi scende')
# 6. spazio tenuto libero (altezza = 46 + 250 + 48 = 344)
RES = json.load(open(os.path.join(QUI, 'riserva4_cinque-per-mille.json'), encoding='utf-8')) if os.path.exists(os.path.join(QUI, 'riserva4_cinque-per-mille.json')) else {}
h = sost(h, '#ch-firma:not(:has(*)){min-height:380px}', '#ch-firma:not(:has(*)){min-height:344px}')
h = sost(h, '#ch-firma:not(:has(*)){min-height:400px}', '#ch-firma:not(:has(*)){min-height:344px}')
if 'lg' in RES:
    h = sost(h, '#lg-firma:not(:has(*)){min-height:43px}', '#lg-firma:not(:has(*)){min-height:%dpx}' % RES['lg'])
scrivi('cinque-per-mille', h)
print('titolo:', TITOLO)
