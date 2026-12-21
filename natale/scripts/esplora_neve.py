"""Esplorazione: neve a Linate e Malpensa tra il 20 dicembre e il 6 gennaio (solo lettura del file di neve-e-nebbia)."""
import csv, sys
F = sys.argv[1]
cols = ['snow_obs_strict','snow_obs_wide','snow_depth_isd_cm','snow_depth_isd_gt0','gsod_snow','gsod_sndp_cm','gsod_snow_depth_gt0','isd_n_hours','gsod_tmean_c']
for r in csv.DictReader(open(F, encoding='utf-8')):
    d = r['date']
    if r['station'] not in ('LINATE','MALPENSA'): continue
    md = d[5:]
    if md in ('12-24','12-25','12-26'):
        s = [r[c] for c in cols]
        if any(x not in ('', '0', '0.0') for x in s[:7]):
            print(d, r['station'], *('%s=%s' % (c, r[c]) for c in cols))
