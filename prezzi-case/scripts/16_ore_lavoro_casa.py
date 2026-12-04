r"""Ore di lavoro per la stessa casa: capitolo «Quante ore di lavoro per la stessa casa» della pagina prezzi-case.
Rifà da capo la scoperta 5 di istat_scarico_2026-12\analisi\correlazioni\CORRELAZIONI.md.

Fonti (tutte locali, nessuna richiesta online):
  - ISTAT, Prezzi delle abitazioni (IPAB), abitazioni acquistate dalle famiglie (CC BY 4.0), scarico del 2 dicembre 2026:
    istat_scarico_2026-12\raw\143_497_DF_DCSP_IPAB_7__4terr_015146.csv, medie annue, base 2025 = 100,
    MEASURE 4 = indice, PURCHASES_DWELLINGS ALL = case nuove ed esistenti. IT = Italia, ITC45 = provincia di Milano.
    È la stessa serie del capitolo «Le case vendute davvero» (15_indice_istat.py).
  - ISTAT, retribuzioni dei dipendenti delle imprese private (RACLI) (CC BY 4.0), stesso scarico:
    533_957_DF_DCSC_RACLI_15__4terr_015146.csv, paga oraria lorda, HOUWAG_ENTEMP_MED_MI = mediana, per provincia del posto
    di lavoro; CONTARCTUAL_OCCUPATION 99 = tutte le qualifiche, 1 = dirigenti e impiegati, 6 = operai. Anni 2014-2023.
    È la stessa paga della pagina occupazione (capitolo «Quanto vale un'ora di lavoro»).
  - Inflazione: ISTAT, FOI senza tabacchi, Italia, mensile 2025 = 100: prezzi-case\pulito\foi_mensile.csv, la stessa serie
    degli «euro di oggi» della pagina (media dei 12 mesi per ogni anno).

Metodo.
  Indice delle case: media annua divisa per la media 2015, per 100 (2015 = 100).
  Paga: mediana dell'anno divisa per quella del 2015, per 100.
  Ore di lavoro per la stessa casa (indice, 2015 = 100) = indice delle case / indice della paga * 100.
  Vuol dire: quante ore pagate alla paga mediana servono per comprare la stessa casa, rispetto al 2015. Non è un prezzo e
  non è un numero di ore: è un rapporto tra due indici. Si parte dal 2015 perché è la base dei due indici ISTAT nella pagina;
  il 2015 è anche l'anno più basso dei prezzi a Milano, quindi si calcola anche dal 2014 (primo anno della paga).
  Paga con l'inflazione tolta: paga / FOI medio dell'anno, 2015 = 100.

Controlli (il programma si ferma se uno non torna):
  1. secondo file: la paga di RACLI_15 (tutte le qualifiche) coincide con RACLI_10 (tutti i paesi di nascita) per IT e ITC45;
  2. la paga 2023 di Milano coincide con quella pubblicata nella pagina occupazione (docs\occupazione\data\paga_oraria.json);
  3. la crescita dell'indice delle case 2015-2025 coincide con quella del capitolo sull'indice (indice_istat_pagina.json);
  4. FOI: 12 mesi in ogni anno usato.

Uscite in docs\prezzi-case\data\: ore_lavoro_casa.json (letto dalla pagina) e ore_lavoro_casa.csv (da scaricare).
Uso: python -I -X utf8 prezzi-case\scripts\16_ore_lavoro_casa.py
"""
import csv, json, os

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'prezzi-case', 'data')
ANNI = list(range(2014, 2024))
AREE = {'ITC45': 'mi', 'IT': 'it'}


def leggi(nome):
    with open(os.path.join(RAW, nome), encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


# ---------- case ----------
ip = {}
for r in leggi('143_497_DF_DCSP_IPAB_7__4terr_015146.csv'):
    if r['MEASURE'] == '4' and r['PURCHASES_DWELLINGS'] == 'ALL' and r['OBS_VALUE'] and r['REF_AREA'] in AREE:
        ip[(AREE[r['REF_AREA']], int(r['TIME_PERIOD']))] = float(r['OBS_VALUE'])
casa = {(a, y): ip[(a, y)] / ip[(a, 2015)] * 100 for (a, y) in ip}
pub = json.load(open(os.path.join(R, 'docs', 'prezzi-case', 'data', 'indice_istat_pagina.json'), encoding='utf-8'))['sintesi']
assert abs(casa[('mi', 2025)] / 100 - 1 - pub['mi']) < 0.0005 and abs(casa[('it', 2025)] / 100 - 1 - pub['it']) < 0.0005, 'controllo 3'


# ---------- paga ----------
def paga(pref, filtro):
    out = {}
    for r in leggi(pref + '__4terr_015146.csv'):
        if r['DATA_TYPE'] == 'HOUWAG_ENTEMP_MED_MI' and r['REF_AREA'] in AREE and r['OBS_VALUE'] and filtro(r):
            k = (AREE[r['REF_AREA']], r.get('CONTARCTUAL_OCCUPATION', '99'), int(r['TIME_PERIOD']))
            assert k not in out, ('doppione', pref, k)
            out[k] = float(r['OBS_VALUE'])
    return out
p15 = paga('533_957_DF_DCSC_RACLI_15', lambda r: True)
p10 = paga('533_957_DF_DCSC_RACLI_10', lambda r: r['COUNTRY_BIRTH'] == 'WORLD' and r['CONTARCTUAL_OCCUPATION'] == '99'
           and r['ECON_ACTIVITY_NACE_2007'] == '0010' and r['EMPLOYESS_CLASS'] == 'TOTAL' and r['SEX'] == '9' and r['AGE'] == 'TOTAL')
for a in AREE.values():  # controllo 1
    for y in ANNI:
        assert abs(p15[(a, '99', y)] - p10[(a, '99', y)]) < 0.005, ('controllo 1', a, y)
occ = json.load(open(os.path.join(R, 'docs', 'occupazione', 'data', 'paga_oraria.json'), encoding='utf-8'))
mi_occ = [t for t in occ['territori'] if t['cod'] == 'ITC45'][0]['med']['tutti']
assert occ['anno'] == 2023 and abs(mi_occ - p15[('mi', '99', 2023)]) < 0.005, 'controllo 2'

# ---------- inflazione (FOI Italia, come la pagina) ----------
fm = {}
with open(os.path.join(R, 'prezzi-case', 'pulito', 'foi_mensile.csv'), encoding='utf-8') as f:
    for r in csv.DictReader(f):
        fm.setdefault(int(r['mese'][:4]), []).append(float(r['indice_raccordato_2025_100']))
for y in ANNI:
    assert len(fm[y]) == 12, ('controllo 4', y)
foi = {y: sum(fm[y]) / 12 for y in ANNI}


def ind(d, y, b=2015):
    return d[y] / d[b] * 100


righe, S = [], {}
for a in AREE.values():
    pg = {y: p15[(a, '99', y)] for y in ANNI}
    for y in ANNI:
        righe.append({'area': a, 'anno': y, 'casa': round(casa[(a, y)], 1), 'paga_euro': pg[y], 'paga': round(ind(pg, y), 1),
                      'ore': round(casa[(a, y)] / ind(pg, y) * 100, 1)})
    S[a] = {'casa': round(casa[(a, 2023)] / 100 - 1, 4), 'paga': round(pg[2023] / pg[2015] - 1, 4),
            'ore': round(casa[(a, 2023)] / ind(pg, 2023) - 1, 4), 'paga_euro': [pg[2015], pg[2023]],
            'ore_dal_2014': round((casa[(a, 2023)] / casa[(a, 2014)]) / (pg[2023] / pg[2014]) - 1, 4),
            'paga_reale': round((pg[2023] / foi[2023]) / (pg[2015] / foi[2015]) - 1, 4)}
    for cod, nome in (('6', 'operai'), ('1', 'impiegati')):
        S[a]['ore_' + nome] = round((casa[(a, 2023)] / 100) / (p15[(a, cod, 2023)] / p15[(a, cod, 2015)]) - 1, 4)
        S[a]['paga_' + nome] = round(p15[(a, cod, 2023)] / p15[(a, cod, 2015)] - 1, 4)
S['foi'] = round(foi[2023] / foi[2015] - 1, 4)
S['casa_2023_2025_mi'] = round(casa[('mi', 2025)] / casa[('mi', 2023)] - 1, 4)
S['casa_2014_mi'] = round(casa[('mi', 2014)], 1)
# anno più alto delle ore a Milano
mi = [r for r in righe if r['area'] == 'mi']
S['ore_max_mi'] = max(mi, key=lambda r: r['ore'])['anno']
S['ore_min_mi'] = min(mi, key=lambda r: r['ore'])['anno']

out = {'fonte': 'ISTAT (CC BY 4.0), scarico del 2 dicembre 2026: prezzi delle abitazioni acquistate dalle famiglie (IPAB) e paga oraria '
                'mediana dei dipendenti delle imprese private (RACLI); inflazione: FOI senza tabacchi, Italia. Calcoli di Milano in dati.',
       'anni': ANNI, 'serie': righe, 'sintesi': S}
with open(os.path.join(OUT, 'ore_lavoro_casa.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'ore_lavoro_casa.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\n')
    w.writerow(['territorio', 'anno', 'indice_case_2015_100', 'paga_oraria_mediana_euro', 'indice_paga_2015_100', 'ore_di_lavoro_per_la_stessa_casa_2015_100'])
    for r in righe:
        w.writerow(['provincia di Milano' if r['area'] == 'mi' else 'Italia', r['anno'], r['casa'], r['paga_euro'], r['paga'], r['ore']])
print(json.dumps(S, ensure_ascii=False, indent=1))
for r in righe:
    print(r)
