"""Dall'ingresso di ognuna delle 21 fermate M4, ore 8: secondi esatti (mezzi o piedi) verso le 2.915 celle e il Duomo, con e senza la M4 -> m4/out/fermate.npz"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import *
import f2_parametri as P
from f2_motore import xy_of
R = {}
for sc in SCEN:
    m = motore(sc); lon, lat, _ = punti(m); D = m.dest(lon[:NC + 1], lat[:NC + 1]); v = []      # l'arrivo NC e' il Duomo
    for i in range(NC + 34, NC + 34 + 21):
        x, y = xy_of(lon[i], lat[i]); o = (float(x[0]), float(y[0])); v.append(np.minimum(m.mezzi(o, D, P.DEPARTURES['08']), m.piedi(o, D)))
    R[sc] = np.array(v)
np.savez_compressed(OUT + '/fermate.npz', **R); print({k: v.shape for k, v in R.items()})
