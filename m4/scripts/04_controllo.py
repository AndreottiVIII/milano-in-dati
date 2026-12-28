"""Controllo: «con la M4» deve ridare i tempi gia' pubblicati nella pagina Bici, auto o mezzi (docs/bici-auto-mezzi/data): minuti interi, 255 = irraggiungibile. Se non torna si ferma."""
import gzip, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import *
T = leggi('con'); D = ROOT + '/docs/bici-auto-mezzi/data'; org = json.load(open(D + '/origini.json', encoding='utf-8'))
mm = lambda v: np.where(np.isfinite(v), np.minimum(np.round(np.where(np.isfinite(v), v, 0)), 254), 255).astype(int); pub = lambda f: np.frombuffer(gzip.open(f).read(), np.uint8).reshape(3, 4, NC)[0, 2].astype(int)
R = {}
for nome, prs in [('dai luoghi alle celle', [(NC + j, D + '/o/n%d.bin.gz' % j) for j in range(34)]), ('dalla griglia alle celle', [(i, D + '/o/c%d.bin.gz' % i) for i in org['grid']])]:
    a = np.array([mm(T[i, :NC]) for i, _ in prs]); b = np.array([pub(f) for _, f in prs]); R[nome] = {'coppie': int(a.size), 'uguali': int((a == b).sum())}
json.dump(R, open(OUT + '/controllo.json', 'w'), indent=1); print(R); assert all(v['coppie'] == v['uguali'] for v in R.values())
