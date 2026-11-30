"""Agosto 1943: la Milano bombardata. Prepara i file della pagina docs/bombardamenti/.
Uso: python -I -X utf8 bombardamenti/scripts/prepara_bombardamenti.py
Rilanciabile: riscrive tutto. Si ferma se i numeri di controllo non tornano.

Legge:
  bombardamenti/raw/edifici_bombardati_1943.geojson  (Comune di Milano, geoportale, CC BY 4.0)
  docs/alberi/data/nil.geojson                       (confini dei quartieri, Comune di Milano, CC BY)
  docs/palazzi/data/nil.csv, riepilogo.json          (ISTAT 2011, CC BY 4.0)
  docs/il-tuo-giorno/data/temperature_brera_giornaliere_1931-2026.csv (stazione di Brera)
Scrive in docs/bombardamenti/data/ e in bombardamenti/pulito/.
"""
import csv, json, math, os, re, sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'bombardamenti', 'raw', 'edifici_bombardati_1943.geojson')
OUT = os.path.join(R, 'docs', 'bombardamenti', 'data')
PUL = os.path.join(R, 'bombardamenti', 'pulito')
os.makedirs(OUT, exist_ok=True)
os.makedirs(PUL, exist_ok=True)

# ---------------------------------------------------------------- lettura
raw = json.load(open(RAW, encoding='utf-8'))['features']
nil = json.load(open(os.path.join(R, 'docs', 'alberi', 'data', 'nil.geojson'), encoding='utf-8'))['features']

TIPI = {'Edifici Privati': 'privato', 'Edifici Pubblici': 'pubblico', 'Edifici Religiosi': 'religioso'}
DANNI = {'Danneggiato': 0, 'Gravemente danneggiato': 1, 'Totalmente distrutto': 2}
DANNO_NOME = ['danneggiato', 'gravemente danneggiato', 'raso al suolo']

# correzioni minime di refusi evidenti nel testo del Comune (elencate nelle note)
REFUSI = {'COLLEGGIO': 'COLLEGIO', 'EX-OSPEDALE': 'EX OSPEDALE', 'CÀ GRANDA': "CA' GRANDA"}

PICCOLE = {'di', 'del', 'della', 'delle', 'dei', 'degli', 'dello', 'e', 'in', 'al', 'alla', 'allo', 'alle', 'ai', 'o', 'da',
           'detto', 'già', 'poi', 'ora', 'ex', 'la', 'il', 'le', 'a', 'su', 'sul', 'secolo', 'seicentesco', 'tipica', 'detta', 'via'}
ARTICOLATE = ("dell'", "all'", "nell'", "sull'", "d'", "l'", "dall'")
ROMANI = re.compile(r'^[IVXL]+$')


def parola(w, primo):
    if not w:
        return w
    if w.startswith('"'):
        return '"' + parola(w[1:], True)
    if w.endswith('"') or w.endswith(')'):
        fine = w[-1]
        return parola(w[:-1], primo) + fine
    if w.startswith('('):
        return '(' + parola(w[1:], False)
    lw = w.lower()
    if ROMANI.match(w):
        return w
    if '-' in w:
        return '-'.join(parola(p, primo and i == 0) for i, p in enumerate(w.split('-')))
    for a in ARTICOLATE:
        if lw.startswith(a) and len(lw) > len(a):
            return a + lw[len(a)].upper() + lw[len(a) + 1:]
    for a in ("sant'", "sant’"):
        if lw.startswith(a):
            return a.capitalize() + lw[len(a)].upper() + lw[len(a) + 1:]
    if "'" in lw or '’' in lw:
        i = max(lw.find("'"), lw.find('’'))
        return lw[:i + 1].capitalize() + lw[i + 1:].capitalize()
    if lw in PICCOLE and not primo:
        return lw
    return lw[0].upper() + lw[1:]


def titolo(s):
    s = s.strip()
    for k, v in REFUSI.items():
        s = s.replace(k, v)
    return ' '.join(parola(w, i == 0) for i, w in enumerate(s.split())).replace("'", '’').replace('"La', '«La').replace('monetta"', 'monetta»')


def indirizzo(s):
    s = s.strip().replace('’', "'")
    s = re.sub(r'([A-Za-zàèéìòù])(\d)', r'\1 \2', s)      # "Via Olmetto3" -> "Via Olmetto 3"
    return s.replace("'", '’')


# ---------------------------------------------------------------- geometria
def anelli_esterni(g):
    if g['type'] == 'Polygon':
        return [g['coordinates'][0]]
    return [p[0] for p in g['coordinates']]


def dp(pts, tol):
    """Douglas-Peucker su coordinate in metri."""
    if len(pts) < 4:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    pila = [(0, len(pts) - 1)]
    while pila:
        a, b = pila.pop()
        ax, ay = pts[a]
        bx, by = pts[b]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy) or 1e-9
        mx, mi = -1, -1
        for i in range(a + 1, b):
            d = abs(dy * (pts[i][0] - ax) - dx * (pts[i][1] - ay)) / L
            if d > mx:
                mx, mi = d, i
        if mx > tol:
            keep[mi] = True
            pila += [(a, mi), (mi, b)]
    return [p for p, k in zip(pts, keep) if k]


KX = 111320 * math.cos(math.radians(45.465))
KY = 110574


def semplifica(ring, tol_m=1.2):
    pts = [(p[0] * KX, p[1] * KY) for p in ring[:-1]] if ring[0] == ring[-1] else [(p[0] * KX, p[1] * KY) for p in ring]
    pts = dp(pts + [pts[0]], tol_m)[:-1]
    if len(pts) < 3:
        pts = [(p[0] * KX, p[1] * KY) for p in ring[:-1]]
    return [[round(x / KX, 5), round(y / KY, 5)] for x, y in pts]


def centro(ring):
    a = cx = cy = 0.0
    n = len(ring)
    for i in range(n):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % n]
        c = x0 * y1 - x1 * y0
        a += c
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    if abs(a) < 1e-18:
        return sum(p[0] for p in ring) / n, sum(p[1] for p in ring) / n
    return cx / (3 * a), cy / (3 * a)


def area_m2(ring):
    a = 0.0
    n = len(ring)
    for i in range(n):
        x0, y0 = ring[i][0] * KX, ring[i][1] * KY
        x1, y1 = ring[(i + 1) % n][0] * KX, ring[(i + 1) % n][1] * KY
        a += x0 * y1 - x1 * y0
    return abs(a) / 2


def dentro(pt, g):
    def in_ring(r):
        x, y = pt
        c = False
        j = len(r) - 1
        for i in range(len(r)):
            xi, yi = r[i]
            xj, yj = r[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                c = not c
            j = i
        return c
    polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    for p in polys:
        if in_ring(p[0]) and not any(in_ring(h) for h in p[1:]):
            return True
    return False


def quartiere(pt):
    for f in nil:
        if dentro(pt, f['geometry']):
            return f['properties']['n']
    return None


# ---------------------------------------------------------------- edifici
ED = []
for f in raw:
    p = f['properties']
    anelli = [semplifica(r) for r in anelli_esterni(f['geometry'])]
    grande = max(anelli_esterni(f['geometry']), key=area_m2)
    cx, cy = centro(grande)
    q = quartiere((cx, cy))
    scheda = p['URL_ALLEG'] if p.get('URL_ALLEG') and 'nessuno' not in p['URL_ALLEG'] else ''
    ED.append({
        'i': p['ID'], 'n': titolo(p['NOME']), 'a': indirizzo(p['INDIRIZZO']),
        't': TIPI[p['TIPOLOGIA']], 'd': DANNI[p['STATO']], 'e': 1 if p['ESISTENTE'] == 'Si' else 0,
        'q': q, 'qc': p['nil'], 's': scheda, 'c': [round(cx, 5), round(cy, 5)], 'g': anelli,
        'm2': round(area_m2(grande)),
    })
ED.sort(key=lambda e: e['i'])

# ---------------------------------------------------------------- controlli
N = len(ED)
assert N == 119, N
assert sum(1 for e in ED if e['e']) == 109
assert sum(1 for e in ED if e['d'] == 2) == 10
assert all((e['d'] == 2) == (e['e'] == 0) for e in ED), 'danno e esistenza non coincidono'
assert all(e['q'] for e in ED), [e['n'] for e in ED if not e['q']]
diff = [(e['n'], e['qc'], e['q']) for e in ED if e['qc'].lower().replace('.', '').replace(' ', '') != e['q'].lower().replace('.', '').replace(' ', '')]
print('quartiere del file diverso dal nostro (confini di oggi):', len(diff))
for d in diff:
    print('   ', d)

# ---------------------------------------------------------------- conteggi
per_q = {}
for e in ED:
    o = per_q.setdefault(e['q'], [0, 0, 0])
    o[e['d']] += 1
quartieri = sorted(([k, v, sum(v)] for k, v in per_q.items()), key=lambda x: (-x[2], x[0]))
tipo_danno = {t: [sum(1 for e in ED if e['t'] == t and e['d'] == d) for d in range(3)] for t in ('privato', 'pubblico', 'religioso')}
rasi = [{'i': e['i'], 'n': e['n'], 'a': e['a'], 't': e['t'], 'q': e['q']} for e in ED if e['d'] == 2]
duomo = per_q.get('Duomo', [0, 0, 0])
print('quartieri:', [(k, s) for k, v, s in quartieri])
print('tipo x danno:', tipo_danno)

# fuori dal riquadro della mappa del centro
RIQ = {'lo0': 9.1655, 'lo1': 9.2095, 'la0': 45.4525, 'la1': 45.4800}
fuori = [{'i': e['i'], 'n': e['n'], 'a': e['a'], 'q': e['q']} for e in ED
         if not (RIQ['lo0'] <= e['c'][0] <= RIQ['lo1'] and RIQ['la0'] <= e['c'][1] <= RIQ['la1'])]
print('fuori riquadro:', [f['n'] for f in fuori])

# ---------------------------------------------------------------- meteo di Brera, 5-19 agosto 1943
meteo = []
with open(os.path.join(R, 'docs', 'il-tuo-giorno', 'data', 'temperature_brera_giornaliere_1931-2026.csv'), encoding='utf-8-sig') as fh:
    for r in csv.DictReader(fh, delimiter=';'):
        if '1943-08-05' <= r['data'] <= '1943-08-19':
            meteo.append({'data': r['data'], 'min': float(r['minima_gradi']), 'max': float(r['massima_gradi'])})
assert len(meteo) == 15
with open(os.path.join(OUT, 'meteo_agosto_1943.csv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['data', 'minima_gradi', 'massima_gradi'])
    for m in meteo:
        w.writerow([m['data'], str(m['min']).replace('.', ','), str(m['max']).replace('.', ',')])

# ---------------------------------------------------------------- palazzi (ISTAT 2011)
pal = list(csv.DictReader(open(os.path.join(R, 'docs', 'palazzi', 'data', 'nil.csv'), encoding='utf-8-sig')))
citta = json.load(open(os.path.join(R, 'docs', 'palazzi', 'data', 'riepilogo.json'), encoding='utf-8'))['citta']
quartieri_pal = []
for r in pal:
    if r['quote_affidabili_(almeno_100_edifici)'] != 'si':
        continue
    quartieri_pal.append({'n': r['nil'], 'edifici': int(r['edifici_residenziali_2011']), 'pre46': float(r['quota_prima_del_1946_pct']),
                          'colpiti': per_q.get(r['nil'], [0, 0, 0])})
for q in quartieri_pal:
    q['nc'] = sum(q['colpiti'])
with open(os.path.join(OUT, 'edifici_epoca_quartieri.csv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['quartiere', 'edifici_residenziali_2011', 'quota_costruiti_prima_del_1946_pct', 'edifici_bombardati_censiti'])
    for q in quartieri_pal:
        w.writerow([q['n'], q['edifici'], str(q['pre46']).replace('.', ','), q['nc']])
pre46_citta = citta['edifici_pre46_pct']
dopo45_citta = round(100 - pre46_citta, 1)
q_duomo = next(q for q in quartieri_pal if q['n'] == 'Duomo')
dopo45_duomo = round(100 - q_duomo['pre46'], 1)

# ---------------------------------------------------------------- storia (fatti con fonte)
COL = 'Mauro Colombo, «I bombardamenti aerei su Milano durante la II guerra mondiale» (Comune di Cinisello Balsamo, Pietre d’inciampo)'
WIK = 'Wikipedia, «Bombing of Milan in World War II»'
storia = {
    'notti': [
        {'n': 1, 'da': '1943-08-07', 'a': '1943-08-08', 'titolo': 'Tra il 7 e l’8 agosto', 'giorno_ore_piccole': '1943-08-08',
         'testo': 'Il primo attacco: bombe soprattutto incendiarie, dall’una e dieci. 600 edifici distrutti, 161 morti e 281 feriti. Colpiti il Corriere della Sera, il teatro Filodrammatici, il Fatebenefratelli, il Museo di storia naturale, il Castello, Villa Reale e Palazzo Sormani.',
         'fonte': COL},
        {'n': 2, 'da': '1943-08-12', 'a': '1943-08-13', 'titolo': 'Tra il 12 e il 13 agosto', 'giorno_ore_piccole': '1943-08-13',
         'testo': 'La più pesante: 504 aerei (321 Lancaster e 183 Halifax) per circa un’ora, con 380.000 spezzoni incendiari. Danni a Palazzo Marino, al Castello, a San Fedele, a Santa Maria delle Grazie (non al Cenacolo, protetto da sacchi di sabbia), alla Galleria e al Duomo.',
         'fonte': COL},
        {'n': 3, 'da': '1943-08-14', 'a': '1943-08-15', 'titolo': 'Tra il 14 e il 15 agosto', 'giorno_ore_piccole': '1943-08-15',
         'testo': '140 Lancaster dopo mezzanotte, guidati dagli incendi ancora accesi. Di nuovo colpiti il Castello e Palazzo Reale, il teatro Dal Verme e il teatro Verdi. In città erano rimasti in pochi.',
         'fonte': COL},
        {'n': 4, 'da': '1943-08-15', 'a': '1943-08-16', 'titolo': 'Tra il 15 e il 16 agosto', 'giorno_ore_piccole': '1943-08-16',
         'testo': 'L’ultima notte del ciclo: 199 Lancaster decollati, non tutti arrivati. Colpiti l’Archivio di Stato, il Duomo, la Rinascente (distrutta), l’Ospedale Maggiore e il teatro alla Scala, con il tetto sfondato.',
         'fonte': COL + '; ' + WIK},
    ],
    'prima_dopo': [
        {'data': '1942-10-24', 'testo': 'Attacco di giorno, 73 Lancaster: 135 morti.', 'fonte': COL},
        {'data': '1943-02-14', 'testo': 'Notte tra il 14 e il 15 febbraio: 133 morti, 7.950 senza tetto.', 'fonte': COL},
        {'data': '1944-10-20', 'testo': 'Gorla, scuola elementare: circa 614 morti, per un attacco americano.', 'fonte': COL},
    ],
    'bilancio_agosto': {'stabili_colpiti_pct': 50, 'gravemente_pct': 15, 'senza_tetto': 250000, 'sfollati': 300000, 'fonte': COL},
    'guerra': {'attacchi': 60, 'morti_min': 1200, 'morti_max': 2000, 'terzo_costruzioni': True, 'scala_riaperta': '1946-05-11', 'fonte': COL},
}

# ---------------------------------------------------------------- scrittura
riepilogo = {
    'edifici': N,
    'esistono': sum(1 for e in ED if e['e']),
    'rasi': len(rasi),
    'danno': {'danneggiato': sum(1 for e in ED if e['d'] == 0), 'grave': sum(1 for e in ED if e['d'] == 1), 'raso': len(rasi)},
    'danno_nomi': DANNO_NOME,
    'tipo_danno': tipo_danno,
    'tipo_tot': {t: sum(v) for t, v in tipo_danno.items()},
    'quartieri': [{'n': k, 'd': v, 't': s} for k, v, s in quartieri],
    'duomo': {'tot': sum(duomo), 'quota': round(100 * sum(duomo) / N, 1)},
    'rasi_elenco': rasi,
    'fuori_riquadro': fuori,
    'riquadro': RIQ,
    'meteo': meteo,
    'palazzi': {'citta_pre46': pre46_citta, 'citta_dopo45': dopo45_citta, 'duomo_pre46': q_duomo['pre46'], 'duomo_dopo45': dopo45_duomo,
                'quartieri': quartieri_pal, 'anno_dati': 2011},
    'storia': storia,
    'fonte': {'titolo': 'Edifici bombardati 1943', 'ente': 'Comune di Milano, Demanio patrimonio', 'licenza': 'CC BY 4.0',
              'url': 'https://gisportal.comune.milano.it/server/rest/services/D_Demanio_patrimonio/Edifici_bombardati_1943/MapServer/0',
              'scaricato': '2026-11-30', 'aggiornamento_dati': 'ultima rilevazione 2023 (dalla scheda del Comune)'},
}
json.dump(riepilogo, open(os.path.join(OUT, 'riepilogo.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump([{k: v for k, v in e.items() if k not in ('qc', 'm2')} for e in ED],
          open(os.path.join(OUT, 'edifici.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

CAMPI = ['id', 'nome', 'indirizzo', 'tipo', 'danno', 'esiste_ancora', 'quartiere', 'lon', 'lat', 'scheda_del_comune']
for dest in (OUT, PUL):
    with open(os.path.join(dest, 'edifici.csv'), 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter=';')
        w.writerow(CAMPI)
        for e in ED:
            w.writerow([e['i'], e['n'], e['a'], e['t'], DANNO_NOME[e['d']], 'sì' if e['e'] else 'no', e['q'],
                        str(e['c'][0]).replace('.', ','), str(e['c'][1]).replace('.', ','), e['s']])

for f in sorted(os.listdir(OUT)):
    print('%-32s %8d byte' % (f, os.path.getsize(os.path.join(OUT, f))))
print('Duomo:', duomo, round(100 * sum(duomo) / N, 1), '%  dopo il 1945 Milano', dopo45_citta, 'Duomo', dopo45_duomo)
print('Fatto.')
