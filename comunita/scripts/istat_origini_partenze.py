"""Due capitoli della pagina Le comunita' con i dati ISTAT scaricati il 2/12/2026.

FONTE
  ISTAT, IstatData (esploradati.istat.it), CC BY 4.0. Copie locali in istat_scarico_2026-12/raw/ (solo lettura,
  nessuna richiesta a ISTAT da questo programma):
  1) Censimento permanente della popolazione, residenti per luogo di nascita dei genitori:
     DF_DCSS_MIGR_BACKG_PAR_TV_1_COM (totali, 2021-2023) e TV_2 ... TV_7 (per eta', uno per gruppo:
     italiani dalla nascita nati in Italia / all'estero, italiani per acquisizione nati in Italia / all'estero,
     stranieri nati in Italia / all'estero). Secondo file di controllo: DF_DCSS_POPRES_SERIES_TV_1
     (popolazione residente del censimento, serie storica).
  2) Iscrizioni e cancellazioni anagrafiche: 28_185_DF_DCIS_MIGRAZIONI_7 (cancellazioni per trasferimento
     di residenza, voce "estero", cittadinanza italiana, provincia di Milano ITC45, 2002-2025, 2025 provvisorio).
     Secondi file di controllo: 28_185_DF_DCIS_MIGRAZIONI_5 (per cittadinanza) e _6 (per paese di destinazione),
     che hanno solo l'Italia intera: confermano il totale italiano letto da _7.

METODO
  1) Quota con almeno un genitore nato all'estero = (tutti e due all'estero + solo la madre + solo il padre)
     / residenti. Per eta': si sommano i sei gruppi TV_2...TV_7 (cosi' si ricostruisce tutta la popolazione);
     le classi 90-99 e 100 e piu' sono unite in "90 e piu'". Territori: comune di Milano (015146) e Italia (IT).
  2) Cancellazioni per l'estero di cittadini italiani, tutte le eta' e per fascia d'eta' (fino a 17, 18-39,
     40-64, 65 e piu').

CONTROLLI (il programma si ferma se uno non torna)
  - le quattro voci sul luogo di nascita dei genitori sommano ai residenti, ogni anno e territorio;
  - italiani + stranieri = residenti; italiani dalla nascita + per acquisizione = italiani;
    stranieri nati all'estero + nati in Italia = stranieri;
  - la somma delle eta' dei sei gruppi ridà i residenti e le stesse quattro voci del totale (2021 e 2023);
  - residenti uguali nel secondo file (POPRES_SERIES) per gli anni che ha;
  - partenze: fasce d'eta' = totale; uomini + donne = totale; italiani + stranieri = tutte le cittadinanze;
  - partenze, Italia intera: lo stesso totale in _7, in _5 (cittadinanza IT) e in _6 (destinazione "tutti i paesi");
  - confini della provincia (aggiunto il 4/12/2026): nei file ISTAT la provincia di Milano (ITC45) fino al 2009
    comprende anche Monza e Brianza. Prove lette dal programma: (a) Monza e Brianza (IT108, nel file gemello
    28_185_DF_DCIS_MIGRAZIONI_7__15terr_058091) ha dati solo dal 2010; (b) tra il 2008 e il 2010 tutte le
    cancellazioni anagrafiche della provincia (ogni destinazione, ogni cittadinanza) calano di oltre un quarto, mentre
    in Lombardia (ITC4, confini invariati) variano di meno del 10%; (c) provincia 2010 + Monza e Brianza 2010 ridanno
    quasi la provincia del 2008. Il 2009 e' a meta' (la nuova provincia parte nel corso dell'anno).
    Monza e Brianza per gli anni fino al 2009 non c'e' nei file, quindi non si puo' togliere: il grafico parte dal
    primo anno con i confini di oggi (confini_oggi_dal = 2010). Il file JSON tiene tutti gli anni (con la nota) per
    non rompere la pagina gia' pubblicata, che li legge.

SCRIVE (file nuovi, non tocca quelli esistenti)
  docs/comunita/data/genitori_estero.json
  docs/comunita/data/partenze_estero.json

Uso: python -I -X utf8 comunita/scripts/istat_origini_partenze.py
"""
import csv, json, os

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'comunita', 'data')


def leggi(prefisso):
    nomi = [f for f in os.listdir(RAW) if f.startswith(prefisso) and f.endswith('.csv')]
    if len(nomi) > 1:
        # dal 3/12 lo scarico ha aggiunto file gemelli con altre citta' (__15terr_058091): qui serve quello di Milano
        nomi = [f for f in nomi if '__4terr_015146' in f]
    assert len(nomi) == 1, (prefisso, nomi)
    with open(os.path.join(RAW, nomi[0]), encoding='utf-8', newline='') as f:
        righe = list(csv.DictReader(f))
    note = {k for r in righe for k, v in r.items() if k.startswith('NOTE_') and v}
    if note:
        print('  nota nel file', nomi[0], sorted(note))
    return righe


def num(v):
    """Alcune stime del censimento hanno decimali (2021): si tengono per i conti e si arrotondano solo alla fine."""
    return float(v)


def ug(a, b):
    """Uguali a meno degli arrotondamenti delle stime (meno di una persona)."""
    return abs(a - b) < 1


# ---------------------------------------------------------------- 1) genitori nati all'estero
VOCI = ['BPBAB', 'MBAB_FBIT', 'MBIT_FBAB', 'BPBIT']   # tutti e due all'estero, solo madre, solo padre, tutti e due in Italia
TERR = ['015146', 'IT']
t1 = {}
for r in leggi('DF_DCSS_MIGR_BACKG_PAR_TV_1_COM'):
    if r['GENDER'] == 'T' and r['AGE_CLASS'] == 'TOTAL':
        t1[(r['REF_AREA'], r['INDICATOR'], r['PLACE_BIRTH_PAR'], int(r['TIME_PERIOD']))] = num(r['OBS_VALUE'])
anni_g = sorted({k[3] for k in t1})
terr_tutti = sorted({k[0] for k in t1})

tot = {}
for te in terr_tutti:
    tot[te] = {}
    for a in anni_g:
        res = t1[(te, 'RESPOP_AV', 'ALL', a)]
        v = {p: t1[(te, 'RESPOP_AV', p, a)] for p in VOCI}
        assert ug(sum(v.values()), res), ('voci genitori', te, a)
        g = lambda ind: t1[(te, ind, 'ALL', a)]
        assert ug(g('RESITPOP') + g('RESFORPOP_AV'), res), ('italiani + stranieri', te, a)
        assert ug(g('IT_BIRT') + g('NATIT'), g('RESITPOP')), ('italiani dalla nascita + acquisizione', te, a)
        assert ug(g('FOR_B_AB') + g('FOR_B_IT'), g('RESFORPOP_AV')), ('stranieri nati estero + Italia', te, a)
        tot[te][a] = {k: round(x) for k, x in {
            'residenti': res, 'entrambi': v['BPBAB'], 'solo_madre': v['MBAB_FBIT'], 'solo_padre': v['MBIT_FBAB'],
            'nessuno': v['BPBIT'], 'italiani': g('RESITPOP'), 'italiani_acquisizione': g('NATIT'),
            'italiani_acquisizione_nati_italia': g('NATIT_B_IT'), 'stranieri': g('RESFORPOP_AV'),
            'stranieri_nati_italia': g('FOR_B_IT')}.items()}

# secondo file: popolazione residente del censimento
pop2 = {}
for r in leggi('DF_DCSS_POPRES_SERIES_TV_1'):
    pop2[(r['REF_AREA'], int(r['TIME_PERIOD']))] = num(r['OBS_VALUE'])
confermati = []
for te in terr_tutti:
    for a in anni_g:
        if (te, a) in pop2:
            assert ug(pop2[(te, a)], tot[te][a]['residenti']), ('secondo file', te, a, pop2[(te, a)], tot[te][a]['residenti'])
            confermati.append((te, a))
assert ('015146', 2021) in confermati and ('015146', 2023) in confermati

# per eta': somma dei sei gruppi
GRUPPI = [('DF_DCSS_MIGR_BACKG_PAR_TV_2_COM', 'IT_BIRT_IT', {}), ('DF_DCSS_MIGR_BACKG_PAR_TV_3_COM', 'IT_BIRT_AB', {}),
          ('DF_DCSS_MIGR_BACKG_PAR_TV_4_COM', 'NATIT_B_IT', {'PREVOUS_CITIZEN': 'TOTAL'}),
          ('DF_DCSS_MIGR_BACKG_PAR_TV_5_COM', 'NATIT_B_AB', {'PREVOUS_CITIZEN': 'TOTAL'}),
          ('DF_DCSS_MIGR_BACKG_PAR_TV_6_COM', 'FOR_B_IT', {'CITIZENSHIP': 'FRGAPO'}),
          ('DF_DCSS_MIGR_BACKG_PAR_TV_7_COM', 'FOR_B_AB', {'CITIZENSHIP': 'FRGAPO'})]
CLASSI = ['Y0-9', 'Y10-19', 'Y20-29', 'Y30-39', 'Y40-49', 'Y50-59', 'Y60-69', 'Y70-79', 'Y80-89', 'Y90-99', 'Y_GE100']
ETICHETTE = ['0-9', '10-19', '20-29', '30-39', '40-49', '50-59', '60-69', '70-79', '80-89', '90 e più']
eta = {}   # (terr, anno, classe, voce) -> somma
for nome, ind, filtri in GRUPPI:
    for r in leggi(nome):
        if r['GENDER'] != 'T' or r['INDICATOR'] != ind or any(r[c] != v for c, v in filtri.items()):
            continue
        k = (r['REF_AREA'], int(r['TIME_PERIOD']), r['AGE_CLASS'], r['PLACE_BIRTH_PAR'])
        eta[k] = eta.get(k, 0) + num(r['OBS_VALUE'])

ANNI_ETA = [2021, 2023]
per_eta = {'etichette': ETICHETTE, 'anni': ANNI_ETA}
for te in terr_tutti:
    for a in ANNI_ETA:
        for p in VOCI + ['ALL']:
            s_classi = sum(eta[(te, a, c, p)] for c in CLASSI)
            atteso = t1[(te, 'RESPOP_AV', p, a)]
            assert ug(s_classi, atteso) and ug(atteso, eta[(te, a, 'TOTAL', p)]), ('eta', te, a, p, s_classi, atteso)
for te in TERR:
    per_eta[te] = {}
    for a in ANNI_ETA:
        def serie(p):
            v = [eta[(te, a, c, p)] for c in CLASSI]
            return [round(x) for x in v[:-2] + [v[-2] + v[-1]]]
        per_eta[te][str(a)] = {'residenti': serie('ALL'), 'entrambi': serie('BPBAB'),
                               'uno': [round(eta[(te, a, c, 'MBAB_FBIT')] + eta[(te, a, c, 'MBIT_FBAB')]) for c in CLASSI[:-2]]
                               + [round(sum(eta[(te, a, c, p)] for c in CLASSI[-2:] for p in ('MBAB_FBIT', 'MBIT_FBAB')))]}

gen = {'anni': anni_g, 'territori': {'015146': 'Comune di Milano', 'ITC45': 'Provincia di Milano', 'ITC4': 'Lombardia', 'IT': 'Italia'},
       'totale': {te: {str(a): tot[te][a] for a in anni_g} for te in terr_tutti}, 'eta': per_eta}

# ---------------------------------------------------------------- 2) partenze per l'estero
m7 = {}
stato = {}
for r in leggi('28_185_DF_DCIS_MIGRAZIONI_7'):
    if r['DATA_TYPE'] != 'TDEREG':
        continue
    k = (r['REF_AREA'], r['CHANGE_OF_RESIDENCE'], r['CITIZENSHIP'], r['SEX'], r['AGE'], int(r['TIME_PERIOD']))
    m7[k] = int(r['OBS_VALUE'])   # conteggi interi (int() fallisce se non lo sono)
    if r['REF_AREA'] == 'ITC45':
        stato[int(r['TIME_PERIOD'])] = stato.get(int(r['TIME_PERIOD']), set()) | {r['OBS_STATUS']}
anni_p = sorted({k[5] for k in m7})
FASCE = [('Y_UN17', 'fino_17'), ('Y18-39', 'y18_39'), ('Y40-64', 'y40_64'), ('Y_GE65', 'da_65')]
for te in ['ITC45', 'IT']:
    for a in anni_p:
        for cit in ['IT', 'FOR', 'TOTAL']:
            for sx in ['1', '2', '9']:
                t = m7[(te, 'FREIGN', cit, sx, 'TOTAL', a)]
                assert sum(m7[(te, 'FREIGN', cit, sx, c, a)] for c, _ in FASCE) == t, ('fasce', te, a, cit, sx)
            for c in ['TOTAL'] + [c for c, _ in FASCE]:
                assert m7[(te, 'FREIGN', cit, '1', c, a)] + m7[(te, 'FREIGN', cit, '2', c, a)] == m7[(te, 'FREIGN', cit, '9', c, a)], ('sesso', te, a, cit, c)
        for sx in ['1', '2', '9']:
            assert m7[(te, 'FREIGN', 'IT', sx, 'TOTAL', a)] + m7[(te, 'FREIGN', 'FOR', sx, 'TOTAL', a)] == m7[(te, 'FREIGN', 'TOTAL', sx, 'TOTAL', a)], ('cittadinanza', te, a)

# secondi file (solo Italia intera)
it7 = {a: m7[('IT', 'FREIGN', 'IT', '9', 'TOTAL', a)] for a in anni_p}
it5 = {int(r['TIME_PERIOD']): int(r['OBS_VALUE']) for r in leggi('28_185_DF_DCIS_MIGRAZIONI_5')
       if r['CHANGE_OF_RESIDENCE'] == 'FREIGN' and r['CITIZENSHIP'] == 'IT' and r['SEX'] == '9' and r['AGE'] == 'TOTAL'}
it6 = {int(r['TIME_PERIOD']): int(r['OBS_VALUE']) for r in leggi('28_185_DF_DCIS_MIGRAZIONI_6')
       if r['CHANGE_OF_RESIDENCE'] == 'FREIGN' and r['CITIZENSHIP'] == 'IT' and r['SEX'] == '9' and r['AGE'] == 'TOTAL' and r['COUNTRY_NEXT_RESID'] == 'X1033'}
assert it7 == it5 == it6, 'secondo file partenze'

# confini della provincia: Monza e Brianza (IT108) separata solo dal 2010 (vedi CONTROLLI)
mz = {}
with open(os.path.join(RAW, '28_185_DF_DCIS_MIGRAZIONI_7__15terr_058091.csv'), encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        if r['REF_AREA'] == 'IT108' and r['DATA_TYPE'] == 'TDEREG' and r['SEX'] == '9' and r['AGE'] == 'TOTAL':
            mz[(r['CHANGE_OF_RESIDENCE'], r['CITIZENSHIP'], int(r['TIME_PERIOD']))] = int(r['OBS_VALUE'])
CONFINI = min(a for (_, _, a) in mz)
tutte = lambda te, a: m7[(te, 'ALL', 'TOTAL', '9', 'TOTAL', a)]
calo_prov = tutte('ITC45', 2010) / tutte('ITC45', 2008) - 1
calo_lom = tutte('ITC4', 2010) / tutte('ITC4', 2008) - 1
somma10 = (tutte('ITC45', 2010) + mz[('ALL', 'TOTAL', 2010)]) / tutte('ITC45', 2008) - 1
assert CONFINI == 2010, ('primo anno di Monza e Brianza', CONFINI)
assert calo_prov < -0.25 and abs(calo_lom) < 0.10 and abs(somma10) < 0.15, ('prova del cambio di confini', calo_prov, calo_lom, somma10)
fr = lambda a: m7[('ITC45', 'FREIGN', 'IT', '9', 'TOTAL', a)]
print('confini: cancellazioni totali 2008->2010 provincia %+.0f%%, Lombardia %+.0f%%; provincia+Monza 2010 vs provincia 2008 %+.0f%%'
      % (100 * calo_prov, 100 * calo_lom, 100 * somma10))
print('partenze per l\'estero di italiani: provincia 2008 %d, 2009 %d, 2010 %d; Monza e Brianza 2010 %d; provincia+Monza 2010 %d'
      % (fr(2008), fr(2009), fr(2010), mz[('FREIGN', 'IT', 2010)], fr(2010) + mz[('FREIGN', 'IT', 2010)]))

provvisori = [a for a in anni_p if 'p' in stato[a]]
par = {'anni': anni_p, 'territorio': 'Provincia di Milano (codice ISTAT ITC45)', 'provvisori': provvisori,
       'totale': [m7[('ITC45', 'FREIGN', 'IT', '9', 'TOTAL', a)] for a in anni_p],
       'italia': [it7[a] for a in anni_p],
       'tutte_cittadinanze': [m7[('ITC45', 'FREIGN', 'TOTAL', '9', 'TOTAL', a)] for a in anni_p]}
for c, n in FASCE:
    par[n] = [m7[('ITC45', 'FREIGN', 'IT', '9', c, a)] for a in anni_p]
par['confini_oggi_dal'] = CONFINI
par['monza_brianza'] = [mz.get(('FREIGN', 'IT', a)) for a in anni_p]
par['nota_confini'] = ('Fino al 2009 la provincia di Milano (ITC45) dei file ISTAT comprende anche Monza e Brianza; '
                       'dal 2010 ha i confini di oggi. Monza e Brianza (IT108) ha dati solo dal 2010 ("monza_brianza"). '
                       'Gli anni fino al 2009 non sono confrontabili con quelli dopo.')

os.makedirs(OUT, exist_ok=True)
for nome, d in [('genitori_estero.json', gen), ('partenze_estero.json', par)]:
    with open(os.path.join(OUT, nome), 'w', encoding='utf-8', newline='') as f:
        json.dump(d, f, ensure_ascii=False, separators=(',', ':'))

# ---------------------------------------------------------------- riepilogo
m = gen['totale']['015146']
for te in ['015146', 'IT']:
    for a in anni_g:
        x = gen['totale'][te][str(a)]
        print(te, a, 'almeno un genitore all\'estero %.1f%%, tutti e due %.1f%%, residenti %d' % (
            100 * (x['entrambi'] + x['solo_madre'] + x['solo_padre']) / x['residenti'], 100 * x['entrambi'] / x['residenti'], x['residenti']))
for te in TERR:
    e = per_eta[te]['2023']
    print(te, '2023 per eta\':', ', '.join('%s %.1f' % (l, 100 * (b + u) / r) for l, b, u, r in zip(ETICHETTE, e['entrambi'], e['uno'], e['residenti'])))
print('secondo file conferma i residenti per', confermati)
i10 = anni_p.index(CONFINI)
print('dal %d (confini di oggi): 2024/%d = %.2f; 18-39: %d -> %d; Italia %.2f' % (
    CONFINI, CONFINI, par['totale'][anni_p.index(2024)] / par['totale'][i10], par['y18_39'][i10],
    par['y18_39'][anni_p.index(2024)], par['italia'][anni_p.index(2024)] / par['italia'][i10]))
i02, i24 = anni_p.index(2002), anni_p.index(2024)
print('partenze provincia', dict(zip(anni_p, par['totale'])))
print('2024/2002 = %.2f; 18-39: %d -> %d; Italia %.2f; provvisori %s' % (
    par['totale'][i24] / par['totale'][i02], par['y18_39'][i02], par['y18_39'][i24], par['italia'][i24] / par['italia'][i02], provvisori))
print('controlli superati')
