# -*- coding: utf-8 -*-
"""anteprima_costellazioni.py - mette la bozza bozze-grafici/cielo-v3/ in docs/anteprima/cielo-costellazioni/
senza toccare l'anteprima «cielo». Stesso metodo di bozze-grafici/anteprima.py (noindex, striscia gialla,
link interni che scorrono nella pagina).
Uso: python -I -X utf8 cielo/scripts/anteprima_costellazioni.py"""
import os, shutil, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NOME = 'cielo-costellazioni'
h = open(os.path.join(R, 'bozze-grafici', 'cielo-v3', 'index.html'), encoding='utf-8').read()
out = os.path.join(R, 'docs', 'anteprima', NOME)
os.makedirs(out, exist_ok=True)
shutil.copytree(os.path.join(R, 'bozze-grafici', 'cielo-v3', 'data'), os.path.join(out, 'data'), dirs_exist_ok=True)
pre = '../anteprima/%s/data/' % NOME
h = h.replace("var DATA='data/'", "var DATA='%s'" % pre).replace('href="data/', 'href="%s' % pre)
assert pre in h
TESTA = '<base href="../../cielo/"><meta name="robots" content="noindex,nofollow">'
STRISCIA = ('<div style="background:#FFD500;color:#000;font:600 14px/1.3 system-ui,Arial,sans-serif;padding:8px 16px;text-align:center">'
            'Anteprima: questa versione non è ancora pubblicata.</div>')
SCRIPT = """<script>
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;
  var id=a.getAttribute('href').slice(1),el=id&&document.getElementById(id);if(!el)return;
  e.preventDefault();el.scrollIntoView({behavior:'smooth'});history.replaceState(null,'',location.pathname+'#'+id)},true);
</script>"""
i = h.index('<head>') + len('<head>')
h = h[:i] + TESTA + h[i:]
j = h.index('>', h.index('<body')) + 1
h = h[:j] + STRISCIA + h[j:]
k = h.rindex('</body>')
h = h[:k] + SCRIPT + h[k:]
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(h)
sys.path.insert(0, os.path.join(R, 'strumenti'))
import sito
print('%santeprima/%s/' % (sito.BASE, NOME))
