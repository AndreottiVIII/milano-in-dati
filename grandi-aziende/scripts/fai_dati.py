# -*- coding: utf-8 -*-
"""
Costruisce i dati della pagina "grandi-aziende" (bozza) a partire dai file ISTAT gia' scaricati.
FONTI (ISTAT, licenza CC BY 4.0):
  - 183_285_DF_DICA_ASIAULP_7  unita' locali (LU) e addetti medi annui (LUEMPDAA) per classe di addetti e settore (Ateco 2 cifre),
      comune di Milano, provincia (ITC45), Lombardia (ITC4), Italia (IT), 2012-2024
      -> istat_scarico_2026-12/raw/183_285_DF_DICA_ASIAULP_7__4terr_015146.csv
  - stessa tabella, tutti i comuni, solo 2024, totale settori      -> grandi-aziende/raw/ASIAULP_7_tutti_2024.csv
  - stessa tabella, altre 6 grandi citta', 2012-2024, totale       -> grandi-aziende/raw/ASIAULP_7_citta.csv
  - DF_DIPS_SIR_IND_TERR_DRT_MUN_1 (indicatori delle unita' locali, 2016-2020; etichette in CL_SIR_INDICATORS)
      -> istat_scarico_2026-12/raw/DF_DIPS_SIR_IND_TERR_DRT_MUN_1__{4terr_015146,15terr_058091}.csv
METODO: nessuna stima. Una classe assente nella tabella = nessuna unita' locale in quella classe (controllato: la somma
        dei comuni della provincia coincide con il dato provinciale). Le quote sono calcolate sul totale della tabella.
Uso: python -I -X utf8 grandi-aziende/scripts/fai_dati.py
Scrive: bozze-grafici/grandi-aziende-v2/data/*.json   e   grandi-aziende/NUMERI.txt
"""
import json, os, sys
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SC = os.path.join(ROOT, 'istat_scarico_2026-12', 'raw')
RAW = os.path.join(ROOT, 'grandi-aziende', 'raw')
OUT = os.path.join(ROOT, 'bozze-grafici', 'grandi-aziende-v2', 'data')
os.makedirs(OUT, exist_ok=True)
CL = ['TOTAL', 'W0_9', 'W10_49', 'W50_249', 'W_GE250']
CN = ['t', 'a', 'b', 'c', 'd']          # t=totale, a=0-9, b=10-49, c=50-249, d=250 e piu'
ANNI = list(range(2012, 2025))
NOTE = []
def nota(s):
    NOTE.append(s); print(s)

def r1(x):
    return None if pd.isna(x) else round(float(x), 1)

def leggi(f, **k):
    return pd.read_csv(f, dtype={'REF_AREA': str, 'ECON_ACTIVITY_NACE_2007': str}, low_memory=False, **k)

# ---------- 1. serie 2012-2024, totale settori, 4 territori ----------
d7 = leggi(os.path.join(SC, '183_285_DF_DICA_ASIAULP_7__4terr_015146.csv'))
d7 = d7[['REF_AREA', 'DATA_TYPE', 'ECON_ACTIVITY_NACE_2007', 'PERS_EMPL_SIZE_CLASS', 'TIME_PERIOD', 'OBS_VALUE']]
tot = d7[d7.ECON_ACTIVITY_NACE_2007 == '0010']

def serie(df, ref):
    """{'LU':{'t':[..13 anni..],'a':..}, 'AD':{...}} per un territorio"""
    out = {}
    for dt, nm in (('LU', 'LU'), ('LUEMPDAA', 'AD')):
        o = {}
        for c, n in zip(CL, CN):
            s = df[(df.REF_AREA == ref) & (df.DATA_TYPE == dt) & (df.PERS_EMPL_SIZE_CLASS == c)].set_index('TIME_PERIOD').OBS_VALUE
            o[n] = [r1(s.get(a, 0.0)) if a in s.index else 0.0 for a in ANNI]
        out[nm] = o
    return out

TERR = {'mi': '015146', 'pr': 'ITC45', 'lo': 'ITC4', 'it': 'IT'}
classi = {'anni': ANNI}
for k, ref in TERR.items():
    classi[k] = serie(tot, ref)
    # controllo: somma delle classi = totale
    for dt in ('LU', 'AD'):
        for i, a in enumerate(ANNI):
            s = sum(classi[k][dt][n][i] for n in 'abcd')
            t = classi[k][dt]['t'][i]
            if abs(s - t) > max(2.0, t * 1e-4):
                nota('ATTENZIONE somma classi != totale: %s %s %s %s %s' % (k, dt, a, s, t))
json.dump(classi, open(os.path.join(OUT, 'classi.json'), 'w', encoding='utf-8'), separators=(',', ':'))

# ---------- 2. settori (Ateco 2 cifre), Milano e Italia, 2024 e 2012 ----------
DIV = {
 '05': 'Estrazione di carbone', '06': 'Estrazione di petrolio e gas', '07': 'Estrazione di minerali metalliferi', '08': 'Altre miniere e cave',
 '09': 'Servizi di supporto alle miniere', '10': 'Industria alimentare', '11': 'Bevande', '12': 'Tabacco', '13': 'Tessile', '14': 'Abbigliamento',
 '15': 'Pelle e calzature', '16': 'Legno', '17': 'Carta', '18': 'Stampa', '19': 'Raffinerie', '20': 'Chimica', '21': 'Farmaceutica',
 '22': 'Gomma e plastica', '23': 'Vetro, ceramica, cemento', '24': 'Metallurgia', '25': 'Prodotti in metallo', '26': 'Elettronica e computer',
 '27': 'Apparecchi elettrici', '28': 'Macchinari', '29': 'Autoveicoli', '30': 'Altri mezzi di trasporto', '31': 'Mobili',
 '32': 'Altre industrie (gioielli, giocattoli, dispositivi medici)', '33': 'Riparazione e installazione di macchine',
 '35': 'Energia elettrica e gas', '36': 'Acqua', '37': 'Fognature', '38': 'Rifiuti', '39': 'Bonifiche',
 '41': 'Costruzione di edifici', '42': 'Strade, ponti e opere civili', '43': 'Impianti e finiture edili',
 '45': 'Commercio e riparazione di auto', '46': 'Commercio all’ingrosso', '47': 'Commercio al dettaglio',
 '49': 'Trasporto terrestre', '50': 'Trasporto marittimo', '51': 'Trasporto aereo', '52': 'Magazzini e logistica', '53': 'Poste e corrieri',
 '55': 'Alberghi', '56': 'Ristoranti e bar', '58': 'Editoria', '59': 'Cinema, video e musica', '60': 'Radio e televisione',
 '61': 'Telecomunicazioni', '62': 'Software e consulenza informatica', '63': 'Servizi di informazione', '64': 'Banche e finanza',
 '65': 'Assicurazioni e pensioni', '66': 'Servizi ausiliari della finanza', '68': 'Attività immobiliari', '69': 'Studi legali e contabili',
 '70': 'Sedi centrali e consulenza di gestione', '71': 'Architettura e ingegneria', '72': 'Ricerca scientifica', '73': 'Pubblicità e ricerche di mercato',
 '74': 'Altre attività professionali', '75': 'Veterinari', '77': 'Noleggio', '78': 'Agenzie per il lavoro', '79': 'Agenzie di viaggio',
 '80': 'Vigilanza e investigazione', '81': 'Pulizie e giardinaggio', '82': 'Servizi d’ufficio e call center', '85': 'Istruzione', '86': 'Sanità',
 '87': 'Assistenza residenziale', '88': 'Assistenza sociale senza alloggio', '90': 'Arte e spettacolo', '91': 'Biblioteche e musei',
 '92': 'Giochi e scommesse', '93': 'Sport e divertimento', '95': 'Riparazione di computer e beni personali', '96': 'Servizi alla persona',
}
sett = d7[(d7.ECON_ACTIVITY_NACE_2007.str.len() == 2) & d7.ECON_ACTIVITY_NACE_2007.str.isdigit() & d7.REF_AREA.isin(['015146', 'IT']) & (d7.TIME_PERIOD == 2024)]
settori = []
for cod in sorted(DIV):
    row = {'c': cod, 'n': DIV[cod]}
    ok = False
    for k, ref in (('mi', '015146'), ('it', 'IT')):
        for dt, nm in (('LU', 'LU'), ('LUEMPDAA', 'AD')):
            s = sett[(sett.ECON_ACTIVITY_NACE_2007 == cod) & (sett.REF_AREA == ref) & (sett.DATA_TYPE == dt)].set_index('PERS_EMPL_SIZE_CLASS').OBS_VALUE
            row[k + nm] = [round(float(s.get(c, 0.0)), 1) if c in s.index else 0.0 for c in CL]
            if row[k + nm][0] > 0:
                ok = True
    if ok:
        settori.append(row)
nomi_mancanti = set(sett.ECON_ACTIVITY_NACE_2007) - set(DIV)
if nomi_mancanti:
    nota('divisioni senza nome: %s' % sorted(nomi_mancanti))
json.dump(settori, open(os.path.join(OUT, 'settori.json'), 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)

# ---------- 3. le sette grandi citta' ----------
CIT = {'015146': 'Milano', '058091': 'Roma', '001272': 'Torino', '037006': 'Bologna', '048017': 'Firenze', '010025': 'Genova', '063049': 'Napoli'}
fc = os.path.join(RAW, 'ASIAULP_7_citta.csv')
citta = None
if os.path.exists(fc):
    dc = leggi(fc)
    dc = dc[['REF_AREA', 'DATA_TYPE', 'ECON_ACTIVITY_NACE_2007', 'PERS_EMPL_SIZE_CLASS', 'TIME_PERIOD', 'OBS_VALUE']]
    dm = tot[tot.REF_AREA == '015146']
    allc = pd.concat([dm, dc[dc.ECON_ACTIVITY_NACE_2007 == '0010']])
    citta = {'anni': ANNI}
    for ref, nome in CIT.items():
        citta[nome] = serie(allc, ref)
    json.dump(citta, open(os.path.join(OUT, 'citta.json'), 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
else:
    nota('MANCA ASIAULP_7_citta.csv')

# ---------- 4. tutti i comuni della provincia (2024) ----------
g = json.load(open(os.path.join(ROOT, 'docs', 'hinterland', 'data', 'comuni.geojson'), encoding='utf-8'))
ids = {f['properties']['i']: (f['properties']['n'], f['properties']['g']) for f in g['features']}
da = leggi(os.path.join(RAW, 'ASIAULP_7_tutti_2024.csv'))
da = da[(da.ECON_ACTIVITY_NACE_2007 == '0010') & (da.TIME_PERIOD == 2024)]
comuni = []
for ref, (n, gr) in ids.items():
    x = da[da.REF_AREA == ref]
    row = {'i': ref, 'n': n, 'g': gr}
    for dt, nm in (('LU', 'LU'), ('LUEMPDAA', 'AD')):
        s = x[x.DATA_TYPE == dt].set_index('PERS_EMPL_SIZE_CLASS').OBS_VALUE
        row[nm] = [round(float(s.get(c, 0.0)), 1) if c in s.index else 0.0 for c in CL]
    comuni.append(row)
# controllo NaN = nessuna sede: somma dei comuni MI (esclusa Monza e Brianza) = provincia (ITC45)
sm = sum(r['LU'][4] for r in comuni if r['g'] in ('MI', 'MILANO'))
nota('sedi 250+: somma dei comuni della provincia di Milano = %d, dato provinciale ISTAT = %d' % (sm, classi['pr']['LU']['d'][-1]))
sa = sum(r['AD'][4] for r in comuni if r['g'] in ('MI', 'MILANO'))
nota('addetti 250+: somma comuni = %.0f, provincia = %.0f' % (sa, classi['pr']['AD']['d'][-1]))
st = sum(r['AD'][0] for r in comuni if r['g'] in ('MI', 'MILANO'))
nota('addetti totale: somma comuni = %.0f, provincia = %.0f' % (st, classi['pr']['AD']['t'][-1]))
json.dump(comuni, open(os.path.join(OUT, 'comuni.json'), 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
# anche i confini (stessi di Hinterland), copiati
import shutil
shutil.copyfile(os.path.join(ROOT, 'docs', 'hinterland', 'data', 'comuni.geojson'), os.path.join(OUT, 'comuni.geojson'))

# ---------- 5. indicatori delle unita' locali (valore aggiunto per addetto, ecc.) ----------
ind = pd.concat([leggi(os.path.join(SC, 'DF_DIPS_SIR_IND_TERR_DRT_MUN_1__4terr_015146.csv')), leggi(os.path.join(SC, 'DF_DIPS_SIR_IND_TERR_DRT_MUN_1__15terr_058091.csv'))])
ind = ind.drop_duplicates(['REF_AREA', 'DATA_TYPE', 'TIME_PERIOD'])
IND = {'va': 'ATFT_VAXPE_LU_RT_EURTH', 'lc': 'ATFT_LCXDE_LUDE_RT_EURTH', 'ht': 'ATFT_PEHTXPE_LU_SH_PCT', 'mp': 'AIAT_MICPEXPE_LU_SH_PCT',
       'mv': 'AIATFT_MICROVAXVA_LU_SH_PCT', 'ie': 'AT_IEXPE_LU_SH_PCT'}
TT = dict(CIT); TT.update({'IT': 'Italia', 'ITC45': 'Provincia di Milano'})
indic = {'anni': [2016, 2017, 2018, 2019, 2020], 'cod': IND}
for ref, nome in TT.items():
    o = {}
    for k, dt in IND.items():
        s = ind[(ind.REF_AREA == ref) & (ind.DATA_TYPE == dt)].set_index('TIME_PERIOD').OBS_VALUE
        o[k] = [r1(s.get(a)) if a in s.index else None for a in indic['anni']]
    indic[nome] = o
json.dump(indic, open(os.path.join(OUT, 'indicatori.json'), 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)

# ---------- numeri ----------
def q(k, dt, i=-1, n='d'):
    return classi[k][dt][n][i] / classi[k][dt]['t'][i] * 100
L = []
L.append('sedi 250+ Milano 2024: %d su %d Italia = %.1f%%' % (classi['mi']['LU']['d'][-1], classi['it']['LU']['d'][-1], classi['mi']['LU']['d'][-1] / classi['it']['LU']['d'][-1] * 100))
L.append('addetti Milano su Italia 2024: %.2f%%' % (classi['mi']['AD']['t'][-1] / classi['it']['AD']['t'][-1] * 100))
for k in TERR:
    L.append('%s quota addetti per classe 2024: %s' % (k, ' '.join('%s=%.1f' % (n, q(k, 'AD', -1, n)) for n in 'abcd')))
    L.append('%s quota addetti 250+ 2012: %.1f  2024: %.1f' % (k, q(k, 'AD', 0), q(k, 'AD', -1)))
for k in TERR:
    L.append('%s quota SEDI per classe 2024: %s' % (k, ' '.join('%s=%.1f' % (n, q(k, 'LU', -1, n)) for n in 'abcd')))
for n in 'abcd':
    L.append('peso di Milano su Italia, sedi classe %s: %.1f%%  addetti: %.1f%%' % (n, classi['mi']['LU'][n][-1] / classi['it']['LU'][n][-1] * 100, classi['mi']['AD'][n][-1] / classi['it']['AD'][n][-1] * 100))
if citta:
    for nome in CIT.values():
        L.append('%s addetti 250+: 2012 %.1f%% 2024 %.1f%%  | addetti tot 2024 %.0f | sedi 250+ %d' % (nome, citta[nome]['AD']['d'][0] / citta[nome]['AD']['t'][0] * 100, citta[nome]['AD']['d'][-1] / citta[nome]['AD']['t'][-1] * 100, citta[nome]['AD']['t'][-1], citta[nome]['LU']['d'][-1]))
for nome in list(CIT.values()) + ['Italia', 'Provincia di Milano']:
    L.append('%s 2020: valore aggiunto per addetto %s, alta tecnologia %s, addetti in microimprese %s' % (nome, indic[nome]['va'][-1], indic[nome]['ht'][-1], indic[nome]['mp'][-1]))
n_gr = sum(1 for r in comuni if r['LU'][4] > 0)
L.append('comuni dei 188 con almeno una sede 250+: %d (provincia di Milano: %d, Monza e Brianza: %d)' % (n_gr, sum(1 for r in comuni if r['LU'][4] > 0 and r['g'] != 'MB'), sum(1 for r in comuni if r['LU'][4] > 0 and r['g'] == 'MB')))
L += NOTE
open(os.path.join(ROOT, 'grandi-aziende', 'NUMERI.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
