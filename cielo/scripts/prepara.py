# -*- coding: utf-8 -*-
"""prepara.py - i dati della pagina «Il cielo di Milano» (cielo).

Scrive bozze-grafici/cielo-v2/data/cielo.json e eclissi_milano.csv (e li copia in docs/cielo/data/ se la pagina
è già pubblicata). Legge solo file già sul disco: rilanciarlo rifà tutto da capo in un minuto.

Ingressi:
 1. eclissi: _idee/fonti_2026-12-22b/bozze/eclissi/raw/eclissi_finali.tsv, cioè le circostanze NASA per il Duomo
    (Espenak e Meeus, Five Millennium Canon; programmi nasa_milano.py e confronta_nasa.py in ../bozze/eclissi/script/);
 2. curve minuto per minuto delle sei eclissi da mettere in pagina: calcolo con astropy, allineato al massimo NASA;
 3. stelle: Globe at Night 2006-2025 (CC BY 4.0), _idee/fonti_2026-12-22b/raw/globeatnight/GaN*.csv;
 4. catalogo HYG v4.0 (CC BY-SA 4.0), _idee/fonti_2026-12-22b/bozze/stelle/raw/hygdata_v40.csv.gz.

Uso: python -X utf8 cielo/scripts/prepara.py
"""
import collections, csv, datetime as dt, glob, gzip, io, json, math, os, random, shutil, statistics, sys, warnings
from zoneinfo import ZoneInfo

warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

import numpy as np
import astropy.units as u
from astropy.coordinates import AltAz, EarthLocation, get_body, solar_system_ephemeris
from astropy.time import Time
from astropy.utils import iers

iers.conf.auto_download = False
iers.conf.iers_degraded_accuracy = 'ignore'
solar_system_ephemeris.set('builtin')

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(R, '_idee', 'fonti_2026-12-22b')
ECL = os.path.join(F, 'bozze', 'eclissi', 'raw', 'eclissi_finali.tsv')
GAN = os.path.join(F, 'raw', 'globeatnight')
HYG = os.path.join(F, 'bozze', 'stelle', 'raw', 'hygdata_v40.csv.gz')
OUT = os.path.join(R, 'bozze-grafici', 'cielo-v2', 'data')

DUOMO = (45.4642, 9.19)
MI = EarthLocation(lat=DUOMO[0] * u.deg, lon=DUOMO[1] * u.deg, height=120 * u.m)
RS, RM = 695700.0, 1737.4          # raggi di Sole e Luna, km
ROMA = ZoneInfo('Europe/Rome')

# ---------------------------------------------------------------- eclissi
def secondi(s):
    p = [int(x) for x in s.replace('(r)', '').replace('(s)', '').split(':')]
    return p[0] * 3600 + p[1] * 60 + (p[2] if len(p) > 2 else 0)


def ora_locale(data, sec):
    """Dal 1900 ora italiana (con l'ora legale); prima, ora del sole a Milano (UT + 36'46")."""
    y, m, d = map(int, data.split('-'))
    t = dt.datetime(y, m, d, tzinfo=dt.timezone.utc) + dt.timedelta(seconds=sec)
    if y >= 1900:
        l = t.astimezone(ROMA)
        return l.strftime('%H:%M'), l.strftime('%Z'), int(l.utcoffset().total_seconds())
    l = t + dt.timedelta(seconds=36 * 60 + 46)
    return l.strftime('%H:%M'), 'sole', 36 * 60 + 46


def curva(data, ut_max):
    y, m, d = map(int, data.split('-'))
    t0 = Time(dt.datetime(y, m, d) + dt.timedelta(seconds=ut_max), scale='utc')
    off = np.arange(-150, 151, 1) / 1440.0
    t = t0 + off
    s = get_body('sun', t, location=MI)
    mo = get_body('moon', t, location=MI)
    sep = s.separation(mo).rad
    a = np.arcsin(RS / s.distance.to(u.km).value)
    b = np.arcsin(RM / mo.distance.to(u.km).value)
    osc = []
    for dd, aa, bb in zip(sep, a, b):
        if dd >= aa + bb:
            osc.append(0.0)
        elif dd <= abs(aa - bb):
            osc.append(1.0 if bb >= aa else (bb / aa) ** 2)
        else:
            x1 = math.acos((dd * dd + aa * aa - bb * bb) / (2 * dd * aa))
            x2 = math.acos((dd * dd + bb * bb - aa * aa) / (2 * dd * bb))
            osc.append((aa * aa * (x1 - math.sin(2 * x1) / 2) + bb * bb * (x2 - math.sin(2 * x2) / 2)) / (math.pi * aa * aa))
    alt = s.transform_to(AltAz(obstime=t, location=MI)).alt.deg
    sposta = 150 - int(np.argmax(osc))          # minuti per far cadere il massimo all'ora NASA
    punti = [[i - 150 + sposta, round(float(osc[i]), 3), round(float(alt[i]), 1)] for i in range(len(off)) if osc[i] > 0]
    return punti, sposta


ecl = []
for r in csv.DictReader(io.open(ECL, encoding='utf-8'), delimiter='\t'):
    sec = secondi(r['massimo_ut'])
    ora, fuso, scarto = ora_locale(r['data'], sec)
    ecl.append(dict(d=r['data'], t=r['tipo'], o=float(r['oscuramento']), g=float(r['grandezza']), ora=ora, fuso=fuso,
                    h=float(r['altezza_sole_massimo']), alba=int(r['alba']), tram=int(r['tramonto']),
                    dur=r['durata_centrale'] if r['durata_centrale'] != '-' else '', _sec=sec, _scarto=scarto))

# le sei dei riquadri: oltre il 90% del Sole coperto, più l'anulare
curve = {}
for e in ecl:
    if e['o'] >= 0.9 or e['t'] == 'A':
        punti, sposta = curva(e['d'], e['_sec'])
        # «max» = minuto del giorno, ora locale, del massimo
        curve[e['d']] = dict(max=round(((e['_sec'] + e['_scarto']) / 60) % 1440, 2), punti=punti)
        print('curva', e['d'], 'spostamento di', sposta, 'minuti')
for e in ecl:
    del e['_sec'], e['_scarto']

# ---------------------------------------------------------------- stelle
def km(a, b, c, d):
    p = math.pi / 180
    x = (d - b) * p * math.cos((a + c) / 2 * p)
    y = (c - a) * p
    return 6371 * math.hypot(x, y)


CITTA = {'Milano': (45.4642, 9.1900), 'Roma': (41.9028, 12.4964), 'Torino': (45.0703, 7.6869), 'Napoli': (40.8518, 14.2681),
         'Parigi': (48.8566, 2.3522), 'Madrid': (40.4168, -3.7038), 'Londra': (51.5074, -0.1278), 'Berlino': (52.52, 13.405),
         'Barcellona': (41.3874, 2.1686), 'Vienna': (48.2082, 16.3738)}
oss = []
for f in sorted(glob.glob(os.path.join(GAN, 'GaN*.csv'))):
    for r in csv.DictReader(io.open(f, encoding='utf-8', errors='replace')):
        try:
            la = float(r['Latitude']); lo = float(r['Longitude']); m = int(float(r['LimitingMag']))
        except (ValueError, TypeError, KeyError):
            continue
        if (la == 0 and lo == 0) or not 0 <= m <= 7:
            continue
        cc = (r.get('CloudCover') or '').lower()
        if not (cc in ('clear', '0', '1/4 of sky', '') or 'clear' in cc):
            continue
        oss.append((f[-8:-4], la, lo, m))

fasce = []
for a, b in ((0, 5), (5, 10), (10, 20), (20, 40)):
    v = [o[3] for o in oss if a <= km(*DUOMO, o[1], o[2]) < b]
    fasce.append(dict(da=a, a=b, n=len(v), mezzo=statistics.median(v), distrib=[v.count(k) for k in range(8)]))
    print('fascia', a, b, 'km:', len(v), 'osservazioni, valore di mezzo', statistics.median(v), [v.count(k) for k in range(8)])

random.seed(1)
citta = []
for c, (la, lo) in CITTA.items():
    v = [o[3] for o in oss if km(la, lo, o[1], o[2]) < 8]
    bs = sorted(statistics.mean(random.choices(v, k=len(v))) for _ in range(2000))
    citta.append(dict(citta=c, n=len(v), media=round(statistics.mean(v), 2), lo=round(bs[100], 2), hi=round(bs[1899], 2)))
citta.sort(key=lambda d: d['media'])
for c in citta:
    print(c)

centro = collections.Counter(o[0] for o in oss if km(*DUOMO, o[1], o[2]) < 5)

stelle, orione = [], []
with gzip.open(HYG, 'rt', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        if r['id'] == '0':           # il Sole
            continue
        try:
            mag = float(r['mag']); ra = float(r['ra']); de = float(r['dec'])
        except ValueError:
            continue
        if mag > 7:
            continue
        stelle.append((mag, de))
        if 4.6 <= ra <= 6.4 and -12 <= de <= 23 and mag <= 6.5:
            orione.append([round(ra, 4), round(de, 3), round(mag, 2), r['proper'] or ''])
# il cielo che passa sopra Milano in un anno: declinazione sopra -(90 - latitudine)
sopra = [s for s in stelle if s[1] > -(90 - DUOMO[0])]
conti = {m: sum(1 for s in sopra if s[0] <= m + 0.5) for m in range(1, 7)}
print('stelle per grandezza (fino a mezzo punto oltre):', conti, '| stelle di Orione:', len(orione))

# ---------------------------------------------------------------- scrittura
os.makedirs(OUT, exist_ok=True)
J = dict(fonti='NASA, Five Millennium Canon of Solar Eclipses (Espenak e Meeus): Eclipse Predictions by Fred Espenak, NASA\'s GSFC; '
               'Globe at Night (NSF NOIRLab) CC BY 4.0; HYG Database v4.0 CC BY-SA 4.0',
         eclissi=ecl, curve=curve, fasce=fasce, citta=citta, anni_centro=sorted(centro.items()), stelle=conti, orione=orione)
p = os.path.join(OUT, 'cielo.json')
io.open(p, 'w', encoding='utf-8').write(json.dumps(J, ensure_ascii=False, separators=(',', ':')))
q = os.path.join(OUT, 'eclissi_milano.csv')
with io.open(q, 'w', encoding='utf-8-sig', newline='') as o:
    w = csv.writer(o, delimiter=';')
    w.writerow(['giorno', 'tipo', 'sole_coperto_per_cento', 'ora_del_massimo', 'fuso', 'altezza_sole_gradi',
                'comincia_prima_dell_alba', 'finisce_dopo_il_tramonto', 'durata_fase_totale_o_anulare'])
    TIPO = {'T': 'totale', 'A': 'anulare', 'P': 'parziale'}
    FUSO = {'sole': 'ora del sole a Milano', 'CET': 'ora solare italiana', 'CEST': 'ora legale italiana'}
    for e in ecl:
        w.writerow([e['d'], TIPO[e['t']], str(round(e['o'] * 100, 1)).replace('.', ','), e['ora'], FUSO[e['fuso']],
                    round(e['h']), 'sì' if e['alba'] else 'no', 'sì' if e['tram'] else 'no', e['dur']])
for x in (p, q):
    print(os.path.relpath(x, R), os.path.getsize(x), 'byte')
pub = os.path.join(R, 'docs', 'cielo')
if os.path.isdir(pub):
    os.makedirs(os.path.join(pub, 'data'), exist_ok=True)
    for x in (p, q):
        shutil.copy(x, os.path.join(pub, 'data'))

print('eclissi:', len(ecl), '| oltre 90%:', [e['d'] for e in ecl if e['o'] >= .9], '| totali:', [e['d'] for e in ecl if e['t'] == 'T'],
      '| anulari:', [e['d'] for e in ecl if e['t'] == 'A'])
