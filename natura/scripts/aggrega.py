"""Dalle osservazioni scaricate (raw/occ) ai file aggregati della pagina (bozze-grafici/natura-v2/data/).
Si possono pubblicare solo conteggi: niente singole osservazioni, niente nomi di persone (chi ha osservato e' solo contato).
Uso: python -I -X utf8 scripts/aggrega.py   (usa raw/nomi_it.json e raw/griis_italia.json se ci sono)"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _dati import *
import pandas as pd, numpy as np
from shapely.geometry import shape
OUT = os.path.join(RAD, 'bozze-grafici', 'natura-v2', 'data'); os.makedirs(OUT, exist_ok=True)
A0, A1 = 2015, 2025
df = carica()
n_scaricate = len(df)
n2026 = int((df.year == 2026).sum())
df = df[df.year.between(A0, A1)].copy()
SORG = {'4fa7b334-ce0d-4e88-aaae-2e0c138d049e': 'ebird', '50c9509d-22c7-4a22-a47d-8c48425ef4a7': 'inat',
        '7daaf1d0-b66c-437d-af45-835a81997af1': 'atlanti', 'a722377c-ceda-4d15-b02a-f5c7c6a07652': 'atlanti',
        '14476c1d-496e-44c1-b31c-3c52c400d765': 'atlanti',
        '14d5676a-2c54-4f94-9023-1e8dcd822aa0': 'plantnet', '7a3679ef-5582-4aaa-81f0-8c2545cafc81': 'plantnet'}
df['fonte'] = df.datasetKey.map(SORG).fillna('altro')
def gruppo(r):
    if r['class'] == 'Aves': return 'uccelli'
    if r['kingdom'] == 'Plantae': return 'piante'
    if r['class'] == 'Insecta': return 'insetti'
    if r['class'] == 'Mammalia': return 'mammiferi'
    if r['class'] in ('Testudines', 'Squamata', 'Crocodylia', 'Amphibia', 'Reptilia'): return 'rettili e anfibi'
    if r['kingdom'] == 'Fungi': return 'funghi'
    return 'altri'
df['gruppo'] = df.apply(gruppo, axis=1)
df['nil'] = assegna_nil(df)
df['preciso'] = df.coordinateUncertaintyInMeters.isna() | (df.coordinateUncertaintyInMeters <= 1000)

print('scaricate', n_scaricate, 'nel periodo', len(df), '2026:', n2026)
df.to_pickle(os.path.join(R, 'raw', 'tabella.pkl'))
ANNI = list(range(A0, A1 + 1))
def per_anno(s):  # serie ordinata sugli anni
    return [int(s.get(a, 0)) for a in ANNI]
FONTI = ['ebird', 'inat', 'atlanti', 'plantnet', 'altro']
info = json.load(open(os.path.join(R, 'raw', 'dataset_info.json'), encoding='utf-8'))
nomi = json.load(open(os.path.join(R, 'raw', 'nomi_it.json'), encoding='utf-8')) if os.path.exists(os.path.join(R, 'raw', 'nomi_it.json')) else {}
CORREZIONI_NOMI = {'5219681': 'Scoiattolo grigio'}   # il catalogo scrive "Scioattolo Grigio"
nomi.update(CORREZIONI_NOMI)
griis = json.load(open(os.path.join(R, 'raw', 'griis_italia.json'), encoding='utf-8'))
ALIENI = set(int(g['nub']) for g in griis if g['nub'])
df['spk'] = df.speciesKey.fillna(0).astype(int)
sp = df[df.spk > 0]
# Specie presenti nell'elenco GRIIS Italia ma che per Milano non si possono dire "arrivate da fuori" (in Italia sono introdotte solo in alcune zone): tolte
ESCLUSE_SCI = ['Pica pica', 'Tarentola mauritanica']
ESCLUSE = {int(k): n for k, n in sp[sp.species.isin(ESCLUSE_SCI)].groupby('spk').species.first().items()}
ALIENI = ALIENI - set(ESCLUSE)
R_ = {}
R_['meta'] = {'soglia_poco': 30, 'scaricato': '2026-12-09', 'anni': ANNI, 'n': int(len(df)), 'specie': int(sp.spk.nunique()), 'n_2026': n2026,
              'n_senza_specie': int((df.spk == 0).sum()), 'senza_quartiere': int((df.nil == 0).sum()),
              'imprecise': int((~df.preciso).sum()), 'osservazioni_con_posizione_precisa': int(df.preciso.sum())}
R_['anni'] = {'n': per_anno(df.groupby('year').size()),
              'specie': per_anno(sp.groupby('year').spk.nunique()),
              'fonti': {f: per_anno(df[df.fonte == f].groupby('year').size()) for f in FONTI},
              'persone_ebird': per_anno(df[df.fonte == 'ebird'].groupby('year').obs.nunique()),
              'persone_inat': per_anno(df[df.fonte == 'inat'].groupby('year').obs.nunique()),
              'n_ebird': per_anno(df[df.fonte == 'ebird'].groupby('year').size()),
              'n_inat': per_anno(df[df.fonte == 'inat'].groupby('year').size())}
GR = ['uccelli', 'piante', 'insetti', 'mammiferi', 'rettili e anfibi', 'funghi', 'altri']
R_['gruppi'] = [{'id': g, 'n': int((df.gruppo == g).sum()), 'specie': int(sp[sp.gruppo == g].spk.nunique())} for g in GR]
R_['mesi_gruppo'] = {g: [int(((df.gruppo == g) & (df.month == m)).sum()) for m in range(1, 13)] for g in ('uccelli', 'piante', 'insetti')}
R_['mesi_tutti'] = [int((df.month == m).sum()) for m in range(1, 13)]
R_['fonti'] = []
for k, c in df.groupby('datasetKey').size().sort_values(ascending=False).head(8).items():
    i = info.get(k, {})
    R_['fonti'].append({'k': k, 'titolo': i.get('titolo'), 'editore': i.get('editore'), 'doi': i.get('doi'), 'licenza': i.get('licenza'), 'n': int(c)})
LIC = {'by/4.0': 'by', 'by-nc/4.0': 'bync', 'zero/1.0': 'cc0'}
R_['licenze'] = {}
for k, v in df.license.value_counts().items():
    for a, b in LIC.items():
        if a in k: R_['licenze'][b] = int(v)
# --- specie (le piu' osservate) ---
TOP = 300
tot = sp.groupby('spk').size().sort_values(ascending=False)
nome_sci = sp.groupby('spk').species.first()
grp = sp.groupby('spk').gruppo.first()
prec = sp[sp.preciso & (sp.nil > 0)]
S = []
for k in tot.index[:TOP]:
    d = sp[sp.spk == k]; dp = prec[prec.spk == k]
    S.append({'k': int(k), 'it': nomi.get(str(k)), 'sci': nome_sci[k], 'g': grp[k], 'n': int(tot[k]),
              'm': [int((d.month == m).sum()) for m in range(1, 13)],
              'a': per_anno(d.groupby('year').size()),
              'q': {str(int(i)): int(c) for i, c in dp.groupby('nil').size().items()},
              'alien': int(k) in ALIENI})
json.dump({'specie': S}, open(os.path.join(OUT, 'specie.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# --- specie da fuori (GRIIS Italia) ---
spa = sp[sp.spk.isin(ALIENI)]
al = spa.groupby('spk').size().sort_values(ascending=False)
R_['campioni'] = {}
for g in ('uccelli', 'piante', 'insetti', 'mammiferi', 'rettili e anfibi'):
    t3 = sp[sp.gruppo == g].groupby('spk').size().sort_values(ascending=False).head(3)
    R_['campioni'][g] = [{'k': int(k), 'it': nomi.get(str(int(k))), 'sci': nome_sci[k], 'n': int(c)} for k, c in t3.items()]
# calendario: regole fisse, nessuna scelta a mano
mm = sp.groupby('spk').apply(lambda d: [int((d.month == m).sum()) for m in range(1, 13)], include_groups=False)
def quota(k, mesi):
    v = mm[k]; return sum(v[m - 1] for m in mesi) / max(1, sum(v))
cand = [k for k in tot.index if tot[k] >= 300 and grp[k] == 'uccelli']
estate = sorted(cand, key=lambda k: -quota(k, (6, 7, 8)))[:6]
inverno = sorted(cand, key=lambda k: -quota(k, (12, 1, 2)))[:6]
tutto_anno = [k for k in tot.index if grp[k] == 'uccelli' and k not in estate and k not in inverno][:4]
fiori = sorted([k for k in tot.index if grp[k] == 'piante' and tot[k] >= 150], key=lambda k: -max(mm[k]) / sum(mm[k]))
fiori4 = []; usati = set()
for k in fiori:
    pk = int(np.argmax(mm[k]))
    if pk not in usati: usati.add(pk); fiori4.append(k)
    if len(fiori4) == 4: break
fiori4 = sorted(fiori4, key=lambda k: int(np.argmax(mm[k])))
R_['cal'] = {'estate': [int(k) for k in estate], 'inverno': [int(k) for k in inverno], 'anno': [int(k) for k in tutto_anno], 'fiori': [int(k) for k in fiori4]}
R_['cal_nomi'] = {str(int(k)): {'it': nomi.get(str(int(k))), 'sci': nome_sci[k]} for k in estate + inverno + tutto_anno + fiori4}
R_['alieni'] = {'escluse': sorted(ESCLUSE.values()), 'specie': int(al.shape[0]), 'n': int(len(spa)), 'quota': len(spa) / len(sp),
                'per_anno_n': per_anno(spa.groupby('year').size()), 'per_anno_tot': per_anno(sp.groupby('year').size()),
                'top': [{'k': int(k), 'it': nomi.get(str(int(k))), 'sci': nome_sci[k], 'g': grp[k], 'n': int(c),
                         'anni': int(spa[spa.spk == k].year.nunique())} for k, c in al.head(40).items()]}
# --- quartieri ---
nl = nil()
vd = pd.read_csv(os.path.join(RAD, 'docs', 'verde', 'data', 'nil_verde.csv'), sep=';')
vd = vd.set_index('id_nil')
Q = []
for i, nome, geom in nl:
    d = prec[prec.nil == i]
    area = float(vd.loc[i, 'area_m2']) / 1e6 if i in vd.index else None
    ab = float(vd.loc[i, 'abitanti_2024']) if i in vd.index else None
    top = d[d.spk > 0].groupby('spk').size().sort_values(ascending=False).head(8)
    Q.append({'i': int(i), 'n': nome, 'oss': int(len(d)), 'specie': int(d[d.spk > 0].spk.nunique()), 'km2': area, 'ab': ab,
              'verde': float(vd.loc[i, 'pct_area_A']) if i in vd.index else None,
              'top': [{'k': int(k), 'it': nomi.get(str(int(k))), 'sci': nome_sci[k], 'n': int(c)} for k, c in top.items()],
              'uccelli': int((d.gruppo == 'uccelli').sum()), 'piante': int((d.gruppo == 'piante').sum())})
json.dump({'quartieri': Q}, open(os.path.join(OUT, 'quartieri.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(R_, open(os.path.join(OUT, 'riepilogo.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
import shutil
shutil.copy(os.path.join(RAD, 'docs', 'caldo', 'data', 'nil.geojson'), os.path.join(OUT, 'nil.geojson'))
for f in os.listdir(OUT): print(f, os.path.getsize(os.path.join(OUT, f)))
