"""Compone la bozza: tiene la parte HTML/CSS di bozze-grafici/natura-v2/index.html e rimette il codice dei grafici da scripts/pagina_js.js."""
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(os.path.dirname(R), 'bozze-grafici', 'natura-v2', 'index.html')
h = open(p, encoding='utf-8').read()
js = open(os.path.join(R, 'scripts', 'pagina_js.js'), encoding='utf-8').read()
i = h.index('/* ---------- in alto ---------- */')
j = h.index('})();\n</script>')
open(p, 'w', encoding='utf-8').write(h[:i] + js + h[j:])
print('ok', os.path.getsize(p))
