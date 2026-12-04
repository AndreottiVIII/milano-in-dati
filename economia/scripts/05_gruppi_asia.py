"""I «mestieri più milanesi»: gruppi di attività (ATECO 2007 a 3 cifre) dove il comune di Milano ha la quota più alta
degli addetti italiani, 2024. Scrive docs/economia/data/gruppi.json e docs/economia/data/addetti_gruppi_comune.csv.
Uso, dalla cartella del progetto:  python -I -X utf8 economia/scripts/05_gruppi_asia.py

FONTE
- ISTAT, registro statistico delle imprese attive ASIA, unità locali (sedi di lavoro), tavole scaricate il 2/12/2026
  in istat_scarico_2026-12/raw/ (solo lettura, nessuna richiesta a ISTAT da questo programma):
  - 183_285_DF_DICA_ASIAULP_3  addetti medi annui (DATA_TYPE = LUEMPDAA) e unità locali (LU) per gruppo ATECO 2007
    a 3 cifre, comune di Milano (015146), Città metropolitana (ITC45) e Italia (IT), 2012-2024 (file principale);
  - 183_1163_DF_DICA_ASIAULP_TERRIFDATA_3  stessa tavola con il territorio dell'anno dei dati, 2018-2024 (controllo);
  - 183_285_DF_DICA_ASIAULP_6  stessi gruppi con le classi di addetti (controllo sul totale delle classi);
  - 183_285_DF_DICA_ASIAULP_2  categorie a 4 e 5 cifre, ma SOLO per Città metropolitana, Lombardia e Italia:
    il comune a 4-5 cifre non esiste nei file scaricati. Serve solo per due esempi nei limiti dei dati.
  Licenza ISTAT: CC BY 4.0.

METODO
- Addetti = media annua di dipendenti e indipendenti delle unità locali delle imprese dell'industria e dei servizi.
- Quota di Milano = addetti del comune / addetti dell'Italia nello stesso gruppo e nello stesso anno.
- Gruppi tenuti: almeno 500 addetti in Italia nel 2024 (MIN_IT).
- Effetti di sede: ASIA non dice quanto pesa la singola impresa nel comune (le classi di addetti per il comune ci
  sono solo a 2 cifre). Si scartano quindi i gruppi con uno di questi due segni:
  * la quota di Milano cambia di più di 5 punti in un anno tra il 2019 e il 2024 (SALTO): un salto così vuol dire
    che un'impresa ha spostato o aperto una sede grande;
  * meno di 30 unità locali nel comune nel 2024 (MIN_SEDI): pochi uffici, quindi una sola impresa può fare il dato.
  Il trasporto aereo (51.1), già escluso nel capitolo sulla consulenza, cade per entrambe le regole.
- Grafico: i primi 10 gruppi rimasti per quota (TOP). Gli esclusi che avrebbero avuto una quota più alta del decimo
  sono elencati nel JSON e nella nota sotto il grafico.
- I nomi dei gruppi sono riassunti a mano dalla classificazione ATECO 2007: nei file c'è solo il codice.

CONTROLLI (il programma si ferma se uno non torna)
1. Comune e Italia, ogni anno 2012-2024: somma dei gruppi a 3 cifre = totale (voce 0010), scarto < 1 addetto.
2. Il file con il territorio dell'anno dei dati (TERRIFDATA_3) dà gli stessi addetti per i gruppi mostrati, 2018-2024.
3. Il file con le classi di addetti (ASIAULP_6) dà gli stessi totali per i gruppi mostrati nel 2024.
4. Città metropolitana: nel file a 5 cifre la somma delle categorie dei gruppi citati ridà il gruppo, e il gruppo
   ridà il valore del file a 3 cifre.
5. La quota sul totale (5,4%) è la stessa del capitolo sulla consulenza (addetti.json).
"""
import os, csv, json

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(ROOT, 'docs', 'economia', 'data')
ANNI = [str(a) for a in range(2012, 2025)]
MI, IT, CM = '015146', 'IT', 'ITC45'
MIN_IT, SALTO, MIN_SEDI, TOP = 500, 5.0, 30, 10

NOMI = {
    '663': 'Gestione di fondi comuni e pensione', '649': 'Società finanziarie: leasing, prestiti, factoring',
    '592': 'Case discografiche ed edizioni musicali', '581': 'Editoria di libri, giornali e riviste',
    '732': 'Ricerche di mercato e sondaggi', '651': 'Assicurazioni', '731': 'Pubblicità',
    '854': 'Università private', '823': 'Fiere e congressi', '702': 'Consulenza aziendale',
    '701': 'Sedi centrali dei gruppi', '582': 'Edizione di software',
    # esclusi (nomi per la nota)
    '774': 'marchi e brevetti', '781': 'agenzie di ricerca del personale', '612': 'telefonia mobile',
    '783': 'altra fornitura di personale', '511': 'trasporto aereo di passeggeri', '602': 'televisioni',
    '429': 'altre opere di ingegneria civile', '491': 'treni passeggeri a lunga e media distanza',
}


def leggi(nome, classe='TOTAL'):
    """{(area, tipo, codice, anno): valore} per addetti (LUEMPDAA) e unità locali (LU)."""
    out = {}
    with open(os.path.join(RAW, nome), encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            if r['DATA_TYPE'] not in ('LUEMPDAA', 'LU') or not r['OBS_VALUE']:
                continue
            if r.get('PERS_EMPL_SIZE_CLASS', 'TOTAL') != classe:
                continue
            k = (r['REF_AREA'], r['DATA_TYPE'], r['ECON_ACTIVITY_NACE_2007'], r['TIME_PERIOD'])
            v = float(r['OBS_VALUE'])
            if k in out and abs(out[k] - v) > 1e-6:
                raise SystemExit('valore doppio diverso: %s' % (k,))
            out[k] = v
    return out


G = leggi('183_285_DF_DICA_ASIAULP_3__4terr_015146.csv')
B = leggi('183_1163_DF_DICA_ASIAULP_TERRIFDATA_3__4terr_015146.csv')
S6 = leggi('183_285_DF_DICA_ASIAULP_6__4terr_015146.csv')
add = lambda area, cod, anno, T=G: T.get((area, 'LUEMPDAA', cod, anno), 0.0)
sedi = lambda area, cod, anno, T=G: T.get((area, 'LU', cod, anno), 0.0)
GRUPPI = sorted({k[2] for k in G if len(k[2]) == 3 and k[2].isdigit()})

# ---- controllo 1: somma dei gruppi = totale
for area in (MI, IT):
    for a in ANNI:
        t, s = add(area, '0010', a), sum(add(area, c, a) for c in GRUPPI)
        assert abs(t - s) < 1, ('somma gruppi', area, a, t, s)

# ---- quote e regole
righe = []
for c in GRUPPI:
    it24 = add(IT, c, '2024')
    if it24 < MIN_IT:
        continue
    q = {a: 100 * add(MI, c, a) / add(IT, c, a) for a in ANNI if add(IT, c, a) > 0}
    salti = [abs(q[str(a)] - q[str(a - 1)]) if str(a) in q and str(a - 1) in q else 99.0 for a in range(2020, 2025)]
    r = {'cod': c, 'ateco': c[:2] + '.' + c[2], 'mi_2012': round(add(MI, c, '2012')), 'mi_2024': round(add(MI, c, '2024')),
         'it_2012': round(add(IT, c, '2012')), 'it_2024': round(it24), 'quota_2012': round(q['2012'], 1) if '2012' in q else None,
         'quota_2024': round(q['2024'], 1), 'sedi_mi_2024': round(sedi(MI, c, '2024')),
         'quota_min_2019_2024': round(min(q.get(str(a), 0) for a in range(2019, 2025)), 1),
         'quota_max_2019_2024': round(max(q.get(str(a), 0) for a in range(2019, 2025)), 1),
         'salto_max': round(max(salti), 1), 'quota_anni': [round(q[a], 1) if a in q else None for a in ANNI],
         'var_mi': round(100 * (add(MI, c, '2024') / add(MI, c, '2012') - 1), 1) if add(MI, c, '2012') else None}
    motivi = []
    if r['salto_max'] > SALTO:
        motivi.append('salto')
    if r['sedi_mi_2024'] < MIN_SEDI:
        motivi.append('poche sedi')
    r['motivi'] = motivi
    righe.append(r)
righe.sort(key=lambda r: -r['quota_2024'])
tenuti = [r for r in righe if not r['motivi']][:TOP]
soglia = tenuti[-1]['quota_2024']
esclusi = [r for r in righe if r['motivi'] and r['quota_2024'] > soglia]
for r in tenuti + esclusi:
    if r['cod'] not in NOMI:
        raise SystemExit('manca il nome del gruppo %s' % r['cod'])
    r['nome'] = NOMI[r['cod']]

# ---- controllo 2 e 3: seconda tavola e tavola con le classi
for r in tenuti:
    for area in (MI, IT):
        for a in ANNI[6:]:
            assert abs(add(area, r['cod'], a) - add(area, r['cod'], a, B)) < 1, ('TERRIFDATA', r['cod'], area, a)
        assert abs(add(area, r['cod'], '2024') - add(area, r['cod'], '2024', S6)) < 1, ('ASIAULP_6', r['cod'], area)

# ---- Città metropolitana: la gestione dei fondi fuori dal comune, e due esempi a 5 cifre (solo per i limiti)
C5 = {}
with open(os.path.join(RAW, '183_285_DF_DICA_ASIAULP_2__4terr_015146.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        if r['TIME_PERIOD'] == '2024' and r['OBS_VALUE'] and r['DATA_TYPE'] in ('LUEMPDAA', 'LU'):
            C5[(r['REF_AREA'], r['DATA_TYPE'], r['ECON_ACTIVITY_NACE_2007'])] = float(r['OBS_VALUE'])
assert not any(k[0] == MI for k in C5), 'il comune a 4-5 cifre ora c’è: rivedere i limiti'
for g3, c5 in (('661', '66110'), ('062', '06200'), ('663', '66300')):
    for area in (CM, IT):
        cat = [k for k in C5 if k[0] == area and k[1] == 'LUEMPDAA' and len(k[2]) == 5 and k[2][:3] == g3]
        assert abs(sum(C5[k] for k in cat) - C5[(area, 'LUEMPDAA', g3)]) < 1, ('5 cifre', g3, area)
        assert abs(C5[(area, 'LUEMPDAA', g3)] - add(area, g3, '2024')) < 1, ('2 contro 3', g3, area)
es5 = lambda c5, nome: {'cod': c5[:2] + '.' + c5[2:4] + ('.' + c5[4] if c5[4] != '0' else ''), 'nome': nome,
                        'cm_2024': round(C5[(CM, 'LUEMPDAA', c5)]), 'it_2024': round(C5[(IT, 'LUEMPDAA', c5)]),
                        'quota_cm': round(100 * C5[(CM, 'LUEMPDAA', c5)] / C5[(IT, 'LUEMPDAA', c5)], 1),
                        'sedi_cm': round(C5[(CM, 'LU', c5)])}
esempi5 = [es5('66110', 'mercati finanziari (la borsa)'), es5('06200', 'estrazione di gas naturale')]
f = tenuti[0]
assert f['cod'] == '663', 'il primo gruppo non è più la gestione dei fondi: rivedere i testi'
fondi_cm = round(add(CM, '663', '2024'))

# ---- controllo 5: quota su tutti i settori uguale a quella di addetti.json
tot = round(100 * add(MI, '0010', '2024') / add(IT, '0010', '2024'), 2)
with open(os.path.join(OUT, 'addetti.json'), encoding='utf-8') as fh:
    A = json.load(fh)
assert abs(A['serie']['quota_milano'][-1] - tot) < 0.01, (A['serie']['quota_milano'][-1], tot)

D = {'meta': {'fonte': 'ISTAT, ASIA unità locali (183_285_DF_DICA_ASIAULP_3), addetti medi annui per gruppo ATECO 2007',
              'scaricato': '2026-12-02', 'licenza': 'CC BY 4.0',
              'regole': {'min_addetti_italia': MIN_IT, 'salto_max_punti_2019_2024': SALTO, 'min_sedi_comune': MIN_SEDI, 'primi': TOP}},
     'quota_tutti_2024': tot, 'gruppi_considerati': len(righe), 'tenuti': tenuti, 'esclusi': esclusi,
     'fondi_citta_metropolitana_2024': fondi_cm, 'fondi_fuori_comune_2024': fondi_cm - f['mi_2024'],
     'esempi_5_cifre_citta_metropolitana': esempi5,
     'controlli': {'somma_gruppi_uguale_totale': True, 'terrifdata_2018_2024_uguale': True, 'classi_addetti_uguale': True,
                   'cinque_cifre_uguale_tre': True, 'quota_tutti_uguale_addetti_json': True}}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'gruppi.json'), 'w', encoding='utf-8', newline='') as fh:
    json.dump(D, fh, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'addetti_gruppi_comune.csv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter=';', lineterminator='\n')
    w.writerow(['ateco', 'gruppo', 'nel_grafico', 'motivo_esclusione', 'addetti_comune_2012', 'addetti_comune_2024',
                'addetti_italia_2012', 'addetti_italia_2024', 'quota_comune_2012_pct', 'quota_comune_2024_pct',
                'unita_locali_comune_2024', 'salto_annuo_max_2019_2024_punti'])
    for r in tenuti + esclusi:
        w.writerow([r['ateco'], r['nome'], 'sì' if not r['motivi'] else 'no', ', '.join(r['motivi']), r['mi_2012'], r['mi_2024'],
                    r['it_2012'], r['it_2024'], r['quota_2012'], r['quota_2024'], r['sedi_mi_2024'], r['salto_max']])

print('gruppi con almeno %d addetti in Italia: %d; quota su tutti i settori %.2f%%' % (MIN_IT, len(righe), tot))
for r in tenuti:
    print('  tenuto  %s %-48s %6d su %7d  %5.1f%% (2012 %4.1f%%)  sedi %5d  salto %4.1f' % (
        r['ateco'], r['nome'], r['mi_2024'], r['it_2024'], r['quota_2024'], r['quota_2012'], r['sedi_mi_2024'], r['salto_max']))
for r in esclusi:
    print('  escluso %s %-48s %6d su %7d  %5.1f%% (2012 %4.1f%%)  sedi %5d  salto %4.1f  %s' % (
        r['ateco'], r['nome'], r['mi_2024'], r['it_2024'], r['quota_2024'], r['quota_2012'], r['sedi_mi_2024'], r['salto_max'], r['motivi']))
print('fondi nella Città metropolitana %d, fuori dal comune %d; esempi a 5 cifre: %s' % (fondi_cm, fondi_cm - f['mi_2024'], esempi5))
print('scritti gruppi.json e addetti_gruppi_comune.csv in', OUT)
