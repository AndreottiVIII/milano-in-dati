"""Controlli sui CSV del 5 per mille di ogni anno in raw/afAAAA (da lanciare dopo aver aggiunto un anno).

FONTE: elenchi complessivi dell'Agenzia delle Entrate (vedi cpm_leggi.py). I CSV non hanno una riga di totale
nazionale (i totali stanno solo nei PDF): la completezza si controlla cosi':
- il titolo di ogni file dice "parte k di n": n deve essere uguale al numero di file e a anni.json;
- il numero progressivo (Prog) deve andare da 1 a N senza buchi e senza doppioni, attraversando le parti;
- nessun codice fiscale ripetuto;
- colonne riconosciute (le sette categorie, scelte, importi);
- segni nelle colonne di categoria: X, R, altro.
Stampa anche la somma nazionale degli importi, le firme, gli enti di Milano e le righe con R.
Uso: python -I -X utf8 cinque-per-mille/scripts/controlla_anni.py
"""
import csv, glob, os, re, sys
from collections import Counter

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from cpm_leggi import RAW, CATEGORIE, leggi, anni_config, e_milano  # noqa: E402

cfg = anni_config()
ok_tutto = True
for a in sorted(cfg):
    files = sorted(glob.glob(os.path.join(RAW, 'af' + a, 'parte*.csv')),
                   key=lambda p: int(re.sub(r'\D', '', os.path.basename(p)) or 0))
    print('== AF' + a, '-', len(files), 'file, edizione', cfg[a]['edizione'])
    if not files:
        print('   MANCANO I FILE'); ok_tutto = False; continue
    tit, hdr = [], set()
    for f in files:
        with open(f, encoding='utf-8-sig', newline='') as fh:
            testo = fh.read()
        m = re.search(r'parte\s+(\d+)\s+di\s+(\d+)', testo[:400])
        tit.append((int(m.group(1)), int(m.group(2))) if m else None)
        riga = next(l for l in testo.splitlines() if l.startswith('Prog;'))
        hdr.add(riga)
    attesi = [(k + 1, len(files)) for k in range(len(files))]
    p1 = tit == attesi and cfg[a].get('file', len(files)) == len(files)
    print('   titoli "parte k di n":', 'ok' if p1 else 'NO ' + str(tit))
    h = next(csv.reader([sorted(hdr)[0]], delimiter=';'))
    print('   intestazioni uguali in tutte le parti:', 'ok' if len(hdr) == 1 else 'NO')
    manca = [k for k, nomi in CATEGORIE if not any(n in h for n in nomi)]
    print('   colonne:', '; '.join(h[6:]))
    print('   categorie non riconosciute:', manca or 'nessuna')
    R = leggi(a)
    prog = [r['prog'] for r in R]
    p2 = prog == list(range(1, len(R) + 1))
    print('   progressivo 1..%d senza buchi:' % len(R), 'ok' if p2 else 'NO')
    cfs = Counter(r['cf'] for r in R)
    dup = [c for c, n in cfs.items() if n > 1]
    print('   codici fiscali doppi:', len(dup))
    segni = Counter()
    for r in R:
        segni['X'] += len(r['cat_x']); segni['R'] += len(r['cat_r'])
        for s in r['altri_segni']:
            segni[s] += 1
    rr = [r for r in R if r['cat_r']]
    solo = [r for r in R if r['cat_r'] and not r['cat_x']]
    print('   segni nelle categorie:', dict(segni), '| righe con R', len(rr), 'solo R', len(solo),
          'euro solo R', round(sum(r['tot'] for r in solo)), '| categorie con R', dict(Counter(c for r in rr for c in r['cat_r'])))
    mi = [r for r in R if e_milano(r)]
    print('   Italia: enti %d, euro %s, firme %s | Milano: enti %d, euro %s, solo R %d' % (
        len(R), f"{sum(r['tot'] for r in R):,.2f}", f"{sum(r['scelte'] for r in R):,}", len(mi),
        f"{sum(r['tot'] for r in mi):,.2f}", sum(1 for r in mi if r['cat_r'] and not r['cat_x'])))
    # quota della somma per parte: nessuna parte vuota
    per = Counter()
    for r in R:
        per[r['parte']] += 1
    print('   righe per parte:', dict(per))
    ok_tutto &= p1 and p2 and len(hdr) == 1 and not manca and not dup
print('TUTTO OK' if ok_tutto else 'CI SONO PROBLEMI')
