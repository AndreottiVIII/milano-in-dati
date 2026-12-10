"""«Il tuo quartiere» su tutto il sito (approvato da Davide il 10/12/2026): applica la bozza alle pagine VERE di docs/.
- home e le 25 pagine con un dato per quartiere: una riga in più dopo quella di menu.js
      <script src="../tuo-quartiere.js" defer></script>      (home: src="tuo-quartiere.js")
- pagina quartiere: la stessa riga (la scheda d'apertura e «Salva come il mio quartiere» le disegna tuo-quartiere.js),
  colori invertiti (quartiere nero, Milano rossa) e le righe di pallini chiuse in un riquadro apribile.
Si può rilanciare: ciò che è già applicato viene saltato. Non fa commit.
Uso: python -I -X utf8 tuo-quartiere/applica.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fai_anteprime import PATCH_QUARTIERE

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(R, 'docs')
PAGINE = ['eta', 'comunita', 'censimenti', 'arrivi-partenze', 'redditi', 'prezzi-case', 'quartieri-che-cambiano',
          'affitti-brevi', 'case-popolari', 'costruzioni', 'citta-15-minuti', 'scuole', 'scuole-domani', 'biblioteche',
          'antenne', 'alberi', 'suolo', 'caldo', 'ristoranti', 'cani', 'beni-confiscati', 'botteghe', 'pietre-inciampo',
          'statue', 'elezioni', 'quartiere']

# pagina quartiere: le 42 righe di pallini dentro un riquadro chiuso
TEMI_OLD = '<div id="temi"></div>'
TEMI_NEW = ('<details id="tutti"><summary>Ogni dato accanto agli altri 87 quartieri</summary>'
            '<p class="sub" style="font-size:.9rem;color:var(--mut);margin:0 0 .4em">Una riga per dato: ogni pallino grigio è un quartiere, '
            'dal valore più basso al più alto. Il pallino nero grande è il tuo quartiere, il trattino rosso è Milano.</p>'
            '<div id="temi"></div></details>')
CSS_ANCORA = '.fondo>details[open]>summary::after{content:"−"}'
CSS_NUOVO = ('\n#tutti{margin:1.6em 0 .4em}'
             '#tutti>summary{cursor:pointer;list-style:none;display:flex;justify-content:space-between;align-items:center;gap:10px;'
             'min-height:48px;padding:12px 14px;border:2px solid var(--ink);font-weight:750;font-size:1.08rem;color:var(--ink)}'
             '#tutti>summary::-webkit-details-marker{display:none}'
             '#tutti>summary::after{content:"+";font-size:1.4rem;font-weight:400}'
             '#tutti[open]>summary::after{content:"−"}#tutti[open]>summary{margin-bottom:.6em}')
JS_OLD = '  limiti();\n'
JS_NEW = ('  limiti();\n'
          '  /* righe di pallini nel riquadro chiuso: si ridisegnano quando si apre (chiuso non ha larghezza);\n'
          '     i link ai singoli dati (#r-…, #t-…) lo aprono prima di scorrere */\n'
          "  var TU=el('tutti');\n"
          "  TU.addEventListener('toggle',function(){if(TU.open&&A!=null)disegnaStrisce()});\n"
          "  document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^=\"#r-\"],a[href^=\"#t-\"]');"
          'if(a&&!TU.open){TU.open=true;if(A!=null)disegnaStrisce()}},true);\n'
          "  if(/^#[rt]-/.test(location.hash))TU.open=true;\n")


def sostituisci(h, a, b, nome):
    if b in h:
        return h
    assert h.count(a) == 1, (nome, a[:60], h.count(a))
    return h.replace(a, b)


def applica(nome):
    home = nome == 'home'
    f = os.path.join(DOCS, 'index.html') if home else os.path.join(DOCS, nome, 'index.html')
    h0 = h = open(f, encoding='utf-8').read()
    menu = '<script src="menu.js" defer></script>' if home else '<script src="../menu.js" defer></script>'
    riga = '<script src="tuo-quartiere.js" defer></script>' if home else '<script src="../tuo-quartiere.js" defer></script>'
    if home:
        assert '<a class="quartiere" href="quartiere/">' in h, 'home: manca il riquadro a.quartiere'
    h = sostituisci(h, menu, menu + riga, nome)
    if nome == 'quartiere':
        for a, b in PATCH_QUARTIERE:
            h = sostituisci(h, a, b, nome)
        h = sostituisci(h, TEMI_OLD, TEMI_NEW, nome)
        h = sostituisci(h, CSS_ANCORA, CSS_ANCORA + CSS_NUOVO, nome)
        h = sostituisci(h, JS_OLD, JS_NEW, nome)
    if h != h0:
        open(f, 'w', encoding='utf-8', newline='').write(h)
        print('cambiata ', os.path.relpath(f, R))
    else:
        print('già fatta', os.path.relpath(f, R))


if __name__ == '__main__':
    for n in ['home'] + PAGINE:
        applica(n)
