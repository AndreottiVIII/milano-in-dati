"""La ricerca di Milano: lavori scientifici anno per anno (OpenAlex). Scrive file NUOVI in docs/universita/data/.
Uso: python -I -X utf8 universita/scripts/06_ricerca.py
Fonte: OpenAlex (openalex.org), catalogo aperto dei lavori scientifici, dati CC0. Sono solo conteggi (raggruppamenti per anno, materia e paese) già letti il 1 dicembre 2026
con piccole interrogazioni (una al secondo, senza chiave né email): le risposte originali sono in universita/raw/openalex/ (campo _url = richiesta esatta).
Metodo:
 - «enti di Milano» = 70 enti che OpenAlex colloca a Milano (atenei, ospedali con ricerca, istituti di ricerca; esclusi imprese ed enti di governo), elenco in insiemi_enti.json;
 - un lavoro firmato da più enti conta una volta sola nel totale di Milano;
 - SEMPRE senza i lavori di tipo «dataset»: nel 2019 e nel 2025 un archivio dell'Università Statale ne registra migliaia in blocco e falserebbe la serie;
 - ultimo anno chiuso: 2025 (il 2026 è parziale e non entra nei grafici);
 - Italia = lavori con almeno un autore con affiliazione italiana."""
import os, json, csv

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'universita', 'raw', 'openalex')
OUT = os.path.join(R, 'docs', 'universita', 'data')
os.makedirs(OUT, exist_ok=True)
def J(n): return json.load(open(os.path.join(RAW, n + '.json'), encoding='utf-8'))
def gb(n, num=True):
    d = J(n)
    return {g['key']: g['count'] for g in d['group_by']}

mil = gb('anno_milano70_senza_dataset'); ita = gb('anno_italia_senza_dataset'); mil_t = gb('anno_milano70_tutti')
ANNI = list(range(2005, 2026))
serie = [{'anno': a, 'milano': mil[str(a)], 'italia': ita[str(a)], 'quota_pct': round(100 * mil[str(a)] / ita[str(a)], 1), 'milano_con_dataset': mil_t[str(a)]} for a in ANNI]
p26 = {'anno': 2026, 'milano': mil['2026'], 'italia': ita['2026']}

# materie (campo = primary_topic.field di OpenAlex)
NOMI = {'Medicine': 'Medicina', 'Engineering': 'Ingegneria', 'Social Sciences': 'Scienze sociali', 'Physics and Astronomy': 'Fisica e astronomia',
        'Biochemistry, Genetics and Molecular Biology': 'Biochimica e genetica', 'Computer Science': 'Informatica', 'Environmental Science': 'Ambiente',
        'Arts and Humanities': 'Arte e discipline umanistiche', 'Economics, Econometrics and Finance': 'Economia e finanza',
        'Agricultural and Biological Sciences': 'Agraria e biologia', 'Business, Management and Accounting': 'Management e aziende',
        'Earth and Planetary Sciences': 'Scienze della Terra', 'Neuroscience': 'Neuroscienze', 'Psychology': 'Psicologia', 'Materials Science': 'Scienza dei materiali',
        'Mathematics': 'Matematica', 'Chemistry': 'Chimica', 'Chemical Engineering': 'Ingegneria chimica', 'Energy': 'Energia', 'Health Professions': 'Professioni sanitarie',
        'Immunology and Microbiology': 'Immunologia e microbiologia', 'Pharmacology, Toxicology and Pharmaceutics': 'Farmacologia', 'Nursing': 'Infermieristica',
        'Dentistry': 'Odontoiatria', 'Veterinary': 'Veterinaria', 'Decision Sciences': 'Scienze decisionali', 'Multidisciplinary': 'Multidisciplinare'}
def campi(anno):
    m = J('campo_milano70_%d' % anno); i = J('campo_italia_%d' % anno)
    tm = m['meta']['count']; ti = i['meta']['count']      # quota sul totale dei lavori (anche quelli senza materia)
    nm = {g['key']: (g['key_display_name'], g['count']) for g in m['group_by']}; ni = {g['key']: g['count'] for g in i['group_by']}
    out = []
    for k, (n, c) in nm.items():
        if n == 'unknown' or k in ('unknown', '-111'): continue
        out.append({'materia': NOMI.get(n, n), 'milano': c, 'italia': ni.get(k, 0), 'milano_pct': round(100 * c / tm, 1), 'italia_pct': round(100 * ni.get(k, 0) / ti, 1)})
    out.sort(key=lambda r: -r['milano'])
    return {'totale_milano': tm, 'totale_italia': ti, 'campi': out}
c25 = campi(2025); c15 = campi(2015)

# atenei: 2010 e 2025 senza dataset (un lavoro con due atenei conta due volte)
ATE = ['Statale', 'Politecnico', 'Cattolica', 'Bicocca', 'San Raffaele', 'Bocconi', 'IULM']
atenei = []
for a in ATE:
    d = gb('ateneo_' + a.replace(' ', '_'))
    atenei.append({'ateneo': a, 'y2010': d['2010'], 'y2025': d['2025'], 'volte': round(d['2025'] / d['2010'], 1), 'var_pct': round(100 * (d['2025'] / d['2010'] - 1))})

# controlli sul salto dei «dataset»
tipo25 = gb('tre_tipo_2025'); tipo24 = gb('tre_tipo_2024')
ds = {'tre_atenei_2025_tutti': sum(tipo25.values()), 'tre_atenei_2025_dataset': tipo25.get('https://openalex.org/types/dataset', 0),
      'tre_atenei_2024_tutti': sum(tipo24.values()), 'tre_atenei_2024_dataset': tipo24.get('https://openalex.org/types/dataset', 0),
      'dataset_milano_2025_dalla_statale': J('dataset_fonte_2025')['group_by'][0]['count'], 'dataset_milano_2025': J('dataset_fonte_2025')['meta']['count'],
      'milano_2019_con_dataset': mil_t['2019'], 'milano_2019_senza': mil['2019'], 'milano_2025_con_dataset': mil_t['2025'], 'milano_2025_senza': mil['2025']}

# collaborazioni (articoli e rassegne del 2025) e accesso aperto
par = J('partner_milano70_2025')
PAESI = {'US': 'Stati Uniti', 'GB': 'Regno Unito', 'DE': 'Germania', 'FR': 'Francia', 'ES': 'Spagna', 'NL': 'Paesi Bassi', 'CH': 'Svizzera', 'CA': 'Canada', 'BE': 'Belgio',
         'CN': 'Cina', 'AU': 'Australia', 'SE': 'Svezia', 'AT': 'Austria', 'DK': 'Danimarca', 'PT': 'Portogallo', 'BR': 'Brasile', 'GR': 'Grecia', 'PL': 'Polonia'}
tot_art = par['meta']['count']
partner = []
for g in par['group_by']:
    c = g['key'].rsplit('/', 1)[-1]
    if c == 'IT': continue
    partner.append({'paese': PAESI.get(c, g['key_display_name']), 'n': g['count'], 'pct': round(100 * g['count'] / tot_art, 1)})
partner = partner[:10]
oa25 = gb('oa_milano70_2025'); oa15 = gb('oa_milano70_2015')
oa = {'y2025': round(100 * oa25['true'] / sum(oa25.values()), 1), 'y2015': round(100 * oa15['true'] / sum(oa15.values()), 1), 'articoli_2025': tot_art}

res = {'meta': {'fonte': 'OpenAlex (CC0)', 'letto': '1 dicembre 2026', 'enti': len(json.load(open(os.path.join(RAW, 'insiemi_enti.json')))['tutti_milano_70_enti'])},
       'serie': serie, 'parziale_2026': p26, 'campi_2025': c25, 'campi_2015': c15, 'atenei': atenei, 'controllo_dataset': ds, 'partner_2025': partner, 'accesso_aperto': oa}
json.dump(res, open(os.path.join(OUT, 'ricerca.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

def csvw(nome, head, rows):
    with open(os.path.join(OUT, nome), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';'); w.writerow(head); w.writerows(rows)
csvw('ricerca_per_anno.csv', ['anno', 'lavori_enti_di_milano', 'lavori_italia', 'quota_milano_pct'], [[s['anno'], s['milano'], s['italia'], s['quota_pct']] for s in serie])
csvw('ricerca_materie_2025.csv', ['materia', 'lavori_milano', 'quota_milano_pct', 'lavori_italia', 'quota_italia_pct'],
     [[c['materia'], c['milano'], c['milano_pct'], c['italia'], c['italia_pct']] for c in c25['campi']])
csvw('ricerca_atenei.csv', ['ateneo', 'lavori_2010', 'lavori_2025', 'variazione_pct'], [[a['ateneo'], a['y2010'], a['y2025'], a['var_pct']] for a in atenei])

print('serie', [(s['anno'], s['milano'], s['italia'], s['quota_pct']) for s in serie if s['anno'] in (2005, 2010, 2015, 2019, 2020, 2024, 2025)])
print('x', round(mil['2025'] / mil['2010'], 2), 'Italia x', round(ita['2025'] / ita['2010'], 2), '2015->2025', round(mil['2025'] / mil['2015'], 2))
print('2026 parziale', p26)
print('campi 2025', c25['totale_milano'], c25['totale_italia']); [print('  ', c) for c in c25['campi'][:12]]
print('medicina 2015', [c for c in c15['campi'] if c['materia'] == 'Medicina'])
print('atenei', atenei)
print('controllo', ds)
print('partner', partner, oa)
