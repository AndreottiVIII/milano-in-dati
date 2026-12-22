# -*- coding: utf-8 -*-
"""Prepara bozze-grafici/merci-v2/data/merci.json per la pagina «Le merci di Milano».
Uso: python -I -X utf8 merci/scripts/fai_dati.py
Legge solo file già scaricati (nessuna richiesta di rete):
  Eurostat (CC BY 4.0), in _idee/fonti_2026-12-22b/raw/eurostat/: road_go_na_rl3g e road_go_na_ru3g
    (merci caricate e scaricate per provincia NUTS 3, trasporto nazionale su strada, migliaia di t),
    demo_r_pjanaggr3 (popolazione).
  Regione Lombardia (CC0): Matrice OD2016 veicoli commerciali e pesanti (9gnt-7umh),
    in _idee/fonti_2026-12-22b/raw/lombardia_od_merci/.
  merci/raw/: zone_od2016.geojson (dati.lombardia.it tdk6-ix8r, CC0), nst07_en.tsv e eurostat_geo_en.tsv
    (elenchi dei nomi Eurostat: tipi di merce e province).
Metodo e limiti in merci/NOTE.md."""
import os, re, csv, gzip, glob, json, math

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONTI = os.path.join(R, '_idee', 'fonti_2026-12-22b', 'raw')
RAW = os.path.join(R, 'merci', 'raw')
OUT = os.path.join(R, 'bozze-grafici', 'merci-v2', 'data', 'merci.json')
MEZZO = 50.0  # km: mezzo lato del riquadro della mappa attorno al centro


def tavola(nome):
    with gzip.open(os.path.join(FONTI, 'eurostat', nome + '.tsv.gz'), 'rt', encoding='utf-8') as f:
        righe = f.read().splitlines()
    h = [x.strip() for x in righe[0].split('\t')]
    out = {}
    for l in righe[1:]:
        p = l.split('\t')
        v = {}
        for i in range(1, len(p)):
            s = p[i].strip().split(' ')[0]
            v[h[i]] = float(s) if s not in (':', '') else None
        out[tuple(p[0].split(','))] = v
    return out


def nomi_tsv(f):
    with open(os.path.join(RAW, f), encoding='utf-8') as fh:
        return dict(l.split('\t', 1) for l in fh.read().splitlines() if '\t' in l)


CAR, SCA, POP = tavola('road_go_na_rl3g'), tavola('road_go_na_ru3g'), tavola('demo_r_pjanaggr3')
ANNI = list(range(2012, 2026))
MI = 'ITC4C'
car = [CAR[('A', 'TOTAL', 'THS_T', MI)][str(a)] for a in ANNI]
sca = [SCA[('A', 'TOTAL', 'THS_T', MI)][str(a)] for a in ANNI]
pop = int(POP[('A', 'NR', 'T', 'TOTAL', MI)]['2025'])

# ---------- province d'Europa, merci scaricate 2025 ----------
geo = nomi_tsv('eurostat_geo_en.tsv')
eur = sorted(((v['2025'], k[3]) for k, v in SCA.items() if k[1] == 'TOTAL' and k[2] == 'THS_T' and len(k[3]) == 5
              and not k[3].endswith('ZZ') and v.get('2025') is not None), reverse=True)
IT_NOMI = {'ES511': 'Barcellona', 'ES300': 'Madrid', 'ES523': 'Valencia', 'CZ020': 'Boemia Centrale', 'SE232': 'Västra Götaland',
           'ES620': 'Murcia', 'FRE11': 'Nord (Lilla)', 'ES522': 'Castellón', 'NL366': 'Zona di Rotterdam', 'ITC47': 'Brescia',
           'ES618': 'Siviglia', 'ITC4C': 'Milano', 'ITH31': 'Verona', 'ITC46': 'Bergamo', 'ITC11': 'Torino', 'ITI43': 'Roma'}
posto = {c: i + 1 for i, (v, c) in enumerate(eur)}
pm = posto[MI]
paese = {'ES': 'Spagna', 'CZ': 'Cechia', 'SE': 'Svezia', 'FR': 'Francia', 'NL': 'Paesi Bassi', 'IT': 'Italia'}
prime = [[posto[c], IT_NOMI.get(c, geo.get(c, c)), round(v), c[:2], paese.get(c[:2], c[:2])] for v, c in eur[:max(pm, 12)]]
italiane = [c for v, c in eur if c.startswith('IT')]
altre = [[posto[c], IT_NOMI.get(c, geo.get(c, c)), round(SCA[('A', 'TOTAL', 'THS_T', c)]['2025']), 'IT', 'Italia']
         for c in italiane if posto[c] > pm][:4]

# ---------- tipi di merce ----------
MERCI = {'GT01': 'prodotti agricoli e pesce', 'GT02': 'carbone, petrolio greggio, gas', 'GT03': 'sabbia, ghiaia, pietre e minerali',
         'GT04': 'alimentari e bevande', 'GT05': 'tessili e pelle', 'GT06': 'legno, carta, stampa', 'GT07': 'carburanti e derivati del petrolio',
         'GT08': 'chimica, gomma, plastica', 'GT09': 'cemento, vetro, laterizi', 'GT10': 'metalli e prodotti in metallo',
         'GT11': 'macchine ed elettronica', 'GT12': 'mezzi di trasporto', 'GT13': 'mobili e altri manufatti',
         'GT14': 'rifiuti e materie da riciclo', 'GT15': 'posta e pacchi', 'GT16': 'contenitori e pallet vuoti',
         'GT17': 'traslochi e bagagli', 'GT18': 'merci miste (carichi raggruppati)', 'GT19': 'merci non identificabili',
         'GT20': 'altre merci'}
tipi = []
for g, nome in MERCI.items():
    v = SCA.get(('A', g, 'THS_T', MI))
    if not v:
        continue
    tre = [v[a] for a in ('2023', '2024', '2025') if v.get(a) is not None]
    tutti = [v[str(a)] for a in ANNI if v.get(str(a)) is not None]
    if tre:
        tipi.append({'n': nome, 'm': round(sum(tre) / len(tre)), 'anni': [v.get(a) and round(v[a]) for a in ('2023', '2024', '2025')],
                     'min': round(min(tutti)), 'max': round(max(tutti))})
tipi.sort(key=lambda t: -t['m'])

# ---------- matrice OD: chi entra nel comune ----------
righe = []
for f in sorted(glob.glob(os.path.join(FONTI, 'lombardia_od_merci', '*.csv'))):
    with open(f, encoding='utf-8') as fh:
        righe += list(csv.DictReader(fh))
milano = lambda n: n.startswith('MILANO ')
entra, nome_o, classi, interni = {}, {}, [0.0, 0.0, 0.0], 0.0
for r in righe:
    o, d = r['z_iil_o_nome'], r['z_iil_d_nome']
    v = [float(r['n1'] or 0), float(r['n2'] or 0), float(r['n3'] or 0)]
    if milano(d) and milano(o):
        interni += sum(v)
    if milano(d) and not milano(o):
        a = entra.setdefault(r['z_iil_o'], [0.0, 0.0, 0.0])
        for i in range(3):
            a[i] += v[i]
            classi[i] += v[i]
        nome_o[r['z_iil_o']] = o

# ---------- zone: forme, centro, distanza ----------
LAT0 = math.radians(45.5)


def pr(lon, lat):
    return (lon * math.cos(LAT0) * 111.32, -lat * 110.57)


def rdp(p, eps):
    if len(p) < 3:
        return p
    (x1, y1), (x2, y2) = p[0], p[-1]
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1e-9
    im, dm = 0, 0
    for i in range(1, len(p) - 1):
        d = abs(dy * p[i][0] - dx * p[i][1] + x2 * y1 - y2 * x1) / L
        if d > dm:
            im, dm = i, d
    if dm > eps:
        return rdp(p[:im + 1], eps)[:-1] + rdp(p[im:], eps)
    return [p[0], p[-1]]


PICCOLE = {'Di', 'Del', 'Della', 'Dei', 'Degli', 'Delle', 'Sul', 'Sulla', 'Al', 'Alla', 'Con', 'In', 'Ed', 'E', 'De', 'Da', 'Nel'}


def bello(s):
    # la Regione scrive l'accento con un apice rovesciato: CANTU` = Cantù, ma DE` = de' e D` = d'
    s = s.strip().lower().replace("de` ", "de' ").replace("de' ", "de' ").replace('d`', "d'")
    for a, b in (('a`', 'à'), ('e`', 'è'), ('i`', 'ì'), ('o`', 'ò'), ('u`', 'ù')):
        s = s.replace(a, b)
    s = s.replace('`', "'")
    s = re.sub(r"(?<!\bde)'$", '', s)
    s = re.sub(r"(^|[\s\-'(])(\w)", lambda m: m.group(1) + m.group(2).upper(), s)
    p = s.split(' ')
    s = ' '.join([p[0]] + [w.lower() if w in PICCOLE else w for w in p[1:]])
    s = re.sub(r" (D|Dell|Sant)'", lambda m: ' ' + ('Sant' if m.group(1) == 'Sant' else m.group(1).lower()) + "'", s).replace('Xxiii', 'XXIII')
    s = re.sub(r" (De'|Sull'|Dall'|Dell')", lambda m: ' ' + m.group(1).lower(), s).replace('Dècaprioli', "de' Caprioli")
    return s


def comuni_di(nome):
    out = []
    for p in re.split(r'\s*-\s*', nome):
        c = re.sub(r'\s+\d+$', '', p.strip())
        if c and not c.isdigit():
            c = bello(c)
            if c not in out:
                out.append(c)
    return out


with open(os.path.join(RAW, 'zone_od2016.geojson'), encoding='utf-8') as fh:
    gj = json.load(fh)
feat = []
for f in gj['features']:
    g = f['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    anelli, best, cen = [], 0, None
    for poly in polys:
        ring = [pr(*p[:2]) for p in poly[0]]
        a = cx = cy = 0
        x0, y0 = ring[0]
        for i in range(len(ring) - 1):
            xa, ya, xb, yb = ring[i][0] - x0, ring[i][1] - y0, ring[i + 1][0] - x0, ring[i + 1][1] - y0
            c = xa * yb - xb * ya
            a += c
            cx += (xa + xb) * c
            cy += (ya + yb) * c
        if a and abs(a) > best:
            best, cen = abs(a), (x0 + cx / (3 * a), y0 + cy / (3 * a))
        m = len(ring) // 2
        s = rdp(ring[:m + 1], 0.25)[:-1] + rdp(ring[m:], 0.25)
        if len(s) >= 4:
            anelli.append(s)
    feat.append((f['properties']['id_z_iil'], f['properties']['desc_zona'], anelli, cen))
centro = next(c for i, n, a, c in feat if n.startswith('MILANO 1-'))

zone = []
for zid, n, anelli, cen in feat:
    mio = milano(n)
    v = [0.0, 0.0, 0.0] if mio else entra.get(zid, [0.0, 0.0, 0.0])
    dentro = any(abs(x - centro[0]) <= MEZZO and abs(y - centro[1]) <= MEZZO for r in anelli for x, y in r)
    path = ''
    if dentro:
        for r in anelli:
            path += 'M' + 'L'.join('%.1f,%.1f' % (x - centro[0], y - centro[1]) for x, y in r) + 'Z'
    z = {'c': ['Milano'] if mio else comuni_di(n), 'v': [round(x, 1) for x in v],
         'd': round(math.hypot(cen[0] - centro[0], cen[1] - centro[1]), 1),
         'x': [round(cen[0] - centro[0], 1), round(cen[1] - centro[1], 1)]}
    if mio:
        z['mi'] = 1
    if n == '0':  # la zona senza nome a est di Milano è l'area di Linate: l'aeroporto è contato tra le partenze «senza zona»
        z['aer'] = 'Aeroporto di Linate'
    if path:
        z['p'] = path
    zone.append(z)

ids = {f[0] for f in feat}

# ---------- distanze e partenze senza zona ----------
tot = sum(classi)
fasce = [['0-10', 0, 10], ['10-20', 10, 20], ['20-30', 20, 30], ['30-40', 30, 40], ['40-50', 40, 50], ['oltre 50', 50, 9999]]
bande = []
for lab, a, b in fasce:
    dentro = [entra[i] for i, n, an, c in feat if i in entra and a <= math.hypot(c[0] - centro[0], c[1] - centro[1]) < b]
    bande.append([lab, round(sum(map(sum, dentro))), round(sum(x[2] for x in dentro))])

NOMI_EST = {'NOVARA': 'Provincia di Novara', 'm_PORTO DI GENOVA': 'Porto di Genova', 'LIGURIA': 'Liguria',
            'VENETO (RESTO)': 'Veneto, resto della regione', 'PIEMONTE (RESTO)': 'Piemonte, resto della regione',
            'AEROPORTO MALPENSA': 'Aeroporto di Malpensa', 'm_ITE VERONA': 'Interporto di Verona', 'VERONA': 'Provincia di Verona',
            'm_GALLARATE HUPAC': 'Terminal ferroviario di Gallarate', 'm_GERMANIA': 'Germania',
            'EMILIA ROMAGNA (RESTO)': 'Emilia-Romagna, resto della regione', 'm_ITE NOVARA': 'Interporto di Novara',
            'm_PORTO DI LA SPEZIA': 'Porto della Spezia', 'm_ASIA': 'Asia', 'TOSCANA': 'Toscana', 'PIACENZA': 'Provincia di Piacenza',
            'm_TI SEGRATE': 'Terminal ferroviario di Segrate', 'm_TI MELZO CONTSHIP ITALIA': 'Terminal ferroviario di Melzo',
            'ALESSANDRIA': 'Provincia di Alessandria', 'm_BENELUX': 'Belgio, Olanda, Lussemburgo',
            'm_ITE PIACENZA': 'Interporto di Piacenza', 'AEROPORTO ORIO AL SERIO': 'Aeroporto di Orio al Serio'}


def nome_est(n):
    if n in NOMI_EST:
        return NOMI_EST[n]
    s = bello(n.replace('m_', ''))
    return s


est = sorted(((sum(v), v, nome_o[k]) for k, v in entra.items() if k not in ids), reverse=True)
porte = [[nome_est(n), round(t), round(v[0]), round(v[1]), round(v[2])] for t, v, n in est if round(t) > 0]
fuori = sum(t for t, v, n in est)
bande.append(['da fuori', round(fuori), round(sum(v[2] for t, v, n in est))])

entro40 = sum(sum(entra[i]) for i, n, an, c in feat if i in entra and math.hypot(c[0] - centro[0], c[1] - centro[1]) < 40)

out = {'anni': ANNI, 'car': [round(x) for x in car], 'sca': [round(x) for x in sca], 'pop': pop,
       'eu_n': len(eur), 'eu_posto': pm, 'it_posto': italiane.index(MI) + 1, 'eu': prime, 'it': altre,
       'tipi': tipi, 'tot': round(tot), 'classi': [round(c) for c in classi], 'interni': round(interni),
       'entro40': round(entro40), 'fuori': round(fuori), 'bande': bande, 'porte': porte, 'zone': zone, 'mezzo': MEZZO}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
with open(OUT, 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(s)
print('merci.json', len(s.encode('utf-8')), 'byte')
print('tot', out['tot'], 'classi', out['classi'], 'interni Milano', out['interni'], 'entro 40', out['entro40'], '%.1f%%' % (100 * entro40 / tot))
print('bande', bande)
print('porte', porte[:12])
print('EU', pm, 'di', len(eur), 'IT', out['it_posto'], prime, altre)
print('scaricate 2025', sca[-1], 'al giorno', sca[-1] * 1000 / 365, 'a testa', sca[-1] * 1000 / pop, 'pop', pop)
print('tipi', [(t['n'], t['m'], t['anni']) for t in tipi[:5]])
print('zone', len(zone), 'nel riquadro', sum('p' in z for z in zone), 'con zero', sum(sum(z['v']) == 0 and 'mi' not in z for z in zone))
print([z['c'] for z in sorted(zone, key=lambda z: -sum(z['v']))[:8]])
print([z['c'] for z in zone if any("'" in c or 'à' in c for c in z['c'])][:8])
