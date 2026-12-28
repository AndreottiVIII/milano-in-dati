"""Tempi coi mezzi alle 8 (media di 6 partenze 8:00-8:10, martedi' 3/11/2026) da ogni punto a ogni punto, con e senza la M4.
Uso: python -X utf8 01_tempi.py <con|senza> <k>   con k da 0 a 5 (parti da lanciare insieme) -> m4/out/tempi/<scenario>_<k>.npz (secondi/2; 65535 = no). Salta le parti gia' fatte."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comune import *
import f2_parametri as P
from f2_motore import xy_of
sc, k = sys.argv[1], int(sys.argv[2]); fn = f'{OUT}/tempi/{sc}_{k}.npz'; os.makedirs(OUT + '/tempi', exist_ok=True)
if os.path.exists(fn): print('gia fatto', fn); sys.exit()
m = motore(sc); lon, lat, _ = punti(m); D = m.dest(lon, lat); idx = np.arange(len(lon))[k::PARTI]; t0 = time.time()
q = lambda a: np.where(np.isfinite(a), np.minimum(np.round(np.where(np.isfinite(a), a, 0) / 2), 65534), 65535).astype(np.uint16)
tr = np.zeros((len(idx), len(lon)), np.uint16); wk = np.zeros_like(tr)
for j, i in enumerate(idx):
    x, y = xy_of(lon[i], lat[i]); o = (float(x[0]), float(y[0])); tr[j] = q(m.mezzi(o, D, P.DEPARTURES['08']))
    if sc == 'con': wk[j] = q(m.piedi(o, D))
np.savez_compressed(fn + '.tmp.npz', idx=idx, tr=tr, wk=wk if sc == 'con' else 0); os.replace(fn + '.tmp.npz', fn)
print('fatto', fn, 'tratti M4 tolti', getattr(m, 'tolti', 0), round(time.time() - t0), 's')
