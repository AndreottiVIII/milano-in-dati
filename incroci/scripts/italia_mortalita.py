"""Capitolo "Milano e l'Italia" della pagina Incroci: quanti morti ogni 100 incidenti con feriti.

Fonte (CSV SDMX di ISTAT scaricati il 2 dicembre 2026, in istat_scarico_2026-12/raw/, solo lettura):
- 41_287_DF_DCIS_INDINCIDENT_1 "Indice di mortalita'" (KILLEDINDX), territori IT, ITC4 (Lombardia),
  ITC45 (Citta' metropolitana / provincia di Milano), 2001-2025;
- 41_287_DF_DCIS_INDINCIDENT_2 "Indice di lesivita'" (INJUREDINDX), stessi territori;
- 41_983_DF_DCIS_INCIDMORFER_COM_1 "Incidenti, morti e feriti - comuni", comune 015146, 2001-2025
  (ROADACC/9 = incidenti, KILLINJ/M = morti, KILLINJ/F = feriti).
Metodo:
- per i tre territori si usa ACCIDENT_LOCALIZATON = 9 (tutte le strade). Le etichette dei codici non sono nello
  scarico: che 9 sia il totale si controlla qui sotto (per ogni territorio e anno il valore 9 sta tra il minimo e il
  massimo dei codici 1, 2, 3). I codici 1-3 (tipi di strada) non si usano;
- per il comune l'indice non c'e' e si calcola come ISTAT: morti / incidenti x 100 (lesivita' = feriti / incidenti x 100);
- "un morto ogni N incidenti" = 100 / indice.
Controlli:
- i totali del comune 2010-2024 devono essere identici a quelli dei microdati ISTAT pubblicati da Regione Lombardia
  gia' usati nella pagina (docs/incroci/data/riepilogo.json, chiave "serie"): secondo file che conferma;
- 100 / indice 2024 deve dare 142 (provincia: 100 / 0,70638 = 141,6) e 57 (Italia). IDEE.md scriveva 141 e,
  per il 2025, 189: erano troncati; arrotondati sono 142 e 190.
Non si sommano voci di livelli diversi. Esce docs/incroci/data/italia_mortalita.json (piccolo).
Uso: python -I -X utf8 incroci/scripts/italia_mortalita.py
"""
import csv, json, os

R = r'C:\Users\davide\Desktop\ClaudeTower\milano-in-dati'
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'incroci', 'data', 'italia_mortalita.json')
ANNI = list(range(2001, 2026))
TERR = ['IT', 'ITC4', 'ITC45']


def leggi(nome):
    with open(os.path.join(RAW, nome), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def indice(nome, tipo):
    t = {}
    for r in leggi(nome):
        assert r['DATA_TYPE'] == tipo and r['FREQ'] == 'A', r
        t[(r['REF_AREA'], r['ACCIDENT_LOCALIZATON'], int(r['TIME_PERIOD']))] = float(r['OBS_VALUE'])
    # 9 = tutte le strade: sta tra il minimo e il massimo dei tipi di strada 1, 2, 3
    for a in TERR:
        for y in ANNI:
            parti = [t[(a, c, y)] for c in '123']
            assert min(parti) - 1e-9 <= t[(a, '9', y)] <= max(parti) + 1e-9, (nome, a, y)
    return {a: [round(t[(a, '9', y)], 4) for y in ANNI] for a in TERR}


mort = indice('41_287_DF_DCIS_INDINCIDENT_1__4terr_015146.csv', 'KILLEDINDX')
les = indice('41_287_DF_DCIS_INDINCIDENT_2__4terr_015146.csv', 'INJUREDINDX')

c = {}
for r in leggi('41_983_DF_DCIS_INCIDMORFER_COM_1__mi.csv'):
    assert r['REF_AREA'] == '015146'
    c[(r['DATA_TYPE'], r['RESULT'], int(r['TIME_PERIOD']))] = int(float(r['OBS_VALUE']))
inc = [c[('ROADACC', '9', y)] for y in ANNI]
morti = [c[('KILLINJ', 'M', y)] for y in ANNI]
feriti = [c[('KILLINJ', 'F', y)] for y in ANNI]
com_mort = [round(m / i * 100, 4) for m, i in zip(morti, inc)]
com_les = [round(f / i * 100, 2) for f, i in zip(feriti, inc)]

# secondo file: microdati ISTAT (Regione Lombardia) 2010-2024 gia' nella pagina
with open(os.path.join(R, 'docs', 'incroci', 'data', 'riepilogo.json'), encoding='utf-8') as f:
    S = json.load(f)['serie']
for k, v in (('incidenti', inc), ('morti', morti), ('feriti', feriti)):
    for j, y in enumerate(S['anno']):
        assert S[k][j] == v[ANNI.index(y)], (k, y, S[k][j], v[ANNI.index(y)])

i24 = ANNI.index(2024)
assert round(100 / mort['ITC45'][i24]) == 142 and round(100 / mort['IT'][i24]) == 57

out = {
    'nota': 'ISTAT, indici di mortalita e lesivita (41_287_DF_DCIS_INDINCIDENT_1 e _2, tutte le strade) e incidenti, '
            'morti e feriti del comune di Milano (41_983_DF_DCIS_INCIDMORFER_COM_1). Mortalita = morti ogni 100 incidenti '
            'con feriti; lesivita = feriti ogni 100 incidenti. Per il comune calcolati da morti, feriti e incidenti. '
            'Scaricati il 2 dicembre 2026.',
    'anno': ANNI,
    'mortalita': {'italia': mort['IT'], 'lombardia': mort['ITC4'], 'provincia': mort['ITC45'], 'comune': com_mort},
    'lesivita': {'italia': les['IT'], 'lombardia': les['ITC4'], 'provincia': les['ITC45'], 'comune': com_les},
    'comune': {'incidenti': inc, 'morti': morti, 'feriti': feriti},
}
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))

for y in (2001, 2024, 2025):
    j = ANNI.index(y)
    print(y, {k: (v[j], round(100 / v[j])) for k, v in out['mortalita'].items()},
          'lesivita', {k: round(v[j], 1) for k, v in out['lesivita'].items()})
print('comune 2025: incidenti', inc[-1], 'morti', morti[-1], 'feriti', feriti[-1])
print('scritto', OUT, os.path.getsize(OUT), 'byte')
