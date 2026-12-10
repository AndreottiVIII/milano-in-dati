"""Riprova OpenBDAP (Ragioneria generale dello Stato): robots.txt, pagina iniziale, catalogo dati. Una richiesta ogni 6 secondi.
Salva le risposte in raw/bdap/ e stampa stato e dimensione. Uso: python -I -X utf8 14_openbdap.py"""
import os, time, urllib.request, urllib.error
QUI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(QUI), 'raw', 'bdap')
UA = 'milano-in-dati-ricerca (dati aperti, una richiesta alla volta)'
U = [('openbdap_robots.txt', 'https://openbdap.rgs.mef.gov.it/robots.txt'),
     ('openbdap_home.html', 'https://openbdap.rgs.mef.gov.it/'),
     ('bdapopendata_robots.txt', 'https://bdap-opendata.rgs.mef.gov.it/robots.txt'),
     ('bdapopendata_home.html', 'https://bdap-opendata.rgs.mef.gov.it/'),
     ('bdap_pkg_search.json', 'https://bdap-opendata.rgs.mef.gov.it/api/3/action/package_search?q=rendiconto%20comuni%20entrate&rows=20')]
for i, (n, u) in enumerate(U):
    fn = os.path.join(OUT, n)
    if os.path.exists(fn): print(n, 'gia fatto'); continue
    if i: time.sleep(6)
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60) as r:
            b = r.read(); open(fn, 'wb').write(b); print(n, r.status, len(b))
    except urllib.error.HTTPError as e:
        open(fn + '.err', 'w').write(str(e)); print(n, 'HTTP', e.code)
    except Exception as e:
        open(fn + '.err', 'w').write(str(e)); print(n, 'errore', e)
