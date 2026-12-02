"""Capitolo «Fuori da una casa» della pagina Senza dimora: campi attrezzati, strutture per immigrati, senza tetto.
Uso: python -I -X utf8 fuori_casa.py <cartella milano-in-dati>

Fonte: ISTAT, censimento permanente della popolazione, tabelle per comune (dati al 31/12/2021 e al 31/12/2024),
scaricate dal servizio SDMX dell'ISTAT il 2 dicembre 2026 in istat_scarico_2026-12/raw/:
  - DF_DCSS_POP_CAMPI_ATTR_TV_1: popolazione che vive nei campi attrezzati, negli insediamenti tollerati e spontanei;
  - DF_DCSS_CONVIVENZE_TV_1 e _TV_2: popolazione residente in convivenza per tipo di convivenza
    (voce WINST_IMMIGR = strutture assistenziali per immigrati, una delle parti di WELFARE_INST);
  - DF_DCSS_CONVIVENZE_TV_4: numero di convivenze per tipo;
  - DF_DCSS_SENZA_TETTO_TV_1: persone senza tetto e senza fissa dimora.
Metodo: si leggono solo le righe del comune di Milano (015146), con i confronti per Lombardia (ITC4) e Italia (IT).
Nessuna somma tra voci di livelli diversi: si prendono i totali pubblicati e si controlla che le parti tornino.
Controlli: uomini+donne = totale; italiani+stranieri = totale; somma delle classi d'età = totale;
la voce strutture per immigrati è uguale in TV_1 e TV_2 (secondo file); le parti degli istituti assistenziali
sommano al loro totale; i senza tetto 2021 coincidono con i dati per sezione già usati dalla pagina (riepilogo.json).
Scrive docs/senza-dimora/data/fuori_casa.json."""
import csv, json, os, sys

R = sys.argv[1]
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'senza-dimora', 'data', 'fuori_casa.json')
ANNI = ('2021', '2024')


def leggi(nome):
    with open(os.path.join(RAW, nome + '__4terr_015146.csv'), encoding='utf-8') as f:
        return list(csv.DictReader(f))


def val(rows, **k):
    """Un solo valore per la combinazione richiesta (errore se manca o se e' doppio)."""
    x = [r for r in rows if all(r[a] == b for a, b in k.items())]
    assert len(x) == 1, (k, len(x))
    return int(float(x[0]['OBS_VALUE']))


def val0(rows, **k):
    x = [r for r in rows if all(r[a] == b for a, b in k.items())]
    assert len(x) <= 1, (k, len(x))
    return int(float(x[0]['OBS_VALUE'])) if x else 0


def controlla_base(rows, area, anno, eta, extra=None):
    """Uomini+donne, italiani+stranieri e classi d'eta' tornano col totale."""
    e = extra or {}
    t = val(rows, REF_AREA=area, TIME_PERIOD=anno, GENDER='T', AGE_CLASS='TOTAL', CITIZENSHIP='TOTAL', **e)
    assert val(rows, REF_AREA=area, TIME_PERIOD=anno, GENDER='M', AGE_CLASS='TOTAL', CITIZENSHIP='TOTAL', **e) + \
        val(rows, REF_AREA=area, TIME_PERIOD=anno, GENDER='F', AGE_CLASS='TOTAL', CITIZENSHIP='TOTAL', **e) == t
    assert val0(rows, REF_AREA=area, TIME_PERIOD=anno, GENDER='T', AGE_CLASS='TOTAL', CITIZENSHIP='ITL', **e) + \
        val0(rows, REF_AREA=area, TIME_PERIOD=anno, GENDER='T', AGE_CLASS='TOTAL', CITIZENSHIP='FRGAPO', **e) == t
    assert sum(val0(rows, REF_AREA=area, TIME_PERIOD=anno, GENDER='T', AGE_CLASS=c, CITIZENSHIP='TOTAL', **e) for c in eta) == t
    return t


def serie(rows, **k):
    return [val(rows, TIME_PERIOD=a, **k) for a in ANNI]


out = {'anni': [2021, 2024]}

# ---------- campi attrezzati e insediamenti ----------
C = leggi('DF_DCSS_POP_CAMPI_ATTR_TV_1')
ETA5 = ('Y_UN17', 'Y18-34', 'Y35-54', 'Y_GE55')
for area in ('015146', 'ITC4', 'IT'):
    for a in ANNI:
        controlla_base(C, area, a, ETA5)
k = dict(REF_AREA='015146', GENDER='T', AGE_CLASS='TOTAL')
out['campi'] = {
    'tot': serie(C, CITIZENSHIP='TOTAL', **k),
    'ita': serie(C, CITIZENSHIP='ITL', **k),
    'str': serie(C, CITIZENSHIP='FRGAPO', **k),
    'uomini': serie(C, REF_AREA='015146', GENDER='M', AGE_CLASS='TOTAL', CITIZENSHIP='TOTAL'),
    'minori': serie(C, REF_AREA='015146', GENDER='T', AGE_CLASS='Y_UN17', CITIZENSHIP='TOTAL'),
    'minori_ita': serie(C, REF_AREA='015146', GENDER='T', AGE_CLASS='Y_UN17', CITIZENSHIP='ITL'),
    'confronto': {n: {'tot': serie(C, REF_AREA=a, GENDER='T', AGE_CLASS='TOTAL', CITIZENSHIP='TOTAL'),
                      'ita': serie(C, REF_AREA=a, GENDER='T', AGE_CLASS='TOTAL', CITIZENSHIP='ITL')}
                  for n, a in (('Lombardia', 'ITC4'), ('Italia', 'IT'))},
}

# ---------- strutture per immigrati (convivenze) ----------
V1 = leggi('DF_DCSS_CONVIVENZE_TV_1')
V2 = leggi('DF_DCSS_CONVIVENZE_TV_2')
V4 = leggi('DF_DCSS_CONVIVENZE_TV_4')
ETA9 = ('Y_UN17', 'Y18-24', 'Y25-34', 'Y35-44', 'Y45-54', 'Y55-64', 'Y65-74', 'Y75-84', 'Y_GE85')
W = dict(TYPE_INST_HOUSEHOLD='WINST_IMMIGR')
for a in ANNI:
    t1 = controlla_base(V1, '015146', a, ETA9, W)
    t2 = val(V2, REF_AREA='015146', TIME_PERIOD=a, GENDER='T', TYPE_INST_HOUSEHOLD='WINST_IMMIGR')
    assert t1 == t2, ('TV_1 e TV_2 non coincidono', a, t1, t2)
    # le strutture per immigrati sono una parte degli istituti assistenziali: le parti tornano col totale
    parti = sum(val(V1, REF_AREA='015146', TIME_PERIOD=a, GENDER='T', AGE_CLASS='TOTAL', CITIZENSHIP='TOTAL', TYPE_INST_HOUSEHOLD=p)
                for p in ('WINST_ADULT', 'WINST_CHILD', 'WINST_IMMIGR', 'OTHER_WINST'))
    assert parti == val(V1, REF_AREA='015146', TIME_PERIOD=a, GENDER='T', AGE_CLASS='TOTAL', CITIZENSHIP='TOTAL', TYPE_INST_HOUSEHOLD='WELFARE_INST')
k = dict(REF_AREA='015146', TYPE_INST_HOUSEHOLD='WINST_IMMIGR')
out['immigr'] = {
    'tot': serie(V1, GENDER='T', AGE_CLASS='TOTAL', CITIZENSHIP='TOTAL', **k),
    'str': serie(V1, GENDER='T', AGE_CLASS='TOTAL', CITIZENSHIP='FRGAPO', **k),
    'uomini': serie(V1, GENDER='M', AGE_CLASS='TOTAL', CITIZENSHIP='TOTAL', **k),
    'minori': serie(V1, GENDER='T', AGE_CLASS='Y_UN17', CITIZENSHIP='TOTAL', **k),
    'eta_18_34': [a + b for a, b in zip(serie(V1, GENDER='T', AGE_CLASS='Y18-24', CITIZENSHIP='TOTAL', **k),
                                        serie(V1, GENDER='T', AGE_CLASS='Y25-34', CITIZENSHIP='TOTAL', **k))],
    'strutture': serie(V4, REF_AREA='015146', TYPE_INST_HOUSEHOLD='WINST_IMMIGR'),
}

# ---------- senza tetto e senza fissa dimora ----------
S = leggi('DF_DCSS_SENZA_TETTO_TV_1')
for a in ANNI:
    controlla_base(S, '015146', a, ETA5)
k = dict(REF_AREA='015146', GENDER='T', AGE_CLASS='TOTAL')
out['senza_tetto'] = {
    'tot': serie(S, CITIZENSHIP='TOTAL', **k),
    'str': serie(S, CITIZENSHIP='FRGAPO', **k),
    'uomini': serie(S, REF_AREA='015146', GENDER='M', AGE_CLASS='TOTAL', CITIZENSHIP='TOTAL'),
    'minori': serie(S, REF_AREA='015146', GENDER='T', AGE_CLASS='Y_UN17', CITIZENSHIP='TOTAL'),
}
# secondo file: il 2021 deve coincidere con le sezioni fittizie del censimento 2021 (prepara.py)
with open(os.path.join(R, 'docs', 'senza-dimora', 'data', 'riepilogo.json'), encoding='utf-8') as f:
    rie = json.load(f)
assert int(rie['serie']['2021']['sd']) == out['senza_tetto']['tot'][0], 'senza tetto 2021 diverso dai dati per sezione'
out['senza_tetto']['sezioni_2023'] = int(rie['serie']['2023']['sd'])

with open(OUT, 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
c, m, s = out['campi'], out['immigr'], out['senza_tetto']
print('campi', c['tot'], 'italiani %.1f%%' % (100 * c['ita'][1] / c['tot'][1]),
      'variazione %.1f%%' % (100 * (c['tot'][1] / c['tot'][0] - 1)))
print('strutture per immigrati', m['tot'], 'variazione %.1f%%' % (100 * (m['tot'][1] / m['tot'][0] - 1)), 'strutture', m['strutture'])
print('senza tetto', s['tot'], 'sezioni 2023', s['sezioni_2023'])
print('scritto', OUT, os.path.getsize(OUT), 'byte')
