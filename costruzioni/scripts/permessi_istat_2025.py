r"""Permessi di costruire ISTAT 2010-2025: capitolo "La provincia fino al 2025" della pagina costruzioni.

Fonte (tutto locale, nessuna richiesta online):
  ISTAT, Permessi di costruire (IstatData, dataflow DCSC_RESID_CONSTR e DCSC_NONRESID_CONSTR), licenza CC BY 4.0,
  scarico del 2 dicembre 2026 in istat_scarico_2026-12\raw\:
    11_111_DF_DCSC_RESID_CONSTR_1__4terr_015146.csv    fabbricati residenziali nuovi e abitazioni: IT, ITC4, ITC45   (serie usata)
    11_111_DF_DCSC_RESID_CONSTR_1__15terr_058091.csv   la stessa tavola per 9 altre province                       (serie usata)
    11_111_DF_DCSC_RESID_CONSTR_6__4terr / __15terr     abitazioni nuove per numero di stanze                          (controllo)
    11_111_DF_DCSC_RESID_CONSTR_7__4terr_015146.csv    abitazioni nuove per classe di superficie                      (controllo)
    11_111_DF_DCSC_RESID_CONSTR_2__4terr_015146.csv    ampliamenti di fabbricati residenziali (abitazioni ricavate)   (limiti)
    11_111_DF_DCSC_RESID_CONSTR_4__4terr_015146.csv    nuovi edifici residenziali per titolo, solo Italia             (limiti)
    11_111_DF_DCSC_RESID_CONSTR_5__4terr_015146.csv    nuovi edifici residenziali per durata prevista dei lavori, Italia (limiti)
    22_222_DF_DCSC_NONRESID_CONSTR_1__4terr_015146.csv fabbricati non residenziali nuovi                               (nota)
  Secondo file per il confronto: costruzioni\raw\istat\resid_constr_1_milano.csv (stessa tavola scaricata il 1 novembre 2026,
  usata gia' dalla pagina pubblicata).
Codici (dedotti dai nomi e verificati sui totali): NUMDW = abitazioni nei fabbricati residenziali nuovi; NRB_NUM = fabbricati
  residenziali nuovi; NNRB_NUM = fabbricati non residenziali nuovi; EXT_DWRB_NUMD = abitazioni ricavate con ampliamenti
  residenziali. Territori: ITC45 Citta' metropolitana di Milano, IT Italia, ITC4 Lombardia, ITC11 Torino, ITC33 Genova,
  ITD55 Bologna, ITE14 Firenze, ITE43 Roma, ITF33 Napoli, IT108 Monza e Brianza, ITC46 Bergamo, ITC47 Brescia.
Metodo:
  - per ogni territorio la serie annua 2010-2025 delle abitazioni nei fabbricati residenziali nuovi (NUMDW), come pubblicata;
  - variazione 2022 -> 2025 in percento; per non dipendere da un solo anno anche la media 2023-2025 contro la media 2017-2022;
  - nessuna somma tra voci di livelli diversi: ogni numero e' una cella della tavola o un rapporto tra celle dello stesso livello.
Controlli (il programma si ferma se non tornano):
  1. 16 anni (2010-2025) per ogni territorio, nessun valore mancante, nessuno stato "provvisorio" segnato nel file;
  2. abitazioni per numero di stanze (_6): la somma delle classi = il totale = NUMDW di _1, per ogni territorio e anno;
  3. abitazioni per classe di superficie (_7): la somma delle classi = il totale = NUMDW di _1 (IT, ITC4, ITC45);
  4. ITC45 <= ITC4 <= IT per ogni anno;
  5. secondo file: lo scarico del 1 novembre da' gli stessi NUMDW e NRB_NUM per ITC45 e IT in tutti gli anni;
  6. durata prevista e titolo (_5, _4): la somma delle classi = il totale dei nuovi edifici di _1 per l'Italia.
Uscite NUOVE in docs\costruzioni\data\: permessi_istat.json (per la pagina), permessi_istat_province.csv (per scaricare).
Uso: python -I -X utf8 permessi_istat_2025.py <cartella milano-in-dati>
"""
import sys, os, csv, json

R = sys.argv[1]
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'costruzioni', 'data')
ANNI = list(range(2010, 2026))
NOMI = {'ITC45': 'Milano', 'IT': 'Italia', 'ITC11': 'Torino', 'ITC33': 'Genova', 'ITD55': 'Bologna', 'ITE14': 'Firenze',
        'ITE43': 'Roma', 'ITF33': 'Napoli', 'IT108': 'Monza e Brianza', 'ITC46': 'Bergamo', 'ITC47': 'Brescia'}
ALTRE = ['ITC11', 'ITC33', 'ITD55', 'ITE14', 'ITE43', 'ITF33', 'IT108', 'ITC46', 'ITC47']


def leggi(nome, cartella=RAW):
    with open(os.path.join(cartella, nome), encoding='utf-8') as f:
        return list(csv.DictReader(f))


def tab(righe, tipo, dim=None):
    """{(area, classe): {anno: valore}} per un DATA_TYPE; classe = valore della dimensione dim (o None)."""
    out = {}
    for r in righe:
        if r['DATA_TYPE'] != tipo or r['OBS_VALUE'] == '':
            continue
        assert not r.get('OBS_STATUS'), ('stato segnato', r['REF_AREA'], r['TIME_PERIOD'], r['OBS_STATUS'])
        k = (r['REF_AREA'], r[dim] if dim else None)
        out.setdefault(k, {})[int(r['TIME_PERIOD'])] = float(r['OBS_VALUE'])
    return out


def serie(t, area, classe=None):
    s = t[(area, classe)]
    assert sorted(s) == ANNI, ('anni mancanti', area, classe, sorted(s))
    return [int(round(s[a])) for a in ANNI]


def pct(a, b):
    return round((b / a - 1) * 100, 1)


# ---------- serie principali ----------
r1 = leggi('11_111_DF_DCSC_RESID_CONSTR_1__4terr_015146.csv') + leggi('11_111_DF_DCSC_RESID_CONSTR_1__15terr_058091.csv')
dw = tab(r1, 'NUMDW')
fab = tab(r1, 'NRB_NUM')
ab = {a: serie(dw, a) for a in ['ITC45', 'IT', 'ITC4'] + ALTRE}          # controllo 1

# ---------- controllo 2: stanze ----------
r6 = leggi('11_111_DF_DCSC_RESID_CONSTR_6__4terr_015146.csv') + leggi('11_111_DF_DCSC_RESID_CONSTR_6__15terr_058091.csv')
st = tab(r6, 'NUMDW', 'NUM_ROOM')
for a in ab:
    tot = serie(st, a, 'TOT')
    som = [sum(x) for x in zip(*[serie(st, a, c) for c in ['N1', 'N2', 'N3', 'N4', 'N5', 'N6_GE']])]
    assert tot == som == ab[a], ('stanze', a)
# ---------- controllo 3: superficie ----------
st7 = tab(leggi('11_111_DF_DCSC_RESID_CONSTR_7__4terr_015146.csv'), 'NUMDW', 'USEFUL_FLOOR_AREA_CL')
for a in ['IT', 'ITC4', 'ITC45']:
    tot = serie(st7, a, 'TOT')
    som = [sum(x) for x in zip(*[serie(st7, a, c) for c in ['SM_UN45', 'SM46-75', 'SM76-110', 'SM_GE111']])]
    assert tot == som == ab[a], ('superficie', a)
# ---------- controllo 4: livelli ----------
for i, a in enumerate(ANNI):
    assert ab['ITC45'][i] <= ab['ITC4'][i] <= ab['IT'][i], ('livelli', a)
# ---------- controllo 5: secondo file (scarico del 1 novembre) ----------
nov = leggi('resid_constr_1_milano.csv', os.path.join(R, 'costruzioni', 'raw', 'istat'))
for tipo, t in [('NUMDW', dw), ('NRB_NUM', fab)]:
    tn = tab(nov, tipo)
    for a in ['ITC45', 'IT']:
        assert serie(tn, a) == serie(t, a), ('secondo file diverso', tipo, a)

# ---------- altre tavole (limiti e note) ----------
nonres = tab(leggi('22_222_DF_DCSC_NONRESID_CONSTR_1__4terr_015146.csv'), 'NNRB_NUM')
ampl = tab(leggi('11_111_DF_DCSC_RESID_CONSTR_2__4terr_015146.csv'), 'EXT_DWRB_NUMD')
dur = tab(leggi('11_111_DF_DCSC_RESID_CONSTR_5__4terr_015146.csv'), 'NRB_NUM', 'EST_DUR_WORK')
tit = tab(leggi('11_111_DF_DCSC_RESID_CONSTR_4__4terr_015146.csv'), 'NRB_NUM', 'TITLE_BUILD')
fab_it = serie(fab, 'IT')
# controllo 6: classi = totale dei nuovi edifici (Italia, 2025)
i25 = ANNI.index(2025)
dcl = {c: dur[('IT', c)][2025] for c in ['M1-5', 'M6-10', 'M11-15', 'M16-20', 'M21-30', 'M_GE31']}
assert sum(dcl.values()) == dur[('IT', 'TOTAL')][2025] == fab_it[i25], 'durata'
tcl = {c: tit[('IT', c)].get(2025, 0) for c in ['BUILD_PERM', 'DIA', 'ED_PUB', 'SCIA', 'SCIA_AL']}
assert sum(tcl.values()) == tit[('IT', 'ALL')][2025] == fab_it[i25], 'titoli'


# ---------- misure ----------
def misure(s):
    v = dict(zip(ANNI, s))
    m1 = sum(v[a] for a in range(2017, 2023)) / 6
    m2 = sum(v[a] for a in range(2023, 2026)) / 3
    return {'v2010': v[2010], 'v2022': v[2022], 'v2025': v[2025], 'var_2022_2025_pct': pct(v[2022], v[2025]),
            'var_2010_2025_pct': pct(v[2010], v[2025]), 'media_2017_2022': round(m1), 'media_2023_2025': round(m2),
            'var_medie_pct': pct(m1, m2)}


mi = ab['ITC45']
vmi = dict(zip(ANNI, mi))
# anno piu' alto prima del 2022 che supera il 2022, anno piu' recente sotto il 2025
piu_alto_prima = max(a for a in ANNI if a < 2022 and vmi[a] > vmi[2022])
piu_basso_prima = max(a for a in ANNI if a < 2025 and vmi[a] < vmi[2025])

J = {
    'generato_da': 'costruzioni/scripts/permessi_istat_2025.py',
    'fonte': 'ISTAT, Permessi di costruire (IstatData, DCSC_RESID_CONSTR_1 e DCSC_NONRESID_CONSTR_1), CC BY 4.0, scaricati il 2 dicembre 2026',
    'anni': ANNI,
    'nomi': NOMI,
    'ordine_altre': sorted(['IT'] + ALTRE, key=lambda a: (a != 'IT', pct(ab[a][ANNI.index(2022)], ab[a][i25]))),
    'abitazioni': {a: ab[a] for a in ['ITC45', 'IT'] + ALTRE},
    'misure': {a: misure(ab[a]) for a in ['ITC45', 'IT'] + ALTRE},
    'milano': {
        'fabbricati_res': serie(fab, 'ITC45'),
        'anno_piu_alto_prima_del_2022': piu_alto_prima, 'anno_piu_basso_prima_del_2025': piu_basso_prima,
        'valore_anno_piu_basso_prima_del_2025': vmi[piu_basso_prima],
        'calo_2022_2024_abitazioni': vmi[2022] - vmi[2024],
        'nonres_fabbricati': {'2022': int(nonres[('ITC45', None)][2022]), '2025': int(nonres[('ITC45', None)][2025])},
        'ampliamenti_abitazioni': {'2022': int(ampl[('ITC45', None)][2022]), '2025': int(ampl[('ITC45', None)][2025])},
    },
    'italia_2025': {
        'nuovi_edifici_res': fab_it[i25],
        'durata_oltre_20_mesi': int(dcl['M21-30'] + dcl['M_GE31']), 'durata_oltre_30_mesi': int(dcl['M_GE31']),
        'con_permesso_di_costruire': int(tcl['BUILD_PERM']), 'con_scia_o_scia_alternativa': int(tcl['SCIA'] + tcl['SCIA_AL']),
    },
    'controlli': ['16 anni per territorio, nessuno stato segnato', 'stanze: classi = totale = NUMDW (11 territori)',
                  'superficie: classi = totale = NUMDW (IT, ITC4, ITC45)', 'ITC45 <= ITC4 <= IT',
                  'scarico del 1 novembre 2026: stessi NUMDW e NRB_NUM per ITC45 e IT',
                  'durata e titolo: classi = nuovi edifici Italia 2025'],
}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'permessi_istat.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(J, f, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'permessi_istat_province.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';', lineterminator='\n')
    w.writerow(['anno'] + [NOMI[a] for a in ['ITC45', 'IT'] + ALTRE])
    for i, a in enumerate(ANNI):
        w.writerow([a] + [ab[k][i] for k in ['ITC45', 'IT'] + ALTRE])

m = J['misure']
print('Milano', m['ITC45'])
print('Italia', m['IT'])
for a in J['ordine_altre']:
    print(f"{NOMI[a]:16s} 22->25 {m[a]['var_2022_2025_pct']:+6.1f}%  medie {m[a]['var_medie_pct']:+6.1f}%")
print('milano', J['milano'])
print('italia 2025', J['italia_2025'])
print('controlli superati:', len(J['controlli']))
