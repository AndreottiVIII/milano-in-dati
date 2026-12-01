"""Mercati di Milano: banchi per settore, quartieri senza mercato, tempi a piedi, mercati degli agricoltori.
Fonte: Comune di Milano, dati aperti (CC BY 4.0), file di maggio 2024: ds291 (scoperti), ds2471 (coperti), ds2629 (agricoltori).
Tempi a piedi: stessi dati e stesso metodo della pagina "citta-15-minuti" (rete pedonale OpenStreetMap, 4,5 km/h, indirizzi in vigore,
residenti del quartiere distribuiti in parti uguali sugli indirizzi residenziali): letti da citta-15-minuti/out/civici_tempi.csv.
Scrive file NUOVI in docs/negozi/data/ (non tocca quelli esistenti).
Uso: python -I -X utf8 negozi/scripts/mercati.py <percorso di milano-in-dati>"""
import csv, json, sys, re
from pathlib import Path
import numpy as np, pandas as pd
from shapely.geometry import shape, Point
R = Path(sys.argv[1]); RAW = R/'negozi'/'raw'; OUT = R/'docs'/'negozi'/'data'
GIORNI = ['LUNEDI', 'MARTEDI', 'MERCOLEDI', 'GIOVEDI', 'VENERDI', 'SABATO', 'DOMENICA']
GN = {'LUNEDI': 'lunedì', 'MARTEDI': 'martedì', 'MERCOLEDI': 'mercoledì', 'GIOVEDI': 'giovedì', 'VENERDI': 'venerdì', 'SABATO': 'sabato', 'DOMENICA': 'domenica'}

s = pd.read_csv(RAW/'ds291.csv', sep=';', encoding='utf-8-sig')
c = pd.read_csv(RAW/'ds2471.csv', sep=';', encoding='utf-8-sig')
a = pd.read_csv(RAW/'ds2629.csv', encoding='utf-8-sig')
s = s[s['status mss'] == 'attivo'].copy()
for col in ['POSTEGGI_A', 'POSTEGGI_B', 'post_batt']: s[col] = s[col].fillna(0).astype(int)
s['giorni'] = [[GN[d] for d in GIORNI if isinstance(r[d], str) and r[d].strip()] for _, r in s.iterrows()]
s['ng'] = s.giorni.map(len)
s['alim'] = s.POSTEGGI_A; s['nonalim'] = s.POSTEGGI_B; s['tot'] = s.alim + s.nonalim

# ---- nomi puliti dei mercati (il file li ha in minuscolo, con sigle e un nome tagliato)
FIX = {'darsena (f. senigallia)': 'Darsena (Fiera di Senigallia)', 'tabacchi - baravalle - gi': 'Tabacchi - Baravalle - Giordani',
       'carbonia (drago - cittadini arsia - zoagli)': 'Carbonia', 'via f.lli di dio (ex cabella)': 'Via Fratelli Di Dio',
       'q.re olmi (betulle)': 'Quartiere Olmi (Betulle)', 'gelsomini (segneri)': 'Gelsomini', 'martesana (aristotele)': 'Martesana',
       'garigliano segmento 1': 'Garigliano', 'pagano mm1': 'Pagano (domenica)', 'quinto alpini - pagano': 'Quinto Alpini - Pagano',
       'moretto da brescia': 'Moretto da Brescia', 'di rudini': 'Di Rudinì', 'dei guarneri': 'Dei Guarneri'}
def bello(n):
    k = n.strip().lower()
    if k in FIX: return FIX[k]
    t = re.sub(r"(^|[\s'(-])([a-zàèéìòù])", lambda m: m.group(1)+m.group(2).upper(), k)
    return re.sub(r' (Di|Da|Del|Della|Dei|Delle|De) ', lambda m: m.group(0).lower(), t)
s['nome'] = s.MERCATO.map(bello)

# ---- quartieri: punto dentro il poligono (confini del sito)
g = json.load(open(OUT/'nil.geojson', encoding='utf-8'))
nil = {int(f['properties']['i']): (f['properties']['n'], int(f['properties']['ab']), shape(f['geometry'])) for f in g['features']}
def nil_di(lon, lat):
    p = Point(lon, lat)
    for k, (n, ab, geo) in nil.items():
        if geo.contains(p): return k
    return None
s['nil'] = [nil_di(x, y) for x, y in zip(s.LONG_X_4326, s.LAT_Y_4326)]
c['nil'] = [nil_di(x, y) for x, y in zip(c.LONG_X_4326, c.LAT_Y_4326)]
a['nil'] = [nil_di(x, y) for x, y in zip(a.LONG_WGS84, a.LAT_WGS84)]
CK = {}
for nm, df, col in (('scoperti', s, 'ID_NIL'), ('coperti', c, 'ID_NIL'), ('agricoltori', a, 'ID_NIL')):
    CK[f'nil_nel_file_diverso_dal_punto_{nm}'] = int((df[col].astype(float) != df.nil.astype(float)).sum())
    CK[f'senza_nil_{nm}'] = int(df.nil.isna().sum())

ca = c[c.attivo == 'SI']
tot_ab = sum(v[1] for v in nil.values())
rows = []
for k, (n, ab, geo) in sorted(nil.items()):
    ss = s[s.nil == k]; cc = ca[ca.nil == k]; aa = a[a.nil == k]
    rows.append(dict(id=k, quartiere=n, abitanti=ab, scoperti=len(ss), coperti_aperti=len(cc), agricoltori=len(aa),
                     banchi_alim=int(ss.alim.sum()), banchi_nonalim=int(ss.nonalim.sum()), banchi=int(ss.tot.sum()), box=int(cc.NUM_BOX.sum())))
q = pd.DataFrame(rows)
q['senza_mercato'] = ((q.scoperti + q.coperti_aperti + q.agricoltori) == 0).astype(int)
q['senza_scoperto'] = (q.scoperti == 0).astype(int)

# ---- a piedi: stesso metodo della pagina citta-15-minuti
cv = pd.read_csv(R/'citta-15-minuti'/'out'/'civici_tempi.csv', usecols=['RESIDENZIALE', 'ID_NIL', 'min_mercati'])
cv = cv[(cv.RESIDENZIALE == 1) & cv.ID_NIL.notna()].copy(); cv['ID_NIL'] = cv.ID_NIL.astype(int)
cnt = cv.groupby('ID_NIL').size()
cv['peso'] = cv.ID_NIL.map(q.set_index('id').abitanti) / cv.ID_NIL.map(cnt)
cv = cv[cv.peso.notna()].copy()
cv['m'] = cv.min_mercati.fillna(99)       # mai raggiunto: oltre 43 minuti
CK['residenti_distribuiti'] = round(float(cv.peso.sum())); CK['residenti_anagrafe'] = tot_ab
def quota(df, soglia): return float(df.peso[df.m <= soglia].sum() / df.peso.sum()) if df.peso.sum() > 0 else float('nan')
def mediano(df):
    o = np.argsort(df.m.values); cw = np.cumsum(df.peso.values[o]); return float(df.m.values[o][np.searchsorted(cw, cw[-1]/2)])
ids = set(q.id[q.senza_mercato == 1])
for soglia in (5, 10, 15):
    q[f'entro{soglia}'] = [round(quota(cv[cv.ID_NIL == k], soglia), 4) if (cv.ID_NIL == k).any() else np.nan for k in q.id]
q['minuti_mediani'] = [round(mediano(cv[cv.ID_NIL == k]), 1) if (cv.ID_NIL == k).any() else np.nan for k in q.id]
q.loc[(q.abitanti == 0) | (q.minuti_mediani >= 99), 'minuti_mediani'] = np.nan   # 99 = nessun mercato raggiungibile a piedi (meno di 43 minuti)
q['residenti_oltre15'] = ((1 - q.entro15) * q.abitanti).round().astype('Int64')
q['residenti_oltre10'] = ((1 - q.entro10) * q.abitanti).round().astype('Int64')

sm = cv[cv.ID_NIL.isin(ids)]; cm = cv[~cv.ID_NIL.isin(ids)]
senza = q[q.senza_mercato == 1]
ab_senza = int(senza.abitanti.sum())
sint = dict(
    mercati_scoperti=len(s), giornate_mercato=int(s.ng.sum()), coperti_tot=len(c), coperti_aperti=len(ca), coperti_chiusi=len(c) - len(ca), agricoltori=len(a),
    box_aperti=int(ca.NUM_BOX.sum()), box_tot=int(c.NUM_BOX.sum()),
    banchi_alim=int(s.alim.sum()), banchi_nonalim=int(s.nonalim.sum()), banchi=int(s.tot.sum()), battitori=int(s.post_batt.sum()),
    quota_alim=round(float(s.alim.sum() / s.tot.sum()), 4),
    quartieri=len(q), quartieri_senza_mercato=int(len(senza)), abitanti_senza_mercato=ab_senza, abitanti_totali=int(tot_ab), quota_abitanti_senza=round(ab_senza / tot_ab, 4),
    quartieri_senza_scoperto=int(q.senza_scoperto.sum()), abitanti_senza_scoperto=int(q[q.senza_scoperto == 1].abitanti.sum()),
    citta_entro5=round(quota(cv, 5), 4), citta_entro10=round(quota(cv, 10), 4), citta_entro15=round(quota(cv, 15), 4), citta_mediano=round(mediano(cv), 1),
    senza_entro10=round(quota(sm, 10), 4), senza_entro15=round(quota(sm, 15), 4), senza_mediano=round(mediano(sm), 1),
    con_entro10=round(quota(cm, 10), 4), con_entro15=round(quota(cm, 15), 4),
    senza_residenti_oltre10=int(round((1 - quota(sm, 10)) * ab_senza)), senza_residenti_oltre15=int(round((1 - quota(sm, 15)) * ab_senza)),
    citta_residenti_oltre10=int(round((1 - quota(cv, 10)) * tot_ab)), citta_residenti_oltre15=int(round((1 - quota(cv, 15)) * tot_ab)),
    indirizzi=int(len(cv)),
    banchi_ogni1000=round(1000 * s.tot.sum() / tot_ab, 1),
    mercati_per_giorno={GN[d]: int(sum(isinstance(x, str) and x.strip() != '' for x in s[d])) for d in GIORNI},
    controlli=CK)

# ---- note con il numero di un altro giorno (es. "sab: 82+166+2= 250")
altri = []
for r in s.itertuples():
    m = re.match(r'\s*(\w+):\s*(\d+)\+(\d+)', r.note) if isinstance(r.note, str) else None
    if m and int(m.group(2)) + int(m.group(3)) != r.tot:
        altri.append(dict(n=r.nome, base=int(r.tot), giorno_nota=m.group(1), nota=int(m.group(2)) + int(m.group(3))))
sint['mercati_con_altro_giorno'] = altri

# ---- scritture
def wr(name, df, cols, sep=';'):
    df[cols].to_csv(OUT/name, sep=sep, index=False, encoding='utf-8', lineterminator='\n')
sc = s.sort_values('tot', ascending=False).copy()
sc['giorni_txt'] = sc.giorni.map(lambda g: ' e '.join(g))
sc['quartiere'] = sc.nil.map(lambda k: nil[int(k)][0] if pd.notna(k) else '')
sc['lon'] = sc.LONG_X_4326.round(5); sc['lat'] = sc.LAT_Y_4326.round(5)
sc = sc.rename(columns={'post_batt': 'battitori', 'alim': 'banchi_alimentari', 'nonalim': 'banchi_non_alimentari', 'tot': 'banchi'})
wr('mercati_banchi.csv', sc, ['nome', 'giorni_txt', 'quartiere', 'banchi_alimentari', 'banchi_non_alimentari', 'battitori', 'banchi', 'lon', 'lat'])
ag = a.copy()
NOMI_AG = {"LA CAMPAGNA NUTRE LA CITTA'": 'La Campagna Nutre la Città', 'CAMPAGNA AMICA': 'Campagna Amica', 'MERCATO CONTADINO': 'Mercato Contadino',
           'IL BUONO IN TAVOLA': 'Il Buono in Tavola', 'VERZIERE BIO': 'Verziere Bio'}
ag['nome'] = ag.NOME_MERCATO.str.strip().map(lambda x: NOMI_AG.get(x, x.title()))
def luogo(i):
    i = re.split(r'\s*\(|-da ', i.strip(), flags=re.I)[0]
    i = re.sub(r'\s+', ' ', i).title()
    return re.sub(r' (Di|Da|Del|Della|Dei|Delle|De|In) ', lambda m: m.group(0).lower(), i)
ag['giorno'] = ag.GIORNO.str.strip().str.lower().str.replace("'", '').replace({'lunedi': 'lunedì', 'martedi': 'martedì', 'mercoledi': 'mercoledì', 'giovedi': 'giovedì', 'venerdi': 'venerdì'})
ag['indirizzo'] = ag.INDIRIZZO.map(luogo)
ag['quartiere'] = ag.nil.map(lambda k: nil[int(k)][0])
ag['lon'] = ag.LONG_WGS84.round(5); ag['lat'] = ag.LAT_WGS84.round(5)
ag['orari'] = ag.ORARI.astype(str).str.strip()
wr('mercati_agricoltori.csv', ag, ['nome', 'indirizzo', 'giorno', 'orari', 'quartiere', 'lon', 'lat'])
q2 = q.copy()
wr('mercati_quartieri.csv', q2, ['id', 'quartiere', 'abitanti', 'scoperti', 'coperti_aperti', 'agricoltori', 'banchi_alimentari' if False else 'banchi_alim', 'banchi_nonalim', 'banchi', 'box', 'senza_mercato', 'entro5', 'entro10', 'entro15', 'minuti_mediani', 'residenti_oltre10', 'residenti_oltre15'])
dati = dict(sintesi=sint, quartieri=json.loads(q.to_json(orient='records')),
            banchi=[dict(n=r.nome, g=r.giorni_txt, q=r.quartiere, a=int(r.banchi_alimentari), b=int(r.banchi_non_alimentari), bt=int(r.battitori), t=int(r.banchi), lon=float(r.lon), lat=float(r.lat)) for r in sc.itertuples()],
            agricoltori=[dict(n=r.nome, ind=r.indirizzo, g=r.giorno, o=r.orari, q=r.quartiere, lon=float(r.lon), lat=float(r.lat)) for r in ag.itertuples()],
            coperti=[dict(n=bello(r.MCC), box=int(r.NUM_BOX), ap=r.attivo == 'SI', nota=(r.NOTE if isinstance(r.NOTE, str) else ''), q=nil[int(r.nil)][0], lon=round(float(r.LONG_X_4326), 5), lat=round(float(r.LAT_Y_4326), 5)) for r in c.itertuples()])
json.dump(dati, open(OUT/'mercati_nuovi.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(json.dumps(sint, ensure_ascii=False, indent=1))
print(senza.sort_values('abitanti', ascending=False)[['id', 'quartiere', 'abitanti', 'entro10', 'entro15', 'minuti_mediani']].to_string())
print(sc[['nome', 'giorni_txt', 'banchi_alimentari', 'banchi_non_alimentari', 'banchi']].head(16).to_string())
print(ag[['nome', 'indirizzo', 'giorno', 'orari', 'quartiere']].to_string())
