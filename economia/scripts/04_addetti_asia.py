"""Addetti delle imprese nel comune di Milano, 2012-2024, e quota di Milano sugli addetti italiani per settore.
Scrive docs/economia/data/addetti.json e due CSV per la sezione «File» della pagina economia/.
Uso, dalla cartella del progetto:  python -I -X utf8 economia/scripts/04_addetti_asia.py

FONTE
- ISTAT, registro statistico delle imprese attive ASIA, unità locali (sedi di lavoro), tavole scaricate il 2/12/2026
  in istat_scarico_2026-12/raw/ (solo lettura, nessuna richiesta a ISTAT da questo programma):
  - 183_285_DF_DICA_ASIAULP_7  addetti medi annui (DATA_TYPE = LUEMPDAA) per settore ATECO 2007 a 2 cifre, 2012-2024
    (file principale);
  - 183_285_DF_DICA_ASIAULP_3  stessi addetti con i gruppi a 3 cifre (controllo e divisione 70 in 70.1 e 70.2);
  - 183_1163_DF_DICA_ASIAULP_TERRIFDATA_7  stessa tavola con il territorio dell'anno dei dati, 2018-2024 (controllo);
  - DF_DCSS_POPRES_SERIES_TV_1  residenti del censimento permanente (per gli addetti ogni 100 residenti).
  Licenza ISTAT: CC BY 4.0.
- Territori: 015146 comune di Milano, IT Italia, ITC45 Città metropolitana di Milano.

METODO
- Addetti = media annua di dipendenti e indipendenti delle unità locali (le sedi di lavoro) delle imprese dell'industria
  e dei servizi. ASIA non comprende agricoltura, pubblica amministrazione e non profit.
- Il totale è la voce 0010. I settori sono le DIVISIONI a 2 cifre (codici di 2 numeri) e, solo per un confronto
  dichiarato, la SEZIONE C (manifattura). Le sezioni (lettere) non vengono mai sommate alle divisioni.
- Quota di Milano = addetti del comune / addetti dell'Italia nello stesso settore e nello stesso anno.
- Indice 2012 = 100 = addetti dell'anno / addetti del 2012 x 100.

CONTROLLI (il programma si ferma se uno non torna)
1. Per Milano e per l'Italia, in ogni anno: totale = somma delle sezioni = somma delle divisioni (scarto < 1 addetto,
   i valori sono medie con decimali).
2. Il file con il territorio dell'anno dei dati (TERRIFDATA_7) dà gli stessi totali di Milano dal 2018 al 2024.
3. Il file a 3 cifre (ASIAULP_3) dà gli stessi totali e gli stessi valori di divisione dei settori mostrati,
   e la somma dei gruppi a 3 cifre ridà la divisione (per esempio 70.1 + 70.2 = 70).
"""
import os, csv, json

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(ROOT, 'docs', 'economia', 'data')
ANNI = [str(a) for a in range(2012, 2025)]
MI, IT, CM = '015146', 'IT', 'ITC45'

# settori mostrati: divisioni ATECO 2007 dove Milano pesa di piu' (almeno 3.000 addetti nel 2024),
# poi alcuni settori di confronto. Il trasporto aereo (51, quota 25,7%) e' escluso: e' un effetto di sede
# (addetti contati nella sede milanese anche se lavorano altrove), +515% dal 2012.
ALTI = [('65', 'Assicurazioni'), ('58', 'Editoria'), ('73', 'Pubblicità e ricerche di mercato'),
        ('60', 'Radio e televisione'), ('70', 'Consulenza aziendale e sedi di gruppi'),
        ('59', 'Cinema, video e musica'), ('62', 'Software e informatica'), ('61', 'Telecomunicazioni'),
        ('64', 'Banche e servizi finanziari'), ('72', 'Ricerca scientifica')]
CONFRONTO = [('46', 'Commercio all’ingrosso'), ('56', 'Ristoranti e bar'), ('47', 'Negozi'),
             ('C', 'Manifattura (tutta)')]


def leggi(nome, filtro):
    """Righe del file {(area, settore, anno): valore} per gli addetti medi annui, con il filtro sulle colonne."""
    out = {}
    with open(os.path.join(RAW, nome), encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            if r['DATA_TYPE'] != 'LUEMPDAA' or not r['OBS_VALUE']:
                continue
            if any(r.get(k) != v for k, v in filtro.items()):
                continue
            k = (r['REF_AREA'], r['ECON_ACTIVITY_NACE_2007'], r['TIME_PERIOD'])
            v = float(r['OBS_VALUE'])
            if k in out and abs(out[k] - v) > 1e-6:
                raise SystemExit('valore doppio diverso: %s' % (k,))
            out[k] = v
    return out


A = leggi('183_285_DF_DICA_ASIAULP_7__4terr_015146.csv', {'PERS_EMPL_SIZE_CLASS': 'TOTAL'})
B = leggi('183_1163_DF_DICA_ASIAULP_TERRIFDATA_7__4terr_015146.csv', {'PERS_EMPL_SIZE_CLASS': 'TOTAL'})
G3 = leggi('183_285_DF_DICA_ASIAULP_3__4terr_015146.csv', {'PERS_EMPL_SIZE_CLASS': 'TOTAL'})
codici = sorted({k[1] for k in A})
SEZ = [c for c in codici if c.isalpha() and len(c) == 1]
DIV = [c for c in codici if c.isdigit() and len(c) == 2]
v = lambda area, cod, anno, T=A: T[(area, cod, anno)]

# ---- controllo 1: totale = sezioni = divisioni
for area in (MI, IT, CM):
    for a in ANNI:
        t = v(area, '0010', a)
        s1 = sum(A.get((area, c, a), 0) for c in SEZ)
        s2 = sum(A.get((area, c, a), 0) for c in DIV)
        assert abs(t - s1) < 1 and abs(t - s2) < 1, (area, a, t, s1, s2)
# ---- controllo 2: seconda serie, territorio dell'anno dei dati
for a in ANNI[6:]:
    assert abs(v(MI, '0010', a) - v(MI, '0010', a, B)) < 1, a
# ---- controllo 3: file a 3 cifre
for a in ANNI:
    assert abs(v(MI, '0010', a) - v(MI, '0010', a, G3)) < 1, a
for cod, _ in ALTI + CONFRONTO[:3]:
    for area in (MI, IT):
        for a in ('2012', '2024'):
            assert abs(v(area, cod, a) - v(area, cod, a, G3)) < 1, (cod, area, a)
            gruppi = [k for k in G3 if k[0] == area and k[2] == a and len(k[1]) == 3 and k[1][:2] == cod]
            if gruppi:
                assert abs(sum(G3[k] for k in gruppi) - v(area, cod, a)) < 1, (cod, area, a)

# ---- residenti del comune (censimento permanente), per gli addetti ogni 100 residenti
res = {}
with open(os.path.join(RAW, 'DF_DCSS_POPRES_SERIES_TV_1__4terr_015146.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        if (r['REF_AREA'], r['INDICATOR'], r['GENDER'], r['AGE_CLASS'], r['CITIZENSHIP']) == (MI, 'RESPOP_AV', 'T', 'TOTAL', 'TOTAL'):
            res[r['TIME_PERIOD']] = int(float(r['OBS_VALUE']))
res24 = res['2024']

# ---- serie
mi = [round(v(MI, '0010', a)) for a in ANNI]
it = [round(v(IT, '0010', a)) for a in ANNI]
cm = [round(v(CM, '0010', a)) for a in ANNI]
r1 = lambda x, n=1: round(x, n)
serie = {'anni': [int(a) for a in ANNI], 'milano': mi, 'italia': it, 'citta_metropolitana': cm,
         'indice_milano': [r1(100 * x / mi[0]) for x in mi], 'indice_italia': [r1(100 * x / it[0]) for x in it],
         'quota_milano': [r1(100 * x / y, 2) for x, y in zip(mi, it)]}
primo_milione = next(a for a, x in zip(ANNI, mi) if x >= 1_000_000)


def riga(cod, nome, gruppo):
    m12, m24, i12, i24 = v(MI, cod, '2012'), v(MI, cod, '2024'), v(IT, cod, '2012'), v(IT, cod, '2024')
    return {'cod': cod, 'nome': nome, 'gruppo': gruppo, 'mi_2012': round(m12), 'mi_2024': round(m24),
            'it_2012': round(i12), 'it_2024': round(i24), 'quota_2012': r1(100 * m12 / i12), 'quota_2024': r1(100 * m24 / i24),
            'var_mi': r1(100 * (m24 / m12 - 1))}


settori = [riga(c, n, 'alto') for c, n in ALTI] + [riga(c, n, 'confronto') for c, n in CONFRONTO]
settori[:len(ALTI)] = sorted(settori[:len(ALTI)], key=lambda r: -r['quota_2024'])
g = lambda cod, area, a='2024': v(area, cod, a, G3)
consulenza = {'mi_702': round(g('702', MI)), 'it_702': round(g('702', IT)), 'quota_702': r1(100 * g('702', MI) / g('702', IT)),
              'mi_701': round(g('701', MI)), 'it_701': round(g('701', IT)), 'quota_701': r1(100 * g('701', MI) / g('701', IT))}
aereo = riga('51', 'Trasporto aereo', 'escluso')

D = {'meta': {'fonte': 'ISTAT, ASIA unità locali (183_285_DF_DICA_ASIAULP_7), addetti medi annui', 'scaricato': '2026-12-02',
              'licenza': 'CC BY 4.0'},
     'serie': serie, 'primo_milione': int(primo_milione), 'residenti_2024': res24,
     'per_100_residenti_2024': r1(100 * mi[-1] / res24),
     'crescita_milano': r1(100 * (mi[-1] / mi[0] - 1)), 'crescita_italia': r1(100 * (it[-1] / it[0] - 1)),
     'settori': settori, 'consulenza': consulenza, 'aereo': aereo,
     'controlli': {'totale_uguale_sezioni_divisioni': True, 'terrifdata_2018_2024_uguale': True, 'file_3_cifre_uguale': True}}

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'addetti.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(D, f, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'addetti_comune.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\n')
    w.writerow(['anno', 'addetti_comune_milano', 'addetti_citta_metropolitana', 'addetti_italia', 'quota_comune_su_italia_pct'])
    for k, a in enumerate(ANNI):
        w.writerow([a, mi[k], cm[k], it[k], serie['quota_milano'][k]])
with open(os.path.join(OUT, 'addetti_settori_comune.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\n')
    w.writerow(['ateco', 'settore', 'addetti_comune_2012', 'addetti_comune_2024', 'addetti_italia_2012', 'addetti_italia_2024',
                'quota_comune_2012_pct', 'quota_comune_2024_pct'])
    for r in settori + [aereo]:
        w.writerow([r['cod'], r['nome'], r['mi_2012'], r['mi_2024'], r['it_2012'], r['it_2024'], r['quota_2012'], r['quota_2024']])

print('Milano comune: %s -> %s (%+.1f%%), Italia %+.1f%%; primo anno sopra il milione: %s' % (mi[0], mi[-1], D['crescita_milano'], D['crescita_italia'], primo_milione))
print('quota 2012 %.2f%% -> 2024 %.2f%%; addetti ogni 100 residenti 2024: %.1f (residenti %d)' % (serie['quota_milano'][0], serie['quota_milano'][-1], D['per_100_residenti_2024'], res24))
for r in settori:
    print('  %-3s %-40s %7d  quota %4.1f%% (2012 %4.1f%%)  %+.0f%%' % (r['cod'], r['nome'], r['mi_2024'], r['quota_2024'], r['quota_2012'], r['var_mi']))
print('consulenza 70.2:', consulenza)
print('scritti: addetti.json, addetti_comune.csv, addetti_settori_comune.csv in', OUT)
