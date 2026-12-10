"""Scarica dal portale della Giustizia amministrativa (openga.giustizia-amministrativa.it) i file CSV dei ricorsi.
Rispetta robots.txt: pausa di 10 secondi tra richieste, mai /api/. Riprende da dove si e' fermato (salta i file gia' scaricati).
Uso: python -I -X utf8 scarica.py <cartella_tar>    (la cartella contiene raw/)
Registro in raw/download_log.csv: data, url, byte, sha256."""
import os, sys, re, time, csv, hashlib, datetime, urllib.request, urllib.error, json
R = os.path.abspath(sys.argv[1])
RAW = os.path.join(R, 'raw'); PAG = os.path.join(RAW, 'pagine'); CSV = os.path.join(RAW, 'csv')
for d in (PAG, CSV): os.makedirs(d, exist_ok=True)
UA = 'milanoindati-bot (dati aperti, uso non commerciale)'
BASE = 'https://openga.giustizia-amministrativa.it'
LOG = os.path.join(RAW, 'download_log.csv')
ultimo = [0.0]

def get(url):
    pausa = 10.5 - (time.time() - ultimo[0])
    if pausa > 0: time.sleep(pausa)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            b = r.read(); cod = r.status; lm = r.headers.get('Last-Modified', '')
    except urllib.error.HTTPError as e:
        b = b''; cod = e.code; lm = ''
    ultimo[0] = time.time()
    return cod, b, lm

def log(url, n, sha, cod, lm):
    nuovo = not os.path.exists(LOG)
    with open(LOG, 'a', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        if nuovo: w.writerow(['data', 'url', 'http', 'byte', 'sha256', 'last_modified'])
        w.writerow([datetime.date.today().isoformat(), url, cod, n, sha, lm])

def pagina(path, nome):
    f = os.path.join(PAG, nome + '.html')
    if os.path.exists(f): return open(f, encoding='utf-8').read()
    cod, b, lm = get(BASE + path)
    log(BASE + path, len(b), hashlib.sha256(b).hexdigest(), cod, lm)
    if cod != 200: return None
    open(f, 'wb').write(b)
    return b.decode('utf-8')

def org_list():
    s = set()
    for p in (0, 1, 2):
        t = pagina('/organization/' + ('' if p == 0 else '?q=&sort=&page=%d' % p), 'organizzazioni_%d' % p)
        if t is None: continue
        s |= set(re.findall(r'href="/organization/(tar-[^"?#/]+)"', t))
    return sorted(s)

def scarica_dataset(slug, tag):
    """Scarica tutti i CSV di un dataset. Ritorna il numero di file."""
    t = pagina('/dataset/' + slug, 'ds_' + slug)
    if t is None:
        print('  pagina assente:', slug); return 0
    links = sorted(set(re.findall(r'href="(https://openga[^"]+\.csv)"', t)))
    n = 0
    for u in links:
        nome = tag + '__' + u.rsplit('/', 1)[1]
        f = os.path.join(CSV, nome)
        if os.path.exists(f): n += 1; continue
        cod, b, lm = get(u)
        log(u, len(b), hashlib.sha256(b).hexdigest(), cod, lm)
        if cod == 200 and b:
            open(f, 'wb').write(b); n += 1
            print('  scaricato', nome, len(b))
        else:
            print('  ERRORE', cod, u)
    return n

if __name__ == '__main__':
    # 1) Milano: tutti i dataset che servono alla pagina
    milano = ['tar-lombardia-milano-ricorsi-pervenuti-per-classificazione',
              'tar-lombardia-milano-ricorsi-pervenuti-in-materia-d-appalto',
              'tar-lombardia-milano-ricorsi-pendenti-per-periodo',
              'tar-lombardia-milano-ricorsi-definiti-per-classificazione-ed-esito']
    for s in milano:
        print(s); scarica_dataset(s, 'milano_' + s.replace('tar-lombardia-milano-ricorsi-', ''))
    # 2) Gli altri TAR: ricorsi pervenuti per classificazione
    for o in org_list():
        if o == 'tar-lombardia-milano': continue
        print(o)
        s = o + '-ricorsi-pervenuti-per-classificazione'
        n = scarica_dataset(s, o)
        if n == 0:
            print('  nessun file per', o)
    print('FINITO')
