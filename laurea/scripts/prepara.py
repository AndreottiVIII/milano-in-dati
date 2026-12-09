"""Prepara i dati della pagina "Quanto vale una laurea a Milano".
FONTE: ISTAT, registro RACLI (retribuzioni lorde orarie dei dipendenti del settore privato non agricolo), dataflow 533_957_DF_DCSC_RACLI_*, licenza CC BY 4.0.
  - RACLI_11: per titolo di studio, province (file nello scarico di dicembre 2026 per Milano, Lombardia, Italia e 9 province; file con TUTTE le province scaricato con scarica_province.py)
  - RACLI_3: Italia, per sesso, titolo di studio e settore (solo mediana)
  - RACLI_8 e RACLI_9: Milano, Lombardia, Italia per sesso e per eta'
  - Indice dei prezzi al consumo (generale, medie annue, base 2005=100): dalla pagina Costo della vita (ISTAT, pubblicato dal Comune di Milano)
  - Confini delle province: ISTAT, limiti amministrativi generalizzati 1/1/2026 (CC BY 4.0), semplificati.
VOCI DELLA TABELLA (codelist ISTAT CL_TIPO_DATO7):
  HOUWAG_ENTEMP_MED_MI  = retribuzione lorda oraria per ora retribuita, in euro, MEDIANA  <- QUELLA USATA come "paga tipica"
  HOUWAG_ENTEMP_AV_MI   = stessa cosa, MEDIA (tirata su dai pochi stipendi molto alti: Milano laureati 28,01 contro mediana 19,84)
  HOUWAG_ENTEMP_FIRD_MI = primo decile (il 10% che prende meno)   HOUWAG_ENTEMP_NIND_MI = nono decile (soglia del 10% che prende di piu')
TITOLO (CL_TITOLO_STUDIO): 11 = laurea e post-laurea; 7 = diploma (2-3 anni e maturita'); 13 = nessun titolo, licenza elementare e media; 99 = totale.
Uso: python -I -X utf8 laurea/scripts/prepara.py"""
import csv, json, os, re, statistics, sys
import xml.etree.ElementTree as ET
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # .../laurea
P = os.path.dirname(R)                                                    # radice progetto
RAW = os.path.join(R, 'raw')
OUT = os.path.join(P, 'bozze-grafici', 'laurea-v2', 'data')
os.makedirs(OUT, exist_ok=True)
SHP = os.path.join(P, 'hinterland', 'toponimi', 'raw', 'istat_confini', 'x', 'ProvCM01012026_g', 'ProvCM01012026_g_WGS84.shp')

def leggi(f):
    return list(csv.DictReader(open(os.path.join(RAW, f), encoding='utf8')))

def num(x):
    return float(x)

# ---- nomi dei territori
names = {}
for e in ET.parse(os.path.join(RAW, '_codelist_CL_ITTER107.xml')).iter():
    if e.tag.endswith('}Code'):
        for c in e:
            if c.tag.endswith('}Name') and c.get('{http://www.w3.org/XML/1998/namespace}lang') == 'it':
                names[e.get('id')] = c.text
names['IT'] = 'Italia'
names['ITD10'] = 'Bolzano'
names['ITC20'] = "Valle d'Aosta"
names['ITF65'] = 'Reggio Calabria'
names['IT108'] = 'Monza e Brianza'
names['ITD53'] = "Reggio Emilia"

# ---- 1. titolo di studio x provincia (tutte, solo mediana)
TT = {'11': 'laurea', '7': 'diploma', '13': 'media'}
M = {}   # (area, titolo, anno) -> mediana
for r in leggi('RACLI_11_tutte_province_mediana.csv'):
    if r['SEX'] == '9' and r['AGE'] == 'TOTAL' and r['EDU_LEV_HIGHEST'] in TT:
        M[(r['REF_AREA'], TT[r['EDU_LEV_HIGHEST']], int(r['TIME_PERIOD']))] = num(r['OBS_VALUE'])
prov = sorted({k[0] for k in M if len(k[0]) == 5 and all((k[0], t, 2023) in M for t in TT.values())})
assert len(prov) == 107, len(prov)
righe = []
for a in prov:
    la, di, me = M[(a, 'laurea', 2023)], M[(a, 'diploma', 2023)], M[(a, 'media', 2023)]
    righe.append({'c': a, 'n': names[a], 'laurea': la, 'diploma': di, 'media': me, 'premio': round((la / me - 1) * 100, 1)})
for k in ('premio', 'laurea', 'media'):
    for i, x in enumerate(sorted(righe, key=lambda x: -x[k])):
        x['r_' + k] = i + 1
# classi del premio: 5 classi con conteggi simili (quantili sui 107)
ps = sorted(x['premio'] for x in righe)
tagli = [round(ps[int(len(ps) * q / 5)], 0) for q in (1, 2, 3, 4)]
for x in righe:
    x['cl'] = sum(1 for t in tagli if x['premio'] >= t)
cnt = [sum(1 for x in righe if x['cl'] == i) for i in range(5)]
print('tagli premio', tagli, 'conteggi', cnt)
json.dump({'anno': 2023, 'tagli': tagli, 'conteggi': cnt, 'province': righe,
           'mediana_premio_province': round(statistics.median(ps), 1)}, open(os.path.join(OUT, 'province.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))

# ---- 2. dettaglio (decili, media) per Milano, Italia, Lombardia e 9 province
STAT = {'HOUWAG_ENTEMP_FIRD_MI': 'd1', 'HOUWAG_ENTEMP_MED_MI': 'med', 'HOUWAG_ENTEMP_AV_MI': 'media', 'HOUWAG_ENTEMP_NIND_MI': 'd9'}
TT4 = dict(TT, **{'99': 'tutti'})
DET = {}
for f in ('533_957_DF_DCSC_RACLI_11__4terr_015146.csv', '533_957_DF_DCSC_RACLI_11__15terr_058091.csv'):
    for r in leggi(f):
        a, t, y, s = r['REF_AREA'], TT4[r['EDU_LEV_HIGHEST']], int(r['TIME_PERIOD']), STAT[r['DATA_TYPE']]
        DET.setdefault(a, {}).setdefault(t, {}).setdefault(y, {})[s] = num(r['OBS_VALUE'])
# controllo: la mediana del file con tutte le province coincide con quella del file di dettaglio
for a in DET:
    for t in TT.values():
        for y in range(2014, 2024):
            assert abs(DET[a][t][y]['med'] - M[(a, t, y)]) < 1e-9, (a, t, y)
ordine = ['ITC45', 'IT', 'ITC4', 'ITE43', 'ITC11', 'ITF33', 'ITD55', 'ITE14', 'ITC33', 'IT108', 'ITC46', 'ITC47']
det = {a: {'n': names[a], 't': {t: {str(y): v for y, v in DET[a][t].items() if y in (2014, 2023)} for t in DET[a]}} for a in ordine}
json.dump({'ordine': ordine, 'aree': det}, open(os.path.join(OUT, 'titoli.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))

# ---- 3. nel tempo: premio (Milano, Italia, Roma, Torino) e paga in euro di oggi (Milano)
idx = {}
for r in csv.DictReader(open(os.path.join(RAW, 'costo_vita_indici_annui_2005_100.csv'), encoding='utf8'), delimiter=';'):
    idx[int(r['anno'])] = {'milano': float(r['generale_milano']), 'italia': float(r['generale_italia'])}
anni = list(range(2014, 2024))
premio = {a: [round((DET[a]['laurea'][y]['med'] / DET[a]['media'][y]['med'] - 1) * 100, 1) for y in anni] for a in ('ITC45', 'IT', 'ITE43', 'ITC11')}
reale = {}
for t in TT.values():
    nom = [DET['ITC45'][t][y]['med'] for y in anni]
    rea = [round(v * idx[2023]['milano'] / idx[y]['milano'], 2) for v, y in zip(nom, anni)]
    reale[t] = {'nominale': nom, 'oggi': rea, 'var_nom': round((nom[-1] / nom[0] - 1) * 100, 1), 'var_oggi': round((rea[-1] / rea[0] - 1) * 100, 1)}
json.dump({'anni': anni, 'premio': premio, 'nomi': {a: names[a] for a in premio},
           'indice_milano': [idx[y]['milano'] for y in anni], 'indice_italia': [idx[y]['italia'] for y in anni], 'reale_milano': reale},
          open(os.path.join(OUT, 'tempo.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))

# ---- 4. Italia: sesso x titolo; settori
S = {}
SETT = {}
for r in leggi('533_957_DF_DCSC_RACLI_3__4terr_015146.csv'):
    if r['CONTARCTUAL_OCCUPATION'] != '99' or r['EMPLOYESS_CLASS'] != 'TOTAL' or r['EDU_LEV_HIGHEST'] not in TT4:
        continue
    t, y, v = TT4[r['EDU_LEV_HIGHEST']], int(r['TIME_PERIOD']), num(r['OBS_VALUE'])
    if r['ECON_ACTIVITY_NACE_2007'] == '0010':
        S.setdefault(str({'1': 'uomini', '2': 'donne', '9': 'tutti'}[r['SEX']]), {}).setdefault(t, {})[y] = v
    elif r['SEX'] == '9' and y == 2023 and len(r['ECON_ACTIVITY_NACE_2007']) == 1:
        SETT.setdefault(r['ECON_ACTIVITY_NACE_2007'], {})[t] = v
NOMI_SETT = {'B': 'Miniere e cave', 'C': 'Fabbriche (manifatturiero)', 'D': 'Energia elettrica e gas', 'E': 'Acqua e rifiuti', 'F': 'Costruzioni',
             'G': 'Commercio', 'H': 'Trasporti e magazzini', 'I': 'Alberghi e ristoranti', 'J': 'Informatica e comunicazione', 'K': 'Banche e assicurazioni',
             'L': 'Immobiliare', 'M': 'Studi professionali e consulenza', 'N': 'Servizi alle imprese', 'P': 'Istruzione (privata)', 'Q': 'Sanità e assistenza (private)',
             'R': 'Arte, sport, intrattenimento', 'S': 'Altri servizi alla persona'}
sett = []
for k, v in SETT.items():
    if all(t in v for t in TT.values()) and k in NOMI_SETT:
        sett.append({'k': k, 'n': NOMI_SETT[k], 'laurea': v['laurea'], 'diploma': v['diploma'], 'media': v['media'], 'diff': round(v['laurea'] - v['media'], 2)})
sett.sort(key=lambda x: -x['diff'])
sesso = {s: {t: {str(y): S[s][t][y] for y in (2014, 2023)} for t in ('laurea', 'diploma', 'media', 'tutti')} for s in S}
# Milano, Lombardia, Italia per sesso e eta' (tutti i titoli)
sx, et = {}, {}
for r in leggi('533_957_DF_DCSC_RACLI_8__4terr_015146.csv'):
    if r['TIME_PERIOD'] == '2023' and r['DATA_TYPE'].endswith('MED_MI'):
        sx.setdefault(names[r['REF_AREA']], {})[{'1': 'uomini', '2': 'donne', '9': 'tutti'}[r['SEX']]] = num(r['OBS_VALUE'])
for r in leggi('533_957_DF_DCSC_RACLI_9__4terr_015146.csv'):
    if r['TIME_PERIOD'] == '2023' and r['DATA_TYPE'].endswith('MED_MI'):
        et.setdefault(names[r['REF_AREA']], {})[r['AGE']] = num(r['OBS_VALUE'])
json.dump({'sesso_italia': sesso, 'settori_italia': sett, 'sesso_aree': sx, 'eta_aree': et}, open(os.path.join(OUT, 'dentro.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))

# ---- 5. confini delle province (ISTAT 2026, semplificati; Sardegna riunita nelle province in vigore nel 2023)
import shapefile
from pyproj import Transformer
from shapely.geometry import shape as shp_shape, mapping
from shapely.ops import unary_union
import shapely
sf = shapefile.Reader(SHP, encoding='utf8')
tr = Transformer.from_crs('EPSG:32632', 'EPSG:4326', always_xy=True)
def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower().replace('à', 'a').replace('è', 'e').replace('ì', 'i').replace('ò', 'o').replace('ù', 'u').replace('é', 'e'))
geo = {}
for rec, sh in zip(sf.records(), sf.shapes()):
    geo.setdefault(rec['DEN_UTS'], []).append(shp_shape(sh.__geo_interface__))
geoN = {norm(k): unary_union(v) for k, v in geo.items()}
def trova(a):
    n = norm(names[a])
    if a == 'ITG25': return unary_union([geoN[norm('Sassari')], geoN[norm('Gallura Nord-Est Sardegna')]])
    if a == 'ITG26': return unary_union([geoN[norm('Nuoro')], geoN[norm('Ogliastra')]])
    if a == 'ITG27': return geoN[norm('Cagliari')]
    if a == 'ITG28': return geoN[norm('Oristano')]
    if a == 'IT111': return unary_union([geoN[norm('Medio Campidano')], geoN[norm('Sulcis Iglesiente')]])
    if a == 'ITC20': return geoN[norm("Valle d'Aosta/Vallée d'Aoste")]
    if a == 'ITD10': return geoN[norm('Bolzano/Bozen')]
    if a == 'ITF65': return geoN[norm('Reggio Calabria')]
    if a == 'ITD53': return geoN[norm('Reggio nell\'Emilia')]
    if a == 'IT108': return geoN[norm('Monza e della Brianza')]
    for k in (n, norm(names[a].split('/')[0]), norm(names[a].split(' / ')[0])):
        if k in geoN: return geoN[k]
    raise KeyError(a + ' ' + names[a])
feats = []
for x in righe:
    g = trova(x['c']).simplify(1200, preserve_topology=True)
    g = shapely.transform(g, lambda c: __import__('numpy').column_stack(tr.transform(c[:, 0], c[:, 1])))
    m = mapping(g)
    def rnd(c):
        return [rnd(i) for i in c] if isinstance(c[0], (list, tuple)) else [round(c[0], 3), round(c[1], 3)]
    feats.append({'type': 'Feature', 'properties': {'c': x['c'], 'n': x['n']}, 'geometry': {'type': m['type'], 'coordinates': rnd(m['coordinates'])}})
fp = os.path.join(OUT, 'province.geojson')
json.dump({'type': 'FeatureCollection', 'features': feats}, open(fp, 'w', encoding='utf8'), separators=(',', ':'))
print('province.geojson', os.path.getsize(fp), 'byte', len(feats), 'poligoni')

# ---- 6. numeri della pagina (tutto calcolato)
mi, it = DET['ITC45'], DET['IT']
ri = {x['c']: x for x in righe}
riep = {
    'anno': 2023,
    'laurea_mi': mi['laurea'][2023]['med'], 'laurea_it': it['laurea'][2023]['med'],
    'media_mi': mi['media'][2023]['med'], 'media_it': it['media'][2023]['med'],
    'diploma_mi': mi['diploma'][2023]['med'], 'diploma_it': it['diploma'][2023]['med'],
    'premio_mi': ri['ITC45']['premio'], 'premio_it': round((it['laurea'][2023]['med'] / it['media'][2023]['med'] - 1) * 100, 1),
    'rank_premio_mi': ri['ITC45']['r_premio'], 'rank_laurea_mi': ri['ITC45']['r_laurea'], 'rank_media_mi': ri['ITC45']['r_media'], 'n_province': len(righe),
    'seconda_premio': [x['n'] for x in sorted(righe, key=lambda x: -x['premio'])[1:2]][0], 'seconda_premio_v': sorted(righe, key=lambda x: -x['premio'])[1]['premio'],
    'd9_laurea_mi': mi['laurea'][2023]['d9'], 'd9_laurea_it': it['laurea'][2023]['d9'],
    'media_aritm_laurea_mi': mi['laurea'][2023]['media'], 'media_aritm_media_mi': mi['media'][2023]['media'],
    'premio_media_aritm_mi': round((mi['laurea'][2023]['media'] / mi['media'][2023]['media'] - 1) * 100, 1),
    'donne_vs_uomini_laurea': round((S['donne']['laurea'][2023] / S['uomini']['laurea'][2023] - 1) * 100, 1),
    'donne_vs_uomini_media': round((S['donne']['media'][2023] / S['uomini']['media'][2023] - 1) * 100, 1),
    'donne_vs_uomini_diploma': round((S['donne']['diploma'][2023] / S['uomini']['diploma'][2023] - 1) * 100, 1),
    'reale_laurea': reale['laurea']['var_oggi'], 'reale_diploma': reale['diploma']['var_oggi'], 'reale_media': reale['media']['var_oggi'],
    'nom_laurea': reale['laurea']['var_nom'], 'prezzi_mi': round((idx[2023]['milano'] / idx[2014]['milano'] - 1) * 100, 1),
    'premio_mi_2014': premio['ITC45'][0], 'premio_it_2014': premio['IT'][0],
    'anni_milano_prima': [y for y in range(2014, 2024) if max((M[(a, 'laurea', y)] / M[(a, 'media', y)], a) for a in {k[0] for k in M if len(k[0]) == 5 and k[2] == y and (k[0], 'laurea', y) in M and (k[0], 'media', y) in M})[1] == 'ITC45'],
}
json.dump(riep, open(os.path.join(OUT, 'riepilogo.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(riep, ensure_ascii=False, indent=1))
