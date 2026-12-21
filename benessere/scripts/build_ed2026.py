"""Bes dei territori, edizione 2026: costruisce pulito/bes_lungo.csv e pulito/indicatori.csv dall'edizione 2026 (IstatData, SDMX).
Uso: python -I -X utf8 build_ed2026.py <benessere assoluto>
Sostituisce build.py (che legge i file Excel dell'edizione 2025): stesso formato di uscita, cosi' analisi.py e pagina.py restano uguali.

Legge:  raw/ed2026/t1.csv ... t12.csv   (flusso IT1,DF_BES_TERRIT_0T, sesso = totale, dal 2004; un file per tema BES_01..BES_12;
                                         scaricati il 21/12/2026 con richieste distanziate, vedi NOTE.md)
        raw/ed2026/codelists.json         (nomi di territori e indicatori dalla struttura dati ISTAT BES_TERRIT 1.1)
        pulito/indicatori_ed2025.csv      (metadati e direzione degli indicatori dell'edizione 2025: copia di pulito/indicatori.csv prima di questo programma)
        pulito/bes_lungo_ed2025.csv       (solo per il confronto tra edizioni; facoltativo)
Scrive: pulito/bes_lungo.csv, pulito/indicatori.csv, pulito/controlli_build.json, pulito/controlli_confronto.json,
        pulito/confronto_ed2025_ed2026.csv

Regole:
 - la direzione (polarita) resta quella scritta da ISTAT per l'edizione 2025 (alias_polarita.csv): gli indicatori nuovi dell'edizione 2026 non
   hanno una direzione scritta da ISTAT e restano 'assente' (solo valori, fuori da posti e graduatorie);
 - il testo dei valori (valore_grezzo) ha le stesse cifre decimali per tutto l'indicatore (ISTAT nel file SDMX toglie gli zeri finali)."""
import sys, json, pathlib, re
import pandas as pd

base = pathlib.Path(sys.argv[1])
raw = base / 'raw' / 'ed2026'
P = base / 'pulito'

CM14 = ['Torino', 'Genova', 'Milano', 'Venezia', 'Bologna', 'Firenze', 'Roma', 'Napoli', 'Bari',
        'Reggio di Calabria', 'Palermo', 'Messina', 'Catania', 'Cagliari']
RIPART = {'ITC': 'Nord-ovest', 'ITD': 'Nord-est', 'ITE': 'Centro', 'ITF': 'Sud', 'ITG': 'Isole', 'ITCD': 'Nord', 'ITFG': 'Mezzogiorno'}
DOMINI = {'BES_01': 'Salute', 'BES_02': 'Istruzione e formazione', 'BES_03': 'Lavoro e conciliazione dei tempi di vita',
          'BES_04': 'Benessere economico', 'BES_05': 'Relazioni sociali', 'BES_06': 'Politica e istituzioni', 'BES_07': 'Sicurezza',
          'BES_08': 'Benessere soggettivo', 'BES_09': 'Paesaggio e patrimonio culturale', 'BES_10': 'Ambiente',
          'BES_11': 'Innovazione, ricerca e creatività', 'BES_12': 'Qualità dei servizi'}
UNITA = {'VAL_PERC': 'Valori percentuali', 'EURO': 'Euro', 'PER_100THOU_INHA': 'Per 100.000 abitanti'}

J = json.load(open(raw / 'codelists.json', encoding='utf-8'))
TERR = {k: v['it'] for k, v in J['CL_ITTER107'].items()}
NOMI_IND = {k: v['it'] for k, v in J['CL_BES_INDICATOR'].items()}
DEF_IND = {k: v['it'] for k, v in J['CL_BES_INDICATOR_NOTE'].items()}

df = pd.concat([pd.read_csv(f, dtype=str) for f in sorted(raw.glob('t*.csv'))], ignore_index=True)
df = df[df.SEX == 'T'].copy()
df = df.dropna(subset=['OBS_VALUE'])
assert df.EDITION.unique().tolist() == ['2026'], df.EDITION.unique()

old = pd.read_csv(P / 'indicatori_ed2025.csv', dtype=str).fillna('')
oldmap = old.set_index('codice')


def nome_terr(code):
    if code == 'IT':
        return 'Italia'
    if code in RIPART:
        return RIPART[code]
    if code == 'ITC20':
        return 'Aosta'
    n = TERR[code].replace(' / ', '/')
    if code == 'ITDA':
        return 'Trentino-Alto Adige/Südtirol'
    return n


PROV107 = set(c for c in pd.read_csv(raw / 't1.csv', dtype=str, usecols=['REF_AREA']).REF_AREA.unique() if len(c) == 5)   # 107 province attuali (tema Salute)


def tipo_terr(code):
    if code == 'IT':
        return 'italia'
    if code in RIPART:
        return 'ripartizione'
    if len(code) == 4:
        return 'regione'
    return 'provincia' if code in PROV107 else 'provincia_storica'


aree = pd.DataFrame({'REF_AREA': sorted(df.REF_AREA.unique())})
aree['territorio'] = aree.REF_AREA.map(nome_terr)
aree['tipo_territorio'] = aree.REF_AREA.map(tipo_terr)
aree['citta_metropolitana'] = (aree.territorio.isin(CM14)) & (aree.tipo_territorio == 'provincia')
assert (aree.tipo_territorio == 'provincia').sum() == 107, (aree.tipo_territorio == 'provincia').sum()
assert aree.citta_metropolitana.sum() == 14
assert aree.territorio.is_unique

# decimali per indicatore: massimo di cifre dopo il punto in tutto l'indicatore (ISTAT toglie gli zeri finali)
df['dec'] = df.OBS_VALUE.str.split('.').str[1].fillna('').str.len()
decind = df.groupby('DATA_TYPE').dec.max()
df['valore'] = pd.to_numeric(df.OBS_VALUE)
df['valore_grezzo'] = [('%.*f' % (int(decind[c]), v)).replace('.', ',') for c, v in zip(df.DATA_TYPE, df.valore)]

# ---------------- indicatori (metadati) ----------------
codici = sorted(df.DATA_TYPE.unique())
rows = []
for c in codici:
    sub = df[df.DATA_TYPE == c]
    if c in oldmap.index:
        r = oldmap.loc[c].to_dict()
        r['codice'] = c
        r['dominio'] = r['dominio']  # nome del tema come nell'edizione 2025
    else:
        um = sub.UNIT_MEAS.dropna().iloc[0] if sub.UNIT_MEAS.notna().any() else ''
        dom = DOMINI[sub.DOMAIN.iloc[0]]
        r = dict(codice=c, dominio_dati=dom, indicatore=NOMI_IND[c][:1].upper() + NOMI_IND[c][1:], unita=UNITA.get(um, um),
                 fonte_dato='', dominio=dom, tipo_indicatore='', num_indicatore='', indicatore_meta=NOMI_IND[c],
                 definizione=DEF_IND.get(c, ''), unita_meta='', fonte_ente='', polarita='', livello_polarita='assente',
                 nome_in_nota_istat='', motivo_polarita='Indicatore nuovo dell\'edizione 2026: ISTAT non ne scrive la direzione',
                 fonte_polarita='')
    # il tema dei dati 2026 e' quello del file (BES_xx)
    r['dominio'] = DOMINI[sub.DOMAIN.iloc[0]]
    r['dominio_dati'] = r['dominio']
    rows.append(r)
ind = pd.DataFrame(rows)
ind['livello_polarita'] = ind['livello_polarita'].replace('', 'assente')
ind['_o'] = ind.num_indicatore.replace('', 'zz')
ordine_temi = {v: k for k, v in enumerate(DOMINI.values())}    # stesso ordine dei temi di ISTAT (BES_01...BES_12): la pagina lo usa per le etichette
ind['_t'] = ind.dominio.map(ordine_temi)
ind = ind.sort_values(['_t', '_o', 'codice']).drop(columns=['_o', '_t'])

# ---------------- formato lungo ----------------
m = df.merge(aree, on='REF_AREA', how='left')
m = m.merge(ind[['codice', 'indicatore', 'unita', 'polarita', 'livello_polarita', 'tipo_indicatore', 'dominio', 'fonte_dato']],
            left_on='DATA_TYPE', right_on='codice', how='left')
m['sesso'] = 'Totale'
m['anno'] = m.TIME_PERIOD.astype(int)
m['flag_valore'] = ''
m['nota_edizione'] = ''
m['edizione'] = 2026
m['codice_territorio'] = m.REF_AREA
cols = ['dominio', 'codice', 'indicatore', 'unita', 'polarita', 'livello_polarita', 'tipo_indicatore', 'sesso',
        'territorio', 'codice_territorio', 'tipo_territorio', 'citta_metropolitana', 'anno', 'valore', 'flag_valore',
        'valore_grezzo', 'nota_edizione', 'fonte_dato', 'edizione']
out = m[cols].sort_values(['codice', 'codice_territorio', 'anno'])
out.to_csv(P / 'bes_lungo.csv', index=False, encoding='utf-8')
ind.to_csv(P / 'indicatori.csv', index=False, encoding='utf-8')

# ---------------- confronto con l'edizione 2025 ----------------
ctrl_c = {}
f25 = P / 'bes_lungo_ed2025.csv'
if f25.exists():
    o = pd.read_csv(f25, low_memory=False)
    o = o[o.sesso == 'Totale'][['codice', 'territorio', 'anno', 'valore']].rename(columns={'valore': 'v25'})
    n = out[['codice', 'territorio', 'anno', 'valore']].rename(columns={'valore': 'v26'})
    j = o.merge(n, on=['codice', 'territorio', 'anno'], how='inner')
    j['uguale'] = (j.v25 - j.v26).abs() < 1e-9
    ctrl_c = dict(celle_confrontate=int(len(j)), celle_uguali=int(j.uguale.sum()), pct_uguali=round(100 * j.uguale.mean(), 1),
                  celle_solo_ed2025=int(len(o) - len(j)), celle_solo_ed2026=int(len(n) - len(j)))
    mi = j[(j.territorio == 'Milano') & ~j.uguale].copy()
    mi['diff'] = mi.v26 - mi.v25
    mi.sort_values(['codice', 'anno']).to_csv(P / 'confronto_ed2025_ed2026.csv', index=False, encoding='utf-8')
    ctrl_c['milano_celle_confrontate'] = int((j.territorio == 'Milano').sum())
    ctrl_c['milano_celle_diverse'] = int(len(mi))
# il confronto con l'Appendice del Report CM 2024 e' stato fatto sull'edizione 2025: resta quello (file copiato prima)
ca = P / 'controlli_confronto_ed2025.json'
if ca.exists():
    ctrl_c['confronto_appendice_report_cm2024'] = json.load(open(ca, encoding='utf-8'))['confronto_appendice_report_cm2024']
json.dump(ctrl_c, open(P / 'controlli_confronto.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

ctrl = dict(righe_lungo=int(len(out)), indicatori=int(ind.codice.nunique()), domini=sorted(ind.dominio.unique().tolist()),
            nuovi_rispetto_ed2025=sorted(set(ind.codice) - set(old.codice)), spariti_rispetto_ed2025=sorted(set(old.codice) - set(ind.codice)),
            territori_per_tipo={k: int(v) for k, v in aree.groupby('tipo_territorio').size().items()},
            livelli_polarita={k: int(v) for k, v in ind['livello_polarita'].value_counts().items()},
            anni=[int(out.anno.min()), int(out.anno.max())], decimali=decind.to_dict())
json.dump(ctrl, open(P / 'controlli_build.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in ctrl.items() if k != 'decimali'}, ensure_ascii=False, indent=1))
print(json.dumps(ctrl_c, ensure_ascii=False, indent=1))
