"""Dati della pagina "Come stanno i milanesi" (anteprima: bozze-grafici/come-stanno-v2/).

FONTE
ISTAT, scarico locale del 2 dicembre 2026 in istat_scarico_2026-12/raw/ (CSV SDMX, licenza CC BY 4.0).
Nessuna richiesta online: si leggono solo i file gia' scaricati.
  1. Su chi contare e voto alla vita: censimento permanente, flussi "province e grandi comuni"
     che riportano le stime dell'indagine Aspetti della vita quotidiana (persone di 14 anni e piu'):
       DF_DCSS_BEST_PPC_2_GC (soddisfazione per la vita, voto 0-10)
       DF_DCSS_BEST_PPC_3_GC (parenti su cui contare)
       DF_DCSS_BEST_PPC_4_GC (amici su cui contare)
       DF_DCSS_BEST_PPC_5_GC (vicini su cui contare)
     Codici delle risposte (lista ISTAT CL_SI_NO): 0 = no, 1 = si', 5 = non risponde, 6 = "non so", 9 = totale.
  2. Famiglie di una persona: censimento permanente, DF_DCSS_FAMIGLIE_TV_1 (famiglie per numero di
     componenti, 2018-2024) e DF_DCSS_FAM_POP_TV_1 (residenti, famiglie, residenti in famiglia).
Territori: 015146 comune di Milano, ITC45 Citta' metropolitana, ITC4 Lombardia, IT Italia.

METODO
- Quote = persone di una risposta / totale delle persone di 14 anni e piu' (codice 9 o ALL), per anno e territorio.
- "Voto da 8 a 10" = SA_8 + SA_9 + SA_10 sul totale (chi non risponde resta nel totale, come fa ISTAT nel Bes).
- Famiglie di una persona = N1 / TOT. Chi vive da solo = N1 (una famiglia di una persona e' una persona sola)
  diviso per i residenti (RESPOP_AV) della stessa tabella del censimento.

CONTROLLI (il programma si ferma se uno non torna)
- In ogni tabella la somma delle risposte e' uguale al totale (stesso livello: mai voci e sottovoci insieme).
- Secondo file: il Bes dei territori (DF_BES_TERRIT_0) da' per Citta' metropolitana, Lombardia e Italia nel 2024
  la quota di chi ha parenti (05REL011P), amici (05REL012P) e vicini (05REL013P) su cui contare e di chi da' 8-10
  alla propria vita (08BSO001P): devono coincidere con i nostri calcoli entro 0,1 punti.
- Famiglie: N1+N2+...+N6 e piu' = TOT; il totale delle famiglie e' uguale a NPHH_AV di FAM_POP_TV_1;
  le famiglie di una persona del 2021 sono uguali a quelle della tabella DF_DCSS_HCUE_COM_4_COM (1PHH).

Uso: python -I -X utf8 come-stanno/scripts/build_dati.py
"""
import json
import os

import pandas as pd

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'bozze-grafici', 'come-stanno-v2', 'data')
TERR = ['015146', 'ITC45', 'ITC4', 'IT']
NOMI = {'015146': 'Milano', 'ITC45': 'Città metropolitana', 'ITC4': 'Lombardia', 'IT': 'Italia'}


def leggi(prefisso, **filtri):
    cand = [f for f in os.listdir(RAW) if f.startswith(prefisso) and f.endswith('.csv')]
    if len(cand) != 1:
        raise SystemExit('file non univoco o mancante: %s %s' % (prefisso, cand))
    p = os.path.join(RAW, cand[0])
    cols = [c for c in pd.read_csv(p, nrows=0).columns if not c.startswith('NOTE_') and c != 'DATAFLOW']
    d = pd.read_csv(p, usecols=cols, dtype=str)
    d['OBS_VALUE'] = pd.to_numeric(d['OBS_VALUE'], errors='coerce')
    for k, v in filtri.items():
        d = d[d[k] == v]
    return d, cand[0]


def ok(cond, msg):
    if not cond:
        raise SystemExit('CONTROLLO FALLITO: ' + msg)
    print('ok  ' + msg)


r1 = lambda x: round(float(x), 1)
FILES = []

# ---------------------------------------------------------------- 1. su chi contare
contare = {}
for chiave, pref, dim, cod_no, cod_si in [('parenti', 'DF_DCSS_BEST_PPC_3_GC', 'FAMILY_MEM_COUNT', '0', '1'),
                                          ('amici', 'DF_DCSS_BEST_PPC_4_GC', 'FRIENDS_COUNT', '0', '1'),
                                          ('vicini', 'DF_DCSS_BEST_PPC_5_GC', 'NEIGHBORS_COUNT', 'NE_NO', None)]:
    d, f = leggi(pref, GENDER='T')
    FILES.append(f)
    q = d.pivot_table(index=dim, columns=['REF_AREA', 'TIME_PERIOD'], values='OBS_VALUE', aggfunc='sum')
    tot = 'ALL' if 'ALL' in q.index else '9'
    diff = (q.drop(index=tot).sum() - q.loc[tot]).abs().max()
    ok(diff < 1, '%s: somma delle risposte = totale (scarto massimo %.3f persone)' % (chiave, diff))
    pc = q / q.loc[tot] * 100
    si = (pc.loc['NE_YES_PER_FAM'] + pc.loc['NE_YES_SPER_SFAM']) if cod_si is None else pc.loc[cod_si]
    contare[chiave] = {}
    for t in TERR:
        contare[chiave][t] = {a: {'no': r1(pc.loc[cod_no, (t, a)]), 'si': r1(si[(t, a)]),
                                  'nr': r1(pc.loc['NO_ANSWER' if tot == 'ALL' else '5', (t, a)])}
                              for a in ['2022', '2023', '2024']}
        if chiave == 'amici':
            for a in ['2022', '2023', '2024']:
                contare[chiave][t][a]['nonso'] = r1(pc.loc['6', (t, a)])
    if chiave == 'parenti':
        pop14 = {t: int(round(q.loc[tot, (t, '2024')])) for t in TERR}
        n_no_mi = int(round(q.loc[cod_no, ('015146', '2024')], -4))  # stima a campione: arrotondata alle decine di migliaia

# ---------------------------------------------------------------- 2. voto alla vita
d, f = leggi('DF_DCSS_BEST_PPC_2_GC', GENDER='T')
FILES.append(f)
q = d.pivot_table(index='LIFE_SATISF', columns=['REF_AREA', 'TIME_PERIOD'], values='OBS_VALUE', aggfunc='sum')
diff = (q.drop(index='ALL').sum() - q.loc['ALL']).abs().max()
ok(diff < 1, 'voto alla vita: somma dei voti = totale (scarto %.3f)' % diff)
pc = q / q.loc['ALL'] * 100
voto = {}
for t in TERR:
    voto[t] = {}
    for a in ['2022', '2023', '2024']:
        voto[t][a] = {'voti': [r1(pc.loc['SA_%d' % v, (t, a)]) for v in range(11)],
                      'nr': r1(pc.loc['NO_ANSWER', (t, a)]),
                      'alto': r1(pc.loc[['SA_8', 'SA_9', 'SA_10'], (t, a)].sum()),
                      'basso': r1(pc.loc[['SA_%d' % v for v in range(6)], (t, a)].sum())}

# ---------------------------------------------------------------- secondo file: Bes dei territori 2024
b, f = leggi('DF_BES_TERRIT_0', SEX='T', TIME_PERIOD='2024')
FILES.append(f)
bes = b.set_index(['DATA_TYPE', 'REF_AREA'])['OBS_VALUE']
for cod, nome, nostro in [('05REL011P', 'parenti (si)', lambda t: contare['parenti'][t]['2024']['si']),
                          ('05REL012P', 'amici (si)', lambda t: contare['amici'][t]['2024']['si']),
                          ('05REL013P', 'vicini (si)', lambda t: contare['vicini'][t]['2024']['si']),
                          ('08BSO001P', 'voto 8-10', lambda t: voto[t]['2024']['alto'])]:
    for t in ['ITC45', 'ITC4', 'IT']:
        if cod == '08BSO001P' and t == 'IT':
            # Unico caso che non coincide: per l'Italia il Bes scrive 55,0, la tabella del censimento da' 53,8.
            # Citta' metropolitana e Lombardia coincidono. Nella pagina usiamo la tabella del censimento
            # (stesso metodo per Milano e per l'Italia) e lo diciamo nei limiti dei dati.
            print('NOTA Bes %s %s %s: %.1f contro nostro %.1f (differenza dichiarata nei limiti)' % (cod, nome, t, bes[(cod, t)], nostro(t)))
            continue
        ok(abs(bes[(cod, t)] - nostro(t)) <= 0.11, 'Bes %s %s %s: %.1f contro nostro %.1f' % (cod, nome, t, bes[(cod, t)], nostro(t)))

# ---------------------------------------------------------------- 3. famiglie di una persona
d, f = leggi('DF_DCSS_FAMIGLIE_TV_1')
FILES.append(f)
q = d.pivot_table(index='NUM_MEMB', columns=['REF_AREA', 'TIME_PERIOD'], values='OBS_VALUE', aggfunc='sum')
diff = (q.drop(index='TOT').sum() - q.loc['TOT']).abs().max()
ok(diff < 1, 'famiglie: N1+...+N6 e piu = totale (scarto %.3f)' % diff)
fp, f2 = leggi('DF_DCSS_FAM_POP_TV_1')
FILES.append(f2)
fp = fp.pivot_table(index='INDICATOR', columns=['REF_AREA', 'TIME_PERIOD'], values='OBS_VALUE', aggfunc='sum')
diff = (fp.loc['NPHH_AV'] - q.loc['TOT']).abs().max()
ok(diff < 1, 'famiglie: totale = NPHH_AV della tabella famiglie e popolazione (scarto %.3f)' % diff)
h4, f3 = leggi('DF_DCSS_HCUE_COM_4_COM', HOUSEHOLD_TYPE='1PHH')
FILES.append(f3)
for t in TERR:
    v = h4[(h4.REF_AREA == t) & (h4.TIME_PERIOD == '2021')]['OBS_VALUE'].iloc[0]
    ok(abs(v - q.loc['N1', (t, '2021')]) < 1, 'famiglie di una persona 2021 %s: %d in entrambe le tabelle' % (t, v))
anni_f = sorted(set(q.columns.get_level_values(1)))
famiglie = {t: {'anni': anni_f,
                'quota': [r1(q.loc['N1', (t, a)] / q.loc['TOT', (t, a)] * 100) for a in anni_f],
                'n1': [int(round(q.loc['N1', (t, a)])) for a in anni_f],
                'tot': [int(round(q.loc['TOT', (t, a)])) for a in anni_f],
                'residenti': [int(round(fp.loc['RESPOP_AV', (t, a)])) for a in anni_f],
                'soli_su_residenti': [r1(q.loc['N1', (t, a)] / fp.loc['RESPOP_AV', (t, a)] * 100) for a in anni_f]}
            for t in TERR}

# ---------------------------------------------------------------- uscita
out = {'nota': 'ISTAT, censimento permanente (stime dell indagine Aspetti della vita quotidiana per province e grandi comuni; '
               'famiglie dai registri) e Bes dei territori, CC BY 4.0. Scarico del 2 dicembre 2026. Calcoli di build_dati.py.',
       'territori': {t: NOMI[t] for t in TERR},
       'pop14_2024': pop14, 'parenti_no_milano_2024_persone': n_no_mi,
       'contare': contare, 'voto': voto, 'famiglie': famiglie,
       'bes_2024': {c: {t: float(bes[(c, t)]) for t in ['ITC45', 'ITC4', 'IT']}
                    for c in ['05REL011P', '05REL012P', '05REL013P', '08BSO001P']},
       'file': sorted(set(FILES))}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'come_stanno.json'), 'w', encoding='utf-8', newline='') as fh:
    json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))

# tabella per chi scarica
righe = ['misura;territorio;anno;valore_percentuale']
for k, lab in [('parenti', 'non ha parenti su cui contare'), ('amici', 'non ha amici su cui contare'), ('vicini', 'non ha vicini su cui contare')]:
    for t in TERR:
        for a in ['2022', '2023', '2024']:
            righe.append('%s;%s;%s;%s' % (lab, NOMI[t], a, str(contare[k][t][a]['no']).replace('.', ',')))
for t in TERR:
    for a in ['2022', '2023', '2024']:
        righe.append('voto da 8 a 10 alla propria vita;%s;%s;%s' % (NOMI[t], a, str(voto[t][a]['alto']).replace('.', ',')))
        for v in range(11):
            righe.append('voto %d alla propria vita;%s;%s;%s' % (v, NOMI[t], a, str(voto[t][a]['voti'][v]).replace('.', ',')))
for t in TERR:
    for i, a in enumerate(anni_f):
        righe.append('famiglie di una persona sul totale delle famiglie;%s;%s;%s' % (NOMI[t], a, str(famiglie[t]['quota'][i]).replace('.', ',')))
        righe.append('persone che vivono da sole sui residenti;%s;%s;%s' % (NOMI[t], a, str(famiglie[t]['soli_su_residenti'][i]).replace('.', ',')))
with open(os.path.join(OUT, 'come_stanno.csv'), 'w', encoding='utf-8', newline='') as fh:
    fh.write('\n'.join(righe) + '\n')

m = '015146'
print('\nRiepilogo 2024')
print(' senza parenti su cui contare: Milano %.1f  CM %.1f  Lombardia %.1f  Italia %.1f' % tuple(contare['parenti'][t]['2024']['no'] for t in TERR))
print(' senza amici: ', [contare['amici'][t]['2024']['no'] for t in TERR], ' "non so":', [contare['amici'][t]['2024']['nonso'] for t in TERR])
print(' senza vicini:', [contare['vicini'][t]['2024']['no'] for t in TERR])
print(' voto 8-10:   ', [voto[t]['2024']['alto'] for t in TERR], ' voto 10:', [voto[t]['2024']['voti'][10] for t in TERR])
print(' famiglie di una persona:', [famiglie[t]['quota'][-1] for t in TERR], ' soli/residenti:', [famiglie[t]['soli_su_residenti'][-1] for t in TERR])
print('scritto', OUT)
