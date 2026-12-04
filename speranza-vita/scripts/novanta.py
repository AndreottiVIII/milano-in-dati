"""Capitolo "Quanti arrivano a 90 anni" della pagina speranza-vita: scrive docs/speranza-vita/data/novanta.json.

Uso: python -I -X utf8 speranza-vita/scripts/novanta.py      (dalla radice del repo; solo lettura dei CSV locali, nessuna richiesta online)

FONTE
  ISTAT, Tavole di mortalita' (dataflow 26_295_DF_DCIS_MORTALITA1), CC BY 4.0, scaricate il 2 dicembre 2026:
  - istat_scarico_2026-12/raw/26_295_DF_DCIS_MORTALITA1_2__4terr_015146.csv   singole eta', IT ITC4 ITC45, 1974-2025
  - istat_scarico_2026-12/raw/26_295_DF_DCIS_MORTALITA1_2__12terr_058091.csv  singole eta', 6 grandi province, 1992-2025
  - istat_scarico_2026-12/raw/26_295_DF_DCIS_MORTALITA1_1__4terr_015146.csv   classi di eta' (solo per un controllo)
  Nomi dei territori: codelist ufficiale CL_ITTER107 in raw/_codelist_CL_ITTER107.xml (letta qui sotto, non dedotta).

METODO
  - "Su 100 nati, quanti arrivano a 80 / 90 anni" = sopravviventi della tavola (SURVIVORS) a 80 / 90 anni divisi 1.000
    (la tavola parte da 100.000 nati). Vuol dire: con i rischi di morte di quell'anno a ogni eta'.
  - Speranza di vita alla nascita = LIFEXP a eta' Y0.
  - Serie lunga 1974-2025: Lombardia (ITC4) contro Italia. NON si usa la provincia di Milano (ITC45) per la serie lunga:
    nei file ISTAT fino al 2008-2009 comprende anche Monza e Brianza, quindi i confini cambiano.
  - Confronto tra province: solo l'ultimo anno (2025), con i confini di oggi.

CONTROLLI (si ferma se uno non torna)
  1. SURVIVORS a 0 anni = 100.000 per ogni territorio, anno e sesso.
  2. LIFEXP a Y0 (singole eta') = LIFEXP a Y_UN4 (classi di eta') entro 0,05 anni, per IT ITC4 ITC45.
  3. Secondo file: speranza di vita della Lombardia e dell'Italia contro "Il Bes dei territori" gia' usato dalla pagina
     (docs/speranza-vita/data/citta_anno.csv, 2012-2024), entro 0,15 anni (il Bes arrotonda a un decimale).
  4. Sopravviventi decrescenti con l'eta' (a 80 >= a 90).
"""
import os, re, json
import pandas as pd

QUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(QUI))
RAW = os.path.join(REPO, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(REPO, 'docs', 'speranza-vita', 'data', 'novanta.json')


def leggi(fn):
    p = os.path.join(RAW, fn)
    cols = [c for c in pd.read_csv(p, nrows=0).columns if not c.startswith('NOTE_') and c != 'DATAFLOW']
    d = pd.read_csv(p, usecols=cols, dtype=str)
    d['OBS_VALUE'] = pd.to_numeric(d['OBS_VALUE'], errors='coerce')
    return d


def nomi(codici):
    t = open(os.path.join(RAW, '_codelist_CL_ITTER107.xml'), encoding='utf-8').read()
    out = {}
    for c in codici:
        m = re.search(r'<[^>]*Code id="%s"[^>]*>(.*?)</[^>]*Code>' % c, t, re.S)
        nm = [x for x in re.findall(r'xml:lang="it">([^<]*)', m.group(1)) if not x.isdigit()]
        out[c] = nm[0]
    return out


AVVISI = []
def check(cond, testo):
    print(('ok  ' if cond else '!!  ') + testo)
    if not cond:
        AVVISI.append(testo)


s1 = pd.concat([leggi('26_295_DF_DCIS_MORTALITA1_2__4terr_015146.csv'),
                leggi('26_295_DF_DCIS_MORTALITA1_2__12terr_058091.csv')])
s1 = s1[s1.DATA_TYPE.isin(['SURVIVORS', 'LIFEXP']) & s1.AGE.isin(['Y0', 'Y80', 'Y90'])]
s1['k'] = s1.DATA_TYPE + '_' + s1.AGE
p = s1.pivot_table(index=['REF_AREA', 'SEX', 'TIME_PERIOD'], columns='k', values='OBS_VALUE').reset_index()
p['anno'] = p.TIME_PERIOD.astype(int)

# controllo 1 e 4
check((p.SURVIVORS_Y0 == 100000).all(), 'sopravviventi a 0 anni sempre 100.000 (%d tavole)' % len(p))
check((p.SURVIVORS_Y80 >= p.SURVIVORS_Y90).all(), 'sopravviventi a 80 >= a 90 in ogni tavola')

# controllo 2: LIFEXP singole eta' contro classi di eta'
c = leggi('26_295_DF_DCIS_MORTALITA1_1__4terr_015146.csv')
c = c[(c.DATA_TYPE == 'LIFEXP') & (c.AGE == 'Y_UN4')][['REF_AREA', 'SEX', 'TIME_PERIOD', 'OBS_VALUE']]
m = p.merge(c, on=['REF_AREA', 'SEX', 'TIME_PERIOD'])
dmax = (m.LIFEXP_Y0 - m.OBS_VALUE).abs().max()
check(len(m) == 2 * 3 * 52 + 3 * 34 and dmax <= 0.05,   # IT e ITC4 dal 1974, ITC45 solo dal 1992
      'speranza di vita: singole eta\' = classi di eta\' (%d righe, scarto max %.3f)' % (len(m), dmax))

# controllo 3: Bes dei territori (secondo file)
bes = pd.read_csv(os.path.join(REPO, 'docs', 'speranza-vita', 'data', 'citta_anno.csv'), sep=';', decimal=',')
scarti = []
for terr, nb in [('ITC4', 'Lombardia'), ('IT', 'Italia')]:
    for sx, nsx in [('1', 'Maschi'), ('2', 'Femmine'), ('9', 'Totale')]:
        q = p[(p.REF_AREA == terr) & (p.SEX == sx)].set_index('anno').LIFEXP_Y0
        for _, r in bes.iterrows():
            scarti.append(abs(q[int(r.anno)] - r['bes_%s_%s' % (nb, nsx)]))
check(max(scarti) <= 0.15, 'Lombardia e Italia contro il Bes 2012-2024: %d confronti, scarto max %.2f anni' % (len(scarti), max(scarti)))


def v(terr, sx, anno, col, d=1):
    x = p[(p.REF_AREA == terr) & (p.SEX == sx) & (p.anno == anno)][col]
    return round(float(x.iloc[0]) / (1000 if col.startswith('SURV') else 1), d)


# serie lunga Lombardia - Italia
serie = []
for a in range(1974, 2026):
    row = {'anno': a}
    for terr, k in [('ITC4', 'lomb'), ('IT', 'it')]:
        for sx, ks in [('1', 'M'), ('2', 'F'), ('9', 'T')]:
            row['p90_%s_%s' % (ks, k)] = v(terr, sx, a, 'SURVIVORS_Y90')
            row['p80_%s_%s' % (ks, k)] = v(terr, sx, a, 'SURVIVORS_Y80')
            row['e0_%s_%s' % (ks, k)] = v(terr, sx, a, 'LIFEXP_Y0', 2)
    serie.append(row)
S = pd.DataFrame(serie).set_index('anno')


def sorpasso_di(col_l, col_i, pari):
    """Senza contare il 2020 (Covid, quando la Lombardia torna sotto):
    ultimo anno con la Lombardia chiaramente sotto l'Italia (scarto < -pari) e primo anno da cui resta sempre
    chiaramente sopra (scarto > +pari). Gli anni in mezzo sono "pari". Si dice a parte che nel 2020 era sotto."""
    d = (S[col_l] - S[col_i]).drop(2020)
    sotto = d.index[d < -pari]
    ult = int(sotto.max())
    non_sopra = d.index[d <= pari]
    dal = int(non_sopra.max()) + 1
    return {'ultimo_anno_sotto': ult, 'sempre_sopra_dal': dal, 'scarto_2020': round(float(S.loc[2020, col_l] - S.loc[2020, col_i]), 2),
            'soglia_pari': pari}


sorpasso = {}
for ks in ['M', 'F', 'T']:
    sorpasso['e0_' + ks] = sorpasso_di('e0_%s_lomb' % ks, 'e0_%s_it' % ks, 0.05)    # anni
    sorpasso['p90_' + ks] = sorpasso_di('p90_%s_lomb' % ks, 'p90_%s_it' % ks, 0.05)  # su 100 nati
check(all(v['scarto_2020'] < 0 for v in sorpasso.values()), "nel 2020 la Lombardia e' sotto l'Italia per ogni misura (Covid)")


# confronto tra le grandi province, 2025
PROV = ['ITC45', 'ITC11', 'ITC33', 'ITD55', 'ITE14', 'ITE43', 'ITF33']
NM = nomi(PROV + ['ITC4', 'IT'])
prov = []
for t in PROV + ['ITC4', 'IT']:
    o = {'cod': t, 'nome': NM[t]}
    for sx, ks in [('1', 'M'), ('2', 'F'), ('9', 'T')]:
        o['p90_' + ks] = v(t, sx, 2025, 'SURVIVORS_Y90')
        o['p80_' + ks] = v(t, sx, 2025, 'SURVIVORS_Y80')
        o['e0_' + ks] = v(t, sx, 2025, 'LIFEXP_Y0', 2)
    prov.append(o)
rank = {ks: [o['nome'] for o in sorted([o for o in prov if o['cod'] in PROV], key=lambda o: -o['p90_' + ks])] for ks in 'MFT'}

out = {
    'fonte': 'ISTAT, Tavole di mortalita\' (26_295_DF_DCIS_MORTALITA1_2), CC BY 4.0, scaricate il 2 dicembre 2026',
    'nota': 'p90/p80 = su 100 nati, quanti arriverebbero a 90/80 anni con i rischi di morte di quell\'anno (sopravviventi della tavola / 1.000). '
            'e0 = speranza di vita alla nascita. Serie lunga: Lombardia (ITC4) e Italia, confini stabili. '
            'La provincia di Milano (ITC45) e\' usata solo per il 2025: fino al 2008-2009 nei file ISTAT comprende Monza e Brianza.',
    'anno_ultimo': 2025,
    'serie': [dict(anno=a, **{k: S.loc[a, k] for k in S.columns}) for a in S.index],
    'sorpasso': sorpasso,
    'province_2025': prov,
    'classifica_p90_2025': rank,
    'controlli_falliti': AVVISI,
}
s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    f.write(s)
print('scritto', OUT, len(s.encode()), 'byte')
print('sorpasso:', json.dumps(sorpasso))
print('classifica:', json.dumps(rank, ensure_ascii=False))
for o in prov:
    print(o)
print(S.loc[[1974, 1980, 1990, 1992, 2000, 2004, 2007, 2019, 2020, 2024, 2025]].to_string())
if AVVISI:
    raise SystemExit('CONTROLLI FALLITI: ' + '; '.join(AVVISI))
