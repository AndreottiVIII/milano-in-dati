"""SIOPE (Ragioneria generale dello Stato e Banca d'Italia), file annuali ENTRATE 2010-2025:
legge ogni zip in streaming (non lo salva), tiene solo le righe del Comune di Milano (ente 800000013)
con i codici delle sanzioni (3132 fino al 2016; 3.02.* dal 2017) e scrive raw/siope_milano/ENTRATE_<anno>_milano.csv.
Riprende da dove si e' fermato (salta gli anni gia' fatti). Pausa di 6 secondi tra un anno e l'altro.
Uso: python -I -X utf8 10_siope_milano.py [anno ...]"""
import os, sys, time, struct, zlib, urllib.request
QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(QUI), 'raw', 'siope_milano')
os.makedirs(OUT, exist_ok=True)
ENTE = '800000013'
URL = 'https://www.siope.it/documenti/siope2/open/last/SIOPE_ENTRATE.%d.zip'
UA = 'milano-in-dati-ricerca (dati aperti, una richiesta alla volta)'

def anno(a):
    fn = os.path.join(OUT, 'ENTRATE_%d_milano.csv' % a)
    if os.path.exists(fn):
        print(a, 'gia fatto'); return
    req = urllib.request.Request(URL % a, headers={'User-Agent': UA})
    tot = righe = 0; tieni = []; resto = b''
    with urllib.request.urlopen(req, timeout=120) as r:
        testa = r.read(30)
        assert testa[:4] == b'PK\x03\x04', 'non e uno zip'
        comp = struct.unpack('<H', testa[8:10])[0]
        nl, el = struct.unpack('<HH', testa[26:30])
        nome = r.read(nl).decode('utf-8', 'replace'); r.read(el)
        assert comp == 8, 'compressione inattesa'
        d = zlib.decompressobj(-15)
        while True:
            blocco = r.read(1 << 20)
            if not blocco: break
            tot += len(blocco)
            txt = resto + d.decompress(blocco)
            righe_b = txt.split(b'\n')
            resto = righe_b.pop()
            for l in righe_b:
                righe += 1
                if l.startswith(b'"' + ENTE.encode() + b'"'):
                    c = l.decode('utf-8', 'replace').strip().replace('"', '').split(',')
                    if c[3] == '3132' or c[3].startswith('3.02.'):
                        tieni.append(c)
            if d.eof: break
    with open(fn, 'w', encoding='utf-8', newline='\n') as f:
        f.write('ente,anno,mese,codice,importo\n')
        for c in tieni: f.write(','.join(c) + '\n')
    print(a, nome, 'scaricati', tot // 1024, 'KB; righe lette', righe, '; righe di Milano tenute', len(tieni))

anni = [int(x) for x in sys.argv[1:]] or list(range(2010, 2026))
for i, a in enumerate(anni):
    anno(a)
    if i < len(anni) - 1: time.sleep(6)
