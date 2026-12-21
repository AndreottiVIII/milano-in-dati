"""Natale a Milano: prepara il file dati della pagina (bozze-grafici/natale-v2/data/natale.json).

Fonti (solo lettura, niente download qui):
 1) Temperature di Brera, un file per decennio: docs/temperature/data/giorni/<decennio>.json
    (serie storica Maugeri / ECA&D fino al 1994, Linate 1986-87, ARPA Lombardia Brera dal 1995: vedi temperature/NOTE.md).
 2) Neve a Linate e Malpensa, 1951 - agosto 2025: neve-e-nebbia/pulito/giorni_neve_nebbia.csv
    (NOAA ISD, definizioni in neve-e-nebbia/NOTE.md; NON si modifica nulla di quella cartella).
 3) Dicembre 2025 - gennaio 2026: METAR di Linate (LIML) e Malpensa (LIMC) dall'archivio dell'Iowa Environmental
    Mesonet, gia' scaricato da scarica_metar.py in natale/raw/iem/ (NOAA ISD non e' aggiornato dopo agosto 2025).

Regole:
 - Giorni della "settimana di Natale": 24, 25, ..., 31 dicembre e 1 gennaio dell'anno dopo.
 - Neve (codice per giorno): 2 = nevicava (almeno un'osservazione con neve in atto, definizione "snow_obs_strict"),
   1 = non nevicava ma c'era neve per terra misurata (profondita' > 0 in ISD o GSOD),
   0 = niente neve, con almeno 4 ore di osservazioni nel giorno; null = osservazioni troppo scarse per dire "niente".
   Un'osservazione di neve vale anche nei giorni con poche osservazioni.
 - Il giorno delle stazioni e' quello UTC (a Milano un'ora avanti): come nella pagina Neve e nebbia.
Si rifa' da capo ogni volta (pochi secondi): python -I -X utf8 natale/scripts/fai_dati.py
"""
import csv, json, os, datetime as dt, glob, re

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(R, 'bozze-grafici', 'natale-v2', 'data', 'natale.json')
GIORNI = [(12, d) for d in range(24, 32)] + [(1, 1)]   # 24/12 ... 31/12, 1/1 (anno dopo)

# ---------- 1) Brera ----------
brera = {}   # data iso -> (tmin, tmax, fonte)
fonti_nomi = None
for f in sorted(glob.glob(os.path.join(R, 'docs', 'temperature', 'data', 'giorni', '*.json'))):
    j = json.load(open(f, encoding='utf-8'))
    fonti_nomi = j['fonti']
    d0 = dt.date.fromisoformat(j['da'])
    for i, r in enumerate(j['r']):
        if r is None:
            continue
        d = d0 + dt.timedelta(days=i)
        if (d.month, d.day) in GIORNI:
            qf = j.get('qflag', {}).get(str(i))
            brera[d.isoformat()] = (r[0], r[1], fonti_nomi[r[3]] if r[3] is not None else None, qf)

def r1(x):
    return None if x is None else round(x, 1)

anni_t = []
a_max = max(int(k[:4]) for k in brera if k[5:] == '12-31')
for a in range(1763, a_max + 1):
    riga = []
    for (m, g) in GIORNI:
        d = dt.date(a + (1 if m == 1 else 0), m, g).isoformat()
        v = brera.get(d)
        riga.append([r1(v[0]), r1(v[1])] if v else None)
    v25 = brera.get('%d-12-25' % a)
    anni_t.append({'a': a, 't': riga, 'f': v25[2] if v25 else None, 'q': v25[3] if v25 and v25[3] else None})

# ---------- 2) Neve 1951 - 2024 (NOAA ISD, file di neve-e-nebbia) ----------
neve = {'LINATE': {}, 'MALPENSA': {}}
F = os.path.join(R, 'neve-e-nebbia', 'pulito', 'giorni_neve_nebbia.csv')
def fl(x):
    try:
        return float(x)
    except Exception:
        return None
for r in csv.DictReader(open(F, encoding='utf-8')):
    st = r['station']
    if st not in neve:
        continue
    m, g = int(r['date'][5:7]), int(r['date'][8:10])
    if (m, g) not in GIORNI:
        continue
    snow = (fl(r['snow_obs_strict']) or 0) > 0
    depth_cm = max([x for x in (fl(r['snow_depth_isd_cm']), fl(r['gsod_sndp_cm'])) if x is not None] or [0])
    ore = int(fl(r['isd_n_hours']) or 0)
    if snow:
        c = 2
    elif depth_cm > 0:
        c = 1
    elif ore >= 4:
        c = 0
    else:
        c = None
    neve[st][r['date']] = (c, round(depth_cm) if depth_cm > 0 else None)

# ---------- 3) Dicembre 2025: METAR (Iowa Environmental Mesonet) ----------
M = os.path.join(R, 'natale', 'raw', 'iem', 'metar_dic2025.csv')
ICAO = {'LIML': 'LINATE', 'LIMC': 'MALPENSA'}
if os.path.exists(M):
    tmp = {}
    for r in csv.DictReader(open(M, encoding='utf-8')):
        st = ICAO.get(r['station'])
        if not st:
            continue
        d, h = r['valid'][:10], r['valid'][11:13]
        x = tmp.setdefault((st, d), {'ore': set(), 'neve': False})
        x['ore'].add(h)
        w = ' ' + (r['wxcodes'] or '') + ' '
        if re.search(r'(?<![A-Z])[-+]?(SH|TS|FZ)?(RA|DZ)?(SN|SG)', w) and 'BLSN' not in w and 'DRSN' not in w:
            x['neve'] = True
    for (st, d), x in tmp.items():
        m, g = int(d[5:7]), int(d[8:10])
        if (m, g) not in GIORNI or d < '2025-08-25':
            continue
        c = 2 if x['neve'] else (0 if len(x['ore']) >= 4 else None)
        neve[st][d] = (c, None)

anni_n = []
for a in range(1951, a_max + 1):
    o = {'a': a}
    for st, k in (('LINATE', 'l'), ('MALPENSA', 'm')):
        cod, cm = [], []
        for (m, g) in GIORNI:
            d = dt.date(a + (1 if m == 1 else 0), m, g).isoformat()
            v = neve[st].get(d)
            cod.append(v[0] if v else None)
            cm.append(v[1] if v else None)
        if any(c is not None for c in cod):
            o[k] = cod
            if any(cm):
                o[k + 'cm'] = cm
    anni_n.append(o)

meta = {
    'giorni': ['24/12', '25/12', '26/12', '27/12', '28/12', '29/12', '30/12', '31/12', '1/1'],
    'brera_da': 1763, 'brera_a': a_max,
    'neve_da': 1951, 'neve_a': a_max,
    'fonti_brera': {'MAUGERI': 'serie storica di Brera (Maugeri e altri)', 'LINATE': 'Linate, durante il trasloco della stazione',
                    'BRERA_H': 'ARPA Lombardia, Brera', 'VICINE_ARPA': 'media delle stazioni ARPA vicine'},
    'nota': 't[i] = [minima, massima] del giorno i (24/12 ... 31/12, 1/1 dell\'anno dopo); f = fonte del 25/12; '
            'neve l/m (Linate/Malpensa): 2 nevicava, 1 neve per terra senza nevicata, 0 niente, null dati scarsi; lcm/mcm = cm di neve per terra quando misurati.',
    'fatto': dt.date.today().isoformat(),
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump({'meta': meta, 'brera': anni_t, 'neve': anni_n}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(OUT, os.path.getsize(OUT), 'byte;', len(anni_t), 'anni Brera,', len(anni_n), 'anni neve')
