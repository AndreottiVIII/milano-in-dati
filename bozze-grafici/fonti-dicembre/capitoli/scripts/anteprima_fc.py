"""Mette una bozza «capitoli» in anteprima: docs/anteprima/fc-<pagina>/index.html (non nel menu, non indicizzata).
Uso: python -I -X utf8 anteprima_fc.py <pagina>
Legge bozze-grafici/fonti-dicembre/capitoli/<pagina>/index.html, scritta per stare in docs/<pagina>/ (dati in data/, menu in ../menu.js).
Con <base> i percorsi restano quelli veri della pagina. Metodo di bozze-grafici/regole/scripts/anteprima_rg.py.
Solo nell'anteprima, i link verso pagine nuove non ancora pubblicate puntano alle loro anteprime."""
import os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
pagina = sys.argv[1]
h = open(os.path.join(R, 'bozze-grafici', 'fonti-dicembre', 'capitoli', pagina, 'index.html'), encoding='utf-8').read()
out = os.path.join(R, 'docs', 'anteprima', 'fc-' + pagina)
os.makedirs(out, exist_ok=True)
TESTA = '<base href="../../%s/"><meta name="robots" content="noindex,nofollow">' % pagina
STRISCIA = ('<div style="background:#FFD500;color:#000;font:600 14px/1.3 system-ui,Arial,sans-serif;padding:8px 16px;text-align:center">'
            'Anteprima: questa versione non è ancora pubblicata. <a href="../../%s/" style="color:#000">Pagina attuale</a></div>' % pagina)
SCRIPT = """<script>
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;
  var id=a.getAttribute('href').slice(1),el=id&&document.getElementById(id);if(!el)return;
  e.preventDefault();el.scrollIntoView({behavior:'smooth'});history.replaceState(null,'',location.pathname+'#'+id)},true);
</script>"""
i = h.index('<head>') + len('<head>')
h = h[:i] + TESTA + h[i:]
j = h.index('<body'); j = h.index('>', j) + 1
h = h[:j] + STRISCIA + h[j:]
k = h.rindex('</body>')
h = h[:k] + SCRIPT + h[k:]
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(h)
print('http://localhost:8815/anteprima/fc-%s/  (%d KB)' % (pagina, len(h.encode('utf-8')) // 1024))
