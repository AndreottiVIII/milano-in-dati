"""Dati della pagina "La spesa sociale del Comune" (anteprima: bozze-grafici/spesa-sociale-v2/).

FONTE
ISTAT, scarico locale del 2 dicembre 2026 in istat_scarico_2026-12/raw/ (CSV SDMX, licenza CC BY 4.0).
Nessuna richiesta online: si leggono solo i file gia' scaricati.
  1. Indagine sugli interventi e i servizi sociali dei comuni, "Utenti e spesa - prov. e com.":
       47_940_DF_DCIS_SPESESERSOC1_4__4terr_015146.csv  (Milano, Lombardia, Italia)
       47_940_DF_DCIS_SPESESERSOC1_4__15terr_058091.csv (le altre grandi citta')
     DATA_TYPE: EXPMUN spesa dei comuni, EXPUSERS quota pagata dagli utenti, EXPSSN quota del Servizio
     sanitario, EXPESTIM parte stimata (solo Firenze, gia' compresa nelle altre voci), TOTEXP spesa totale, EXPTPOP spesa dei comuni per abitante.
     CATEG_OF_BENEFICIARIES (aree di utenza ISTAT): FAM famiglie e minori, DIS disabili, ADD dipendenze,
     ELD anziani (65 anni e piu'), IMMNOM immigrati, rom, sinti e caminanti, POV poverta', disagio adulti
     e senza dimora, MULBEN multiutenza, TOT totale.
  2. Secondo file per i nidi: "Servizi offerti dai comuni - prov. e com." (servizi per la prima infanzia)
       47_850_DF_DCIS_SERVSOCEDU1_3__4terr_015146.csv e __15terr_058091.csv
  3. Prezzi: indice FOI (famiglie di operai e impiegati) di Milano, base 2015 = 100, media annua, indice generale:
       169_746_DF_DCSP_FOI2B2015_1__4terr_015146.csv (REF_AREA ITC45 = Milano capoluogo, MEASURE 4, COICOP 00)
  4. Abitanti, solo per il controllo: 22_315_DF_DCIS_POPORESBIL1_24__4terr_015146.csv (bilancio demografico 2023).
Citta': 015146 Milano, 001272 Torino, 010025 Genova, 037006 Bologna, 048017 Firenze, 058091 Roma, 063049 Napoli; IT Italia.

METODO
- "Per abitante" = EXPTPOP di ISTAT (spesa dei comuni divisa per i residenti). Non contiene la parte
  pagata dagli utenti ne' quella del Servizio sanitario.
- Euro di oggi = euro del 2025: valore x FOI Milano 2025 / FOI Milano dell'anno (2015 = 100).
  La pagina "Bilancio del Comune" usa il FOI nazionale; qui usiamo quello di Milano, che ISTAT pubblica
  nello stesso scarico (la differenza tra i due indici nel 2015-2023 e' di pochi decimi; il programma stampa
  anche la variazione calcolata con il FOI nazionale senza tabacchi).
- Per area: euro per abitante dell'area = EXPTPOP del totale x (EXPMUN dell'area / EXPMUN del totale):
  le aree sommano esattamente al totale per abitante. (ISTAT per le singole aree divide per la popolazione
  di riferimento, per esempio gli anziani: qui no, si divide per tutti, per confrontare le aree tra loro.)
- Quota pagata dagli utenti = EXPUSERS / TOTEXP, totale e per pezzi: nidi e servizi per la prima infanzia
  (servizi DNUR, CONTNUR, ISERIDC, CONTINN dell'area famiglie), anziani (area ELD), il resto.
  Per gli anziani si indica anche la parte che viene dalle strutture residenziali (servizi CONTRES e RESIDS).

CONTROLLI (il programma si ferma se uno non torna)
- TOTEXP = EXPMUN + EXPUSERS + EXPSSN in tutte le righe del totale (EXPESTIM di Firenze e' gia' dentro).
- La somma delle 7 aree = totale (stesso livello: mai aree e servizi insieme).
- Nell'area famiglie la somma dei servizi = totale dell'area.
- Milano 2023: spesa del Comune / media dei residenti a inizio e fine anno = EXPTPOP (entro 1 euro).
- Nidi: spesa totale e quota utenti dei quattro servizi per la prima infanzia = quelle del secondo file
  (SERVSOCEDU1_3, TYPE_SOCIO_EDUC_SERVICE ALL), per le 7 citta' nel 2023 (entro 1 euro).

Uso: python -I -X utf8 spesa-sociale/scripts/build_dati.py
"""
import json
import os

import pandas as pd

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'bozze-grafici', 'spesa-sociale-v2', 'data')

CITTA = {'015146': 'Milano', '037006': 'Bologna', '048017': 'Firenze', '001272': 'Torino', '058091': 'Roma',
         '010025': 'Genova', '063049': 'Napoli', 'IT': 'Italia'}
AREE = [('FAM', 'Famiglie e minori'), ('DIS', 'Disabili'), ('ELD', 'Anziani'),
        ('POV', 'Povertà e senza dimora'), ('IMMNOM', 'Immigrati, rom e sinti'), ('ALTRO', 'Dipendenze e altro')]
NIDI = ['DNUR', 'CONTNUR', 'ISERIDC', 'CONTINN']
ANNO = '2023'
A0, A1 = 2015, 2023     # serie in euro di oggi
BASE = '2025'           # euro di oggi = euro del 2025


def leggi(fn):
    p = os.path.join(RAW, fn)
    cols = pd.read_csv(p, nrows=0).columns.tolist()
    use = [c for c in cols if not c.startswith('NOTE_') and c != 'DATAFLOW']
    df = pd.read_csv(p, usecols=use, dtype=str)
    df['OBS_VALUE'] = pd.to_numeric(df['OBS_VALUE'], errors='coerce')
    return df


def ok(cond, msg):
    if not cond:
        raise SystemExit('CONTROLLO FALLITO: ' + msg)
    print('ok  ', msg)


def scrivi(nome, obj):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, nome), 'w', encoding='utf-8', newline='') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    print('scritto', nome, os.path.getsize(os.path.join(OUT, nome)), 'byte')


# ---------- lettura ----------
s = pd.concat([leggi('47_940_DF_DCIS_SPESESERSOC1_4__4terr_015146.csv'),
               leggi('47_940_DF_DCIS_SPESESERSOC1_4__15terr_058091.csv')]).drop_duplicates()
s = s[s.REF_AREA.isin(list(CITTA) + ['ITC4'])]
tot = s[(s.CATEGORY_OF_SERVICE == 'ALL') & (s.CATEG_OF_BENEFICIARIES == 'TOT')].pivot_table(
    index=['REF_AREA', 'TIME_PERIOD'], columns='DATA_TYPE', values='OBS_VALUE')
area = s[(s.CATEGORY_OF_SERVICE == 'ALL') & (s.CATEG_OF_BENEFICIARIES != 'TOT')].pivot_table(
    index=['REF_AREA', 'TIME_PERIOD'], columns=['DATA_TYPE', 'CATEG_OF_BENEFICIARIES'], values='OBS_VALUE')
serv = s[(s.CATEGORY_OF_SERVICE != 'ALL')].pivot_table(
    index=['REF_AREA', 'TIME_PERIOD', 'CATEG_OF_BENEFICIARIES'], columns=['DATA_TYPE', 'CATEGORY_OF_SERVICE'],
    values='OBS_VALUE', aggfunc='sum')

# ---------- controlli ----------
t = tot.dropna(subset=['TOTEXP'])
somma = t.EXPMUN + t.EXPUSERS + t.EXPSSN.fillna(0)
ok(((somma / t.TOTEXP - 1).abs() < 1e-6).all(), 'spesa totale = Comune + utenti + Servizio sanitario, %d righe (la parte stimata di Firenze sta dentro la spesa del Comune)' % len(t))
for dt in ['EXPMUN', 'EXPUSERS', 'TOTEXP']:
    sa = area[dt].sum(axis=1)
    tt = tot[dt].reindex(sa.index)
    m = tt > 0
    ok(((sa[m] / tt[m] - 1).abs() < 1e-6).all(), 'somma delle 7 aree = totale (%s), %d righe' % (dt, m.sum()))
fam = serv.xs('FAM', level='CATEG_OF_BENEFICIARIES')
fa = area[('TOTEXP', 'FAM')]
fs = fam['TOTEXP'].sum(axis=1).reindex(fa.index)
m = fa > 0
ok(((fs[m] / fa[m] - 1).abs() < 1e-6).all(), 'area famiglie: somma dei servizi = totale dell\'area, %d righe' % m.sum())

pop = leggi('22_315_DF_DCIS_POPORESBIL1_24__4terr_015146.csv')
pm = pop[(pop.REF_AREA == '015146') & (pop.SEX == '9') & (pop.TIME_PERIOD == ANNO)]
b0 = pm[pm.DATA_TYPE == 'BEG'].OBS_VALUE.iloc[0]
b1 = pm[pm.DATA_TYPE == 'DEC_CP'].OBS_VALUE.iloc[0]
calc = tot.loc[('015146', ANNO), 'EXPMUN'] / ((b0 + b1) / 2)
ok(abs(calc - tot.loc[('015146', ANNO), 'EXPTPOP']) < 1,
   'Milano %s: %.0f euro / %d residenti medi = %.1f euro, ISTAT %d' % (ANNO, tot.loc[('015146', ANNO), 'EXPMUN'], (b0 + b1) / 2, calc, tot.loc[('015146', ANNO), 'EXPTPOP']))

e2 = pd.concat([leggi('47_850_DF_DCIS_SERVSOCEDU1_3__4terr_015146.csv'),
                leggi('47_850_DF_DCIS_SERVSOCEDU1_3__15terr_058091.csv')]).drop_duplicates()
e2 = e2[(e2.TYPE_MANAGEMENT == 'ALL') & (e2.TYPE_SOCIO_EDUC_SERVICE == 'ALL') & (e2.TIME_PERIOD == ANNO)].pivot_table(
    index='REF_AREA', columns='DATA_TYPE', values='OBS_VALUE')


def nidi(c, dt):
    r = fam.loc[(c, ANNO)][dt]
    return float(sum(r.get(k, 0) if pd.notna(r.get(k, 0)) else 0 for k in NIDI))


for c in CITTA:
    if c == 'IT':
        continue
    for dt in ['TOTEXP', 'EXPUSERS']:
        ok(abs(nidi(c, dt) - e2.loc[c, dt]) < 1, 'nidi %s %s: %.0f = secondo file %.0f' % (CITTA[c], dt, nidi(c, dt), e2.loc[c, dt]))

# ---------- prezzi ----------
f = leggi('169_746_DF_DCSP_FOI2B2015_1__4terr_015146.csv')
f = f[(f.REF_AREA == 'ITC45') & (f.MEASURE == '4') & (f.E_COICOP_REV_ISTAT == '00')].set_index('TIME_PERIOD').OBS_VALUE.to_dict()
f['2015'] = 100.0
# per confronto: FOI nazionale senza tabacchi (quello della pagina Bilancio del Comune), stessa base
fn = leggi('169_746_DF_DCSP_FOI2B2015_1__4terr_015146.csv')
fn = fn[(fn.REF_AREA == 'IT') & (fn.MEASURE == '4') & (fn.E_COICOP_REV_ISTAT == '00ST')].set_index('TIME_PERIOD').OBS_VALUE.to_dict()
fn['2015'] = 100.0
ok(all(str(y) in f for y in range(A0, int(BASE) + 1)), 'FOI Milano presente dal %d al %s' % (A0, BASE))


def oggi(v, anno):
    return v * f[BASE] / f[str(anno)]


# ---------- 1. citta' ----------
citta = []
for c, n in CITTA.items():
    r = tot.loc[(c, ANNO)]
    ar = area.loc[(c, ANNO)]
    pc = {}
    for k, _ in AREE:
        e = (ar[('EXPMUN', 'ADD')] + ar[('EXPMUN', 'MULBEN')]) if k == 'ALTRO' else ar[('EXPMUN', k)]
        pc[k] = round(float(r.EXPTPOP * e / r.EXPMUN), 2)
    ni_u, ni_t = nidi(c, 'EXPUSERS'), nidi(c, 'TOTEXP')
    an_u = float(ar[('EXPUSERS', 'ELD')])
    citta.append({
        'cod': c, 'n': n,
        'pc': float(r.EXPTPOP),
        'pc2015': float(tot.loc[(c, '2015'), 'EXPTPOP']),
        'mun_mln': round(float(r.EXPMUN) / 1e6, 2),
        'tot_mln': round(float(r.TOTEXP) / 1e6, 2),
        'ute_mln': round(float(r.EXPUSERS) / 1e6, 2),
        'ute_p': round(float(r.EXPUSERS / r.TOTEXP * 100), 2),
        'ute_nidi_p': round(ni_u / float(r.TOTEXP) * 100, 2),
        'ute_anz_p': round(an_u / float(r.TOTEXP) * 100, 2),
        'ute_altro_p': round((float(r.EXPUSERS) - ni_u - an_u) / float(r.TOTEXP) * 100, 2),
        'ute_nidi_mln': round(ni_u / 1e6, 2),
        'ute_anz_mln': round(an_u / 1e6, 2),
        'ute_anz_resid_mln': round(float(sum(serv.loc[(c, ANNO, 'ELD')][('EXPUSERS', k)] for k in ('CONTRES', 'RESIDS'))) / 1e6, 2),
        'nidi_ute_p': round(ni_u / ni_t * 100, 2) if ni_t else None,
        'nidi_tot_mln': round(ni_t / 1e6, 2),
        'nidi_mun_mln': round(nidi(c, 'EXPMUN') / 1e6, 2),
        'fam_mun_mln': round(float(ar[('EXPMUN', 'FAM')]) / 1e6, 2),
        'ute_2015_p': round(float(tot.loc[(c, '2015'), 'EXPUSERS'] / tot.loc[(c, '2015'), 'TOTEXP'] * 100), 2),
        'stimata_mln': round(float(r.get('EXPESTIM', 0)) / 1e6, 2) if pd.notna(r.get('EXPESTIM', 0)) else 0.0,
        'area_pc': pc,
        'area_quota': {k: round(float(((ar[('EXPMUN', 'ADD')] + ar[('EXPMUN', 'MULBEN')]) if k == 'ALTRO' else ar[('EXPMUN', k)]) / r.EXPMUN * 100), 2) for k, _ in AREE},
    })
    ok(abs(sum(pc.values()) - r.EXPTPOP) < 0.05, '%s: le aree per abitante sommano a %d' % (n, r.EXPTPOP))
    ok(abs(citta[-1]['ute_nidi_p'] + citta[-1]['ute_anz_p'] + citta[-1]['ute_altro_p'] - citta[-1]['ute_p']) < 0.02, '%s: nidi + anziani + resto = quota utenti' % n)

lomb = float(tot.loc[('ITC4', ANNO), 'EXPTPOP'])

# ---------- 2. serie di Milano ----------
serie = []
for y in range(A0, A1 + 1):
    r = tot.loc[('015146', str(y))]
    ar = area.loc[('015146', str(y))]
    serie.append({'a': y, 'pc': float(r.EXPTPOP), 'pc_oggi': round(oggi(float(r.EXPTPOP), y), 2), 'foi': f[str(y)],
                  'mun_mln': round(float(r.EXPMUN) / 1e6, 2), 'mun_oggi_mln': round(oggi(float(r.EXPMUN), y) / 1e6, 2),
                  'ute_p': round(float(r.EXPUSERS / r.TOTEXP * 100), 2),
                  'aree_mln': {k: round(float(((ar[('EXPMUN', 'ADD')] + ar[('EXPMUN', 'MULBEN')]) if k == 'ALTRO' else ar[('EXPMUN', k)])) / 1e6, 2) for k, _ in AREE}})
s0, s1 = serie[0], serie[-1]
var_reale = (s1['pc_oggi'] / s0['pc_oggi'] - 1) * 100
var_nom = (s1['pc'] / s0['pc'] - 1) * 100
print('Milano per abitante %d -> %d: %.0f -> %.0f euro di allora (%+.1f%%); %.1f -> %.1f euro del %s (%+.1f%%)'
      % (A0, A1, s0['pc'], s1['pc'], var_nom, s0['pc_oggi'], s1['pc_oggi'], BASE, var_reale))
ok(abs(var_reale - (-7.8)) < 0.05, 'variazione reale 2015-2023 = -7,8% come in IDEE_2.md')
var_reale_naz = (s1['pc'] / fn[str(A1)] * 100 / s0['pc'] - 1) * 100
print('con il FOI nazionale senza tabacchi: %+.1f%%' % var_reale_naz)
prima = {str(y): float(tot.loc[('015146', str(y)), 'EXPTPOP']) for y in (2013, 2014)}

# ---------- riepilogo ----------
C = {x['cod']: x for x in citta}
mi = C['015146']
altre = [x for x in citta if x['cod'] not in ('015146', 'IT')]
rp = {
    'anno': int(ANNO), 'base_prezzi': int(BASE), 'a0': A0, 'a1': A1,
    'pc': mi['pc'], 'pc_bologna': C['037006']['pc'], 'pc_torino': C['001272']['pc'], 'pc_roma': C['058091']['pc'],
    'pc_italia': C['IT']['pc'], 'pc_lombardia': lomb,
    'rango': 1 + sum(1 for x in altre if x['pc'] > mi['pc']), 'n_citta': len(altre) + 1,
    'var_reale_p': round(var_reale, 1), 'var_nom_p': round(var_nom, 1), 'var_reale_naz_p': round(var_reale_naz, 1),
    'foi_naz_a1': fn[str(A1)],
    'pc0_oggi': s0['pc_oggi'], 'pc1_oggi': s1['pc_oggi'], 'pc0': s0['pc'], 'pc1': s1['pc'],
    'foi_a1': f[str(A1)], 'foi_base': f[BASE],
    'mun_mln': mi['mun_mln'], 'tot_mln': mi['tot_mln'], 'ute_mln': mi['ute_mln'], 'ute_p': mi['ute_p'],
    'ute_p_italia': C['IT']['ute_p'], 'ute_2015_p': mi['ute_2015_p'],
    'nidi_ute_p': mi['nidi_ute_p'], 'quota_fam': mi['area_quota']['FAM'],
    'prima_2015': prima,
    'abitanti_controllo': {'inizio': int(b0), 'fine': int(b1), 'calcolato': round(float(calc), 1)},
}
scrivi('citta.json', {'anno': int(ANNO), 'aree': [{'k': k, 'n': n} for k, n in AREE], 'citta': citta, 'lombardia_pc': lomb})
scrivi('serie.json', {'base': int(BASE), 'serie': serie})
scrivi('riepilogo.json', rp)

# tabella scaricabile
rows = ['anno;citta;spesa_comune_euro_per_abitante;spesa_comune_milioni;spesa_totale_milioni;pagato_utenti_milioni;quota_utenti_pct']
for c, n in CITTA.items():
    for y in range(2013, int(ANNO) + 1):
        if (c, str(y)) not in tot.index or pd.isna(tot.loc[(c, str(y)), 'EXPTPOP']):
            continue
        r = tot.loc[(c, str(y))]
        rows.append('%d;%s;%d;%.2f;%.2f;%.2f;%.1f' % (y, n, r.EXPTPOP, r.EXPMUN / 1e6, r.TOTEXP / 1e6, r.EXPUSERS / 1e6, r.EXPUSERS / r.TOTEXP * 100))
with open(os.path.join(OUT, 'spesa_sociale_citta.csv'), 'w', encoding='utf-8', newline='') as g:
    g.write('\n'.join(rows) + '\n')
print('scritto spesa_sociale_citta.csv', len(rows) - 1, 'righe')
