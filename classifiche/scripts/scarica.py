"""Scarica una pagina o un PDF di un editore di classifiche in classifiche/raw/, rispettando robots.txt.
Uso: python -I -X utf8 scarica.py <nome_file> <url> [<nome_file> <url> ...]
Se il file c'e' gia' non lo riscarica (riprende da dove si era fermato). Una richiesta al secondo al massimo.
Per i PDF scrive accanto anche il testo (<nome>.txt) con pdftotext -layout."""
import os, sys, time, subprocess, urllib.robotparser, urllib.parse, requests
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
_rp = {}
def ok_robots(url):
    p = urllib.parse.urlparse(url); base = p.scheme + '://' + p.netloc
    if base not in _rp:
        rp = urllib.robotparser.RobotFileParser()
        try:
            r = requests.get(base + '/robots.txt', headers={'User-Agent': UA}, timeout=20)
            rp.parse(r.text.splitlines() if r.status_code == 200 else [])
        except Exception:
            rp.parse([])
        _rp[base] = rp
    return _rp[base].can_fetch(UA, url) and _rp[base].can_fetch('*', url)
if __name__ != "__main__": a = []
else: a = sys.argv[1:]
for nome, url in zip(a[0::2], a[1::2]):
    out = os.path.join(R, nome)
    if os.path.exists(out) and os.path.getsize(out) > 0:
        print('gia', nome); continue
    if not ok_robots(url):
        print('ROBOTS NO', url); continue
    try:
        r = requests.get(url, headers={'User-Agent': UA, 'Accept-Language': 'it,en;q=0.8'}, timeout=60)
    except Exception as e:
        print('ERR', nome, e); continue
    print(r.status_code, len(r.content), nome, r.headers.get('content-type', ''))
    if r.status_code == 200:
        open(out, 'wb').write(r.content)
        if r.content[:4] == b'%PDF':
            subprocess.run(['pdftotext', '-layout', out, out + '.txt'])
    time.sleep(1.1)
