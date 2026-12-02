"""Pannelli fotovoltaici e teleriscaldamento dopo il 2018, dai dati ISTAT sulle citta', per la pagina "Quanto consumano le case".
Uso: python -I -X utf8 03_istat_energia.py <cartella progetto milano-in-dati>

FONTE (file locali, scaricati da ISTAT il 2 dicembre 2026, licenza CC BY 4.0; nessuna richiesta online):
  istat_scarico_2026-12/raw/609_1_DF_DCCV_URBANENV_8__mi.csv   Dati ambientali nelle citta', energia da fonti rinnovabili
  istat_scarico_2026-12/raw/609_1_DF_DCCV_URBANENV_10__mi.csv  Dati ambientali nelle citta', teleriscaldamento
  istat_scarico_2026-12/raw/609_1_DF_DCCV_URBANENV_7__mi.csv   Dati ambientali nelle citta', consumi di elettricita' e gas
  istat_scarico_2026-12/raw/609_1_DF_DCCV_URBANENV_9__mi.csv   Dati ambientali nelle citta', ricarica auto elettriche (solo controllo)
  istat_scarico_2026-12/raw/DF_DCSS_POPRES_SERIES_TV_1__4terr_015146.csv  residenti del censimento permanente
  Codice territorio 015146 = comune di Milano.

METODO
  Fotovoltaico. ISTAT da' la potenza per 1.000 abitanti (TPPHKLW1000, kW), gli impianti ogni 10 km2 (DPH10KM2)
  e la potenza media di un impianto (AVPPKLW, kW). Megawatt = kW per 1.000 ab x residenti / 1.000 / 1.000.
  Impianti = impianti ogni 10 km2 x 181,67 km2 / 10 (superficie del comune).
  Controllo: impianti x potenza media deve dare quasi gli stessi megawatt (strada indipendente).
  Le altre voci del file (impianti e pannelli dell'amministrazione comunale, solare termico) non si usano.
  Teleriscaldamento. Abitanti serviti (INHACDIS), quota dei residenti (INHACDIS100), volumetria servita (TOTVOLM3).
  Controllo: per il 2017 e il 2018 la volumetria ISTAT deve essere identica a quella del Comune gia' nella pagina
  (riepilogo.json), cosi' le due serie si possono mettere in fila. Controllo: abitanti / quota = residenti.
  Elettricita' consumata in citta' (CELECTGWH, GWh): serve solo per il confronto con la produzione possibile del sole.
  Gas consumato in citta' (CGASMILCUB, milioni di m3), tutti gli usi (domestici e non): una frase nel capitolo sul riscaldamento.
  Controllo: CGASMILCUB x 0,82 tep ogni 1.000 m3 / 181,67 km2 = CGASHM2 (tep per km2), e CELECTKM2 + CGASHM2 = TOTGASEKM2.
  Controllo: CELECTGWH x 0,086 tep/MWh / 181,67 km2 = CELECTKM2 (tep per km2), cioe' l'unita' e' quella giusta.
  Mai sommate voci di livelli diversi.
Scrive docs/case-energia/data/istat_energia.json, fotovoltaico_per_anno.csv, teleriscaldamento_istat.csv."""
import sys, os, json, csv

R = sys.argv[1]
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'docs', 'case-energia', 'data')
KM2 = 181.67
ORE_SOLE = (1000, 1300)  # ore equivalenti a piena potenza in un anno a Milano: ipotesi prudente per il confronto


def leggi(nome):
    """{codice: {anno: valore}} per il comune di Milano."""
    d = {}
    with open(os.path.join(RAW, nome), encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            if r['REF_AREA'] != '015146' or r['OBS_VALUE'] == '':
                continue
            k = r.get('DATA_TYPE') or r.get('INDICATOR')
            d.setdefault(k, {})[int(r['TIME_PERIOD'])] = float(r['OBS_VALUE'])
    return d


def vir(x):
    return str(x).replace('.', ',')


u8 = leggi('609_1_DF_DCCV_URBANENV_8__mi.csv')
u10 = leggi('609_1_DF_DCCV_URBANENV_10__mi.csv')
u7 = leggi('609_1_DF_DCCV_URBANENV_7__mi.csv')
u9 = leggi('609_1_DF_DCCV_URBANENV_9__mi.csv')
pop = list(leggi('DF_DCSS_POPRES_SERIES_TV_1__4terr_015146.csv').values())[0]

# ---------------- fotovoltaico ----------------
sol = []
for a in sorted(u8['TPPHKLW1000']):
    kw = u8['TPPHKLW1000'][a]
    mw = kw * pop[a] / 1e6
    imp = u8['DPH10KM2'][a] * KM2 / 10
    mw2 = imp * u8['AVPPKLW'][a] / 1000
    assert abs(mw - mw2) / mw < 0.05, (a, mw, mw2)  # le due strade devono tornare entro il 5%
    sol.append({'a': a, 'kw1000': kw, 'mw': round(mw, 1), 'impianti': round(imp), 'kw_medio': u8['AVPPKLW'][a], 'mw_da_impianti': round(mw2, 1)})
    print(f'fotovoltaico {a}: {kw} kW/1000 ab x {pop[a]} ab = {mw:.1f} MW | {imp:.0f} impianti x {u8["AVPPKLW"][a]} kW = {mw2:.1f} MW')

el = u7['CELECTGWH']
for a in el:  # unita': GWh x 1000 x 0,086 tep/MWh / km2 = tep/km2 (CELECTKM2)
    assert abs(el[a] * 1000 * 0.086 / KM2 - u7['CELECTKM2'][a]) / u7['CELECTKM2'][a] < 0.01, a
gas = u7['CGASMILCUB']
for a in gas:
    assert abs(gas[a] * 1e6 * 0.82 / 1000 / KM2 - u7['CGASHM2'][a]) / u7['CGASHM2'][a] < 0.01, a
    assert abs(u7['CELECTKM2'][a] + u7['CGASHM2'][a] - u7['TOTGASEKM2'][a]) < 0.2, a
g0, g1 = min(gas), max(gas)
gas_var = 100 * (gas[g1] / gas[g0] - 1)
print(f'gas consumato in citta: {gas[g0]:.1f} milioni di m3 nel {g0} -> {gas[g1]:.1f} nel {g1} ({gas_var:+.1f}%)')
z = sol[-1]
prod = [z['mw'] * h / 1000 for h in ORE_SOLE]  # GWh in un anno
quota = [100 * p / el[z['a']] for p in prod]
print(f'elettricita\' consumata {z["a"]}: {el[z["a"]]:.0f} GWh; il sole ne darebbe {prod[0]:.0f}-{prod[1]:.0f} GWh = {quota[0]:.1f}-{quota[1]:.1f}%')

# ---------------- teleriscaldamento ----------------
riep = json.load(open(os.path.join(OUT, 'riepilogo.json'), encoding='utf-8'))
com = {r['a']: r for r in riep['tele']['serie']}
for a in (2017, 2018):
    assert u10['TOTVOLM3'][a] == com[a]['m3'], (a, u10['TOTVOLM3'][a], com[a]['m3'])
    print(f'teleriscaldamento {a}: volumetria ISTAT {u10["TOTVOLM3"][a]:.0f} = Comune {com[a]["m3"]} (identica)')
tel = []
for a in sorted(u10['INHACDIS']):
    ab, pct = u10['INHACDIS'][a], u10['INHACDIS100'][a]
    res = ab / pct * 100
    assert abs(res - pop[a]) / pop[a] < 0.01, (a, res, pop[a])  # la quota e' sui residenti
    tel.append({'a': a, 'ab': round(ab), 'pct': pct, 'm3': round(u10['TOTVOLM3'][a])})
    print(f'teleriscaldamento {a}: {ab:.0f} abitanti, {pct}% -> residenti {res:.0f} (censimento {pop[a]:.0f})')
mancanti = [a for a in range(tel[0]['a'], tel[-1]['a'] + 1) if a not in u10['INHACDIS']]
print('anni senza dato ISTAT:', mancanti)

# ---------------- colonnine: solo controllo con il Comune ----------------
p24 = u9['DRLI10KM2'][2024] * KM2 / 10
s24 = u9['DRST10KM2'][2024] * KM2 / 10
print(f'ricarica 2024 (ISTAT, voci senza etichetta nei file): {p24:.0f} e {s24:.0f}; Comune: {riep["colonnine"]["punti"]} prese, {riep["colonnine"]["colonnine"]} colonnine')

out = {
    'meta': {'fonte': 'ISTAT, Dati ambientali nelle citta\' (609_1_DF_DCCV_URBANENV_7, _8, _10) e censimento permanente; scarico 2/12/2026',
             'km2': KM2, 'ore_sole': list(ORE_SOLE), 'tele_mancanti': mancanti},
    'solare': sol,
    'elettricita_gwh': {str(a): round(v, 1) for a, v in sorted(el.items())},
    'solare_quota_pct': [round(q, 2) for q in quota],
    'gas_milioni_m3': {str(a): round(v, 1) for a, v in sorted(gas.items())},
    'gas_var_pct': round(gas_var, 1),
    'tele': tel,
}
with open(os.path.join(OUT, 'istat_energia.json'), 'w', encoding='utf-8', newline='') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'fotovoltaico_per_anno.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['anno', 'kw_ogni_1000_abitanti', 'megawatt_stimati', 'impianti_stimati', 'potenza_media_impianto_kw'])
    for r in sol:
        w.writerow([r['a'], vir(r['kw1000']), vir(r['mw']), r['impianti'], vir(r['kw_medio'])])
with open(os.path.join(OUT, 'teleriscaldamento_istat.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['anno', 'abitanti_serviti', 'quota_residenti_pct', 'volumetria_servita_m3'])
    for r in tel:
        w.writerow([r['a'], r['ab'], vir(r['pct']), r['m3']])
print('scritto', OUT)
