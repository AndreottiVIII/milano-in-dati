"""Capitolo "Quanto pesa Milano per ogni comunita'" della pagina Le comunita': per ogni cittadinanza straniera,
quanti dei residenti in Italia abitano in provincia di Milano. Piu' le acquisizioni di cittadinanza italiana.

FONTE
  ISTAT, IstatData (esploradati.istat.it), CC BY 4.0, scaricato il 2/12/2026. Copie locali in istat_scarico_2026-12/raw/
  (solo lettura, nessuna richiesta a ISTAT da questo programma):
  1) 29_317_DF_DCIS_POPSTRCIT1_1  stranieri residenti al 1 gennaio per cittadinanza (paesi), Italia (IT),
     Lombardia (ITC4), provincia di Milano (ITC45), 2019-2025;
     29_317_DF_DCIS_POPSTRCIT1_23 lo stesso per il comune di Milano (015146);
     29_317_DF_DCIS_POPSTRCIT1_24 lo stesso per gruppi di paesi (continenti): serve da controllo.
  2) 22_289_DF_DCIS_POPRES1_1     tutti i residenti al 1 gennaio (per la quota della provincia sugli abitanti).
  3) 29_849_DF_DCIS_ACQCITIZ_4    acquisizioni di cittadinanza italiana per provincia, 2012-2025
     (ITC45 nel file con Italia e Lombardia, Roma ITE43 nel file con le altre province).
     ACQCITIZ_1 e _3 (solo Italia e Lombardia) servono da controllo del totale.
  4) DF_DCSS_POP_DEMCITMIG_TV_3   censimento permanente, stranieri per paese di cittadinanza a fine anno: secondo
     file di controllo delle quote (fine 2024 = 1 gennaio 2025; fine 2020 = 1 gennaio 2021). Per il 2024 ridà gli
     stessi numeri dell'anagrafe: non è una fonte indipendente, ma conferma che i dati letti sono quelli giusti.

METODO
  Quota della provincia = residenti con quella cittadinanza in provincia di Milano / residenti con quella cittadinanza
  in Italia * 100. Si tengono le cittadinanze con almeno 1.000 residenti in Italia nel 2025.
  I codici dei paesi sono i codici internazionali a due lettere (ISO 3166, con UK per il Regno Unito come nell'Unione
  europea); i nomi italiani li ha scritti questo programma: l'elenco ISTAT dei nomi non e' tra i file scaricati.
  Il codice X95 e' letto come Kosovo per deduzione (36 mila residenti in Italia, l'unico codice speciale con
  tanti residenti; il Kosovo non ha un codice a due lettere ufficiale).
  La provincia ITC45 dal 2019 ha i confini di oggi (Citta' metropolitana di Milano, senza Monza e Brianza):
  i residenti totali al 1/1/2025 (3,25 milioni) lo confermano.

CONTROLLI (il programma si ferma se uno non torna)
  - per ogni anno e territorio: paesi a due lettere + X95 + XSD_S + X_RNC_LV + 999 = totale WORLD (esatto nel 2025;
    nel 2019 la somma supera il totale di 27 persone in Italia e di 1-2 negli altri territori: voci contate due volte);
  - i gruppi di paesi dello stesso livello (continenti, file _24) sommano anch'essi al totale WORLD;
  - per ogni paese: comune <= provincia <= Lombardia <= Italia;
  - uomini + donne = totale per ogni paese tenuto;
  - secondo file (censimento): per i paesi principali la quota della provincia differisce di meno di 3 punti;
  - acquisizioni: uomini + donne = totale; provincia <= Lombardia <= Italia; totale italiano uguale in _1, _3, _4.

SCRIVE (file nuovo, non tocca quelli esistenti)
  docs/comunita/data/peso_italia.json

Uso: python -I -X utf8 comunita/scripts/istat_peso_italia.py
"""
import csv, json, os

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'comunita', 'data')


def leggi(nome):
    with open(os.path.join(RAW, nome), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


NOMI = {
    'SV': 'El Salvador', 'EG': 'Egitto', 'KR': 'Corea del Sud', 'PH': 'Filippine', 'EC': 'Ecuador', 'PE': 'Perù',
    'JP': 'Giappone', 'BO': 'Bolivia', 'HN': 'Honduras', 'MU': 'Mauritius', 'LK': 'Sri Lanka', 'ER': 'Eritrea',
    'IR': 'Iran', 'IL': 'Israele', 'FR': 'Francia', 'UY': 'Uruguay', 'AZ': 'Azerbaigian', 'CL': 'Cile', 'TR': 'Turchia',
    'CN': 'Cina', 'KZ': 'Kazakistan', 'ES': 'Spagna', 'NP': 'Nepal', 'JO': 'Giordania', 'LY': 'Libia', 'LB': 'Libano',
    'GR': 'Grecia', 'PT': 'Portogallo', 'MX': 'Messico', 'SE': 'Svezia', 'SY': 'Siria', 'FI': 'Finlandia',
    'CA': 'Canada', 'DK': 'Danimarca', 'RU': 'Russia', 'GT': 'Guatemala', 'BR': 'Brasile', 'IE': 'Irlanda',
    'KE': 'Kenya', 'US': 'Stati Uniti', 'AU': 'Australia', 'CO': 'Colombia', 'NO': 'Norvegia', 'CH': 'Svizzera',
    'ET': 'Etiopia', 'UK': 'Regno Unito', 'GE': 'Georgia', 'BG': 'Bulgaria', 'TH': 'Thailandia', 'LV': 'Lettonia',
    'AM': 'Armenia', 'DM': 'Dominica', 'UZ': 'Uzbekistan', 'ME': 'Montenegro', 'VE': 'Venezuela', 'ID': 'Indonesia',
    'EE': 'Estonia', 'UA': 'Ucraina', 'SO': 'Somalia', 'SD': 'Sudan', 'BE': 'Belgio', 'AF': 'Afghanistan',
    'BD': 'Bangladesh', 'NL': 'Paesi Bassi', 'DO': 'Repubblica Dominicana', 'VN': 'Vietnam', 'DE': 'Germania',
    'LT': 'Lituania', 'AT': 'Austria', 'AO': 'Angola', 'PK': 'Pakistan', 'PS': 'Palestina', 'BY': 'Bielorussia',
    'CG': 'Congo', 'HU': 'Ungheria', 'CU': 'Cuba', 'CV': 'Capo Verde', 'HR': 'Croazia', 'MT': 'Malta',
    'SN': 'Senegal', 'MD': 'Moldova', 'AR': 'Argentina', 'SM': 'San Marino', 'PY': 'Paraguay', 'DZ': 'Algeria',
    'CM': 'Camerun', 'AL': 'Albania', 'TG': 'Togo', 'CZ': 'Repubblica Ceca', 'CD': 'Rep. Dem. del Congo',
    'CI': 'Costa d’Avorio', 'RO': 'Romania', 'MA': 'Marocco', 'BJ': 'Benin', 'SL': 'Sierra Leone',
    'KG': 'Kirghizistan', 'LR': 'Liberia', 'SK': 'Slovacchia', 'TZ': 'Tanzania', 'GM': 'Gambia', 'SI': 'Slovenia',
    'GN': 'Guinea', 'TN': 'Tunisia', 'RS': 'Serbia', 'ML': 'Mali', 'IQ': 'Iraq', 'PL': 'Polonia',
    'GW': 'Guinea-Bissau', 'NE': 'Niger', 'MG': 'Madagascar', 'IN': 'India', 'BA': 'Bosnia-Erzegovina',
    'BF': 'Burkina Faso', 'NG': 'Nigeria', 'GH': 'Ghana', 'MK': 'Macedonia del Nord', 'X95': 'Kosovo',
}
TERR = ['IT', 'ITC4', 'ITC45', '015146']
SOGLIA = 1000
ANNO, ANNO0 = '2025', '2019'

# ---------------------------------------------------------------- 1) stranieri per cittadinanza
P = {}   # (codice, anno, territorio, sesso) -> residenti
for nome in ['29_317_DF_DCIS_POPSTRCIT1_1__ITC45_ITC4_IT.csv', '29_317_DF_DCIS_POPSTRCIT1_23__mi.csv',
             '29_317_DF_DCIS_POPSTRCIT1_24__ITC45_ITC4_IT.csv']:
    for r in leggi(nome):
        assert r['DATA_TYPE'] == 'FJAN'
        k = (r['CITIZENSHIP'], r['TIME_PERIOD'], r['REF_AREA'], r['SEX'])
        v = int(r['OBS_VALUE'])
        assert P.get(k, v) == v, ('valore doppio diverso', k)
        P[k] = v
anni = sorted({k[1] for k in P})
codici = {k[0] for k in P}
CONTINENTI = ['AFR_C_S', 'AFR_E', 'AFR_N', 'AFR_W', 'AME_C_S', 'AME_N', 'ASI_E', 'ASI_W', 'XASI_C_S',
              'EU28', 'XEUR_NEU28_OTH', 'OCE', '999']
SPECIALI = ['X95', 'XSD_S', 'X_RNC_LV', '999']   # Kosovo (dedotto), Sud Sudan e non cittadini lettoni (dedotti, sotto soglia), apolidi e non indicati
paesi = sorted(c for c in codici if len(c) == 2)
assert set(codici) == set(paesi) | set(SPECIALI) | set(CONTINENTI) | {'WORLD'}, sorted(set(codici) - set(paesi))


def g(c, a, t, s='9'):
    return P.get((c, a, t, s), 0)


for a in anni:
    for t in TERR:
        w = g('WORLD', a, t)
        d = sum(g(c, a, t) for c in paesi + SPECIALI) - w
        assert d == 0 if a == ANNO else abs(d) <= 30, ('paesi != totale', a, t, d)   # nel 2019 qualche voce e' contata due volte (+27 in Italia)
        assert sum(g(c, a, t) for c in CONTINENTI) == w, ('continenti != totale', a, t)
    for c in paesi + SPECIALI:
        assert g(c, a, '015146') <= g(c, a, 'ITC45') <= g(c, a, 'ITC4') <= g(c, a, 'IT'), ('ordine territori', c, a)

tenuti = [c for c in paesi + ['X95'] if g(c, ANNO, 'IT') >= SOGLIA]
mancano = [c for c in tenuti if c not in NOMI]
assert not mancano, ('nomi mancanti', mancano)
for c in tenuti:
    for a in [ANNO0, ANNO]:
        for t in TERR:
            assert g(c, a, t, '1') + g(c, a, t, '2') == g(c, a, t), ('sesso', c, a, t)

righe = []
for c in tenuti:
    righe.append({'c': c, 'n': NOMI[c], 'it': g(c, ANNO, 'IT'), 'prov': g(c, ANNO, 'ITC45'), 'lom': g(c, ANNO, 'ITC4'),
                  'com': g(c, ANNO, '015146'), 'it0': g(c, ANNO0, 'IT'), 'prov0': g(c, ANNO0, 'ITC45')})
righe.sort(key=lambda x: (-x['prov'] / x['it'], x['n']))

# ---------------------------------------------------------------- 2) tutti i residenti
pop = {}
for r in leggi('22_289_DF_DCIS_POPRES1_1__ITC45_ITC4_IT.csv'):
    if r['SEX'] == '9' and r['AGE'] == 'TOTAL' and r['MARITAL_STATUS'] == '99':
        pop[(r['REF_AREA'], r['TIME_PERIOD'])] = int(r['OBS_VALUE'])
assert 3_000_000 < pop[('ITC45', ANNO)] < 3_500_000, 'la provincia non ha i confini di oggi?'
stati = {}
for r in leggi('22_289_DF_DCIS_POPRES1_1__ITC45_ITC4_IT.csv'):
    if r['SEX'] == '9' and r['AGE'] == 'TOTAL' and r['TIME_PERIOD'] == ANNO:
        stati.setdefault(r['REF_AREA'], {})[r['MARITAL_STATUS']] = int(r['OBS_VALUE'])
for t, d in stati.items():
    parti = [v for k, v in d.items() if k in ('1', '2', '3', '4')]   # celibi/nubili, coniugati, divorziati, vedovi
    # le altre voci (15, 16, 17) sono unioni civili e simili: se ci sono si aggiungono
    extra = [v for k, v in d.items() if k in ('15', '16', '17')]
    assert sum(parti) + sum(extra) == d['99'], ('stati civili', t, d)

# ---------------------------------------------------------------- 3) acquisizioni di cittadinanza
A = {}
for nome in ['29_849_DF_DCIS_ACQCITIZ_4__ITC45_ITC4_IT.csv', '29_849_DF_DCIS_ACQCITIZ_4__9terr_ITE43.csv']:
    for r in leggi(nome):
        assert r['MOSTREL_CCITENSHIP'] == 'WORLD' and r['ACQUISITION_PROCESS'] == 'ALL' and r['AGE'] == 'TOTAL'
        A[(r['REF_AREA'], r['TIME_PERIOD'], r['SEX'])] = int(r['OBS_VALUE'])
anni_a = sorted({k[1] for k in A})
for (t, a, s) in list(A):
    if s == '9':
        assert A[(t, a, '1')] + A[(t, a, '2')] == A[(t, a, '9')], ('acq sesso', t, a)
for a in anni_a:
    assert A[('ITC45', a, '9')] <= A[('ITC4', a, '9')] <= A[('IT', a, '9')]
c1 = {r['TIME_PERIOD']: int(r['OBS_VALUE']) for r in leggi('29_849_DF_DCIS_ACQCITIZ_1__ITC45_ITC4_IT.csv')
      if r['SEX'] == '9' and r['ACQUISITION_PROCESS'] == 'ALL' and r['AGE'] == 'TOTAL'}
c3 = {r['TIME_PERIOD']: int(r['OBS_VALUE']) for r in leggi('29_849_DF_DCIS_ACQCITIZ_3__ITC45_ITC4_IT.csv')
      if r['SEX'] == '9' and r['ACQUISITION_PROCESS'] == 'ALL' and r['REF_AREA'] == 'IT'}
assert all(c1[a] == c3[a] == A[('IT', a, '9')] for a in anni_a), 'acquisizioni Italia diverse nei tre file'

# ---------------------------------------------------------------- 4) secondo file: censimento permanente
cen = {}
for nome in ['DF_DCSS_POP_DEMCITMIG_TV_3__4terr_015146.csv']:
    for r in leggi(nome):
        if r['GENDER'] == 'T' and r['AGE_CLASS'] == 'TOTAL':
            cen[(r['AREA_CONTRY_CITIZEN'], r['TIME_PERIOD'], r['REF_AREA'])] = float(r['OBS_VALUE'])
conferme = []
for c in ['SV', 'EG', 'KR', 'PH', 'EC', 'PE']:
    for a_ana, a_cen in [(ANNO, '2024'), ('2021', '2020')]:   # il censimento ha l'Italia solo dal 2020
        q1 = 100 * g(c, a_ana, 'ITC45') / g(c, a_ana, 'IT')
        q2 = 100 * cen[(c, a_cen, 'ITC45')] / cen[(c, a_cen, 'IT')]
        assert abs(q1 - q2) < 3, ('censimento diverso', c, a_ana, q1, q2)
        conferme.append('%s %s %.1f / %.1f' % (c, a_ana, q1, q2))

# ---------------------------------------------------------------- scrive
out = {
    'anno': int(ANNO), 'anno0': int(ANNO0), 'soglia': SOGLIA,
    'territori': {'IT': 'Italia', 'ITC4': 'Lombardia', 'ITC45': 'Provincia di Milano (Città metropolitana)',
                  '015146': 'Comune di Milano'},
    'stranieri': {t: g('WORLD', ANNO, t) for t in TERR},
    'stranieri0': {t: g('WORLD', ANNO0, t) for t in TERR},
    'residenti': {t: pop[(t, ANNO)] for t in ['IT', 'ITC4', 'ITC45']},
    'paesi': righe,
    'acquisizioni': {'anni': [int(a) for a in anni_a],
                     'IT': [A[('IT', a, '9')] for a in anni_a],
                     'ITC45': [A[('ITC45', a, '9')] for a in anni_a],
                     'ITE43': [A[('ITE43', a, '9')] for a in anni_a]},
    'nota': 'Residenti stranieri al 1 gennaio per cittadinanza (ISTAT, POPSTRCIT1), cittadinanze con almeno 1.000 '
            'residenti in Italia. Nomi dei paesi scritti a partire dai codici a due lettere; X95 letto come Kosovo. '
            'Acquisizioni di cittadinanza italiana per anno (ISTAT, ACQCITIZ_4); ITE43 = provincia di Roma.',
}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'peso_italia.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))

# ---------------------------------------------------------------- riepilogo
qs = 100 * out['stranieri']['ITC45'] / out['stranieri']['IT']
qr = 100 * out['residenti']['ITC45'] / out['residenti']['IT']
print('cittadinanze tenute', len(righe), '; quota provincia: stranieri %.1f%%, residenti %.1f%%' % (qs, qr))
print('sopra la quota degli stranieri:', sum(1 for x in righe if 100 * x['prov'] / x['it'] > qs))
for x in righe[:12]:
    print('  %-16s %6d / %7d = %.1f%% (2019 %.1f%%), comune %d' % (
        x['n'], x['prov'], x['it'], 100 * x['prov'] / x['it'], 100 * x['prov0'] / x['it0'], x['com']))
ac = out['acquisizioni']
print('acquisizioni', {a: '%d/%d=%.1f%%' % (p, i, 100 * p / i) for a, p, i in zip(ac['anni'], ac['ITC45'], ac['IT'])})
print('Roma', dict(zip(ac['anni'], ac['ITE43'])))
print('secondo file (anagrafe / censimento):', '; '.join(conferme))
print('controlli superati')
