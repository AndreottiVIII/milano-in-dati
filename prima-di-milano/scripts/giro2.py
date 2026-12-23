# -*- coding: utf-8 -*-
"""giro2.py - aggiunge alla pagina «Milano prima di Milano» il secondo giro di capitoli (23/12/2026).

Parte sempre dalla pagina PUBBLICATA (docs/prima-di-milano/index.html, che ha i ritocchi della pubblicazione)
e scrive il sorgente bozze-grafici/prima-di-milano-v2/index.html. Si può rilanciare quante volte si vuole.
I pezzi nuovi (HTML e JavaScript) stanno in prima-di-milano/scripts/giro2/. I numeri vengono da prepara.py.
Uso: python -I -X utf8 prima-di-milano/scripts/giro2.py"""
import os, sys

sys.stdout.reconfigure(encoding="utf-8")
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PEZZI = os.path.join(R, "prima-di-milano", "scripts", "giro2")
DA = os.path.join(R, "docs", "prima-di-milano", "index.html")
A = os.path.join(R, "bozze-grafici", "prima-di-milano-v2", "index.html")

h = open(DA, encoding="utf-8").read()
if 'id="meccanica"' in h:
    sys.exit("La pagina pubblicata ha già i capitoli nuovi: da qui in poi si modifica il sorgente a mano.")


def pezzo(nome):
    return open(os.path.join(PEZZI, nome), encoding="utf-8").read()


def cambia(vecchio, nuovo, volte=1):
    global h
    assert h.count(vecchio) == volte, (vecchio[:70], h.count(vecchio))
    h = h.replace(vecchio, nuovo)


def prima_di(segno, testo):
    cambia(segno, testo + segno)


# --- testa: descrizione e stile
cambia('<meta name="description" content="Milano dal 1783 al 1951 con i numeri stampati nei vecchi volumi di statistica: la ruota degli esposti, il colera, i borghi fuori dalle mura, la spagnola, le fabbriche, le auto del 1904, le case di una stanza, il bagno in casa.">',
       '<meta name="description" content="Milano dal 1783 al 1951 con i numeri stampati nei vecchi volumi di statistica: la ruota degli esposti, il colera, i borghi fuori dalle mura, la spagnola, le fabbriche, le auto del 1904, le case strette, il bagno in casa, le cascine.">')
prima_di(".js .statico{display:none}\n</style>", pezzo("stile.css"))

# --- attacco e indice
cambia("La città dal 1783 al 1951, e il bagno in casa fino al 2001, con i numeri stampati allora nei volumi di statistica del Regno e dell’ISTAT.",
       "La città dal 1783 al 1951, con i numeri stampati allora nei volumi di statistica del Regno e dell’ISTAT. Il bagno in casa arriva al 2001, le cascine al 2021.")
cambia("I tredici capitoli", "I sedici capitoli")
cambia('<li><a href="#ruota"><b>La ruota degli esposti</b><span>1791-1864</span></a></li>',
       '<li><a href="#ruota"><b>La ruota degli esposti</b><span>1791-1887</span></a></li>')
cambia('<li><a href="#fabbriche"><b>Le fabbriche</b><span>1891</span></a></li>\n',
       '<li><a href="#fabbriche"><b>Le fabbriche</b><span>1891</span></a></li>\n'
       '<li><a href="#meccanica"><b>La città della meccanica</b><span>1891-1951</span></a></li>\n'
       '<li><a href="#operai1911"><b>Chi lavorava in fabbrica</b><span>1911</span></a></li>\n')
cambia('<li><a href="#bagno"><b>Il bagno in casa</b><span>1931-2001</span></a></li>\n',
       '<li><a href="#bagno"><b>Il bagno in casa</b><span>1931-2001</span></a></li>\n'
       '<li><a href="#cascine"><b>Le cascine dentro il comune</b><span>1951-2021</span></a></li>\n')

# --- ruota: il grafico in più, dopo quello dei ripresi
cambia('<span class="anni">1791-1864</span>La ruota degli esposti', '<span class="anni">1791-1887</span>La ruota degli esposti')
prima_di("\n<!-- ============ 3 ============ -->", pezzo("ruota.html"))

# --- fabbriche: due capitoli nuovi
prima_di("<!-- ============ 8 ============ -->", pezzo("fabbriche.html"))

# --- case strette: i proprietari del 1921, fra il 1911 e il 1951
prima_di('<div class="fig">\n  <h3 id="t-zone">', pezzo("proprietari.html"))

# --- cascine: ultimo capitolo
prima_di('\n<div class="fondo">', pezzo("cascine.html"))

# --- limiti, parole, come è fatto, fonti
prima_di('</ul></div></details>\n<details id="parole">', pezzo("limiti.html"))
prima_di('</dl></div></details>\n<details id="metodo">', pezzo("parole.html"))
prima_di('<li>Tutti i numeri della pagina si rifanno con un programma dai dati trascritti.</li>', pezzo("metodo.html"))
cambia("<li>Annuario statistico delle città italiane, 1906, 1907-1908, 1909-1910, 1913-1914.</li>\n",
       "<li>Annuario statistico delle città italiane, 1906, 1907-1908, 1909-1910, 1913-1914.</li>\n" + pezzo("fonti.html"))

# --- disegni
cambia("numeri(D);mutuo(D);ruota(D);ripresi(D);colera(D);mura(D);cause(D);spagnola(D);fabbriche(D);nati(D);mestieri(D);anno1904(D);carne(D);stanze(D);zone(D);bagno(D);",
       "numeri(D);mutuo(D);ruota(D);ripresi(D);dopoRuota(D);colera(D);mura(D);cause(D);spagnola(D);fabbriche(D);meccanica(D);operai(D);nati(D);mestieri(D);anno1904(D);carne(D);stanze(D);proprietari(D);zone(D);bagno(D);cascine(D);")
prima_di("})();\n</script>", pezzo("disegni.js"))

open(A, "w", encoding="utf-8", newline="\n").write(h)
print("scritto", A, len(h.encode("utf-8")), "byte")
