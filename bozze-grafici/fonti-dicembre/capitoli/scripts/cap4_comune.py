"""Il montaggio comune dei capitoli del 22/12/2026: mette in una pagina pubblicata (sola lettura) il blocco cap*_<pagina>.html,
il suo codice (cap4_kit.js + cap*_<pagina>.js in uno script a parte), le righe per chi non ha JavaScript, i limiti, il metodo,
le parole, i file e la fonte. Le regole CSS vanno nello style principale."""
import os, re
from _patch import QUI, sost, prima_di
NOME = {'turisti': 'cap2_turisti', 'reati': 'cap_reati', 'affitti-brevi': 'cap_affitti-brevi', 'case-energia': 'cap3_case-energia'}
CSS_COMUNE = ('.fig details.piu .sc{overflow-x:auto}.fig details.piu table{border-collapse:collapse;font-size:.78rem;font-variant-numeric:tabular-nums;width:100%;margin:.3em 0}'
              '.fig details.piu th,.fig details.piu td{padding:4px 3px;border-bottom:1px solid var(--grid);text-align:right;vertical-align:bottom}'
              '.fig details.piu th:first-child,.fig details.piu td:first-child{text-align:left}')
def leggi_f(n):
    return open(os.path.join(QUI, n), encoding='utf-8').read()
def li_js(voci):
    for v in voci:
        assert "'" not in v, v[:60]
    return ''.join("   '%s',\n" % v for v in voci)
def monta(h, pagina, prima, statico_prima, statico, limiti_prima, limiti, metodo_prima, metodo, parole_prima, parole, file_li, fonte, css, alte):
    base = NOME[pagina]
    # 1. stile (con l'altezza riservata ai grafici, per non far saltare la pagina)
    regole = CSS_COMUNE if '.fig details.piu table{' not in h else ''
    regole += css
    regole += ''.join('.js #%s:not(:has(*)){min-height:%dpx}' % (i, a[0]) for i, a in alte.items())
    regole += '@media(min-width:600px){%s}' % ''.join('.js #%s:not(:has(*)){min-height:%dpx}' % (i, a[1]) for i, a in alte.items())
    i = h.index('</style>')
    h = h[:i] + regole + '\n' + h[i:]
    # 2. il blocco
    h = prima_di(h, prima, leggi_f(base + '.html'))
    # 3. elenco per chi non ha JavaScript
    h = prima_di(h, statico_prima, ''.join('<li>%s</li>' % s for s in statico))
    # 4. limiti e metodo
    for ident, voci, segno in (('limiti-lista', limiti, limiti_prima), ('metodo-lista', metodo, metodo_prima)):
        if segno:  # dentro l'elenco, prima di una voce precisa
            h = prima_di(h, segno, li_js(voci))
        else:      # in coda: un push prima della riga che riempie l'elenco
            r = [l for l in h.split('\n') if "'%s'" % ident in l and '.map(' in l]
            assert len(r) == 1, (ident, len(r))
            nome = re.search(r'(\w+)\.map\(', r[0]).group(1)
            h = prima_di(h, r[0], '  %s.push(\n%s);\n' % (nome, li_js(voci).rstrip(',\n')))
    # 5. parole, file, fonte
    if parole_prima:
        h = prima_di(h, parole_prima, parole)
    else:
        i = h.index('<details id="parole">'); j = h.index('</dl>', i)
        h = h[:j] + parole + h[j:]
    i = h.index('<details id="download">'); j = h.index('</ul>', i)
    h = h[:j] + file_li + '\n' + h[j:]
    i = h.index('<footer>'); j = h.index('</p>', i)
    h = h[:j] + fonte + h[j:]
    # 6. codice, in uno script a parte
    js = '<script>\n(function(){\n\'use strict\';\n' + leggi_f('cap4_kit.js') + leggi_f(base + '.js') + '})();\n</script>\n'
    return prima_di(h, '</body>', js)
