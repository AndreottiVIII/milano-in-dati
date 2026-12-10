"""«Il sito letto dal tuo quartiere»: scrive le anteprime docs/anteprima/tq-<nome>/index.html.

Parte SEMPRE dalla versione attuale delle pagine pubblicate (docs/<pagina>/index.html), così si può rifare
quando le pagine cambiano. Non tocca le pagine pubblicate.
Per ogni pagina: <base> verso la pagina vera, noindex, striscia gialla «Anteprima» e UNA riga in più:
    <script src="../tuo-quartiere.js" defer></script>   (nella home: src="tuo-quartiere.js")
Nella pagina quartiere, in più, il pallino del quartiere diventa nero e Milano rossa (regola dei colori).
Uso: python -I -X utf8 tuo-quartiere/fai_anteprime.py [nome ...]      (senza nomi: tutte)
"""
import os, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(R, 'docs')
PAGINE = ['home', 'prezzi-case', 'redditi', 'affitti-brevi', 'quartiere']

SCRIPT_ANCORE = """<script>
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;
  var id=a.getAttribute('href').slice(1),el=id&&document.getElementById(id);if(!el)return;
  e.preventDefault();el.scrollIntoView({behavior:'smooth'});history.replaceState(null,'',location.pathname+'#'+id)},true);
</script>"""

INK = "'#0b0d12'"
PATCH_QUARTIERE = [  # (vecchio, nuovo): ognuno deve comparire una volta sola
    ("""y2="'+(mid+half)+'" stroke="#000" stroke-width="3"/>';""", """y2="'+(mid+half)+'" stroke="'+RED+'" stroke-width="3"/>';"""),
    ("""s+=etich(xc,'Milano '+fmt(ind,ind.citta),12,'');""", """s+=etich(xc,'Milano '+fmt(ind,ind.citta),12,RED);"""),
    ("""s+=grande(A,RED,0,NIL[A].nome);""", "s+=grande(A," + INK + ",0,NIL[A].nome);"),
    ("""if(i===A)return {fillColor:RED,""", "if(i===A)return {fillColor:" + INK + ","),
    ("""el('who').innerHTML=riga(a,RED)""", "el('who').innerHTML=riga(a," + INK + ")"),
    ("""'<span><i style="background:'+RED+'"></i>il tuo quartiere</span>""", """'<span><i style="background:#0b0d12"></i>il tuo quartiere</span>"""),
    ("""Il punto rosso grande è il tuo quartiere, il trattino nero è Milano.""", """Il punto nero grande è il tuo quartiere, il trattino rosso è Milano."""),
    ("""Riferimento del trattino nero:""", """Riferimento del trattino rosso:"""),
    (""".val{font-size:1.9rem;font-weight:800;letter-spacing:-.02em;line-height:1;color:var(--mi);""",
     """.val{font-size:1.9rem;font-weight:800;letter-spacing:-.02em;line-height:1;color:#0b0d12;"""),
    (""".cols .c.a .big{color:var(--mi)}""", """.cols .c.a .big{color:#0b0d12}"""),
]


def fai(nome):
    home = nome == 'home'
    src = os.path.join(DOCS, 'index.html') if home else os.path.join(DOCS, nome, 'index.html')
    h = open(src, encoding='utf-8').read()
    base = '../../' if home else '../../%s/' % nome
    menu = '<script src="menu.js" defer></script>' if home else '<script src="../menu.js" defer></script>'
    riga = '<script src="tuo-quartiere.js" defer></script>' if home else '<script src="../tuo-quartiere.js" defer></script>'
    assert h.count(menu) == 1, (nome, 'menu.js')
    h = h.replace(menu, menu + riga)
    if nome == 'quartiere':
        for a, b in PATCH_QUARTIERE:
            assert h.count(a) == 1, (nome, a)
            h = h.replace(a, b)
    testa = '<base href="%s"><meta name="robots" content="noindex,nofollow">' % base
    striscia = ('<div style="background:#FFD500;color:#000;font:600 14px/1.3 system-ui,Arial,sans-serif;padding:8px 16px;text-align:center">'
                'Anteprima: «il sito letto dal tuo quartiere», non ancora pubblicato. <a href="%s" style="color:#000">Pagina attuale</a></div>' % base)
    i = h.index('<head>') + len('<head>')
    h = h[:i] + testa + h[i:]
    j = h.index('<body'); j = h.index('>', j) + 1
    h = h[:j] + striscia + h[j:]
    k = h.rindex('</body>') if '</body>' in h else len(h)
    h = h[:k] + SCRIPT_ANCORE + h[k:]
    out = os.path.join(DOCS, 'anteprima', 'tq-' + nome)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(h)
    print('ok  anteprima/tq-%s/  (%d KB)' % (nome, len(h.encode('utf-8')) // 1024))


if __name__ == '__main__':
    for n in (sys.argv[1:] or PAGINE):
        fai(n)
