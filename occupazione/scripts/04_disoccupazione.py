"""Disoccupazione, occupazione e inattivita' nella provincia di Milano: dati del capitolo «Disoccupazione al 3%».
Uso: python -I -X utf8 occupazione/scripts/04_disoccupazione.py
Scrive docs/occupazione/data/disoccupazione.json (letto dalla pagina) e disoccupazione_provincia.csv (da scaricare).

Fonte: ISTAT, esploradati (SDMX), indagine sulle forze di lavoro, tassi per provincia, licenza CC BY 4.0.
File locali dello scarico del 2 dicembre 2026 (istat_scarico_2026-12/raw/), nessuna richiesta online:
- serie attuale (dal 2018 per le province, dal 2004 per l'Italia):
  151_914_DF_DCCV_TAXDISOCCU1_8 (disoccupazione), 150_915_DF_DCCV_TAXOCCU1_5 (occupazione),
  152_913_DF_DCCV_TAXINATT1_5 (inattivita'), file __ITC45_ITC4_IT.csv; per le altre province __9terr_ITE43.csv;
- serie del regolamento precedente (fino al 2020; per la provincia dal 2004):
  151_1193_DF_DCCV_TAXDISOCCU1_UNT2020_7, 150_1189_DF_DCCV_TAXOCCU1_UNT2020_4, 152_1196_DF_DCCV_TAXINATT1_UNT2020_4;
- numeri assoluti (migliaia) per il controllo: 151_929_DF_DCCV_DISOCCUPT1_7 (disoccupati 15-74),
  150_938_DF_DCCV_OCCUPATIT1_21 (occupati 15-89, totale).
Secondo file di controllo: docs/occupazione/data/tassi_territori.csv (Comune di Milano, confronti territoriali,
  riga «Provincia», 15-64 anni, scritto da 02_elabora.py), che deve dare gli stessi tassi.

Metodo:
- Provincia di Milano = ITC45. Serie precedente 2004-2017, serie attuale 2018-2025 (negli anni in comune si confrontano).
  Italia = IT, solo serie attuale (ISTAT la ricostruisce dal 2004).
- Disoccupazione sui 15-74 anni (la serie precedente non ha i 15-64); occupazione e inattivita' sui 15-64 anni.
- Confini: fino al 2009 ITC45 comprende Monza e Brianza (IT108 ha dati solo dal 2010): controllato qui sotto.
Controlli (si ferma se uno non torna):
  1. serie attuale 15-64, ogni anno: disoccupazione = (100 - inattivita' - occupazione) / (100 - inattivita'), scarto < 0,05 punti
     (provincia e Italia): i tre tassi tornano tra loro;
  2. disoccupati / (occupati + disoccupati) = tasso di disoccupazione, scarto < 0,15 punti (gli occupati del file sono 15-89);
     occupati uomini + donne = totale;
  3. negli anni 2018 e 2019, presenti in tutte e due le serie, i tassi della provincia differiscono di meno di 0,1 punti;
  4. il Comune di Milano (secondo file) da' gli stessi tassi di occupazione e attivita' della provincia, 15-64, scarto < 0,06
     (arrotonda a un decimale); disoccupazione 15-64 uguale negli anni della serie attuale;
  5. Monza e Brianza (IT108) non ha dati prima del 2010 in nessuna delle due serie;
  6. il 2025 e' il valore piu' basso della provincia, anche guardando solo gli anni dal 2010.
"""
import csv, json, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'occupazione', 'data')
os.makedirs(OUT, exist_ok=True)


def leggi(nome):
    with open(os.path.join(RAW, nome), encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def serie(righe, area, eta, sesso='9'):
    """{anno: valore} delle righe annuali per territorio, eta' e sesso (le altre dimensioni sono totali)."""
    out = {}
    for r in righe:
        if r['FREQ'] == 'A' and r['REF_AREA'] == area and r['AGE'] == eta and r['SEX'] == sesso and r['OBS_VALUE'] != '':
            a = int(r['TIME_PERIOD'])
            assert a not in out, (area, eta, a)
            out[a] = float(r['OBS_VALUE'])
    return out


N = {  # (indicatore, serie) -> file
    ('dis', 'nuova'): '151_914_DF_DCCV_TAXDISOCCU1_8__ITC45_ITC4_IT.csv',
    ('dis', 'vecchia'): '151_1193_DF_DCCV_TAXDISOCCU1_UNT2020_7__ITC45_ITC4_IT.csv',
    ('occ', 'nuova'): '150_915_DF_DCCV_TAXOCCU1_5__ITC45_ITC4_IT.csv',
    ('occ', 'vecchia'): '150_1189_DF_DCCV_TAXOCCU1_UNT2020_4__ITC45_ITC4_IT.csv',
    ('ina', 'nuova'): '152_913_DF_DCCV_TAXINATT1_5__ITC45_ITC4_IT.csv',
    ('ina', 'vecchia'): '152_1196_DF_DCCV_TAXINATT1_UNT2020_4__ITC45_ITC4_IT.csv',
}
F = {k: leggi(v) for k, v in N.items()}
ETA = {'dis': 'Y15-74', 'occ': 'Y15-64', 'ina': 'Y15-64'}
ANNI = list(range(2004, 2026))
NUOVA_DAL = 2018

prov, ita, fonte = {}, {}, []
for k in ('dis', 'occ', 'ina'):
    v = serie(F[(k, 'vecchia')], 'ITC45', ETA[k])
    n = serie(F[(k, 'nuova')], 'ITC45', ETA[k])
    i = serie(F[(k, 'nuova')], 'IT', ETA[k])
    prov[k] = [n[a] if a >= NUOVA_DAL else v[a] for a in ANNI]
    ita[k] = [i[a] for a in ANNI]
    # controllo 3: anni in comune
    for a in (2018, 2019):
        assert abs(v[a] - n[a]) < 0.1, (k, a, v[a], n[a])
    fonte.append((k, {a: round(v[a], 2) for a in (2018, 2019, 2020)}, {a: round(n[a], 2) for a in (2018, 2019, 2020)}))

# controllo 1: i tre tassi 15-64 tornano tra loro (serie attuale)
d1564 = {area: serie(F[('dis', 'nuova')], area, 'Y15-64') for area in ('ITC45', 'IT')}
sc1 = 0
for area in ('ITC45', 'IT'):
    o, i = serie(F[('occ', 'nuova')], area, 'Y15-64'), serie(F[('ina', 'nuova')], area, 'Y15-64')
    for a, d in d1564[area].items():
        calc = 100 * (100 - i[a] - o[a]) / (100 - i[a])
        sc1 = max(sc1, abs(calc - d))
assert sc1 < 0.05, sc1

# controllo 2: numeri assoluti
dz = serie(leggi('151_929_DF_DCCV_DISOCCUPT1_7__ITC45_ITC4_IT.csv'), 'ITC45', 'Y15-74')
oc_r = leggi('150_938_DF_DCCV_OCCUPATIT1_21__4terr_015146.csv')
oz = serie(oc_r, 'ITC45', 'Y15-89')
om, of = serie(oc_r, 'ITC45', 'Y15-89', '1'), serie(oc_r, 'ITC45', 'Y15-89', '2')
dn = serie(F[('dis', 'nuova')], 'ITC45', 'Y15-74')
sc2 = 0
for a in dz:
    assert abs(om[a] + of[a] - oz[a]) < 0.01, a
    sc2 = max(sc2, abs(100 * dz[a] / (dz[a] + oz[a]) - dn[a]))
assert sc2 < 0.15, sc2

# controllo 4: secondo file (Comune di Milano, riga Provincia, 15-64)
com = {}
with open(os.path.join(OUT, 'tassi_territori.csv'), encoding='utf-8', newline='') as h:
    for r in csv.DictReader(h, delimiter=';'):
        if r['territorio'] == 'Provincia' and r['genere'] == 'totale' and r['valore_percento']:
            com[(r['indicatore'], int(r['anno']))] = float(r['valore_percento'])
assert com, 'riga Provincia non trovata'
ind = sorted({k[0] for k in com})
assert ind == ['Tasso di attivita', 'Tasso di disoccupazione', 'Tasso di occupazione'], ind
def chiave(parola):
    return 'Tasso di ' + parola
o_v, o_n = serie(F[('occ', 'vecchia')], 'ITC45', 'Y15-64'), serie(F[('occ', 'nuova')], 'ITC45', 'Y15-64')
i_v, i_n = serie(F[('ina', 'vecchia')], 'ITC45', 'Y15-64'), serie(F[('ina', 'nuova')], 'ITC45', 'Y15-64')
sc4, n4 = 0, 0
for (k, a), x in com.items():
    if k == chiave('occupazione'):
        ist = o_n[a] if a >= 2021 else o_v[a]   # il Comune usa la serie precedente fino al 2020
    elif k == chiave('attivita'):
        ist = 100 - (i_n[a] if a >= 2021 else i_v[a])
    elif k == chiave('disoccupazione') and a >= 2021:
        ist = d1564['ITC45'][a]
    else:
        continue
    sc4 = max(sc4, abs(x - ist)); n4 += 1
assert sc4 < 0.06 and n4 > 40, (sc4, n4)

# controllo 5: Monza e Brianza solo dal 2010
monza = {}
for nome in ('151_1193_DF_DCCV_TAXDISOCCU1_UNT2020_7__9terr_ITE43.csv', '151_914_DF_DCCV_TAXDISOCCU1_8__9terr_ITE43.csv'):
    s = serie(leggi(nome), 'IT108', 'Y15-74')
    monza[nome] = min(s)
    assert min(s) >= 2010, (nome, min(s))
monza_v = serie(leggi('151_1193_DF_DCCV_TAXDISOCCU1_UNT2020_7__9terr_ITE43.csv'), 'IT108', 'Y15-74')
monza_n = serie(leggi('151_914_DF_DCCV_TAXDISOCCU1_8__9terr_ITE43.csv'), 'IT108', 'Y15-74')
monza_s = {a: (monza_n[a] if a >= NUOVA_DAL else monza_v[a]) for a in range(2010, 2026)}

# controllo 6: minimo
P = dict(zip(ANNI, prov['dis']))
amin = min(P, key=P.get)
assert amin == 2025, amin
dal2010 = {a: v for a, v in P.items() if 2010 <= a < 2025}
prima2025 = {a: v for a, v in P.items() if a < 2025}
assert P[2025] < min(dal2010.values())

# altre province, 2025, serie attuale
ALTRE = [('ITD55', 'Bologna'), ('ITE43', 'Roma'), ('ITC11', 'Torino'), ('ITF33', 'Napoli'), ('ITC46', 'Bergamo'),
         ('ITC47', 'Brescia'), ('ITC33', 'Genova'), ('ITE14', 'Firenze'), ('IT108', 'Monza e Brianza')]
r9 = leggi('151_914_DF_DCCV_TAXDISOCCU1_8__9terr_ITE43.csv')
altre = [{'nome': n, 'v': round(serie(r9, c, 'Y15-74')[2025], 3)} for c, n in ALTRE]

# Lombardia, trimestri (l'unico dato piu' recente del 2025; per la provincia non ci sono trimestri)
lomb_t = {}
for r in F[('dis', 'nuova')]:
    if r['FREQ'] == 'Q' and r['REF_AREA'] == 'ITC4' and r['AGE'] == 'Y15-74' and r['SEX'] == '9' and r['TIME_PERIOD'][:4] in ('2025', '2026'):
        lomb_t[r['TIME_PERIOD']] = round(float(r['OBS_VALUE']), 3)
lomb_a = serie(F[('dis', 'nuova')], 'ITC4', 'Y15-74')

sesso = {s: round(serie(F[('dis', 'nuova')], 'ITC45', 'Y15-74', c)[2025], 3) for s, c in (('m', '1'), ('f', '2'))}

def r2(a):
    return [round(x, 3) for x in a]

J = {
    'anni': ANNI, 'nuova_dal': NUOVA_DAL, 'monza_fino': 2009,
    'prov': {k: r2(v) for k, v in prov.items()}, 'ita': {k: r2(v) for k, v in ita.items()},
    'sovrapposte': {k: {'vecchia': v, 'nuova': n} for k, v, n in fonte},
    'sesso_2025': sesso,
    'disoccupati_mila': {str(a): round(dz[a], 1) for a in (2024, 2025)},
    'occupati_mila': {str(a): round(oz[a], 1) for a in (2024, 2025)},
    'altre_2025': altre,
    'lombardia': {'2025': round(lomb_a[2025], 3), 'trimestri': lomb_t},
    'monza_dal_2010': {str(a): round(v, 2) for a, v in monza_s.items()},
    'controlli': {'tassi_tra_loro': round(sc1, 3), 'numeri_assoluti': round(sc2, 3), 'comune': round(sc4, 3), 'confronti_comune': n4},
}
with open(os.path.join(OUT, 'disoccupazione.json'), 'w', encoding='utf-8', newline='') as o:
    json.dump(J, o, ensure_ascii=False, separators=(',', ':'))

NOMI = {'dis': ('Tasso di disoccupazione', '15-74'), 'occ': ('Tasso di occupazione', '15-64'), 'ina': ('Tasso di inattivita', '15-64')}
with open(os.path.join(OUT, 'disoccupazione_provincia.csv'), 'w', encoding='utf-8', newline='') as o:
    w = csv.writer(o, delimiter=';', lineterminator='\n')
    w.writerow(['anno', 'territorio', 'indicatore', 'eta', 'valore_percento', 'serie_istat'])
    for ter, d, lab in (('Provincia di Milano', prov, None), ('Italia', ita, 'attuale')):
        for k in ('dis', 'occ', 'ina'):
            for a, v in zip(ANNI, d[k]):
                w.writerow([a, ter, NOMI[k][0], NOMI[k][1], round(v, 2), lab or ('attuale' if a >= NUOVA_DAL else 'precedente')])

# riepilogo a schermo
print('Provincia, disoccupazione 15-74:', ' '.join('%d=%.2f' % (a, v) for a, v in P.items()))
print('minimo 2025 = %.2f; minimo precedente %d = %.2f; dal 2010: %d = %.2f; massimo %d = %.2f'
      % (P[2025], min(prima2025, key=prima2025.get), min(prima2025.values()), min(dal2010, key=dal2010.get), min(dal2010.values()),
         max(P, key=P.get), max(P.values())))
dd = {a: P[a] - P[a - 1] for a in ANNI[1:]}
print('cambio annuo piu negativo:', min(dd, key=dd.get), round(min(dd.values()), 2), '| piu positivo:', max(dd, key=dd.get), round(max(dd.values()), 2))
for k in ('occ', 'ina'):
    print(k, '2024 -> 2025: %.2f -> %.2f (%+.2f)' % (prov[k][-2], prov[k][-1], prov[k][-1] - prov[k][-2]), '| Italia %.2f' % ita[k][-1])
print('Italia disoccupazione 2025: %.4f' % ita['dis'][-1], '| sesso 2025:', sesso)
print('disoccupati (mila):', {a: dz[a] for a in (2024, 2025)}, '| occupati (mila):', {a: oz[a] for a in (2024, 2025)})
print('serie sovrapposte:', fonte)
print('altre province 2025:', altre)
print('Lombardia: 2025 = %.2f' % lomb_a[2025], lomb_t)
print('Monza e Brianza dal 2010:', {a: round(v, 2) for a, v in monza_s.items()})
print('Monza meno Milano, 2010-2025: media %+.2f, da %+.2f a %+.2f' % (
    sum(monza_s[a] - P[a] for a in monza_s) / len(monza_s), min(monza_s[a] - P[a] for a in monza_s), max(monza_s[a] - P[a] for a in monza_s)))
print('controlli:', J['controlli'])
print('scritto', os.path.join(OUT, 'disoccupazione.json'), os.path.getsize(os.path.join(OUT, 'disoccupazione.json')), 'byte')
