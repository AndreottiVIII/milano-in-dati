"""Controlli di «Il tuo quartiere» sulle pagine VERE (server locale su docs/, porta 8823).
Home, pagina quartiere e le 25 pagine con dato per quartiere, a 375 e 1280 px, con e senza quartiere:
errori in console, scorrimento laterale, riga presente, ancora della sezione presente. Foto in tuo-quartiere/foto/sito_*.
Uso: python -I -X utf8 tuo-quartiere/controlla_sito.py
"""
import json, os, re
from playwright.sync_api import sync_playwright

R = os.path.dirname(os.path.abspath(__file__))
FOTO = os.path.join(R, 'foto'); os.makedirs(FOTO, exist_ok=True)
B = 'http://127.0.0.1:8823/'
JS = open(os.path.join(os.path.dirname(R), 'docs', 'tuo-quartiere.js'), encoding='utf-8').read()
PAG = re.findall(r"^    '([a-z0-9-]+)': \['([a-z0-9_]+)', '([a-z0-9-]+)'", JS, re.M)
ISOLA = {'id': 11, 'nome': 'Isola'}


def contesto(br, w, q):
    c = br.new_context(viewport={'width': w, 'height': 900}, device_scale_factor=2 if w == 375 else 1)
    if q:
        c.add_init_script("try{localStorage.setItem('mid-tuo-quartiere',%s)}catch(e){}" % json.dumps(json.dumps(q)))
    return c


def apri(c, url):
    p = c.new_page(); err = []
    p.on('console', lambda m: err.append(m.text) if m.type == 'error' else None)
    p.on('pageerror', lambda e: err.append(str(e)))
    p.goto(url, wait_until='networkidle'); p.wait_for_timeout(1000)
    return p, err


with sync_playwright() as pw:
    br = pw.chromium.launch()
    male = 0
    lista = [('', None, None), ('quartiere/', None, None)] + [(s + '/', i, a) for s, i, a in PAG]
    for w in (375, 1280):
        for q in (None, ISOLA):
            c = contesto(br, w, q)
            for url, ind, anc in lista:
                p, err = apri(c, B + url)
                m = p.evaluate("""(anc)=>({sb: document.documentElement.scrollWidth - innerWidth,
                    riga: (document.getElementById('tq-riga')||{}).innerText||'',
                    home: (document.querySelector('.tq-home')||{}).innerText||'',
                    scheda: (document.getElementById('tq-scheda-box')||{}).innerText||'',
                    anc: anc ? !!document.getElementById(anc) : true})""", anc)
                testo = (m['riga'] or m['home'] or m['scheda']).replace('\n', ' | ')
                ok = not err and m['sb'] <= 0 and m['anc'] and testo
                if not ok:
                    male += 1
                    print('PROBLEMA', w, 'Isola' if q else '-', url or 'home', err[:2], 'sbordo', m['sb'], 'ancora', m['anc'], testo[:90])
                elif w == 375 and q:
                    print('ok', url or 'home', '->', testo[:110])
                if w == 375 and url in ('', 'quartiere/', 'eta/', 'elezioni/', 'scuole/'):
                    nome = 'sito_%s_%s_375.png' % ((url.strip('/') or 'home'), 'con' if q else 'senza')
                    p.screenshot(path=os.path.join(FOTO, nome), clip={'x': 0, 'y': 0, 'width': 375, 'height': 1100})
                p.close()
            c.close()
    # pagina quartiere: il riquadro delle righe di pallini
    c = contesto(br, 375, ISOLA); p, err = apri(c, B + 'quartiere/')
    print('riquadro chiuso:', not p.evaluate("document.getElementById('tutti').open"),
          '| altezza pagina', p.evaluate('document.documentElement.scrollHeight'))
    p.locator('#hl a').first.click(); p.wait_for_timeout(1200)
    print('tocco su un numero in alto -> riquadro aperto:', p.evaluate("document.getElementById('tutti').open"),
          '| larghezza righe', p.evaluate("(document.querySelector('#temi .ch svg')||{}).clientWidth"), '| errori', err)
    p.screenshot(path=os.path.join(FOTO, 'sito_quartiere_aperto_375.png'))
    y = p.evaluate("document.getElementById('tutti').getBoundingClientRect().top+scrollY-20")
    p.evaluate("document.getElementById('tutti').open=false"); p.wait_for_timeout(300)
    p.screenshot(path=os.path.join(FOTO, 'sito_quartiere_riquadro_375.png'), full_page=True, clip={'x': 0, 'y': y - 300, 'width': 375, 'height': 600})
    c.close()
    br.close()
    print('casi con problemi:', male, 'su', len(lista) * 4)
