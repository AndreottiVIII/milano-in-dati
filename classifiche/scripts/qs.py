"""QS Best Student Cities: per ogni edizione apre la pagina (Playwright) per trovare l'identificativo della classifica (nid),
poi legge tutte le pagine dell'endpoint pubblico che la pagina stessa usa, e salva rango di Milano e numero di citta'.
Scrive raw/qs_letture.json. Controlla robots.txt."""
import os, sys, re, json, time, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scarica import UA, R, ok_robots
from playwright.sync_api import sync_playwright
ED = {'2027': '/city-rankings', '2026': '/city-rankings/2026', '2025': '/city-rankings/2025', '2024': '/city-rankings/2024'}
B = 'https://www.topuniversities.com'
f = os.path.join(R, 'qs_letture.json'); out = json.load(open(f)) if os.path.exists(f) else {}
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(user_agent=UA)
    for y, path in ED.items():
        if y in out: continue
        try:
            with pg.expect_response(lambda r: '/rankings/endpoint?' in r.url, timeout=60000) as ri:
                pg.goto(B + path, wait_until='domcontentloaded', timeout=90000)
            n = re.search(r'nid=(\d+)', ri.value.url).group(1)
        except Exception as e:
            print(y, 'nid non trovato', e); continue
        time.sleep(3); righe = []; page = 0
        while True:
            u = B + '/rankings/endpoint?nid=%s&page=%d&items_per_page=30&tab=indicators&region=&countries=&cities=&search=&star=&sort_by=&order_by' % (n, page)
            if not ok_robots(u): print('ROBOTS NO'); break
            d = pg.evaluate("u => fetch(u).then(r => r.json())", u); time.sleep(1.1)
            righe += [(s['title'], s['rank_display'], s['country']) for s in d['score_nodes']]
            page += 1
            if page >= d['total_pages']: break
        mil = [r for r in righe if r[0] in ('Milan', 'Milano')]
        out[y] = {'nid': n, 'url': B + path, 'citta': len(righe), 'totale_dichiarato': d['total_record'], 'milano': mil, 'italia': [r for r in righe if r[2] == 'Italy']}
        print(y, n, len(righe), mil, out[y]['italia'])
        json.dump(out, open(f, 'w'), indent=1, ensure_ascii=False)
    br.close()
