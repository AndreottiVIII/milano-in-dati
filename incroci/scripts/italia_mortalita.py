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
Confini (controllo del 4 dicembre 2026):
- la provincia di Monza e Brianza (IT108) compare negli stessi file ISTAT (copia "15terr_058091") solo dal 2010.
  Quindi ITC45 2001-2009 e' la vecchia provincia di Milano, con i comuni che oggi sono Monza e Brianza; dal 2010
  sono i confini di oggi. Lo script lo verifica (IT108 assente prima del 2010, presente dal 2010 al 2025);
- i conteggi di incidenti e morti della provincia (e di Monza prima del 2010) non sono nello scarico: l'indice
  2001-2009 non si puo' riportare ai confini di oggi. Si segna il cambio nel grafico (linea tra 2009 e 2010) e nei
  limiti dei dati, e si salva l'indice di Monza 2010-2025 per mostrare che e' vicino a quello di Milano
  (2010: 0,82 contro 0,77; la provincia nel 2009, ancora con Monza, era 0,79: la linea non salta).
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

# Monza e Brianza (IT108): da che anno ISTAT la conta a parte
DAL = 2010
monza = {}
for nome, tipo in (('41_287_DF_DCIS_INDINCIDENT_1__15terr_058091.csv', 'KILLEDINDX'),
                   ('41_287_DF_DCIS_INDINCIDENT_2__15terr_058091.csv', 'INJUREDINDX')):
    m = {int(r['TIME_PERIOD']): float(r['OBS_VALUE']) for r in leggi(nome)
         if r['REF_AREA'] == 'IT108' and r['ACCIDENT_LOCALIZATON'] == '9'}
    assert sorted(m) == list(range(DAL, 2026)), (nome, sorted(m))
    monza[tipo] = [round(m[y], 4) for y in range(DAL, 2026)]
j9, j10 = ANNI.index(2009), ANNI.index(2010)
print('confini: Monza a parte dal', DAL, '| provincia 2009 (con Monza)', mort['ITC45'][j9],
      '2010 (senza)', mort['ITC45'][j10], '| Monza 2010', monza['KILLEDINDX'][0])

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
            'Provincia di Milano: fino al 2009 comprende i comuni che dal 2010 ISTAT conta nella provincia di Monza e '
            'Brianza (indici di Monza in "monza", dal 2010). Scaricati il 2 dicembre 2026.',
    'confini_attuali_dal': DAL,
    'monza': {'anno_inizio': DAL, 'mortalita': monza['KILLEDINDX'], 'lesivita': monza['INJUREDINDX']},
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
