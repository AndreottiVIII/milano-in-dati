"""Controlli della pagina «Milano con e senza la M4» a 375 e 1280 px, piu' i numeri dei testi rifatti dai CSV, dai tempi e dagli orari.
Uso: server su docs/ (python -m http.server 8795 --bind 127.0.0.1 --directory docs), poi python -X utf8 m4/scripts/06_controlla.py [indirizzo] [cartella per le foto]"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import *
import pandas as pd
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8795/m4/'; FOTO = sys.argv[2] if len(sys.argv) > 2 else None
DD = ROOT + '/bozze-grafici/m4-v2/data/'; ERR = []; N = 0
def ok(c, t):
    global N; N += 1
    if not c: ERR.append(t)
n0 = lambda v: f'{int(v):,}'.replace(',', '.'); mila = lambda v: n0(int(v / 1000 + .5)); tondo = lambda v: int(v + .5)
def leggi_csv(f): return [{k: v.replace(',', '.') if k not in ('quartiere', 'fermata', 'quartieri_principali') else v for k, v in r.items()} for r in csv.DictReader(open(DD + f, encoding='utf-8-sig'), delimiter=';')]
Q = {r['quartiere']: r for r in leggi_csv('quartieri.csv')}; F = {r['fermata']: r for r in leggi_csv('fermate.csv')}; C = leggi_csv('cap.csv')
# ---- numeri di citta' rifatti dai tempi, senza passare dal file della pagina
r = pd.read_csv(OUT + '/residenti.csv'); pc = r.groupby('cella').residenti.sum().reindex(range(NC), fill_value=0).values; w = leggi('con', 'wk'); a, b = np.minimum(leggi('con'), w), np.minimum(leggi('senza'), w)
r45 = [((t[:NC, :NC] <= 45) @ pc @ pc) / pc.sum() for t in (a, b)]; ga = lambda c, m: int(pc[np.where(np.isfinite(a[:NC, c]), b[:NC, c], 0) - np.where(np.isfinite(a[:NC, c]), a[:NC, c], 0) >= m].sum())
fermi = [q for q in Q.values() if int(q['residenti_2021']) and float(q['minuti_Duomo_senza_M4']) - float(q['minuti_Duomo_con_M4']) < 1]; ab = [q for q in Q.values() if int(q['residenti_2021'])]
for c in C: c['p'] = int(c['residenti_in_45_min_con_M4']) - int(c['residenti_in_45_min_senza_M4']); c['a'] = int(c['residenti_2021'])
cum, tot, gr = 0, sum(c['a'] for c in C), [[] for _ in range(5)]
for c in C: gr[min(int((cum + c['a'] / 2) / tot * 5), 4)].append(c); cum += c['a']
piu = [sum(c['p'] * c['a'] for c in g) / sum(c['a'] for c in g) for g in gr]; top = sorted(C, key=lambda c: -c['p'])[:2]; G = Q['Giambellino']; gc, gs = int(G['residenti_in_45_min_con_M4']), int(G['residenti_in_45_min_senza_M4']); fr = F['Frattini']
ATTESI = {'hl': [mila(r45[0]) + 'mila', mila(r45[1]) + ' mila', f"{tondo(float(fr['minuti_Duomo_con_M4']))}min", f"Senza la M4 {tondo(float(fr['minuti_Duomo_senza_M4']))}", mila(gc) + 'mila', mila(gs) + ' mila', mila(ga(NC, 5)) + 'mila', f'l’{tondo(100 * ga(NC, 5) / pc.sum())}% della', f'{len(fermi)}su {len(ab)}', '+' + mila(piu[3]) + 'mila', '+' + mila(piu[0]) + ' mila'],
    't-linea': [mila(fr['residenti_in_45_min_senza_M4'] and int(fr['residenti_in_45_min_senza_M4'])) + ' mila'], 't-mappa': [f'oltre {(gc - gs) // 1000} mila'], 'n-mappa': [n0(ga(c, m)) for c in (NC, NC + 7) for m in (5, 10)], 't-redditi': [mila(top[0]['imponibile_medio_2024_euro'] and int(top[0]['imponibile_medio_2024_euro'])) + ' mila euro']}
ok(1e6 <= int(fr['residenti_in_45_min_con_M4']) < 1.05e6, 'Frattini: un milione'); ok(mila(int(top[0]['imponibile_medio_2024_euro'])) == mila(int(top[1]['imponibile_medio_2024_euro'])), 'i due CAP in testa hanno lo stesso reddito in migliaia')
ok(tondo(gc / 1000) - tondo(gs / 1000) == (gc - gs) // 1000, 'titolo della mappa = differenza dei numeri accanto'); ok((len(Q), len(F), len(C), len(np.load(S + '/out/celle.npz')['x'])) == (88, 21, 38, NC), '88 quartieri, 21 fermate, 38 CAP, 2.915 quadrati')
# ---- il bus 973 e le ipotesi del motore
d = S + '/raw/gtfs/ext_comune_new/'; cd = pd.read_csv(d + 'calendar_dates.txt', dtype=str); att = set(cd[(cd.date == '20261103') & (cd.exception_type == '1')].service_id); t = pd.read_csv(d + 'trips.txt', dtype=str); t = t[t.service_id.isin(att) & (t.route_id == 'B973')]
st = pd.concat(x[x.trip_id.isin(set(t.trip_id))] for x in pd.read_csv(d + 'stop_times.txt', dtype=str, usecols=['trip_id', 'departure_time', 'stop_id'], chunksize=500000)); nm = pd.read_csv(d + 'stops.txt', dtype=str).set_index('stop_id').stop_name
cq = set(st[st.stop_id.map(nm).str.contains('5 giornate', case=False)].trip_id); h = sorted(int(x[:2]) * 60 + int(x[3:5]) for x in st[st.trip_id.isin(cq) & st.stop_id.map(nm).str.contains('linate aeroporto', case=False)].departure_time); h8 = [x for x in h if 450 <= x <= 570]; gap = np.diff(h8); ok(len(h8) > 3 and 18 <= np.median(gap) <= 23, f'973 da Linate a piazza Cinque Giornate: ogni {gap} minuti alle 8')
import f2_parametri as PP
ok((PP.WALK_KMH, PP.ACCESS_M, len(PP.DEP_OFFSETS_MIN), max(PP.DEP_OFFSETS_MIN), PP.DATE) == (4.5, 800.0, 6, 10, '20261103'), 'ipotesi scritte in «Come è fatto»')
MIS = r"""() => {const out={vuoti:[],piccoli:[],tocchi:[],fuori:[],larghi:[],svg:0},W=document.documentElement.clientWidth;out.scroll=document.documentElement.scrollWidth-W;
for(const s of document.querySelectorAll('main svg')){if(getComputedStyle(s).display==='none')continue;out.svg++;if(!s.querySelector('rect,circle,path,line'))out.vuoti.push(s.id);const b=s.getBoundingClientRect(),k=b.width/s.viewBox.baseVal.width;
const T=[...s.querySelectorAll('text')].map(t=>({t:t.textContent,r:t.getBoundingClientRect(),px:parseFloat(getComputedStyle(t).fontSize)*k}));
T.forEach(a=>{if(a.px<11.95)out.piccoli.push(s.id+': '+a.t+' '+a.px.toFixed(1));if(a.r.left<b.left-1.5||a.r.right>b.right+1.5||a.r.bottom>b.bottom+3||a.r.top<b.top-3)out.fuori.push(s.id+': '+a.t)});
for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const p=T[i].r,q=T[j].r,x=Math.min(p.right,q.right)-Math.max(p.left,q.left),y=Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top);if(x>1&&y>3)out.tocchi.push(s.id+': '+T[i].t+' / '+T[j].t)}}
const w=document.createTreeWalker(document.querySelector('main'),NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const e=n.parentElement;if(!n.nodeValue.trim()||e.closest('svg'))continue;if(parseFloat(getComputedStyle(e).fontSize)<11.95)out.piccoli.push(n.nodeValue.trim().slice(0,40))}
for(const e of document.querySelectorAll('main *')){if(e.closest('svg')||e.closest('.tabs'))continue;const r=e.getBoundingClientRect();if(r.width&&(r.right>W+.5||r.left<-.5))out.larghi.push(e.tagName+'.'+e.className)}return out}"""
def misura(pg, dove):
    m = pg.evaluate(MIS); ok(m['scroll'] <= 0 and not any(m[k] for k in ('piccoli', 'tocchi', 'fuori', 'larghi', 'vuoti')), f'{dove}: {m["svg"]} disegni ' + str({k: v[:6] for k, v in m.items() if v and k != 'svg'}))
fissi = [n for n in ('Quarto Oggiaro - Vialba - Musocco', 'Figino') if n in Q]; PROVE = ['Giambellino', 'Corsica', 'Duomo', 'Bande Nere', 'Muggiano', 'Parco Sempione', 'Affori', 'Città Studi'] + fissi
with sync_playwright() as p:
    b = p.chromium.launch()
    for larg, alt in ((375, 800), (1280, 900)):
        pg = b.new_page(viewport={'width': larg, 'height': alt}, has_touch=larg < 600); err = []; pg.on('console', lambda m: err.append(m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: err.append(str(e))); pg.on('response', lambda x: err.append(f'{x.status} {x.url}') if x.status >= 400 else None)
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_selector('#hl a'); pg.wait_for_timeout(600); misura(pg, f'{larg} px')
        for i, vv in ATTESI.items():
            tx = pg.inner_text('#' + i) if i != 'hl' else pg.evaluate("[...document.querySelectorAll('#hl a')].map(a=>a.textContent).join(' ')"); [ok(v in tx, f'{larg} {i}: «{v}»') for v in vv]
        for a_ in pg.evaluate("[...document.querySelectorAll('#hl a')].map(a=>a.getAttribute('href').slice(1))"): ok(pg.locator('#' + a_).count() == 1, 'rimando #' + a_)
        for q in PROVE if larg < 600 else list(Q):
            pg.fill('#q-nil', q); pg.dispatch_event('#q-nil', 'change'); s = pg.inner_text('#scheda'); h3 = pg.inner_text('#t-parti'); z = Q[q]
            if larg < 600: print('   ', h3, '|', s.replace('\n', ' ')); misura(pg, q)
            else:
                m = pg.evaluate(MIS); bad = {k: v for k, v in m.items() if k in ('tocchi', 'fuori', 'piccoli') and v}
                if bad: ok(False, f'{q}: {bad}')
            if int(z['residenti_2021']):
                meta = 'San_Babila' if q == 'Duomo' else 'Duomo'; k = [x for x in z if x.startswith('minuti_') and meta.replace('_', ' ') in x]; u, v = float(z[k[0]]), float(z[k[1]]); att_ = f"{tondo(u)} minuti, " + (f'senza la M4 {tondo(v)}' if v - u >= .9999 else 'con o senza la M4')
                if att_ not in h3: ok(False, f'{q}: titolo «{h3}» atteso «{att_}»')
        ok(True, f'{larg} px: quartieri provati')
        if larg > 600:
            pg.fill('#q-nil', 'lambr'); pg.dispatch_event('#q-nil', 'change'); ok('Lambrate' in pg.inner_text('#t-parti'), 'ricerca a pezzi: ' + pg.inner_text('#t-parti'))
        pg.fill('#q-nil', 'Giambellino'); pg.dispatch_event('#q-nil', 'change')
        for i in ('g-parti', 'g-linea', 'g-mappa', 'g-redditi'):
            x = pg.locator(f'#{i} [tabindex]').nth(3); x.scroll_into_view_if_needed(); x.focus(); ok(pg.locator('.tip').is_visible() and len(pg.inner_text('.tip')) > 8, f'{i}: riquadro «{pg.inner_text(".tip")[:60]!r}»')
        ok(pg.locator('details.tab').count() == 4, 'quattro tabelle'); pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); pg.wait_for_timeout(200); ok(pg.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth') <= 0, f'{larg}: tutto aperto, nessuno sbordo'); ok(not err, f'{larg}: errori {err}')
        pg.close()
    if FOTO:
        from PIL import Image
        for larg in (1440, 375):
            pg = b.new_page(viewport={'width': larg, 'height': 900}); pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(700); f = f'{FOTO}/m4_{larg}.png'; pg.screenshot(path=f, full_page=True); im = Image.open(f); H = im.height; k = 0
            if H > 6000:
                for y in range(0, H, 6000): k += 1; im.crop((0, y, larg, min(y + 6000, H))).save(f'{FOTO}/m4_{larg}_{k}.png')
                im.close(); os.remove(f)
            print('foto', larg, H, k)
    b.close()
print('\ncontrolli:', N, 'PROBLEMI:', len(ERR)); [print(' -', e) for e in ERR]
