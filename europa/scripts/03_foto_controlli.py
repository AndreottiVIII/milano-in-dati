"""Passo 3. Controlla l'anteprima docs/anteprima/europa/ dal server locale (porta 8825, da accendere prima:
python -I -m http.server 8825 --bind 127.0.0.1 dentro docs/) con Playwright, a 375 e 1280 px:
errori in console, richieste fallite, scorrimento laterale, testi sotto 12 px, grafici vuoti.
Salva le foto dei grafici a 375 px (e la pagina intera a 1280) in bozze-grafici/europa-v2/screenshot/.
Uso: python -I -X utf8 03_foto_controlli.py"""
import os, sys, asyncio
from playwright.async_api import async_playwright

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
OUT = os.path.join(R, 'bozze-grafici', 'europa-v2', 'screenshot')
URL = 'http://127.0.0.1:8825/anteprima/europa/'
FIG = ['hl', 'ch-caldo', 'ch-giorni', 'ch-aria', 'ch-co2', 'ch-verde', 'ch-cemento', 'ch-conf']

JS_CHECK = r"""() => {
  const out = {sborda: document.documentElement.scrollWidth - document.documentElement.clientWidth, piccoli: [], vuoti: []};
  for (const el of document.querySelectorAll('main *')) {
    if (!el.childNodes.length) continue;
    const testo = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!testo) continue;
    const r = el.getBoundingClientRect(); if (!r.width) continue;
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs < 12 && !el.closest('details:not([open])')) out.piccoli.push(el.tagName + ' ' + fs + ' ' + el.textContent.trim().slice(0, 30));
  }
  for (const id of %s) { const e = document.getElementById(id); if (!e || !e.querySelector('svg, a')) out.vuoti.push(id); }
  return out;
}""" % FIG


async def main():
    os.makedirs(OUT, exist_ok=True)
    errori = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel='msedge')
        for w in (375, 1280):
            pg = await b.new_page(viewport={'width': w, 'height': 900}, device_scale_factor=1)
            msg = []
            pg.on('console', lambda m: msg.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None)
            pg.on('pageerror', lambda e: msg.append('pageerror: ' + str(e)))
            pg.on('requestfailed', lambda r: msg.append('fallita: ' + r.url))
            pg.on('response', lambda r: msg.append('http %d: %s' % (r.status, r.url)) if r.status >= 400 else None)
            await pg.goto(URL, wait_until='networkidle')
            await pg.wait_for_timeout(800)
            ris = await pg.evaluate(JS_CHECK)
            print('@%d: sborda %s px, testi piccoli %d, grafici vuoti %s' % (w, ris['sborda'], len(ris['piccoli']), ris['vuoti']))
            for x in ris['piccoli'][:8]: print('   piccolo:', x)
            for m in msg: print('   ', m)
            errori += len(msg) + (ris['sborda'] > 0) + len(ris['piccoli']) + len(ris['vuoti'])
            if w == 375:
                await pg.add_style_tag(content='#mid-menu,[id*=menu],nav{display:none!important} body::before{display:none!important}')
                for i, fid in enumerate(FIG):
                    el = pg.locator('#' + fid).locator('xpath=ancestor-or-self::div[contains(@class,"fig")][1]') if fid != 'hl' else pg.locator('#hl')
                    if await el.count() == 0: el = pg.locator('#' + fid)
                    await el.first.scroll_into_view_if_needed()
                    await el.first.screenshot(path=os.path.join(OUT, '375_%02d_%s.png' % (i, fid)))
                # strumento: scelta di una città piccola, per provare il campo
                await pg.fill('#in-c2', 'Bergamo (Italia)')
                await pg.keyboard.press('Escape'); await pg.locator('#t-conf').click(); await pg.wait_for_timeout(300)
                el = pg.locator('#ch-conf').locator('xpath=ancestor::div[contains(@class,"fig")][1]')
                await el.screenshot(path=os.path.join(OUT, '375_08_conf_bergamo.png'))
                await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
                await pg.locator('.fondo').screenshot(path=os.path.join(OUT, '375_09_fondo.png'))
            else:
                await pg.screenshot(path=os.path.join(OUT, '1280_pagina.png'), full_page=True)
            await pg.close()
        await b.close()
    print('problemi:', errori)
    return 1 if errori else 0

sys.exit(asyncio.run(main()))
