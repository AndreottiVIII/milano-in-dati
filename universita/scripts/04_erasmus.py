"""Erasmus+ 2014-2023: studenti da e verso gli atenei di Milano. Scrive file NUOVI in docs/universita/data/.
Uso: python -I -X utf8 universita/scripts/04_erasmus.py
Fonte: Digital Geography Lab, Università di Helsinki, «Mobility of Erasmus+ students in Europe», versione 1.1 (2025), Zenodo 16737523, CC BY 4.0.
Il file (parquet, 53 MB) sta in universita/raw/erasmus/; se manca lo scarica da Zenodo (consentito dal robots.txt).
Conti: solo istruzione superiore (Field = Higher Education), solo studenti (Participant Profile = Learner), somma di «Actual Participants».
Milano = comune (codice LAU IT_015146). «Arrivati» = studenti stranieri che vengono in una sede di Milano, «partiti» = studenti di sedi di Milano che vanno all'estero.
Un conteggio è una mobilità, non una persona: chi fa due periodi conta due volte."""
import os, json, csv, re, unicodedata, urllib.request
import pandas as pd

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'universita', 'raw', 'erasmus')
OUT = os.path.join(R, 'docs', 'universita', 'data')
os.makedirs(RAW, exist_ok=True); os.makedirs(OUT, exist_ok=True)
F = os.path.join(RAW, 'Erasmus_2014-2023_individual.parquet')
if not os.path.exists(F):
    u = 'https://zenodo.org/api/records/16737523/files/Erasmus_2014-2023_individual.parquet/content'
    urllib.request.urlretrieve(u, F)

ind = pd.read_parquet(F)
he = ind[(ind['Field'] == 'Higher Education') & (ind['Participant Profile'] == 'Learner')].copy()
P = 'Actual Participants'
M = 'IT_015146'
usc = he[he['orig_LAU'] == M].copy()      # partiti da Milano
ent = he[he['dest_LAU'] == M].copy()      # arrivati a Milano
TU, TE = int(usc[P].sum()), int(ent[P].sum())

# ---------- atenei: i nomi sono scritti in tanti modi, li riuniamo ----------
def asc(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().upper()
    return s.replace('&APOS;', "'").replace('&QUOT;', '"').replace('&AMP;', '&').strip()
ACC = ('BRERA', 'NABA', 'NUOVA ACCADEMIA', 'IED ISTITUTO', 'ACCADEMIA DELLA MODA', 'CONSERVATORIO', 'SCUOLE CIVICHE', 'SCUOLA SUPERIORE PER',
       'SSML', 'MUSSIDA', 'ISTITUTO TECNICO SUPERIORE', 'ADIUVA', 'UNIUMA', 'FONDAZIONE POLITECNICO')
NAPOLI = ('NAPOLI', 'UNINA', 'SUOR ORSOLA', 'UNISOB', 'VANVITELLI', 'CAMPANIA')
def ateneo(nome):
    s = asc(nome)
    if 'BICOCCA' in s or s == 'UNIMIB': return 'Bicocca'
    if s.startswith('FONDAZIONE POLITECNICO'): return 'Accademie'
    if 'POLIMI' in s or s.startswith('POLITECNICO'): return 'Politecnico'
    if 'BOCCONI' in s or s == 'UB': return 'Bocconi'
    if 'CATTOLICA' in s or s == 'UCSC': return 'Cattolica'
    if 'IULM' in s or 'LINGUE E COMUNICAZIONE' in s: return 'IULM'
    if 'SAN RAFFAELE' in s or s == 'UNISR': return 'San Raffaele'
    if re.match(r"^UNIVERSITA'? DEGLI STUDI DI MILANO$", s) or s in ('UMIL', 'UNIVERSITY OF MILAN'): return 'Statale'
    if any(k in s for k in ACC): return 'Accademie'
    if any(k in s for k in NAPOLI): return 'Errore'      # sedi di Napoli attribuite per errore a Milano dalla geocodifica
    return 'Altro'
usc['ate'] = usc['Sending Organization'].map(ateneo)
ent['ate'] = ent['Receiving Organization'].map(ateneo)
SETTE = ['Politecnico', 'Bocconi', 'Statale', 'Cattolica', 'Bicocca', 'IULM', 'San Raffaele']
rows_ate = []
for k in SETTE + ['Accademie', 'Altro', 'Errore']:
    rows_ate.append({'ateneo': k, 'partiti': int(usc[usc.ate == k][P].sum()), 'arrivati': int(ent[ent.ate == k][P].sum())})
ate = pd.DataFrame(rows_ate)

# ---------- per anno ----------
anni = list(range(2014, 2024))
pa = usc.groupby('year')[P].sum(); ea = ent.groupby('year')[P].sum()
per_anno = [{'anno': a, 'partiti': int(pa.get(a, 0)), 'arrivati': int(ea.get(a, 0))} for a in anni]

# ---------- paesi (nomi in italiano) ----------
IT = {'ES': 'Spagna', 'FR': 'Francia', 'DE': 'Germania', 'PT': 'Portogallo', 'NL': 'Paesi Bassi', 'UK': 'Regno Unito', 'BE': 'Belgio', 'PL': 'Polonia',
      'SE': 'Svezia', 'DK': 'Danimarca', 'FI': 'Finlandia', 'AT': 'Austria', 'IE': 'Irlanda', 'CZ': 'Cechia', 'EL': 'Grecia', 'HU': 'Ungheria',
      'NO': 'Norvegia', 'CH': 'Svizzera', 'TR': 'Turchia', 'RO': 'Romania', 'HR': 'Croazia', 'LT': 'Lituania', 'LV': 'Lettonia', 'EE': 'Estonia',
      'SI': 'Slovenia', 'SK': 'Slovacchia', 'BG': 'Bulgaria', 'CY': 'Cipro', 'MT': 'Malta', 'LU': 'Lussemburgo', 'IS': 'Islanda', 'LI': 'Liechtenstein',
      'MK': 'Macedonia del Nord', 'RS': 'Serbia', 'IT': 'Italia', 'AL': 'Albania', 'BA': 'Bosnia', 'ME': 'Montenegro', 'UA': 'Ucraina', 'XK': 'Kosovo',
      'MC': 'Monaco', 'AD': 'Andorra'}
def cod(s): return str(s).split(' - ')[0].strip()
ap = ent.groupby(ent['Sending Country'].map(cod))[P].sum()
pp = usc.groupby(usc['Receiving Country'].map(cod))[P].sum()
paesi = []
for c in sorted(set(ap.index) | set(pp.index)):
    paesi.append({'cod': c, 'paese': IT.get(c, c), 'arrivati': int(ap.get(c, 0)), 'partiti': int(pp.get(c, 0))})
paesi.sort(key=lambda r: -(r['arrivati'] + r['partiti']))
top3 = sorted(paesi, key=lambda r: -r['arrivati'])[:3]
top3_pct = round(100 * sum(r['arrivati'] for r in top3) / TE, 1)
top3p = sorted(paesi, key=lambda r: -r['partiti'])[:3]
top3p_pct = round(100 * sum(r['partiti'] for r in top3p) / TU, 1)
print('Primi 3 paesi di arrivo:', [(r['paese'], r['arrivati']) for r in top3], top3_pct, '% degli arrivati')
print('Primi 3 paesi di destinazione:', [(r['paese'], r['partiti']) for r in top3p], top3p_pct, '% dei partiti')

# ---------- città estere ----------
CITTA_IT = {'Paris': 'Parigi', 'Lisboa': 'Lisbona', 'Barcelona': 'Barcellona', 'Sevilla': 'Siviglia', 'Berlin': 'Berlino', 'Warszawa': 'Varsavia',
            'Stockholm': 'Stoccolma', 'Wien': 'Vienna', 'Bruxelles': 'Bruxelles', 'Praha': 'Praga', 'Köln': 'Colonia', 'München': 'Monaco di Baviera'}
def citta(df, col, ccol):
    g = df.groupby([df[col].str.strip().str.title(), df[ccol].map(cod)])[P].sum().sort_values(ascending=False).head(10)
    return [{'citta': CITTA_IT.get(k[0], k[0]), 'paese': IT.get(k[1], k[1]), 'n': int(v)} for k, v in g.items()]
cit_da = citta(ent, 'Sending City', 'Sending Country')
cit_verso = citta(usc, 'Receiving City', 'Receiving Country')

# ---------- città italiane a confronto ----------
LAU = [('Milano', 'IT_015146'), ('Roma', 'IT_058091'), ('Bologna', 'IT_037006'), ('Torino', 'IT_001272'), ('Napoli', 'IT_063049'), ('Padova', 'IT_028060'), ('Firenze', 'IT_048017')]
conf = []
for nome, lau in LAU:
    o = int(he[he['orig_LAU'] == lau][P].sum()); i = int(he[he['dest_LAU'] == lau][P].sum())
    conf.append({'citta': nome, 'partiti': o, 'arrivati': i})
it_out = int(he[he['o_country'] == 'Italy'][P].sum()); it_in = int(he[he['d_country'] == 'Italy'][P].sum())

# ---------- altri numeri ----------
dur_u = round(float((usc['Mobility Duration'] * usc[P]).sum() / TU)); dur_e = round(float((ent['Mobility Duration'] * ent[P]).sum() / TE))
tir_u = round(100 * usc[usc['Activity (mob)'].str.contains('traineeship', case=False)][P].sum() / TU, 1)
a19 = [r for r in per_anno if r['anno'] == 2019][0]; a23 = [r for r in per_anno if r['anno'] == 2023][0]
err_in = int(ent[ent.ate == 'Errore'][P].sum())
nonome_in = int(ent[(ent['Receiving Organization'].str.strip() == '-')][P].sum()); nonome_out = int(usc[(usc['Sending Organization'].str.strip() == '-')][P].sum())

res = {
    'meta': {'anni': [2014, 2023], 'fonte': 'Digital Geography Lab, Università di Helsinki, Erasmus+ 2014-2023 (v1.1), CC BY 4.0', 'dati_letti': 'maggio 2026'},
    'totale': {'partiti': TU, 'arrivati': TE, 'saldo': TE - TU, 'rapporto': round(TE / TU, 2)},
    'italia': {'partiti': it_out, 'arrivati': it_in, 'rapporto': round(it_in / it_out, 2),
               'quota_milano_partiti': round(100 * TU / it_out, 1), 'quota_milano_arrivati': round(100 * TE / it_in, 1)},
    'anni': per_anno, 'atenei': rows_ate, 'paesi': paesi,
    'top3_arrivati_pct': top3_pct, 'top3_partiti_pct': top3p_pct,
    'citta_arrivano_da': cit_da, 'citta_partono_verso': cit_verso, 'citta_italiane': conf,
    'durata_gg': {'partiti': dur_u, 'arrivati': dur_e}, 'tirocini_partiti_pct': tir_u,
    'crescita_2019_2023': {'partiti': round(100 * (a23['partiti'] / a19['partiti'] - 1), 1), 'arrivati': round(100 * (a23['arrivati'] / a19['arrivati'] - 1), 1)},
    'controlli': {'arrivati_attribuiti_per_errore_napoli': err_in, 'arrivati_senza_nome_istituto': nonome_in, 'partiti_senza_nome_istituto': nonome_out},
}
json.dump(res, open(os.path.join(OUT, 'erasmus.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

def csvw(nome, head, rows):
    with open(os.path.join(OUT, nome), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';'); w.writerow(head); w.writerows(rows)
csvw('erasmus_per_anno.csv', ['anno', 'partiti_da_milano', 'arrivati_a_milano'], [[r['anno'], r['partiti'], r['arrivati']] for r in per_anno])
nm = {'Accademie': 'Accademie, conservatori e scuole di design', 'Altro': 'Aziende, studi e altri enti, o senza nome', 'Errore': 'Sedi di Napoli attribuite a Milano per errore'}
csvw('erasmus_per_ateneo.csv', ['ateneo', 'partiti_da_milano', 'arrivati_a_milano'], [[nm.get(r['ateneo'], r['ateneo']), r['partiti'], r['arrivati']] for r in rows_ate])
csvw('erasmus_per_paese.csv', ['paese', 'partiti_da_milano', 'arrivati_a_milano'], [[r['paese'], r['partiti'], r['arrivati']] for r in paesi])
csvw('erasmus_citta_italiane.csv', ['citta', 'partiti', 'arrivati'], [[r['citta'], r['partiti'], r['arrivati']] for r in conf])

print('Partiti', TU, 'arrivati', TE, 'Italia', it_out, it_in, 'quote', res['italia'])
print('Per anno', per_anno)
print('Atenei', rows_ate)
print('Crescita 2019-2023', res['crescita_2019_2023'], 'durata', res['durata_gg'], 'tirocini partiti %', tir_u)
print('Controlli', res['controlli'])
print('Citta', cit_da[:5], cit_verso[:5])
print('Confronto', conf, 'Italia', it_out, it_in)
for r in paesi[:12]: print(r)
