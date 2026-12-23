# -*- coding: utf-8 -*-
"""scatta.py - foto a pagina intera dell'anteprima «Milano prima di Milano», larghe 1440 e 375 px.
Le foto più alte di 8000 px si tagliano in pezzi di 6000 px al massimo.
Uso: server su docs/ (python -m http.server 8781 --bind 127.0.0.1 --directory docs), poi
python -I -X utf8 prima-di-milano/scripts/scatta.py [indirizzo]"""
import os, sys
from playwright.sync_api import sync_playwright
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
PRE = os.environ.get("FOTO_PREFISSO", "")
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8781/anteprima/prima-di-milano/"
OUT = os.path.join(R, "_idee", "istat-carta_2026-12-23", "costruiti")
os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    for larg in (1440, 375):
        pg = b.new_page(viewport={"width": larg, "height": 900}, device_scale_factor=1)
        pg.goto(URL, wait_until="networkidle")
        pg.wait_for_selector("#hl a")
        pg.wait_for_timeout(600)
        tmp = os.path.join(OUT, "_tmp_%d.png" % larg)
        pg.screenshot(path=tmp, full_page=True)
        pg.close()
        im = Image.open(tmp)
        h = im.height
        for f in os.listdir(OUT):
            if f.startswith(PRE + "prima-di-milano_%d" % larg):
                os.remove(os.path.join(OUT, f))
        if h <= 8000:
            im.save(os.path.join(OUT, PRE + "prima-di-milano_%d.png" % larg))
            print(larg, h, "una foto")
        else:
            n = -(-h // 6000)
            alto = -(-h // n)
            for k in range(n):
                im.crop((0, k * alto, im.width, min(h, (k + 1) * alto))).save(os.path.join(OUT, PRE + "prima-di-milano_%d_%d.png" % (larg, k + 1)))
            print(larg, h, n, "pezzi da", alto)
        im.close()
        os.remove(tmp)
    b.close()
