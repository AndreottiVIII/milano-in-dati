"""Milano e le altre sei grandi aree metropolitane: quanto e' diverso il capoluogo dai comuni intorno.

Fonte: ISTAT, censimento permanente della popolazione e delle abitazioni (esploradati.istat.it), CC BY 4.0.
Copie locali scaricate il 2/12/2026 in istat_scarico_2026-12/raw/ (solo lettura):
  DF_DCSS_CARS_PARK_2      auto di proprieta' delle famiglie, per numero di componenti, 2024
  DF_DCSS_FAMIGLIE_TV_1    famiglie per numero di componenti, 2018-2024
  DF_DCSS_ISTR_LAV_PEN_2_TV_1  residenti per titolo di studio, sesso e classe di eta', 2018-2024
  DF_DCSS_POP_DEMCITMIG_TV_2   residenti per cittadinanza, 2001-2024
  DF_DCSS_HUDW_1_COM       famiglie per titolo di godimento della casa, 2021 (solo per una riga di testo)
  per i controlli: DF_DCSS_FAM_POP_TV_1 (numero di famiglie), DF_DCSS_POP_DEMCITMIG_SETA_1 (residenti per eta' singola),
  DF_DCSS_POP_DEMCITMIG_TV_3 (stranieri per paese).
Ogni flusso ha due file: __4terr_015146 (Milano, Citta' metropolitana di Milano, Lombardia, Italia) e
__15terr_058091 (le altre sei citta', le loro Citta' metropolitane, Monza e Brianza, Bergamo, Brescia).

Metodo.
  - "Comuni intorno" = Citta' metropolitana meno il comune capoluogo, calcolato sui CONTEGGI (auto, famiglie, persone),
    poi diviso: mai differenza di percentuali.
  - Per Milano il confronto principale usa la sola Citta' metropolitana (132 comuni senza Milano), come per le altre citta'.
    La pagina chiama hinterland anche i 55 comuni di Monza e Brianza: il valore con loro (187 comuni) e' scritto a parte.
  - Distacco = capoluogo meno comuni intorno (punti percentuali, o auto ogni 100 famiglie).
  - Laureati = laurea triennale (BL) + laurea magistrale, a ciclo unico o dottorato (ML_RDD), sui residenti 25-49 anni.
    Stranieri = cittadinanza non italiana (FRGAPO) sui residenti (TOTAL). Anno: l'ultimo comune a tutti i file, 2024 (affitto: 2021).
  - "Auto ogni 100 famiglie" non e' la quota di famiglie con l'auto: una famiglia puo' averne piu' di una.
Controlli (il programma si ferma se uno fallisce):
  - le classi sommano al totale (famiglie per componenti, auto per componenti, titoli di studio, cittadinanza, titolo di godimento);
  - in ogni area il capoluogo e' minore della Citta' metropolitana, e capoluogo + comuni intorno = Citta' metropolitana;
  - Citta' metropolitana di Milano + Monza e Brianza + Bergamo + Brescia non superano la Lombardia;
  - secondo file: famiglie 2024 = DF_DCSS_FAM_POP_TV_1; residenti 25-49 = somma delle eta' singole in SETA_1;
    stranieri = totale di DF_DCSS_POP_DEMCITMIG_TV_3.
Scrive docs/hinterland/data/grandi_citta.json. Uso: python -I -X utf8 hinterland/scripts/grandi_citta.py
"""
import csv, glob, json, os
from collections import defaultdict

QUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(QUI, '..', '..'))
RAW = os.path.join(REPO, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(REPO, 'docs', 'hinterland', 'data', 'grandi_citta.json')
ANNO = '2024'
AREE = [('Milano', '015146', 'ITC45'), ('Torino', '001272', 'ITC11'), ('Genova', '010025', 'ITC33'),
        ('Bologna', '037006', 'ITD55'), ('Firenze', '048017', 'ITE14'), ('Roma', '058091', 'ITE43'),
        ('Napoli', '063049', 'ITF33')]
MB = 'IT108'


def righe(flow):
    """Tutte le righe dei due file del flusso, senza doppioni."""
    fs = sorted(glob.glob(os.path.join(RAW, flow + '__*.csv')))
    assert len(fs) == 2, (flow, fs)
    visti, out = set(), []
    for f in fs:
        with open(f, encoding='utf-8', newline='') as h:
            for r in csv.DictReader(h):
                r = {k: v for k, v in r.items() if not k.startswith('NOTE_') and k != 'DATAFLOW'}
                chiave = tuple(sorted((k, v) for k, v in r.items() if k not in ('OBS_VALUE', 'OBS_STATUS')))
                if chiave in visti:
                    continue
                visti.add(chiave)
                r['v'] = float(r['OBS_VALUE']) if r['OBS_VALUE'] not in ('', None) else None
                out.append(r)
    return out


def tabella(rr, col, **filtri):
    """{area: {codice di col: valore}} per le righe che rispettano i filtri."""
    t = defaultdict(dict)
    for r in rr:
        if all(r.get(k) == v for k, v in filtri.items()):
            assert r[col] not in t[r['REF_AREA']], ('doppione', col, r)
            t[r['REF_AREA']][r[col]] = r['v']
    return t


def somma_classi(t, classi, tot, nome):
    for a, d in t.items():
        s = sum(d[c] for c in classi)
        assert abs(s - d[tot]) < 0.5, (nome, a, s, d[tot])


# ---- dati ----
fam = tabella(righe('DF_DCSS_FAMIGLIE_TV_1'), 'NUM_MEMB', TIME_PERIOD=ANNO, NUM_FR_MENB='TOT', INDICATOR='NPHH_AV')
somma_classi(fam, ['N1', 'N2', 'N3', 'N4', 'N5', 'N6_GE'], 'TOT', 'famiglie')
auto = tabella(righe('DF_DCSS_CARS_PARK_2'), 'NUM_HOUS_MEMB', TIME_PERIOD=ANNO, INDICATOR='OWNCAR', CITIZEN_OWNER='TOTAL',
               CITIZEN_HOUS_MEMB='TOTAL', TYPE_CAR_PARK='ALL')
somma_classi(auto, ['N1', 'N2', 'N3', 'N4', 'N5_GE'], 'TOT', 'auto')
edu = tabella(righe('DF_DCSS_ISTR_LAV_PEN_2_TV_1'), 'EDU_ATTAIN', TIME_PERIOD=ANNO, GENDER='T', AGE_NOCLASS='Y25-49',
              CITIZENSHIP='TOTAL', INDICATOR='RESPOP_AV')
somma_classi(edu, ['NED', 'PSE', 'LSE', 'USE_IF', 'BL', 'ML_RDD'], 'ALL', 'titolo di studio')
cit = tabella(righe('DF_DCSS_POP_DEMCITMIG_TV_2'), 'CITIZENSHIP', TIME_PERIOD=ANNO, GENDER='T', AGE_CLASS='TOTAL',
              INDICATOR='RESPOP_AV')
somma_classi(cit, ['FRGAPO', 'ITL'], 'TOTAL', 'cittadinanza')
# affitto: solo 2021 (serve per una riga di testo, non per il grafico)
aff = tabella(righe('DF_DCSS_HUDW_1_COM'), 'TENURE_STATUS_HOU', TIME_PERIOD='2021', INDICATOR='NPHH_AV')
somma_classi(aff, ['OWN', 'RENT', 'OTH_OR'], 'ALL', 'titolo di godimento')

# ---- secondo file ----
fp = tabella(righe('DF_DCSS_FAM_POP_TV_1'), 'INDICATOR', TIME_PERIOD=ANNO)
seta = defaultdict(float)
for r in righe('DF_DCSS_POP_DEMCITMIG_SETA_1'):
    if r['TIME_PERIOD'] == ANNO and r['GENDER'] == 'T' and r['CITIZENSHIP'] == 'TOTAL' and r['AGE_NOCLASS'] in {'Y%d' % i for i in range(25, 50)}:
        seta[r['REF_AREA']] += r['v']
st3 = tabella(righe('DF_DCSS_POP_DEMCITMIG_TV_3'), 'AREA_CONTRY_CITIZEN', TIME_PERIOD=ANNO, GENDER='T', AGE_CLASS='TOTAL')
scarti = {'famiglie': 0, 'residenti 25-49': 0, 'stranieri': 0}
for a in fam:
    scarti['famiglie'] = max(scarti['famiglie'], abs(fam[a]['TOT'] - fp[a]['NPHH_AV']))
    scarti['residenti 25-49'] = max(scarti['residenti 25-49'], abs(edu[a]['ALL'] - seta[a]))
    scarti['stranieri'] = max(scarti['stranieri'], abs(cit[a]['FRGAPO'] - st3[a]['ALL']))
print('secondo file, scarto massimo:', scarti)
assert all(v < 0.5 for v in scarti.values()), scarti

# ---- Lombardia: le parti non superano il tutto ----
for nome, t, k in [('famiglie', fam, 'TOT'), ('auto', auto, 'TOT'), ('residenti 25-49', edu, 'ALL'), ('residenti', cit, 'TOTAL')]:
    parti = sum(t[a][k] for a in ('ITC45', MB, 'ITC46', 'ITC47'))
    assert parti <= t['ITC4'][k], (nome, parti, t['ITC4'][k])
    print('Lombardia, %s: Milano CM + Monza B. + Bergamo + Brescia = %.1f%% della regione' % (nome, 100 * parti / t['ITC4'][k]))

MISURE = [
    dict(k='auto', tit='Auto ogni 100 famiglie', num=(auto, ['TOT']), den=(fam, ['TOT']), dec=0),
    dict(k='uno', tit='Famiglie di una persona, su 100 famiglie', num=(fam, ['N1']), den=(fam, ['TOT']), dec=1),
    dict(k='lau', tit='Laureati, su 100 residenti tra 25 e 49 anni', num=(edu, ['BL', 'ML_RDD']), den=(edu, ['ALL']), dec=1),
    dict(k='str', tit='Stranieri, su 100 residenti', num=(cit, ['FRGAPO']), den=(cit, ['TOTAL']), dec=1),
    dict(k='aff', tit='Famiglie in affitto, su 100 famiglie', num=(aff, ['RENT']), den=(aff, ['ALL']), dec=1, anno=2021),
]


def conta(sp, area):
    t, cl = sp
    return sum(t[area][c] for c in cl)


out = {'fonte': 'ISTAT, censimento permanente della popolazione e delle abitazioni, %s (CC BY 4.0). Scaricato il 2 dicembre 2026.' % ANNO,
       'metodo': 'Comuni intorno = Citta\' metropolitana meno il capoluogo, sui conteggi. Distacco = capoluogo meno comuni intorno.',
       'anno': int(ANNO), 'misure': []}
for m in MISURE:
    rs = []
    for nome, c, p in AREE:
        nc, dc, np_, dp = conta(m['num'], c), conta(m['den'], c), conta(m['num'], p), conta(m['den'], p)
        assert 0 < nc < np_ and 0 < dc < dp, (m['k'], nome)
        nh, dh = np_ - nc, dp - dc
        assert nc + nh == np_ and dc + dh == dp
        rc, rh = 100 * nc / dc, 100 * nh / dh
        rs.append({'citta': nome, 'c': round(rc, 2), 'h': round(rh, 2), 'cm': round(100 * np_ / dp, 2), 'dist': round(rc - rh, 2),
                   'num_c': int(nc), 'den_c': int(dc), 'num_h': int(nh), 'den_h': int(dh)})
    # Milano con anche Monza e Brianza (i 187 comuni della pagina)
    nc, dc = conta(m['num'], '015146'), conta(m['den'], '015146')
    nh = conta(m['num'], 'ITC45') + conta(m['num'], MB) - nc
    dh = conta(m['den'], 'ITC45') + conta(m['den'], MB) - dc
    it = 100 * conta(m['num'], 'IT') / conta(m['den'], 'IT')
    ordine = sorted(rs, key=lambda r: -abs(r['dist']))
    out['misure'].append({'k': m['k'], 'tit': m['tit'], 'dec': m['dec'], 'anno': m.get('anno', int(ANNO)), 'italia': round(it, 2), 'righe': rs,
                          'milano_187': {'h': round(100 * nh / dh, 2), 'dist': round(100 * nc / dc - 100 * nh / dh, 2),
                                         'num_h': int(nh), 'den_h': int(dh)},
                          'posto_milano': 1 + [r['citta'] for r in ordine].index('Milano')})
    print('\n' + m['tit'] + ' (Italia %.1f)' % it)
    for r in ordine:
        print('  %-8s citta %6.1f  intorno %6.1f  CM %6.1f  distacco %+6.1f' % (r['citta'], r['c'], r['h'], r['cm'], r['dist']))
    print('  Milano con Monza e Brianza: intorno %.1f, distacco %+.1f' % (out['misure'][-1]['milano_187']['h'], out['misure'][-1]['milano_187']['dist']))

# Tenuta nel tempo: distacco per le famiglie di una persona in ogni anno 2018-2024 (stesso metodo)
FR = righe('DF_DCSS_FAMIGLIE_TV_1')
out['uno_anni'] = {}
for anno in sorted({r['TIME_PERIOD'] for r in FR}):
    t = tabella(FR, 'NUM_MEMB', TIME_PERIOD=anno, NUM_FR_MENB='TOT', INDICATOR='NPHH_AV')
    somma_classi(t, ['N1', 'N2', 'N3', 'N4', 'N5', 'N6_GE'], 'TOT', 'famiglie ' + anno)
    out['uno_anni'][anno] = {nome: round(100 * t[c]['N1'] / t[c]['TOT'] - 100 * (t[p]['N1'] - t[c]['N1']) / (t[p]['TOT'] - t[c]['TOT']), 2)
                             for nome, c, p in AREE}
    g = out['uno_anni'][anno]
    print('famiglie di una persona, distacco', anno, ' '.join('%s %+.1f' % (k, g[k]) for k in sorted(g, key=lambda k: -g[k])[:3]))

with open(OUT, 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print('\nscritto', OUT, os.path.getsize(OUT), 'byte')
