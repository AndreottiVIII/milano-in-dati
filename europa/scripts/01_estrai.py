"""Passo 1. Legge il GeoPackage JRC GHS-UCDB R2024A (Europa, V1.2) e scrive una tabella larga senza geometrie:
una riga per centro urbano (1.165), una colonna per variabile e anno (circa 2.600).
Fonte: JRC, Commissione europea, GHS Urban Centre Database 2025 (R2024A), CC BY 4.0.
Uso: python -I -X utf8 01_estrai.py   (salta se il file esiste gia'; --rifai per rifarlo)"""
import os, sys, sqlite3, csv
QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
G = os.path.join(BASE, 'raw', 'x', 'GHS_UCDB_REGION_EUROPE_R2024A.gpkg')
OUT = os.path.join(BASE, 'pulito', 'ucdb_europa_largo.csv')
if os.path.exists(OUT) and '--rifai' not in sys.argv:
    print('gia fatto:', OUT); sys.exit()
os.makedirs(os.path.dirname(OUT), exist_ok=True)
c = sqlite3.connect(G)
temi = [t for (t,) in c.execute("select table_name from gpkg_contents") if t.startswith('GHSL_UCDB_THEME')]
dati, colonne = {}, ['ID_UC_G0']
for t in temi:
    cols = [r[1] for r in c.execute('pragma table_info("%s")' % t)]
    tieni = [k for k in cols if k not in ('fid', 'geom') and not k.startswith('Unnamed')]
    nuove = [k for k in tieni if k not in colonne]
    colonne += nuove
    q = 'select %s from "%s"' % (','.join('"%s"' % k for k in tieni), t)
    for row in c.execute(q):
        d = dict(zip(tieni, row))
        uid = d['ID_UC_G0']
        if uid is None: continue
        r = dati.setdefault(uid, {})
        for k in nuove:
            r[k] = d[k]
print(len(dati), 'centri urbani', len(colonne), 'colonne')
with open(OUT, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(colonne)
    for uid in sorted(dati, key=lambda x: int(x)):
        r = dati[uid]; r['ID_UC_G0'] = uid
        w.writerow(['' if r.get(k) is None else r.get(k) for k in colonne])
print('scritto', OUT, os.path.getsize(OUT) // 1024, 'KB')
