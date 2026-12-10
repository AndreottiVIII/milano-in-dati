"""Apre una pagina con Playwright (per le classifiche disegnate da JavaScript), aspetta, e salva il testo visibile
in raw/<nome>.txt e le risposte JSON intercettate in raw/<nome>_json/. Controlla robots.txt come scarica.py.
Uso: python -I -X utf8 rendi.py <nome> <url> [secondi_attesa]"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scarica import ok_robots, R, UA
from playwright.sync_api import sync_playwright
nome, url = sys.argv[1], sys.argv[2]; att = float(sys.argv[3]) if len(sys.argv) > 3 else 6
if not ok_robots(url): print('ROBOTS NO', url); sys.exit()
jd = os.path.join(R, nome + '_json'); os.makedirs(jd, exist_ok=True); k = [0]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(user_agent=UA)
    def on_resp(r):
        try:
            if 'json' in (r.headers.get('content-type') or ''):
                k[0] += 1; open(os.path.join(jd, '%03d.json' % k[0]), 'w', encoding='utf-8').write(r.url + '\n' + r.text())
        except Exception: pass
    pg.on('response', on_resp)
    pg.goto(url, wait_until='domcontentloaded', timeout=90000); time.sleep(att)
    for _ in range(6): pg.mouse.wheel(0, 3000); time.sleep(0.7)
    t = pg.inner_text('body'); open(os.path.join(R, nome + '.txt'), 'w', encoding='utf-8').write(t)
    print(len(t), 'caratteri,', k[0], 'json')
    b.close()
