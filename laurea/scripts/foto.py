"""Controlli e schermate della bozza (Playwright, Edge). Uso: python -I -X utf8 laurea/scripts/foto.py [porta]"""
import os, sys, json
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.dirname(R)
OUT = os.path.join(P, 'bozze-grafici', 'laurea-v2', 'screenshot')
os.makedirs(OUT, exist_ok=True)
porta = sys.argv[1] if len(sys.argv) > 1 else '8804'
URL = 'http://localhost:%s/anteprima/laurea/' % porta
JS_PICCOLI = """() => {
  const out=[];
  document.querySelectorAll('body *').forEach(el=>{
    if(el.closest('script,style,details:not([open])'))return;
    const own=[...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
    if(!own)return;
    const r=el.getBoundingClientRect(); if(!r.width||!r.height)return;
    const fs=parseFloat(getComputedStyle(el).fontSize);
    if(fs<11.99)out.push([el.tagName,fs,el.textContent.trim().slice(0,40)]);
  });
  return out;}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    for w, h in ((375, 800), (1000, 900)):
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2 if w == 375 else 1)
        pg = ctx.new_page()
        err = []
        pg.on('console', lambda m: err.append(m.text) if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto(URL, wait_until='networkidle')
        pg.wait_for_selector('#ch-mappa svg')
        pg.wait_for_timeout(500)
        sc = pg.evaluate('()=>[document.documentElement.scrollWidth,document.documentElement.clientWidth]')
        print(w, 'scrollWidth/clientWidth', sc, 'ERRORI:', err)
        print(w, 'testi sotto 12px:', pg.evaluate(JS_PICCOLI))
        # i numeri portano ai grafici
        ok = pg.evaluate("()=>[...document.querySelectorAll('#hl a')].map(a=>[a.getAttribute('href'),!!document.getElementById(a.getAttribute('href').slice(1))])")
        print(w, 'link numeri', ok)
        if w == 375:
            pg.locator('#hl').screenshot(path=os.path.join(OUT, '00_numeri_375.png'))
            for i, fid in enumerate(['t-mappa', 't-manubri', 't-ventaglio', 't-premio', 't-reale', 't-sesso', 't-settori'], 1):
                pg.locator('#' + fid).locator('xpath=ancestor::div[contains(@class,"fig")]').first.screenshot(path=os.path.join(OUT, '%02d_%s_375.png' % (i, fid[2:])))
        else:
            pg.screenshot(path=os.path.join(OUT, 'pagina_1000.png'), full_page=True)
        ctx.close()
    b.close()

# --- prova degli strumenti a 375 px
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    ctx = b.new_context(viewport={'width': 375, 'height': 800}, device_scale_factor=2)
    pg = ctx.new_page()
    err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    pg.on('console', lambda m: err.append(m.text) if m.type == 'error' else None)
    pg.goto(URL, wait_until='networkidle')
    pg.wait_for_selector('#ch-ventaglio svg')
    pg.select_option('#vs', 'ITE43')
    pg.select_option('#my-t', 'diploma')
    pg.fill('#my-ral', '32000')
    pg.wait_for_timeout(300)
    print('uscita strumento:', pg.inner_text('#my-out'))
    pg.locator('#ch-ventaglio').screenshot(path=os.path.join(OUT, '03b_ventaglio_roma_tu_375.png'))
    # tocco su una provincia della mappa
    pg.locator('#ch-mappa path').nth(20).click(force=True)
    print('tooltip mappa:', pg.inner_text('#tip'))
    print('errori:', err)
    ctx.close(); b.close()
