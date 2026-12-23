# -*- coding: utf-8 -*-
"""controlla.py - controlli della pagina «Milano prima di Milano» a 375 e 1280 px, con le foto a tutta pagina.

Uso: prima un server sulla cartella docs/ (python -m http.server 8781 --bind 127.0.0.1 --directory docs),
poi python -I -X utf8 prima-di-milano/scripts/controlla.py [indirizzo]
Controlla: errori in console, scorrimento laterale, SVG vuoti, testi sotto 12 px, testi che si toccano o escono dal
disegno, tocco, tabelle, testo senza JavaScript uguale ai numeri disegnati."""
import json, os, re, sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8781/anteprima/prima-di-milano/"
FOTO = os.path.join(RADICE, "_idee", "istat-carta_2026-12-23", "costruiti")

MISURE = r"""() => {
  const out = {vuoti: [], piccoli: [], tocchi: [], fuori: [], larghi: []};
  const W = document.documentElement.clientWidth;
  out.scroll = document.documentElement.scrollWidth - W;
  out.svg = 0;
  for (const s of document.querySelectorAll('main svg')) {
    out.svg++;
    const nome = s.id || s.getAttribute('aria-label');
    if (!s.querySelector('rect,circle,path,line')) out.vuoti.push(nome);
    const b = s.getBoundingClientRect(), k = b.width / s.viewBox.baseVal.width;
    const T = [...s.querySelectorAll('text')].map(t => ({t: t.textContent, r: t.getBoundingClientRect(), px: parseFloat(getComputedStyle(t).fontSize) * k}));
    T.forEach(a => {
      if (a.px < 11.95) out.piccoli.push(nome + ': ' + a.t + ' ' + a.px.toFixed(1));
      if (a.r.left < b.left - 1.5 || a.r.right > b.right + 1.5) out.fuori.push(nome + ': ' + a.t);
    });
    for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) {
      const p = T[i].r, q = T[j].r;
      const x = Math.min(p.right, q.right) - Math.max(p.left, q.left), y = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
      if (x > 1 && y > 3) out.tocchi.push(nome + ': «' + T[i].t + '» / «' + T[j].t + '»');
    }
  }
  const w = document.createTreeWalker(document.querySelector('main'), NodeFilter.SHOW_TEXT);
  let n;
  while ((n = w.nextNode())) {
    const e = n.parentElement;
    if (!n.nodeValue.trim() || e.closest('svg')) continue;
    if (parseFloat(getComputedStyle(e).fontSize) < 11.95) out.piccoli.push(e.tagName + ' ' + n.nodeValue.trim().slice(0, 40));
  }
  for (const e of document.querySelectorAll('main *')) {
    if (e.closest('svg') || e.closest('.tabs')) continue;
    const r = e.getBoundingClientRect();
    if (r.width && (r.right > W + .5 || r.left < -.5)) out.larghi.push(e.tagName + '.' + e.className);
  }
  out.titoli = [...document.querySelectorAll('.fig h3')].map(h => h.textContent);
  out.numeri = [...document.querySelectorAll('#hl .n')].map(h => h.textContent);
  out.note = [...document.querySelectorAll('.nota, .racconto')].map(h => h.textContent);
  return out;
}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for larg, alt in ((375, 800), (1280, 900)):
        tocco = larg < 600
        pg = b.new_page(viewport={"width": larg, "height": alt}, has_touch=tocco)
        errori = []
        pg.on("console", lambda m: errori.append(m.text) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: errori.append(str(e)))
        pg.on("response", lambda r: errori.append("%s %s" % (r.status, r.url)) if r.status >= 400 else None)
        pg.goto(URL, wait_until="networkidle")
        pg.wait_for_selector("#hl a")
        pg.wait_for_timeout(500)
        r = pg.evaluate(MISURE)
        print("\n=== %d px ===" % larg)
        print("SVG", r["svg"], "vuoti", r["vuoti"], "| scorrimento laterale", r["scroll"], "| elementi larghi", r["larghi"][:5])
        print("testi piccoli", r["piccoli"][:10])
        print("testi che si toccano", r["tocchi"][:30])
        print("testi fuori dal disegno", r["fuori"][:20])
        pg.screenshot(path=os.path.join(FOTO, os.environ.get("FOTO_PREFISSO", "") + "prima-di-milano_intera_%d.png" % larg), full_page=True)
        if tocco:
            for t in r["titoli"]:
                print("titolo:", t)
            print("numeri:", r["numeri"])
            for t in r["note"]:
                print("nota:", t)
        # tocco: un punto su ogni disegno deve far comparire il riquadro
        senza = []
        for i, s in enumerate(pg.query_selector_all("main .fig svg")):
            s.scroll_into_view_if_needed()
            bb = s.bounding_box()
            visto = None
            for fx, fy in ((.5, .5), (.33, .5), (.5, .3), (.2, .12), (.7, .7), (.5, .9), (.85, .5)):
                x, y = bb["x"] + bb["width"] * fx, bb["y"] + bb["height"] * fy
                if y < 0 or y > alt:
                    pg.evaluate("d => window.scrollBy(0, d)", y - alt / 2)
                    bb = s.bounding_box()
                    x, y = bb["x"] + bb["width"] * fx, bb["y"] + bb["height"] * fy
                pg.mouse.move(x, y)
                if tocco:
                    pg.touchscreen.tap(x, y)
                pg.wait_for_timeout(60)
                visto = pg.evaluate("() => {const t=document.querySelector('.tip'); return t.style.display==='block' ? t.innerText.replace(/\\n/g,' | ') : null}")
                if visto:
                    break
            nome = s.get_attribute("aria-label")[:45]
            if not visto:
                senza.append(nome)
            elif tocco:
                print("tocco", nome, "->", visto)
        print("disegni senza riquadro al tocco:", senza)
        # tabelle e riquadri aperti: niente sbordamenti
        pg.evaluate("() => document.querySelectorAll('details').forEach(d => d.open = true)")
        pg.wait_for_timeout(300)
        r2 = pg.evaluate("() => ({scroll: document.documentElement.scrollWidth - document.documentElement.clientWidth, tab: [...document.querySelectorAll('details.tab table')].map(t => t.rows.length), stretti: [...document.querySelectorAll('.tabs')].filter(t => t.scrollWidth > t.clientWidth + 1).map(t => t.parentElement.parentElement.id || 'tabella')})")
        print("tutto aperto: scorrimento", r2["scroll"], "| righe delle tabelle", r2["tab"], "| tabelle che scorrono", r2["stretti"])
        print("errori in console:", errori or "nessuno")
        pg.close()
    # senza JavaScript
    pg = b.new_page(viewport={"width": 375, "height": 800}, java_script_enabled=False)
    pg.goto(URL)
    fermi = pg.eval_on_selector_all(".statico strong", "a => a.map(x => x.textContent)")
    pg.close()
    pg = b.new_page(viewport={"width": 375, "height": 800})
    pg.goto(URL, wait_until="networkidle")
    vivi = pg.eval_on_selector_all("#hl .n", "a => a.map(x => x.textContent)")
    pulisci = lambda s: re.sub(r"\s+", "", s)
    print("\nsenza JavaScript:", fermi, "| uguali ai disegnati:", [pulisci(x) for x in fermi] == [pulisci(x) for x in vivi])
    b.close()
