# -*- coding: utf-8 -*-
"""controlla.py - controlli della pagina «scioperi» a 375 e 1280 px e le due immagini.
Uso: python -I -X utf8 scioperi/scripts/controlla.py <url> [cartella-immagini]"""
import os, sys
from playwright.sync_api import sync_playwright

URL = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else None
JS = """() => {
 const vw = document.documentElement.clientWidth, out = {sbordi: [], piccoli: [], vuoti: []};
 out.scorre = document.documentElement.scrollWidth - vw;
 for (const e of document.querySelectorAll('body *')) {
   const r = e.getBoundingClientRect(), st = getComputedStyle(e);
   if (!r.width || !r.height || st.visibility === 'hidden' || st.display === 'none') continue;
   if (e.closest('main') && (r.right > vw + 1 || r.left < -1) && !e.closest('.tabs')) out.sbordi.push(e.tagName + ' ' + (e.textContent || '').trim().slice(0, 40) + ' ' + Math.round(r.right));
   const proprio = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
   if (!proprio || ['SCRIPT','STYLE','OPTION','TITLE'].includes(e.tagName)) continue;
   let px = parseFloat(st.fontSize);
   const svg = e.ownerSVGElement;
   if (svg && svg.viewBox.baseVal && svg.viewBox.baseVal.width) px *= svg.getBoundingClientRect().width / svg.viewBox.baseVal.width;
   if (px < 11.95) out.piccoli.push(px.toFixed(1) + ' ' + e.tagName + ' ' + e.textContent.trim().slice(0, 40));
 }
 for (const s of document.querySelectorAll('main svg')) if (!s.querySelector('rect,path,circle,line')) out.vuoti.push(s.id);
 return out; }"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((375, 812), (1280, 900)):
        tocco = w < 600
        c = b.new_context(viewport={'width': w, 'height': h}, has_touch=tocco, device_scale_factor=1)
        pg = c.new_page()
        err = []
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.on('console', lambda m: m.type in ('error', 'warning') and err.append(m.text))
        pg.on('response', lambda r: r.status >= 400 and err.append('%d %s' % (r.status, r.url)))
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(600)
        print('=== larghezza', w)
        print(' risposta iniziale:', pg.inner_text('#risp').replace('\n', ' | '))
        print(' controllo:', pg.evaluate(JS))
        if OUT:
            pg.screenshot(path=os.path.join(OUT, 'scioperi_%d.png' % w), full_page=True)
        for v in ('2026-11-13', '2026-11-14', '2026-06-26', '2021-12-16', '2014-01-01', '2026-12-31', '2019-07-27', '2016-09-06', '2018-10-26', '2021-11-01'):
            pg.fill('#d', v); print(' ', v, '->', pg.inner_text('#risp').replace('\n', ' | '))
        pg.fill('#d', '2026-12-04')
        # tocco sui trattini e cambio di vista
        for vista in ('sett', 'anno'):
            pg.click('.anni button[data-v="%s"]' % vista); pg.wait_for_timeout(150)
            svg = pg.locator('#g-giorni'); svg.scroll_into_view_if_needed()
            # punto di un trattino noto: il centro di un rettangolo colorato
            r = pg.locator('#g-giorni rect[fill="#E30613"]').nth(3); bb = r.bounding_box()
            x, y = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
            (pg.touchscreen.tap if tocco else pg.mouse.move)(x, y); pg.wait_for_timeout(150)
            print(' tocco', vista, ':', pg.locator('.tip').inner_text().replace('\n', ' | '), '| visibile', pg.locator('.tip').is_visible())
            print(' controllo', vista, ':', pg.evaluate(JS))
            pg.click('#tab-giorni summary'); print('  tabella righe', pg.locator('#tab-giorni tr').count(), 'sbordo', pg.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth'))
            if OUT:
                pg.click('#tab-giorni summary')
                pg.mouse.click(2, 2) if not tocco else pg.touchscreen.tap(2, 2)
                pg.evaluate("document.querySelector('.tip').style.display='none';document.activeElement.blur()")
                pg.locator('#t-giorni').locator('xpath=..').screenshot(path=os.path.join(OUT, '_scioperi_%s_%d.png' % (vista, w)))
        for s in ('#g-confronto g', '#g-anni g'):
            loc = pg.locator(s).nth(5); loc.scroll_into_view_if_needed(); bb = loc.bounding_box()
            (pg.touchscreen.tap if tocco else pg.mouse.move)(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2); pg.wait_for_timeout(150)
            print(' tocco', s, ':', pg.locator('.tip').inner_text().replace('\n', ' | '))
        for sm in pg.locator('main details > summary').all():
            sm.click()
        print(' tutto aperto, controllo:', pg.evaluate(JS))
        # numeri in alto
        pg.click('.hl a[data-vista="anno"]'); pg.wait_for_timeout(300)
        print(' numero agosto -> vista', pg.get_attribute('.anni button[aria-pressed="true"]', 'data-v'))
        print(' errori:', err or 'nessuno')
        c.close()
    c = b.new_context(viewport={'width': 375, 'height': 812}, java_script_enabled=False); pg = c.new_page(); pg.goto(URL)
    print('senza JavaScript:', pg.inner_text('.statico')[:200].replace('\n', ' | '))
    b.close()
