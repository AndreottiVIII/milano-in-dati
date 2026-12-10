"""Ministero dell'Interno, finanza locale, certificati al conto consuntivo (quadro 02 Entrate) di Milano (codice ente 1030491450):
scarica le pagine degli anni mancanti 1997-2015 in raw/ministero_certificati/. Salta le pagine gia' scaricate (riprende da dove si e' fermato).
Pausa di 6 secondi tra una richiesta e l'altra. Uso: python -I -X utf8 11_ministero_certificati.py"""
import os, sys, time, urllib.request
QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(QUI), 'raw', 'ministero_certificati')
URL = 'https://finanzalocale.interno.gov.it/apps/floc.php/certificati/index/codice_ente/1030491450/cod/4/anno/%d/md/0/cod_modello/CCOU/tipo_modello/U/cod_quadro/02'
UA = 'milano-in-dati-ricerca (dati aperti, una richiesta alla volta)'
prima = True
for a in range(1997, 2016):
    fn = os.path.join(OUT, 'cons_%d_E_02.html' % a)
    if os.path.exists(fn):
        print(a, 'gia fatto'); continue
    if not prima: time.sleep(6)
    prima = False
    try:
        with urllib.request.urlopen(urllib.request.Request(URL % a, headers={'User-Agent': UA}), timeout=60) as r:
            b = r.read()
        open(fn, 'wb').write(b); print(a, len(b), 'byte')
    except Exception as e:
        print(a, 'errore', e)
