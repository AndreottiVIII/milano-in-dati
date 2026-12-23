# -*- coding: utf-8 -*-
"""anteprima.py - porta in docs/anteprima/prima-di-milano/ il sorgente della pagina, con i SUOI dati.

bozze-grafici/anteprima.py, per una pagina già pubblicata, fa leggere all'anteprima i dati pubblicati.
Qui i capitoli nuovi hanno dati nuovi: dopo quel programma si copiano i dati del sorgente accanto
all'anteprima e si cambiano i riferimenti a data/. La pagina pubblicata non si tocca.
Uso: python -I -X utf8 prima-di-milano/scripts/anteprima.py"""
import os, shutil, subprocess, sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(R, "bozze-grafici", "anteprima.py"), "prima-di-milano"], check=True)
d0 = os.path.join(R, "bozze-grafici", "prima-di-milano-v2", "data")
d1 = os.path.join(R, "docs", "anteprima", "prima-di-milano", "data")
os.makedirs(d1, exist_ok=True)
for f in os.listdir(d0):
    shutil.copy2(os.path.join(d0, f), os.path.join(d1, f))
p = os.path.join(R, "docs", "anteprima", "prima-di-milano", "index.html")
h = open(p, encoding="utf-8").read()
pre = "../anteprima/prima-di-milano/data/"
assert h.count("var DATA='data/'") == 1
h = h.replace("var DATA='data/'", "var DATA='%s'" % pre).replace('href="data/', 'href="%s' % pre)
open(p, "w", encoding="utf-8", newline="\n").write(h)
print("dati dell'anteprima copiati in", d1)
