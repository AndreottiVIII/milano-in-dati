# -*- coding: utf-8 -*-
"""controlla_costellazioni.py - controlli del capitolo «Le costellazioni da Milano» a 375 e 1280 px.

Uso: prima un server sulla cartella docs/ (python -m http.server 8850 --bind 127.0.0.1 --directory docs),
poi python -I -X utf8 cielo/scripts/controlla_costellazioni.py [indirizzo]
Controlla: errori in console, scorrimento laterale, SVG vuoti, testi sotto 12 px, testi che si toccano o escono
dal disegno; prova il motore con sei costellazioni e tre date, il secondo modo (giorno e ora), il tocco.
Scrive la foto del capitolo in _idee/fonti_2026-12-22b/costruiti/costellazioni_375.png e _1280.png."""
import os, re, sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8850/anteprima/cielo-costellazioni/"
FOTO = os.path.join(RADICE, "_idee", "fonti_2026-12-22b", "costruiti")

MISURE = r"""() => {
  const out = {vuoti: [], piccoli: [], tocchi: [], fuori: [], larghi: [], nan: []};
  const W = document.documentElement.clientWidth;
  out.scroll = document.documentElement.scrollWidth - W;
  out.svg = 0;
  for (const s of document.querySelectorAll('main svg')) {
    if (!s.getClientRects().length) continue;
    out.svg++;
    const nome = s.id || s.getAttribute('aria-label');
    if (!s.querySelector('rect,circle,path,line')) out.vuoti.push(nome);
    if (/NaN|Infinity/.test(s.innerHTML)) out.nan.push(nome);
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
    if (!n.nodeValue.trim() || e.closest('svg') || e.tagName === 'OPTION') continue;
    if (parseFloat(getComputedStyle(e).fontSize) < 11.95) out.piccoli.push(e.tagName + ' ' + n.nodeValue.trim().slice(0, 40));
    if (/NaN|undefined|Invalid/.test(n.nodeValue)) out.nan.push(n.nodeValue.slice(0, 60));
  }
  for (const e of document.querySelectorAll('main *')) {
    if (e.closest('svg') || e.closest('.tabs')) continue;
    const r = e.getBoundingClientRect();
    if (r.width && (r.right > W + .5 || r.left < -.5)) out.larghi.push(e.tagName + '.' + e.className);
  }
  return out;
}"""

guai = []


def misura(pg, dove):
    r = pg.evaluate(MISURE)
    problemi = {k: v[:8] for k, v in r.items() if k not in ("svg", "scroll") and v}
    if r["scroll"] > 0:
        problemi["scorrimento"] = r["scroll"]
    print("  [%s] svg %d %s" % (dove, r["svg"], problemi or "a posto"))
    if problemi:
        guai.append((dove, problemi))


def testo(pg, sel):
    return re.sub(r"\s+", " ", pg.inner_text(sel)).strip() if pg.is_visible(sel) else "(nascosto)"


with sync_playwright() as p:
    b = p.chromium.launch()
    for larg, alt in ((375, 800), (1280, 900)):
        tocco = larg < 600
        # fuso del telefono diverso da quello di Milano: gli orari devono restare italiani
        pg = b.new_page(viewport={"width": larg, "height": alt}, has_touch=tocco, timezone_id="Europe/Rome" if tocco else "America/New_York")
        errori = []
        pg.on("console", lambda m: errori.append(m.text) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: errori.append(str(e)))
        pg.on("response", lambda r: errori.append("%s %s" % (r.status, r.url)) if r.status >= 400 else None)
        pg.goto(URL, wait_until="networkidle")
        pg.wait_for_selector("#c-scheda h4")
        pg.wait_for_timeout(400)
        print("\n=== %d px ===" % larg)
        print("numeri in alto:", [re.sub(r"\s+", " ", t) for t in pg.eval_on_selector_all("#hl a", "a => a.map(x => x.innerText)")][-1])
        misura(pg, "apertura")
        for giorno in ("2026-12-22", "2027-04-10", "2027-07-15"):
            pg.fill("#c-giorno", giorno)
            pg.dispatch_event("#c-giorno", "change")
            for sigla in ("Ori", "UMa", "Cas", "Sco", "Cyg", "Cru", "UMi", "Cen", "Hya", "PsA"):
                if sigla not in ("Ori", "UMa", "Cas", "Sco", "Cyg") and giorno != "2026-12-22":
                    continue
                pg.select_option("#cst", sigla)
                pg.wait_for_timeout(60)
                misura(pg, "%s %s %d" % (sigla, giorno, larg))
                if tocco:
                    print("    SCHEDA:", testo(pg, "#c-scheda"))
                    print("    CUPOLA:", testo(pg, "#s-cupola"))
        pg.select_option("#cst", "Ori")
        pg.fill("#c-giorno", "2026-12-22")
        pg.dispatch_event("#c-giorno", "change")
        # tocco su ogni disegno del capitolo
        for ident in ("#g-anno", "#g-cupola", "#g-forma"):
            s = pg.query_selector(ident)
            s.scroll_into_view_if_needed()
            visto = None
            for fx, fy in ((.5, .5), (.33, .5), (.4, .4), (.6, .6), (.5, .3), (.3, .3), (.7, .5), (.5, .7), (.25, .5), (.75, .75)):
                bb = s.bounding_box()
                x, y = bb["x"] + bb["width"] * fx, bb["y"] + bb["height"] * fy
                if y < 0 or y > alt:
                    pg.evaluate("d => window.scrollBy(0, d)", y - alt / 2)
                    bb = s.bounding_box()
                    x, y = bb["x"] + bb["width"] * fx, bb["y"] + bb["height"] * fy
                pg.mouse.move(x, y)
                if tocco:
                    pg.touchscreen.tap(x, y)
                else:
                    pg.mouse.click(x, y)
                pg.wait_for_timeout(120)
                visto = pg.evaluate("() => {const t=document.querySelector('.tip'); return t.style.display==='block' ? t.innerText.replace(/\\n/g,' | ') : null}")
                if visto:
                    break
            print("  tocco", ident, "->", visto, "| ora:", testo(pg, "#ora-ora"))
            if not visto:
                guai.append(("tocco", ident))
        prima = testo(pg, "#ora-ora")
        pg.click("#ora-piu")
        print("  +1 ora:", prima, "->", testo(pg, "#ora-ora"))
        misura(pg, "dopo i tocchi")
        # secondo modo
        pg.click(".modo button[data-m=q]")
        for giorno, ora in (("2026-12-22", "21:00"), ("2027-04-10", "23:00"), ("2027-07-15", "13:00"), ("2027-10-31", "02:30")):
            pg.fill("#q-giorno", giorno)
            pg.fill("#q-ora", ora)
            pg.dispatch_event("#q-ora", "change")
            pg.wait_for_timeout(80)
            misura(pg, "giorno e ora %s %s %d" % (giorno, ora, larg))
            if tocco:
                print("    ", testo(pg, "#s-cupola"))
                print("    ", testo(pg, "#lista")[:400])
        pg.fill("#q-giorno", "2026-12-22")
        pg.fill("#q-ora", "21:00")
        pg.dispatch_event("#q-ora", "change")
        pg.click("#lista .altre")
        misura(pg, "elenco intero %d" % larg)
        pg.click("#lista .altre")
        pg.add_style_tag(content="[id^=mid-]{display:none !important}")   # la barra del menu coprirebbe la foto
        inizio = pg.evaluate("() => document.getElementById('costellazioni').getBoundingClientRect().top + scrollY - 6")
        fine = pg.evaluate("() => document.querySelector('.fondo').getBoundingClientRect().top + scrollY - 20")
        pg.evaluate("() => document.querySelector('.tip').style.display='none'")
        pg.screenshot(path=os.path.join(FOTO, "costellazioni_q_%d.png" % larg), full_page=True,
                      clip={"x": 0, "y": inizio, "width": larg, "height": fine - inizio})
        pg.click("#lista button >> nth=1")
        pg.wait_for_timeout(900)
        print("  dall'elenco alla scheda:", testo(pg, "#c-scheda h4"), "|", testo(pg, "#ora-ora"))
        pg.select_option("#cst", "Ori")
        pg.click("#c-oggi")
        pg.fill("#c-giorno", "2026-12-22")
        pg.dispatch_event("#c-giorno", "change")
        pg.wait_for_timeout(200)
        inizio = pg.evaluate("() => document.getElementById('costellazioni').getBoundingClientRect().top + scrollY - 6")
        fine = pg.evaluate("() => document.querySelector('.fondo').getBoundingClientRect().top + scrollY - 20")
        pg.evaluate("() => document.querySelector('.tip').style.display='none'")
        pg.screenshot(path=os.path.join(FOTO, "costellazioni_%d.png" % larg), full_page=True,
                      clip={"x": 0, "y": inizio, "width": larg, "height": fine - inizio})
        pg.evaluate("() => document.querySelectorAll('details').forEach(d => d.open = true)")
        pg.wait_for_timeout(300)
        misura(pg, "tutto aperto %d" % larg)
        print("  errori in console:", errori or "nessuno")
        if errori:
            guai.append(("console", errori[:5]))
        pg.close()
    b.close()
print("\nPROBLEMI:", guai or "nessuno")
