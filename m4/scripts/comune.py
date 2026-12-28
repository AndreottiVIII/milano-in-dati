"""Pezzi comuni della pagina «Milano con e senza la M4»: percorsi, motore dei tempi (quello di bici-auto-mezzi, solo letto) e i due scenari.
«Senza la M4» = stessi orari, stesse fermate, stessi passaggi a piedi: si tolgono solo le corse della M4. Cosi' ogni differenza viene da quei treni."""
import json, os, sys
os.environ.setdefault('NUMBA_CACHE_DIR', os.path.join(os.environ.get('TEMP', '.'), 'numba_m4'))
sys.dont_write_bytecode = True
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')
S = ROOT + '/bici-auto-mezzi'
OUT = ROOT + '/m4/out'
sys.path.insert(0, S + '/scripts')
SCEN = ['con', 'senza']; NC = 2915; PARTI = 6
FERMATE = [('SAN CRISTOFORO', 'San Cristoforo'), ('SEGNERI', 'Segneri'), ('GELSOMINI', 'Gelsomini'), ('FRATTINI', 'Frattini'), ('TOLSTOJ', 'Tolstoj'), ('BOLIVAR', 'Bolivar'), ('CALIFORNIA', 'California'),
           ('CONI ZUGNA', 'Coni Zugna'), ('SAN AMBROGIO', 'Sant’Ambrogio'), ('DE AMICIS', 'De Amicis'), ('VETRA', 'Vetra'), ('SANTA SOFIA', 'Santa Sofia'), ('SFORZA-POLICLINICO', 'Sforza-Policlinico'), ('SAN BABILA', 'San Babila'),
           ('TRICOLORE', 'Tricolore'), ('DATEO', 'Dateo'), ('SUSA', 'Susa'), ('ARGONNE', 'Argonne'), ('STAZIONE FORLANINI', 'Forlanini'), ('REPETTI', 'Repetti'), ('LINATE AEROPORTO', 'Linate')]

def motore(scenario):
    from f2_motore import Motore
    m = Motore(S, verbose=False); g = m.g; gid = {str(x): i for i, x in enumerate(g['stop_gid'])}; m.fermate_m4 = [gid['atm:' + a] for a, _ in FERMATE]
    if scenario == 'senza':     # tratti della M4: metro, con tutti e due i capi in fermate M4 (San Babila e' l'unica condivisa, con la M1)
        via = (g['rtype'] == 1) & np.isin(g['f'], m.fermate_m4) & np.isin(g['t'], m.fermate_m4); m.tolti = int(via.sum())
        for k in ('f', 't', 'dep', 'arr', 'trip', 'rtype'): g[k] = g[k][~via]
    return m

def punti(m):
    """partenze e arrivi: 2.915 celle da 250 m, 34 luoghi con nome della pagina Bici, auto o mezzi, 21 fermate M4"""
    z = np.load(S + '/out/celle.npz'); n = json.load(open(ROOT + '/docs/bici-auto-mezzi/data/origini.json', encoding='utf-8'))['nomi']; f = m.fermate_m4
    lon = np.r_[z['lon'], [x[1] for x in n], np.asarray(m.g['stop_lon'], float)[f]]; lat = np.r_[z['lat'], [x[2] for x in n], np.asarray(m.g['stop_lat'], float)[f]]
    return lon, lat, [x[0] for x in n]

def leggi(sc, campo='tr'):
    """minuti, inf se irraggiungibile"""
    p = [np.load(f'{OUT}/tempi/{sc}_{k}.npz') for k in range(PARTI)]; i = np.concatenate([a['idx'] for a in p]); v = np.concatenate([a[campo] for a in p])[np.argsort(i)]
    return np.where(v >= 65534, np.inf, v * 2 / 60.)
