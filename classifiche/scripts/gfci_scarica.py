"""GFCI (Z/Yen, Long Finance): per ogni edizione 1-40 legge la pagina della pubblicazione, trova il PDF e lo scarica in raw/gfci/.
Riprende da dove si era fermato (salta i file gia' presenti). Una richiesta ogni 1,2 s."""
import os, re, time, subprocess, requests, json
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', 'gfci'); os.makedirs(R, exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
B = 'https://www.longfinance.net'
idx_f = os.path.join(R, 'indice.json'); idx = json.load(open(idx_f)) if os.path.exists(idx_f) else {}
for n in range(1, 41):
    pdf = os.path.join(R, 'gfci_%02d.pdf' % n)
    if os.path.exists(pdf): continue
    if str(n) not in idx:
        u = B + '/publications/long-finance-reports/the-global-financial-centres-index-%d/' % n
        r = requests.get(u, headers={'User-Agent': UA}, timeout=60); time.sleep(1.2)
        m = re.findall(r'href="(/documents/[^"]+\.pdf)"', r.text, re.I)
        pub = re.search(r'Published by [^<]*?\(([^)]+)\)', r.text)
        idx[str(n)] = {'pagina': u, 'pdf': (B + m[0]) if m else None, 'stato': r.status_code, 'pubblicato': pub.group(1) if pub else None}
        json.dump(idx, open(idx_f, 'w'), indent=1)
    p = idx[str(n)]['pdf']
    print(n, idx[str(n)]['stato'], p)
    if not p: continue
    r = requests.get(p, headers={'User-Agent': UA}, timeout=120); time.sleep(1.2)
    if r.status_code == 200 and r.content[:4] == b'%PDF':
        open(pdf, 'wb').write(r.content); subprocess.run(['pdftotext', '-layout', pdf, pdf + '.txt'])
    else: print('  non scaricato', r.status_code)
