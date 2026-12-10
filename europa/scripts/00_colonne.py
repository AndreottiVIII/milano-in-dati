"""Elenca le colonne di ogni tema del GeoPackage JRC GHS-UCDB 2024 (Europa), per orientarsi."""
import sqlite3, sys, re, collections
G = sys.argv[1]
c = sqlite3.connect(G)
for (t,) in c.execute("select table_name from gpkg_contents"):
    cols = [r[1] for r in c.execute('pragma table_info("%s")' % t)]
    n = c.execute('select count(*) from "%s"' % t).fetchone()[0]
    # raggruppa per radice senza anno
    g = collections.OrderedDict()
    for k in cols:
        m = re.match(r'(.*?)_?(\d{4})$', k)
        r, y = (m.group(1), m.group(2)) if m else (k, '')
        g.setdefault(r, []).append(y)
    print('##', t, n, 'righe', len(cols), 'colonne')
    for r, ys in g.items():
        ys = [y for y in ys if y]
        print('  ', r, (ys[0] + '-' + ys[-1] + ' (%d)' % len(ys)) if ys else '')
