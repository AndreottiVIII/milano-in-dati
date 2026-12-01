"""Capitolo "TAC, risonanze e grandi macchine": apparecchiature sanitarie censite nell'inventario nazionale del Ministero
della Salute (open data, file del 30/11/2026, IODL 2.0), per struttura, con coordinate.
Prima lanciare 08a_verifica_posizioni.py (controllo delle coordinate). Scrive file NUOVI in docs/ospedali/data/.
Uso: python -I -X utf8 08_macchine.py"""
import json, math, pathlib, re
import pandas as pd
from shapely.geometry import shape, Point
B = pathlib.Path(__file__).resolve().parent.parent
R = B.parent
OUT = R / 'docs' / 'ospedali' / 'data'; OUT.mkdir(parents=True, exist_ok=True)

d = pd.read_csv(B/'dati_grezzi'/'salute_apparecchiature_20261130.csv', sep=';', dtype=str, encoding='utf-8')
d.columns = [c.strip() for c in d.columns]
d['n'] = d.num_apparecchiature.astype(int)
d['nd'] = d.num_app_disponibili.astype(int)
d['com'] = d.indirizzo_struttura.str.extract(r'-\s*([^-()]+?)\s*\(([A-Z]{2})\)\s*$')[0].str.strip().str.upper()
assert d.com.notna().all()
# tipi: otto gruppi (gamma camere e SPECT/TAC insieme)
GRUPPO = {'TAC': 'tac', 'RMN': 'rmn', 'PET': 'pet', 'ACC': 'acc', 'MMI': 'mmi', 'ANG': 'ang', 'ROB': 'rob', 'GCC': 'gam', 'GTT': 'gam'}
TIPI = ['tac', 'rmn', 'pet', 'acc', 'mmi', 'ang', 'rob', 'gam']
d['g'] = d.tipo_apparecchiatura.map(GRUPPO); assert d.g.notna().all()
print('Italia: righe', len(d), 'macchine', d.n.sum())
# "disponibili" è ripetuto su ogni riga della stessa classe: si prende una volta per struttura-tipo-classe
grp = d.groupby(['codice_struttura', 'tipo_apparecchiatura', 'cod_classificazione_cnd', 'com']).agg(n=('n', 'sum'), nd=('nd', 'max')).reset_index()
print('Italia macchine (somma classi)', grp.n.sum(), 'disponibili', grp.nd.sum())

# ---------- popolazione 1/1/2025 (ISTAT, dal confronto delle città già nel sito) ----------
cc = pd.read_csv(R/'docs'/'auto'/'data'/'confronto_citta.csv', sep=';')
cc = cc[(cc.anno == 2025) & cc.tipo.isin(['Italia', 'comune'])].set_index('territorio')['popolazione']
POP_IT = int(cc['Italia'])
CITTA = ['Milano', 'Roma', 'Torino', 'Napoli', 'Bologna', 'Firenze', 'Genova', 'Verona', 'Bari', 'Palermo']
print('abitanti 2025', {c: int(cc[c]) for c in CITTA}, 'Italia', POP_IT)
conf = []
for c in CITTA:
    x = d[d.com == c.upper()]
    o = dict(citta=c, abitanti=int(cc[c]), totale=int(x.n.sum()))
    for t in TIPI: o[t] = int(x[x.g == t].n.sum())
    o['sedi'] = int(x.codice_struttura.nunique())
    conf.append(o)
ital = dict(citta='Italia', abitanti=POP_IT, totale=int(d.n.sum()), sedi=int(d.codice_struttura.nunique()))
for t in TIPI: ital[t] = int(d[d.g == t].n.sum())
assert sum(c['totale'] for c in conf) < ital['totale']
pd.DataFrame(conf + [ital]).assign(**{('%s_per_100mila' % t): (lambda df, t=t: (df[t] / df.abitanti * 1e5).round(2)) for t in TIPI + ['totale']}) \
  .to_csv(OUT/'macchine_confronto_citta_2026.csv', sep=';', index=False, encoding='utf-8')

# ---------- Milano: sedi con posizione controllata ----------
riep = json.load(open(OUT/'riepilogo.json', encoding='utf-8'))
NOTI = {o['id']: o for o in riep['ospedali']}
cache = json.load(open(B/'pulito'/'macchine_posizioni.json', encoding='utf-8'))
def via(s):
    s = s.split(' - ')[0]; s = re.sub(r'\s+', ' ', s.replace('Â¿', "'")).strip(' ,'); return s
m = d[d.com == 'MILANO'].copy()
m['lat0'] = pd.to_numeric(m.latitudine, errors='coerce'); m['lon0'] = pd.to_numeric(m.longitudine, errors='coerce')
def km(a, b, c, e): return math.hypot((a-c)*111.2, (b-e)*111.2*math.cos(math.radians(45.46)))
# a mano, dopo il controllo: sedi di cui il file indica la posizione di un ufficio o di un'altra sede
SEDE_DI = {'030702': '30914-0'}   # i macchinari dell'ASST Santi Paolo e Carlo sono all'ospedale San Paolo (via Rudinì 8)
NON_AFFIDABILI = {'NA000675', 'NA000697'}   # stessa posizione di un'altra sede (via Larga, via Omboni) e indirizzo non trovato: fuori dalla mappa
def pos(cod, ind, la, lo):
    """ritorna (lat, lon, come)"""
    if cod in SEDE_DI: o = NOTI[SEDE_DI[cod]]; return o['lat'], o['lon'], 'ospedale', o['indirizzo']
    if cod.startswith('030'):
        k = cod[1:6] + '-' + (cod[7:8] if len(cod) == 8 else '0')
        if k in NOTI: o = NOTI[k]; return o['lat'], o['lon'], 'ospedale', o['indirizzo']
    if cod in NON_AFFIDABILI: return None, None, 'non affidabile', None
    g = cache.get(via(ind) + ', Milano')
    if g and len(g) == 3 and not math.isnan(la) and km(la, lo, g[0], g[1]) > 0.5:
        return g[0], g[1], 'corretta da OpenStreetMap', None
    if math.isnan(la): return None, None, 'mancante', None
    return la, lo, 'file', None
P = {}
for (cod, ind), x in m.groupby(['codice_struttura', 'indirizzo_struttura']):
    P[cod] = pos(cod, ind, x.lat0.iloc[0], x.lon0.iloc[0])
m['lat'] = m.codice_struttura.map(lambda c: P[c][0]); m['lon'] = m.codice_struttura.map(lambda c: P[c][1]); m['come'] = m.codice_struttura.map(lambda c: P[c][2]); m['ind_ok'] = m.codice_struttura.map(lambda c: P[c][3])
print('posizioni corrette o escluse:'); [print(' ', c, v[2], v[:2]) for c, v in P.items() if v[2] not in ('file', 'ospedale')]
print('sedi con posizione da ospedale della pagina:', sum(1 for v in P.values() if v[2] == 'ospedale'), 'dal file:', sum(1 for v in P.values() if v[2] == 'file'))
# pubblico / privato
PUBB_FOND = ('FOND.IRCCS "ISTIT.NAZ.LE TUMORI"MILANO', 'FOND.IRCCS IST.NAZ.NEUROLOGICO C.BESTA-M', "FONDAZ.IRCCS CA' GRANDA - OSPEDALE MAGGI")
def pubblico(r):
    a = r.azienda_sanitaria_ASL.strip()
    if r.codice_struttura == '030127': return True   # Pio Albergo Trivulzio: ente pubblico, il file lo mette sotto l'ATS
    return a.startswith('ASST') or a in PUBB_FOND
m['pub'] = m.apply(pubblico, axis=1)
# quartiere
gj = json.load(open(OUT/'nil_quartieri.geojson', encoding='utf-8'))
polys = [(f['properties']['i'], f['properties']['n'], shape(f['geometry'])) for f in gj['features']]
def nil(la, lo):
    if la is None or (isinstance(la, float) and math.isnan(la)): return None
    p = Point(lo, la)
    for i, n, s in polys:
        if s.contains(p): return i
    return None
m['idnil'] = [nil(a, b) for a, b in zip(m.lat, m.lon)]
assert m[m.come != 'non affidabile'].idnil.notna().all()
ko = m[(m.come != 'non affidabile') & m.idnil.isna()]
print('righe senza quartiere (posizione fuori dai confini):', ko[['codice_struttura', 'denominazione_struttura', 'lat', 'lon']].drop_duplicates().to_string())
# nomi brevi
NOME = {'030913': 'Niguarda', '030701': 'Niguarda', '030935': 'San Raffaele', '030925': 'Policlinico', '000089': 'Ist. Europeo di Oncologia', '030941': 'Ist. Europeo di Oncologia',
        '003554': 'Istituto dei Tumori', '030922': 'Istituto dei Tumori', '030702': 'San Paolo', '030914': 'San Paolo', '000378': 'Galeazzi Sant’Ambrogio', '002300': 'Sacco', '030916': 'Sacco',
        '000185': 'Centro Diagnostico Italiano', '030121': 'San Pio X', '000088': 'Monzino', '030934': 'Monzino', '03093601': 'Auxologico San Luca', '03093602': 'Auxologico San Michele',
        '03093603': 'Capitanio', '030097': 'Clinico Città Studi', '030910': 'Fatebenefratelli', '003556': 'Besta', '030367': 'San Giuseppe', '000066': 'Poliambulatorio via Dezza',
        '030056': 'Buzzi', '002305': 'Buzzi', '030911': 'Pini', '000097': 'Casa di cura Igea', '030100': 'Casa di cura Igea', '030912': 'CTO', '030915': 'San Carlo', '030937': 'Santa Maria Nascente', '030950': 'San Raffaele Turro'}
def nome(cod, den):
    if cod in NOME: return NOME[cod]
    s = re.sub(r'\s+', ' ', den.replace('_', ' ')).strip(' -')
    s = re.sub(r' (SPA|SRL|S\.R\.L\.?|S\.P\.A\.?)$', '', s)
    s = re.sub(r'\s*-\s*MILANO$|\s*-\s*MI$', '', s)
    s = s.title()
    for w in ('Di', 'Da', 'Del', 'Della', 'E', 'Dei'):
        s = re.sub(r'(?<=\w) %s(?= )' % w, ' ' + w.lower(), s)
    return s.replace('Cdi ', 'CDI ').replace(' Spa', '').replace(' Srl', '')
m['nome'] = [nome(c, x) for c, x in zip(m.codice_struttura, m.denominazione_struttura)]
sedi = []
mm = m[m.come != 'non affidabile'].copy()
# una sede = un nome breve noto (stesso ospedale con più codici) oppure una posizione (a 100 metri circa)
mm['chiave'] = [NOME[c] if c in NOME else '%.3f,%.3f' % (a, b) for c, a, b in zip(mm.codice_struttura, mm.lat, mm.lon)]
for k, x in mm.groupby('chiave'):
    oh = x[x.come == 'ospedale']
    r0 = oh.iloc[0] if len(oh) else x.iloc[0]       # la posizione controllata dell'ospedale, se c'è
    o = dict(nome=x.groupby('nome').n.sum().idxmax(), lat=round(float(r0.lat), 5), lon=round(float(r0.lon), 5), indirizzo=(r0.ind_ok if isinstance(r0.ind_ok, str) else via(r0.indirizzo_struttura).replace(' ,', ',').title()),
             idnil=int(r0.idnil) if pd.notna(r0.idnil) else None, pubblico=bool(x.pub.all()), mista=bool(x.pub.any() and not x.pub.all()),
             posizione=r0.come, totale=int(x.n.sum()))
    for t in TIPI: o[t] = int(x[x.g == t].n.sum())
    sedi.append(o)
# le sedi non affidabili: contate nel totale ma non sulla mappa
fuori = m[m.come == 'non affidabile']
fuori_l = []
for c, x in fuori.groupby('codice_struttura'):
    o = dict(nome=nome(c, x.denominazione_struttura.iloc[0]), indirizzo=via(x.indirizzo_struttura.iloc[0]).replace(' ,', ',').title(), pubblico=bool(x.pub.all()), totale=int(x.n.sum()))
    for t in TIPI: o[t] = int(x[x.g == t].n.sum())
    fuori_l.append(o)
sedi.sort(key=lambda o: (-o['totale'], o['nome']))
tot_m = int(m.n.sum())
assert sum(o['totale'] for o in sedi) + sum(o['totale'] for o in fuori_l) == tot_m
assert tot_m == [c for c in conf if c['citta'] == 'Milano'][0]['totale']
mista = [o for o in sedi if o['mista']]
print('sedi miste (pubblico e privato nella stessa posizione):', [(o['nome'], o['totale']) for o in mista])
print('Milano: macchine', tot_m, 'sedi', len(sedi), '+ fuori mappa', fuori_l)
print('per tipo', {t: int(m[m.g == t].n.sum()) for t in TIPI})
print('pubbliche', int(m[m.pub].n.sum()), 'private', int(m[~m.pub].n.sum()))
print('per tipo pubbliche', {t: int(m[(m.g == t) & m.pub].n.sum()) for t in TIPI})
print('quartieri con almeno una macchina', len({o['idnil'] for o in sedi if o['idnil']}), 'su', len(polys))
# disponibili (una volta per struttura-tipo-classe)
gm = grp[grp.com == 'MILANO']; print('Milano macchine', int(gm.n.sum()), 'dichiarate disponibili', int(gm.nd.sum()))
# quanti per tipo "settoriale" (risonanza per le sole estremità)
print('risonanze settoriali Milano', int(m[m.descrizione_cnd.str.contains('SETTORIALI')].n.sum()))
# TAC e risonanze: quante nei grandi ospedali, quante in ambulatori privati
cols = ['nome', 'indirizzo', 'idnil', 'pubblico', 'mista', 'posizione', 'lat', 'lon', 'totale'] + TIPI
pd.DataFrame(sedi)[cols].to_csv(OUT/'macchine_milano_2026.csv', sep=';', index=False, encoding='utf-8')
# sedi con posizione mancante o sbagliata nel file (distanza dalla posizione controllata oltre 500 metri)
errate = 0
for (cod, ind), x in m.groupby(['codice_struttura', 'indirizzo_struttura']):
    v = P[cod]; la, lo = x.lat0.iloc[0], x.lon0.iloc[0]
    if v[2] in ('corretta da OpenStreetMap', 'non affidabile', 'mancante') or (v[2] == 'ospedale' and (math.isnan(la) or km(la, lo, v[0], v[1]) > 0.5)):
        errate += 1; print('posizione errata nel file:', cod, x.denominazione_struttura.iloc[0], v[2])
print('sedi (codici) con posizione errata o mancante nel file:', errate)
rmn_sett = int(m[m.descrizione_cnd.str.contains('SETTORIALI')].n.sum())
json.dump(dict(data='2026-11-30', tipi=TIPI, sedi=sedi, fuori_mappa=fuori_l, citta=conf, italia=ital, popolazione_anno=2025,
               milano=dict(totale=tot_m, disponibili=int(gm.nd.sum()), sedi=len(sedi)+len(fuori_l), posizioni_errate=errate, rmn_settoriali=rmn_sett)),
          open(OUT/'macchine.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for f in sorted(OUT.iterdir()):
    if f.name.startswith('macchine'): print(f.name, f.stat().st_size)

cf = pd.DataFrame(conf + [ital])
for t in TIPI + ['totale']: cf[t + '_100k'] = cf[t] / cf.abitanti * 1e5
pd.set_option('display.width', 250)
print(cf[['citta', 'abitanti', 'totale'] + [t + '_100k' for t in TIPI + ['totale']]].round(1).to_string())
for t in TIPI + ['totale']:
    c = cf[cf.citta != 'Italia'].sort_values(t + '_100k', ascending=False).reset_index(drop=True)
    print(t, 'Milano rango', int(c.index[c.citta == 'Milano'][0] + 1), 'su', len(c))
print('prime sedi:', [(o['nome'], o['totale'], o['pubblico']) for o in sedi[:12]])
print('quota delle prime 3 sedi: %.1f%%' % (100 * sum(o['totale'] for o in sedi[:3]) / tot_m), '| prime 10: %.1f%%' % (100 * sum(o['totale'] for o in sedi[:10]) / tot_m))
print('sedi con una o due macchine:', sum(1 for o in sedi if o['totale'] <= 2), 'su', len(sedi))
