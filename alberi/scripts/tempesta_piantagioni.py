"""Dati per i capitoli «La tempesta del luglio 2023» e «Cosa si pianta oggi» della pagina Alberi.
Uso: python -I -X utf8 tempesta_piantagioni.py <alberi> <milano-in-dati>
Legge alberi/pulito/alberi.csv (tre edizioni del censimento del Comune, ds2484, CC BY: 31/3/2023, 31/3/2024, 31/3/2025).
Scrive FILE NUOVI in docs/alberi/data/: tempesta.json e piantagioni.json (non tocca gli altri file della pagina).
Metodo: un albero e' «sparito» se il suo numero di riconoscimento (obj_id) c'e' in un'edizione e non nella successiva,
«nuovo» se c'e' nella successiva e non nella precedente. Il censimento non dice PERCHE' sparisce (tempesta, taglio programmato,
malattia, scheda rifatta, uscita dalla gestione del Comune): i conti descrivono l'elenco, non le cause.
Le cifre dichiarate dal Comune sulla tempesta (alberi caduti) NON vengono dal censimento: sono scritte qui sotto con la fonte."""
import os, sys, json, csv
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

A, P = sys.argv[1], sys.argv[2]
OUT = os.path.join(P, 'docs', 'alberi', 'data')
df = pd.read_csv(os.path.join(A, 'pulito', 'alberi.csv'), sep=';', dtype={'id': str, 'id_nil': str},
                 usecols=['id', 'edizione', 'genere', 'specie_binomio_normalizzata', 'nome_comune', 'diam_tronc_cm',
                          'diam_chioma_m', 'altezza_m', 'data_inizio_scheda', 'id_nil', 'municipio_file', 'lon', 'lat'],
                 low_memory=False)
dt = pd.to_datetime(df.data_inizio_scheda, errors='coerce')
df['anno'] = dt.dt.year
df['mese'] = dt.dt.month
ed = {e[:4]: df[df.edizione == e].set_index('id') for e in df.edizione.unique()}
E23, E24, E25 = ed['2023'], ed['2024'], ed['2025']

nomi = {}
for l in csv.DictReader(open(os.path.join(OUT, 'generi_2025.csv'), encoding='utf8'), delimiter=';'):
    nomi[l['genere']] = l['nome']

def passaggio(x, y):
    sp = x.loc[x.index.difference(y.index)]
    nu = y.loc[y.index.difference(x.index)]
    return sp, nu

def vicini(sp, nu, r=3.0):
    """quota di alberi spariti con un albero nuovo a meno di r metri (sostituzione o scheda rifatta)"""
    def xy(d):
        return np.c_[(d.lon - 9.19) * 111320 * np.cos(np.radians(45.46)), (d.lat - 45.46) * 110574]
    d, _ = cKDTree(xy(nu)).query(xy(sp))
    return float((d < r).mean() * 100)

def classi_tronco(d):
    t = d.diam_tronc_cm
    c = [int((t == 8).sum()), int(((t != 8) & (t < 30)).sum()), int(((t >= 30) & (t < 50)).sum()), int((t >= 50).sum())]
    c.append(len(d) - sum(c))  # senza misura
    return c

S1, N1 = passaggio(E23, E24)
S2, N2 = passaggio(E24, E25)
res = {'meta': {
    'origine': 'Comune di Milano, censimento degli alberi ds2484 (CC BY), edizioni 31/3/2023, 31/3/2024, 31/3/2025; confronto albero per albero con il numero di riconoscimento.',
    'classi_tronco': ['8 cm esatti (valore di riempimento)', 'altri fino a 29 cm', 'da 30 a 49 cm', '50 cm o più', 'senza misura']}}
res['periodi'] = {}
for k, (x, y, S, N, da, a) in {'2324': (E23, E24, S1, N1, '2023-03-31', '2024-03-31'),
                               '2425': (E24, E25, S2, N2, '2024-03-31', '2025-03-31')}.items():
    res['periodi'][k] = {'da': da, 'a': a, 'alberi_da': len(x), 'alberi_a': len(y), 'spariti': len(S), 'nuovi': len(N),
                         'saldo': len(N) - len(S), 'spariti_per100': round(len(S) / len(x) * 100, 2),
                         'nuovi_per100': round(len(N) / len(x) * 100, 2),
                         'spariti_con_nuovo_a_3m_pct': round(vicini(S, N), 1),
                         'spariti_tronco_50_oltre': int((S.diam_tronc_cm >= 50).sum()),
                         'stock_tronco_50_oltre': int((x.diam_tronc_cm >= 50).sum()),
                         'spariti_tronco_100_oltre': int((S.diam_tronc_cm >= 100).sum())}
res['eccesso_spariti_2324_su_2425'] = len(S1) - len(S2)
res['eccesso_spariti_se_stessa_quota_2425'] = int(round(len(S1) - len(E23) * len(S2) / len(E24)))
res['tronchi'] = {'stock_2023': classi_tronco(E23), 'spariti_2324': classi_tronco(S1), 'spariti_2425': classi_tronco(S2),
                  'nuovi_2324': classi_tronco(N1), 'nuovi_2425': classi_tronco(N2), 'stock_2024': classi_tronco(E24)}

# stima del Comune: scritta a mano, con la fonte (verificata il 2/12/2026)
res['dichiarazioni_comune'] = {
    'data_tempesta': '2023-07-25', 'ora': 'poco dopo le 4 del mattino, notte tra il 24 e il 25 luglio',
    'vento_kmh': 100,
    'stime': [
        {'data': '2023-08-01', 'chi': 'sindaco Beppe Sala', 'alberi': 5000, 'nota': 'circa 5.000 alberi persi',
         'fonte': 'Avvenire, 1 agosto 2023', 'url': 'https://www.avvenire.it/attualita/sala-ripianteremo-5mila-alberi_68734'},
        {'data': '2023-09-21', 'chi': 'Comune di Milano, assessora al Verde Elena Grandi', 'alberi': 5426, 'strade': 1266, 'parchi_giardini_edifici': 4160,
         'nota': 'stima aggiornata dei danni sul verde, censimento «quasi completo», non definitivo',
         'fonte': 'Il Giorno, 21 settembre 2023', 'url': 'https://www.ilgiorno.it/milano/cronaca/cinquemila-alberi-da-ripiantare-fondi-anche-dai-genitori-di-luca-e-una-parete-verde-in-darsena-6d4784e0'},
        {'data': '2025-05-08', 'chi': 'sindaco Beppe Sala', 'alberi': 4700, 'nota': 'i 4.700 alberi persi a causa del nubifragio del 25 luglio 2023',
         'fonte': 'Il Giorno, 8 maggio 2025', 'url': 'https://www.ilgiorno.it/milano/cronaca/nubifragio-del-2023-pareggio-entro-729cbe2d'}],
    'cronaca': {'fonte': 'Il Post, 26 luglio 2023', 'url': 'https://www.ilpost.it/2023/07/26/milano-nubifragio-interventi/'}}

# per quartiere: [alberi23, spariti2324, nuovi2324, alberi24, spariti2425, nuovi2425]
def conta(d, col):
    return d[col].value_counts()
nil = {}
ids = sorted(set(E23.id_nil.dropna()) | set(E25.id_nil.dropna()), key=int)
for i in ids:
    nil[i] = [int((E23.id_nil == i).sum()), int((S1.id_nil == i).sum()), int((N1.id_nil == i).sum()),
              int((E24.id_nil == i).sum()), int((S2.id_nil == i).sum()), int((N2.id_nil == i).sum())]
res['nil'] = nil
mun = []
for m in sorted(E23.municipio_file.dropna().unique()):
    mun.append([int(m), int((E23.municipio_file == m).sum()), int((S1.municipio_file == m).sum()), int((N1.municipio_file == m).sum()),
                int((E24.municipio_file == m).sum()), int((S2.municipio_file == m).sum()), int((N2.municipio_file == m).sum())])
res['municipi'] = mun
# generi: i 12 piu' numerosi
top = list(E23.genere.value_counts().index[:12])
gen = []
for g in top:
    gen.append([g, nomi.get(g, g), int((E23.genere == g).sum()), int((S1.genere == g).sum()), int((N1.genere == g).sum()),
                int((E24.genere == g).sum()), int((S2.genere == g).sum()), int((N2.genere == g).sum())])
res['generi'] = gen
json.dump(res, open(os.path.join(OUT, 'tempesta.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))

# ---------- cosa si pianta: 2023 -> 2025 ----------
SP, NU = passaggio(E23, E25)
pia = {'meta': {'origine': 'Comune di Milano, censimento degli alberi ds2484 (CC BY), edizioni 31/3/2023 e 31/3/2025; nuovo = numero di riconoscimento presente nel 2025 e non nel 2023.'}}
pia['totali'] = {'alberi_2023': len(E23), 'alberi_2025': len(E25), 'nuovi': len(NU), 'spariti': len(SP), 'saldo': len(NU) - len(SP),
                 'nuovi_data_2023_2025': int(NU.anno.between(2023, 2025).sum()),
                 'nuovi_data_2023_2025_pct': round(NU.anno.between(2023, 2025).mean() * 100, 1),
                 'nuovi_per_anno_scheda': {str(int(k)): int(v) for k, v in NU.anno.value_counts().sort_index().items() if k >= 2023},
                 'nuovi_data_nov_mar_pct': round(NU.mese.isin([11, 12, 1, 2, 3]).mean() * 100, 1),
                 'nuovi_specie_non_indicata_pct': round(NU.specie_binomio_normalizzata.str.endswith(' spp').mean() * 100, 1),
                 'stock_specie_non_indicata_pct': round(E23.specie_binomio_normalizzata.str.endswith(' spp').mean() * 100, 1),
                 'spariti_per100_stock': round(len(SP) / len(E23) * 100, 2), 'nuovi_per100_stock': round(len(NU) / len(E23) * 100, 2)}
tg = pd.DataFrame({'st': E23.genere.value_counts(), 'sp': SP.genere.value_counts(), 'nu': NU.genere.value_counts(),
                   'nud': NU[NU.anno.between(2023, 2025)].genere.value_counts()}).fillna(0).astype(int)
tg = tg.sort_values('nu', ascending=False)
pia['generi'] = [[g, nomi.get(g, g), int(r.st), int(r.sp), int(r.nu), int(r.nud)] for g, r in tg.iterrows() if r.nu >= 100 or r.st >= 3000]
pia['altri_generi_nuovi'] = int(len(NU) - sum(x[4] for x in pia['generi']))
sp_ = pd.DataFrame({'nu': NU.specie_binomio_normalizzata.value_counts(), 'sp': SP.specie_binomio_normalizzata.value_counts(),
                    'st': E23.specie_binomio_normalizzata.value_counts()}).fillna(0).astype(int)
nome_sp = pd.concat([E25, E23]).groupby('specie_binomio_normalizzata').nome_comune.agg(lambda s: s.dropna().mode().iloc[0] if s.notna().any() else '')
sp_['rk'] = sp_.st.rank(ascending=False, method='min').astype(int)
sp_['tot'] = sp_.nu + sp_.sp
sp_ = sp_.sort_values('tot', ascending=False).head(40)
pia['specie'] = [[b, nome_sp.get(b, ''), int(r.nu), int(r.sp), int(r.st), int(r.rk)] for b, r in sp_.iterrows()]
pia['nil'] = {i: [int((E23.id_nil == i).sum()), int((SP.id_nil == i).sum()), int((NU.id_nil == i).sum())] for i in ids}
json.dump(pia, open(os.path.join(OUT, 'piantagioni.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('ok', len(S1), len(N1), len(S2), len(N2), len(SP), len(NU))
print(json.dumps(res['periodi'], ensure_ascii=False))
print(json.dumps(pia['totali'], ensure_ascii=False))
