"""Capitolo "Sì o no alla donazione degli organi": dichiarazioni di volontà raccolte dai comuni al rinnovo della
carta d'identità elettronica (CIE), 1/1-31/12/2024. Fonte: Centro nazionale trapianti, Indice del dono 2025
(contenuti CC BY 4.0, dati IODL 2.0). Scrive file NUOVI in docs/ospedali/data/ (non tocca quelli esistenti).
Uso: python -I -X utf8 07_donazione_organi.py"""
import json, pathlib, re, unicodedata
import pandas as pd
B = pathlib.Path(__file__).resolve().parent.parent
R = B.parent
OUT = R / 'docs' / 'ospedali' / 'data'; OUT.mkdir(parents=True, exist_ok=True)
SIGLIA = 300   # sotto le 300 dichiarazioni (sì+no) il comune è troppo piccolo: in grigio sulla mappa

t = pd.read_csv(B/'dati_grezzi'/'cnt_indice_dono_2025_comuni.csv', sep=';', encoding='utf-8-sig', decimal='.')
for c in ['Popolazione', 'CIE EMESSE', 'DICHIARAZIONI REGISTRATE', 'SI', 'NO', 'ASTENUTI']:
    t[c] = pd.to_numeric(t[c], errors='coerce')
t = t.rename(columns={'CIE EMESSE': 'cie', 'DICHIARAZIONI REGISTRATE': 'dich', 'SI': 'si', 'NO': 'no', 'ASTENUTI': 'ast', 'Popolazione': 'pop'})
t['indice'] = pd.to_numeric(t['INDICE DONO'], errors='coerce')
# controlli sulla tabella
assert len(t) == 7474
assert (t.si + t.no == t.dich).all(), 'dich != si+no'
assert (t.dich + t.ast == t.cie).all(), 'cie != dich+ast'

def quota(si, no): return 100 * si / (si + no)
def tot(x): return dict(cie=int(x.cie.sum()), si=int(x.si.sum()), no=int(x.no.sum()), ast=int(x.ast.sum()), pop=int(x['pop'].sum()),
                        pct_si=round(float(quota(x.si.sum(), x.no.sum())), 2), pct_ast=round(float(100 * x.ast.sum() / x.cie.sum()), 2))
italia = tot(t)
lomb = tot(t[t.REGIONE == 'LOMBARDIA'])

# ---------- le grandi città (oltre 100.000 abitanti secondo il file) ----------
BELLI = {'ROMA CAPITALE': 'Roma', 'BOLZANO/BOZEN': 'Bolzano', "FORLI'": 'Forlì', "REGGIO NELL'EMILIA": 'Reggio Emilia',
         'REGGIO DI CALABRIA': 'Reggio Calabria', 'GIUGLIANO IN CAMPANIA': 'Giugliano'}
g = t[t['pop'] >= 100000].copy()
g['citta'] = g.COMUNE.map(lambda s: BELLI.get(s, s.title()))
g['pct_si'] = quota(g.si, g.no); g['pct_no'] = 100 - g.pct_si; g['pct_ast'] = 100 * g.ast / g.cie
g['pct_si_cie'] = 100 * g.si / g.cie; g['pct_no_cie'] = 100 * g.no / g.cie
g = g.sort_values('pct_si', ascending=False).reset_index(drop=True)
g['rango'] = g.index + 1
assert len(g) == 44
mi = g[g.citta == 'Milano'].iloc[0]
print('Milano: rango', int(mi.rango), 'su', len(g), 'sì', int(mi.si), 'no', int(mi.no), 'ast', int(mi.ast), 'cie', int(mi.cie), 'pct_si %.2f pct_ast %.2f' % (mi.pct_si, mi.pct_ast))
# rango per l'indice complessivo del CNT
gi = g.sort_values('indice', ascending=False).reset_index(drop=True)
print('Milano rango per indice del CNT:', int(gi.index[gi.citta == 'Milano'][0] + 1), 'indice', round(float(mi.indice), 1))
cols = ['citta', 'PROV', 'pop', 'cie', 'dich', 'si', 'no', 'ast', 'pct_si', 'pct_no', 'pct_ast', 'pct_si_cie', 'pct_no_cie', 'indice', 'rango']
gg = g[cols].copy(); gg.columns = ['citta', 'provincia', 'abitanti', 'cie_rilasciate', 'dichiarazioni', 'si', 'no', 'astenuti',
                                   'si_su_100_risposte', 'no_su_100_risposte', 'astenuti_su_100_cie', 'si_su_100_cie', 'no_su_100_cie', 'indice_del_dono', 'posto_per_si']
gg.round(2).to_csv(OUT/'donazione_organi_citta_2024.csv', sep=';', index=False, encoding='utf-8')

# ---------- la città metropolitana: Milano + 132 comuni ----------
def nz(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', str(s).lower()).encode('ascii', 'ignore').decode())
geo = json.load(open(R/'docs'/'hinterland'/'data'/'comuni.geojson', encoding='utf-8'))
t['k'] = t.COMUNE.map(nz)
MIt = t[t.PROV == 'MI']; MBt = t[t.PROV == 'MB']
assert len(MIt) == 133 and len(MBt) == 55, (len(MIt), len(MBt))   # 132 comuni + Milano; 55 comuni di Monza e Brianza
hint = MIt[MIt.k != 'milano']
assert len(hint) == 132
H = tot(hint)
big = hint[hint.dich >= SIGLIA]
print('hinterland: sì %.2f astenuti %.2f' % (H['pct_si'], H['pct_ast']), '| comuni con almeno', SIGLIA, 'dichiarazioni:', len(big),
      '| sotto Milano:', int((quota(big.si, big.no) < mi.pct_si).sum()), 'sopra:', int((quota(big.si, big.no) >= mi.pct_si).sum()))
feat = []; nomatch = []
byk = {r.k: r for r in t[t.PROV.isin(['MI', 'MB'])].itertuples()}
for f in geo['features']:
    p = f['properties']; k = nz(p['n']); r = byk.get(k)
    o = dict(n=p['n'], v=0 if p['g'] == 'MILANO' else 1 if p['g'] == 'MI' else 2)
    if r is None: nomatch.append(p['n'])
    else:
        o.update(ab=int(r.pop), cie=int(r.cie), si=int(r.si), no=int(r.no), ast=int(r.ast))
    feat.append(dict(type='Feature', properties=o, geometry=f['geometry']))
print('comuni della mappa senza dato:', nomatch)
assert not nomatch
# i comuni di MI trovati nel geojson sono 133?
assert sum(1 for f in feat if f['properties']['v'] in (0, 1)) == 133
json.dump(dict(type='FeatureCollection', features=feat), open(OUT/'donazione_comuni.geojson', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
cm = MIt.copy(); cm['pct_si'] = quota(cm.si, cm.no); cm['pct_ast'] = 100 * cm.ast / cm.cie
cm = cm.sort_values('pct_si', ascending=False)
cm['comune'] = cm.COMUNE.str.title().where(cm.k != 'milano', 'Milano')
cm[['comune', 'pop', 'cie', 'dich', 'si', 'no', 'ast', 'pct_si', 'pct_ast']].rename(columns=dict(pop='abitanti', cie='cie_rilasciate', dich='dichiarazioni', ast='astenuti',
    pct_si='si_su_100_risposte', pct_ast='astenuti_su_100_cie')).round(2).to_csv(OUT/'donazione_organi_comuni_citta_metropolitana_2024.csv', sep=';', index=False, encoding='utf-8')

# comuni intorno a Milano con più di 30.000 abitanti (per la nota)
bg = hint[hint['pop'] >= 30000].copy(); bg['pct_si'] = quota(bg.si, bg.no); bg['pct_ast'] = 100 * bg.ast / bg.cie
print(bg.sort_values('pct_ast', ascending=False)[['COMUNE', 'pop', 'cie', 'si', 'no', 'ast', 'pct_si', 'pct_ast']].round(1).to_string())
ge = lambda n: g[g.citta == n].iloc[0]
# riepilogo per la pagina (solo numeri: i conti si rifanno nella pagina dai file)
riep = dict(anno=2024, soglia=SIGLIA, italia=italia, lombardia=lomb, milano=dict(cie=int(mi.cie), si=int(mi.si), no=int(mi.no), ast=int(mi.ast), pop=int(mi['pop']),
        pct_si=round(float(mi.pct_si), 2), pct_ast=round(float(mi.pct_ast), 2), rango=int(mi.rango), indice=round(float(mi.indice), 1)),
    hinterland=dict(H, n=132, n_grandi=len(big), sotto_milano=int((quota(big.si, big.no) < mi.pct_si).sum())),
    citta=[dict(n=r.citta, si=int(r.si), no=int(r.no), ast=int(r.ast), cie=int(r.cie), ab=int(r['pop']), ind=round(float(r.indice), 1)) for _, r in g.iterrows()])
json.dump(riep, open(OUT/'donazione_organi.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for f in sorted(OUT.iterdir()):
    if f.name.startswith('donazione'): print(f.name, f.stat().st_size)
print('Italia', italia, '\nLombardia', lomb)
for n in ('Sesto San Giovanni',):
    r = t[t.COMUNE.str.upper() == n.upper()]
    if len(r): r = r.iloc[0]; print(n, 'sì %.1f ast %.1f' % (quota(r.si, r.no), 100 * r.ast / r.cie), int(r.cie))
