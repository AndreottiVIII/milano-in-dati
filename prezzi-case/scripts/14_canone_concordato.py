r"""Canone concordato: le 5 zone dell'accordo locale del 27/7/2023 (Comune di Milano), i valori minimi e massimi, e il confronto
con le stime OMI e con i contratti registrati.
Entrate:
  _esplorazione\dati_nuovi\comune_canone_concordato_2023\allegato2_canoni_zona.csv   Allegato 2, trascritto e ricontrollato a mano
        (euro al m2 all'anno; ultima colonna: canone mensile massimo di una stanza, art. 7.2)
  _esplorazione\dati_nuovi\comune_canone_concordato_2023\allegati_1_2_immagine_da_davide.webp   Allegato 1 (mappa delle zone), SOLO IMMAGINE
  docs\alberi\data\nil.geojson            i 88 quartieri (NIL) del Comune
  docs\prezzi-case\data\zone.geojson, zone_ultimo_semestre.csv    le 42 zone OMI e le loro quotazioni (1° semestre 2026)
  docs\prezzi-case\data\locazioni_pagina.json   contratti registrati 2025 (Agenzia delle Entrate)
Metodo dell'assegnazione dei quartieri alle zone (A VISTA, da un'immagine non georeferenziata):
  1. i pixel dell'immagine con un colore saturo sono classificati per tonalità: giallo = zona 1, magenta = 2, viola = 3, azzurro = 4, verde = 5;
     le strade e i testi (pochi pixel) vengono tolti tenendo solo la macchia più grande;
  2. la macchia colorata coincide col territorio del Comune: l'immagine è posizionata sulla carta facendo combaciare la macchia
     (riempita) con l'unione dei 88 quartieri, con una piccola ricerca di scala e spostamento che massimizza la sovrapposizione
     (proiezione Web Mercator, come le carte a tasselli su cui è disegnata);
  3. per ogni quartiere (e per ogni zona OMI) si contano i pixel colorati dentro il suo contorno: la zona del concordato è quella
     più frequente; si scrive anche la quota (se meno del 70% il quartiere è «a cavallo» tra due zone).
  Limiti: l'immagine è piccola (640 x 814 punti, circa 40 m per punto) e il posizionamento è approssimato; i confini veri sono
  nella mappa e nell'elenco delle vie dell'Allegato 1 del Comune, che non abbiamo.
Uscite NUOVE in docs\prezzi-case\data\:
  canone_concordato_zone.csv          Allegato 2 (valori per zona e fascia)
  canone_concordato_nil.csv           zona assegnata a ciascun quartiere, con la quota di pixel
  canone_concordato_omi.csv           zona del concordato assegnata a ciascuna zona OMI + affitto di mercato OMI
  nil_zone_concordato.geojson         contorni dei quartieri con la zona (per la mappa della pagina)
  canone_concordato_pagina.json       numeri del capitolo
Uso: python -I -X utf8 14_canone_concordato.py <cartella milano-in-dati>
"""
import sys, os, csv, json, math
import numpy as np
from PIL import Image, ImageDraw
import matplotlib.colors as mc
from scipy import ndimage as ndi
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

R = sys.argv[1]
CC = os.path.join(R, '_esplorazione', 'dati_nuovi', 'comune_canone_concordato_2023')
OUT = os.path.join(R, 'docs', 'prezzi-case', 'data')

# ---------------- 1. Allegato 2 ----------------
righe = list(csv.DictReader(open(os.path.join(CC, 'allegato2_canoni_zona.csv'), encoding='utf-8')))
assert [r['zona'] for r in righe] == ['1', '2', '3', '4', '5']
ZONE = []
for r in righe:
    v = {k: (int(x) if x != '' else None) for k, x in r.items()}
    # controlli: le tre fasce sono consecutive e crescenti
    assert v['fascia1_min'] < v['fascia1_max'] < v['fascia2_min'] < v['fascia2_max'] < v['fascia3_min'] < v['fascia3_max']
    assert v['fascia2_min'] == v['fascia1_max'] + 1 and v['fascia3_min'] == v['fascia2_max'] + 1
    ZONE.append({'zona': v['zona'], 'min': v['fascia1_min'], 'max': v['fascia3_max'],
                 'fasce': [[v['fascia1_min'], v['fascia1_max']], [v['fascia2_min'], v['fascia2_max']], [v['fascia3_min'], v['fascia3_max']]],
                 'max_mese': round(v['fascia3_max'] / 12, 2), 'stanza_mese': v['stanza_eur_mese']})
# controllo con il riepilogo del depliant del Comune (minimo e massimo per zona): 100-310, 70-180, 60-170, 55-160, 50-130
assert [(z['min'], z['max']) for z in ZONE] == [(100, 310), (70, 180), (60, 170), (55, 160), (50, 130)]
with open(os.path.join(OUT, 'canone_concordato_zone.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['zona', 'fascia1_min', 'fascia1_max', 'fascia2_min', 'fascia2_max', 'fascia3_min', 'fascia3_max',
                'massimo_al_mese_eur_m2', 'stanza_eur_mese', 'unita'])
    for z in ZONE:
        f_ = z['fasce']
        w.writerow([z['zona'], f_[0][0], f_[0][1], f_[1][0], f_[1][1], f_[2][0], f_[2][1], z['max_mese'], z['stanza_mese'] or '',
                    'euro al m2 all\'anno (stanza: euro al mese)'])

# ---------------- 2. immagine: classi di colore ----------------
im = Image.open(os.path.join(CC, 'allegati_1_2_immagine_da_davide.webp')).convert('RGB')
W_, H_ = im.size
hsv = mc.rgb_to_hsv(np.array(im).astype(float) / 255)
hh, ss = hsv[..., 0] * 360, hsv[..., 1]
sat = ss > 0.22
cls = np.zeros(hh.shape, np.uint8)
cls[sat & (hh >= 35) & (hh < 75)] = 1
cls[sat & ((hh >= 320) | (hh < 20))] = 2
cls[sat & (hh >= 235) & (hh < 300)] = 3
cls[sat & (hh >= 185) & (hh < 235)] = 4
cls[sat & (hh >= 140) & (hh < 185)] = 5
cls[:335, :] = 0                     # sopra la mappa c'è il testo dell'accordo
m = cls > 0
op = ndi.binary_opening(m, structure=np.ones((3, 3)), iterations=3)   # toglie strade e testi sottili
lab, n = ndi.label(op)
k = 1 + int(np.argmax(ndi.sum(op, lab, range(1, n + 1))))
macchia = ndi.binary_fill_holes(ndi.binary_closing(lab == k, structure=np.ones((3, 3)), iterations=4))
cls = np.where(ndi.binary_dilation(macchia, iterations=2), cls, 0).astype(np.uint8)
print('pixel colorati per zona 1-5:', [int((cls == z).sum()) for z in range(1, 6)])

# ---------------- 3. posizionamento sulla carta ----------------
nil = json.load(open(os.path.join(R, 'docs', 'alberi', 'data', 'nil.geojson'), encoding='utf-8'))
nil_geom = [shape(f['geometry']) for f in nil['features']]
U = unary_union(nil_geom)
lo0, la0, lo1, la1 = U.bounds

def merc(lat):
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))

X0, X1, Y0, Y1 = math.radians(lo0), math.radians(lo1), merc(la0), merc(la1)
ys, xs = np.nonzero(macchia)
bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
S = 4  # la maschera di ogni poligono è disegnata a 4 volte la risoluzione dell'immagine

def contorni(g):
    return [g] if g.geom_type == 'Polygon' else list(g.geoms)

def maschera(g, T, scala=1):
    """raster di un poligono (con i buchi) con la trasformazione T(lon, lat) -> pixel"""
    img = Image.new('1', (W_ * scala, H_ * scala), 0)
    d = ImageDraw.Draw(img)
    for p in contorni(g):
        d.polygon([(T(*c)[0] * scala, T(*c)[1] * scala) for c in p.exterior.coords], fill=1)
        for hole in p.interiors:
            d.polygon([(T(*c)[0] * scala, T(*c)[1] * scala) for c in hole.coords], fill=0)
    return np.array(img)

def trasf(sx, sy, dx, dy):
    return lambda lon, lat: (bx0 + dx + (math.radians(lon) - X0) * sx, by1 + dy - (merc(lat) - Y0) * sy)

sx0 = (bx1 - bx0) / (X1 - X0)
sy0 = (by1 - by0) / (Y1 - Y0)
best = (-1, None)
def prova(fs, fy, dx, dy):
    global best
    mk = maschera(U, trasf(sx0 * fs, sy0 * fy, dx, dy))
    iou = (mk & macchia).sum() / (mk | macchia).sum()
    if iou > best[0]:
        best = (iou, (fs, fy, dx, dy))
# ricerca a due passi: prima larga, poi stretta attorno al migliore
for fs in (0.96, 1.0, 1.04, 1.08, 1.12):
    for fy in (0.96, 1.0, 1.04):
        for dx in range(-16, 9, 4):
            for dy in range(-8, 9, 4):
                prova(fs, fy, dx, dy)
c = best[1]
for fs in np.arange(c[0] - 0.02, c[0] + 0.0201, 0.01):
    for fy in np.arange(c[1] - 0.02, c[1] + 0.0201, 0.01):
        for dx in range(c[2] - 3, c[2] + 4):
            for dy in range(c[3] - 3, c[3] + 4):
                prova(round(float(fs), 3), round(float(fy), 3), dx, dy)
print('sovrapposizione migliore (IoU)', round(best[0], 3), 'parametri', best[1], '; rapporto delle scale x/y', round(best[1][0] * sx0 / (best[1][1] * sy0), 3))
fs, fy, dx, dy = best[1]
T = trasf(sx0 * fs, sy0 * fy, dx, dy)
IOU = best[0]
assert IOU > 0.85, IOU

# ---------------- 4. quartieri -> zone ----------------
cls_big = np.kron(cls, np.ones((S, S), np.uint8))

def conta(g):
    mk = maschera(g, T, S)
    v = cls_big[mk]
    return [int((v == z).sum()) for z in range(1, 6)]

def decidi(c):
    tot = sum(c)
    if tot == 0:
        return None, 0, 0
    z = int(np.argmax(c)) + 1
    return z, c[z - 1] / tot, tot

righe_nil = []
for f, g in zip(nil['features'], nil_geom):
    c = conta(g)
    z, q, tot = decidi(c)
    righe_nil.append({'i': f['properties']['i'], 'nome': f['properties']['n'], 'zona': z, 'quota': q, 'pixel': tot,
                      'conti': c, 'km2': f['properties']['km2']})
assert all(r['zona'] for r in righe_nil)
with open(os.path.join(OUT, 'canone_concordato_nil.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['nil', 'quartiere', 'zona_concordato', 'quota_pixel_zona_pct', 'a_cavallo', 'pixel_zona1', 'pixel_zona2',
                'pixel_zona3', 'pixel_zona4', 'pixel_zona5'])
    for r in righe_nil:
        w.writerow([r['i'], r['nome'], r['zona'], round(100 * r['quota']), 'si' if round(100 * r['quota']) < 70 else 'no'] + r['conti'])

feats = []
for f, r, g in zip(nil['features'], righe_nil, nil_geom):
    gs = g.simplify(0.00008, preserve_topology=True)
    gm = mapping(gs)

    def arr(c):
        if isinstance(c[0], (int, float)):
            return [round(c[0], 5), round(c[1], 5)]
        return [arr(x) for x in c]
    feats.append({'type': 'Feature', 'properties': {'i': r['i'], 'n': r['nome'], 'z': r['zona'], 'q': round(100 * r['quota']), 'k': round(r['km2'], 2)},
                  'geometry': {'type': gm['type'], 'coordinates': arr(gm['coordinates'])}})
json.dump({'type': 'FeatureCollection', 'features': feats}, open(os.path.join(OUT, 'nil_zone_concordato.geojson'), 'w', encoding='utf-8'),
          ensure_ascii=False, separators=(',', ':'))

# ---------------- 5. zone OMI -> zone del concordato ----------------
omi_geo = json.load(open(os.path.join(OUT, 'zone.geojson'), encoding='utf-8'))
omi_val = {r['zona']: r for r in csv.DictReader(open(os.path.join(OUT, 'zone_ultimo_semestre.csv'), encoding='utf-8'))}

def poligono_pari_dispari(geom):
    """gli anelli di una zona OMI sono spesso pezzi staccati, non buchi: regola pari/dispari (vedi NOTE.md, fase 1)"""
    anelli = geom['coordinates'] if geom['type'] == 'Polygon' else [a for p in geom['coordinates'] for a in p]
    out = None
    for a in anelli:
        p = shape({'type': 'Polygon', 'coordinates': [a]}).buffer(0)
        out = p if out is None else out.symmetric_difference(p)
    return out

righe_omi = []
for f in omi_geo['features']:
    zid = f['properties']['zona']
    g = poligono_pari_dispari(f['geometry'])
    z, q, tot = decidi(conta(g))
    v = omi_val[zid]
    righe_omi.append({'zona_omi': zid, 'nome': f['properties']['nome_breve'], 'fascia': f['properties']['fascia'], 'z': z, 'quota': q,
                      'loc_min': float(v['loc_min']), 'loc_max': float(v['loc_max']), 'loc_centro': float(v['loc_centro'])})
assert all(r['z'] for r in righe_omi) and len(righe_omi) == 42
with open(os.path.join(OUT, 'canone_concordato_omi.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['zona_omi', 'nome', 'zona_concordato', 'quota_pixel_zona_pct', 'affitto_omi_min_eur_m2_mese', 'affitto_omi_max_eur_m2_mese',
                'affitto_omi_centro_eur_m2_mese', 'affitto_omi_centro_eur_m2_anno'])
    for r in righe_omi:
        w.writerow([r['zona_omi'], r['nome'], r['z'], round(100 * r['quota']), r['loc_min'], r['loc_max'], r['loc_centro'], round(r['loc_centro'] * 12, 1)])

# ---------------- 6. confronto per zona ----------------
LOC = json.load(open(os.path.join(OUT, 'locazioni_pagina.json'), encoding='utf-8'))
tipi = {t['segmento']: t for t in LOC['milano_tipi_2025']}
tot = LOC['milano_tutti_2025']['abitazioni']
conc_n = tipi['AGE_L']['abitazioni'] + tipi['AGE_T']['abitazioni']
per_zona = []
for z in ZONE:
    zi = int(z['zona'])
    nq = [r for r in righe_nil if r['zona'] == zi]
    oz = [r for r in righe_omi if r['z'] == zi]
    anno = sorted(r['loc_centro'] * 12 for r in oz)
    per_zona.append({
        'zona': zi, 'min': z['min'], 'max': z['max'], 'fasce': z['fasce'], 'stanza_mese': z['stanza_mese'],
        'n_nil': len(nq), 'nil': [r['nome'] for r in nq],
        'n_omi': len(oz),
        'omi_mediana': round(float(np.median(anno)), 1) if anno else None,
        'omi_min': round(anno[0], 1) if anno else None, 'omi_max': round(anno[-1], 1) if anno else None,
        'omi_sopra_massimo': sum(1 for a in anno if a > z['max']),
        'omi_sotto_minimo': sum(1 for a in anno if a < z['min'])})
tutte = sorted(r['loc_centro'] * 12 for r in righe_omi)
pagina = {
    'fonte': 'Comune di Milano, Accordo locale per la città metropolitana di Milano, 27 luglio 2023, con le integrazioni del 20 settembre 2023 (Allegato 2: valori di riferimento minimi e massimi per zona urbana omogenea; Allegato 1: mappa delle zone)',
    'zone': per_zona,
    'contratti_2025': {
        'concordato_lungo': {'abitazioni': tipi['AGE_L']['abitazioni'], 'canone_m2_anno': tipi['AGE_L']['canone_m2_anno']},
        'concordato_transitorio': {'abitazioni': tipi['AGE_T']['abitazioni'], 'canone_m2_anno': tipi['AGE_T']['canone_m2_anno']},
        'libero_lungo': {'abitazioni': tipi['ORD_L']['abitazioni'], 'canone_m2_anno': tipi['ORD_L']['canone_m2_anno']},
        'concordati_totale': conc_n, 'contratti_totale': tot, 'quota_concordati': conc_n / tot,
        'concordato_su_libero': tipi['AGE_L']['canone_m2_anno'] / tipi['ORD_L']['canone_m2_anno'] - 1},
    'omi_tutte_mediana_anno': round(float(np.median(tutte)), 1),
    'omi_zone_sopra_130': sum(1 for a in tutte if a > 130), 'omi_zone_totale': len(tutte),
    'omi_zone': [{'id': r['zona_omi'], 'nome': r['nome'], 'z': r['z'], 'q': round(100 * r['quota']), 'a': round(r['loc_centro'] * 12, 1)} for r in righe_omi],
    'quartieri_a_cavallo': [r['nome'] for r in righe_nil if round(100 * r['quota']) < 70],
    'sovrapposizione_immagine': round(float(IOU), 3),
    'semestre_omi': '2026/1'}
json.dump(pagina, open(os.path.join(OUT, 'canone_concordato_pagina.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

print('\nZona | quartieri | zone OMI | OMI mediana/min/max (eur m2 anno) | sopra il massimo | concordato min-max')
for p in per_zona:
    print(p['zona'], p['n_nil'], p['n_omi'], p['omi_mediana'], p['omi_min'], p['omi_max'], p['omi_sopra_massimo'], '/', p['n_omi'], '|', p['min'], p['max'])
print('quartieri a cavallo (<70%):', len(pagina['quartieri_a_cavallo']), pagina['quartieri_a_cavallo'])
print('OMI: mediana %.1f, zone sopra 130: %d su %d' % (pagina['omi_tutte_mediana_anno'], pagina['omi_zone_sopra_130'], len(tutte)))
print('concordati %d su %d = %.1f%%; concordato lungo %.1f contro libero lungo %.1f (%+.1f%%)' % (
    conc_n, tot, 100 * conc_n / tot, tipi['AGE_L']['canone_m2_anno'], tipi['ORD_L']['canone_m2_anno'], 100 * pagina['contratti_2025']['concordato_su_libero']))
