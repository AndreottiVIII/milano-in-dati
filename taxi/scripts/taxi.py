"""Taxi nelle sette grandi citta': licenze, licenze ogni 1.000 abitanti, quota di licenze per auto elettriche o ibride.

Fonte e metodo
- ISTAT, "Dati ambientali nelle citta'", dataflow 609_1_DF_DCCV_URBANENV_13 (Mobilita' urbana - trasporto
  pubblico locale), CSV SDMX scaricati il 2 dicembre 2026 in istat_scarico_2026-12/raw/:
    609_1_DF_DCCV_URBANENV_13__mi.csv            (comune di Milano, 015146)
    609_1_DF_DCCV_URBANENV_13__6terr_058091.csv  (Roma, Torino, Napoli, Bologna, Firenze, Genova)
  Voci usate: TAXILIC (licenze taxi), TAXILIC10000 (licenze ogni 10.000 abitanti),
  LICHYB e LICHYB10000 (dal 2020). Etichetta ufficiale ISTAT (elenco CL_TIPO_DATO_AMB, verificato il 4/12/2026):
  "licenze di taxi per esercizio con veicoli elettrici/ibridi". E' una voce sola: non si possono separare le
  elettriche dalle ibride. Nei nomi interni del programma e dei JSON "ibride" vuol dire "elettriche o ibride".
- Residenti: ISTAT al 1 gennaio 2025, gli stessi della pagina (docs/auto/data/confronto_citta.csv, anno 2024).
  Licenze ogni 1.000 abitanti = TAXILIC 2024 / residenti * 1.000, come le auto della pagina.
- Tariffe: indice dei prezzi della voce taxi di Milano (Comune di Milano / ISTAT, 2005 = 100), gia' usato dalla
  pagina costo-vita (docs/costo-vita/data/voci_annue_2005_100_v3.json).
- Auto private: ibride ed elettriche della provincia di Milano 2024 (ACI, docs/auto/data/carburante_province.csv).

Controlli (il programma si ferma se uno non torna)
1. LICHYB non supera mai TAXILIC, in tutte le citta' e tutti gli anni.
2. LICHYB / LICHYB10000 e TAXILIC / TAXILIC10000 danno la stessa popolazione: LICHYB10000 rifatto con la
   popolazione implicita di TAXILIC torna entro l'arrotondamento (0,1). Quindi LICHYB conta licenze sulla stessa
   base dei taxi, non un'altra grandezza.
3. Nella stessa tabella la voce dei bus FULELHYB diviso BUSES * 100 da' FULEL100BUS (entro 0,1 in oltre 9 casi su 10):
   la sigla HYB e' usata per contare mezzi (bus elettrici o ibridi): confermato dall'elenco ISTAT (FULELHYB = autobus elettrici o ibridi).
4. Secondo file: licenze ogni 10.000 abitanti rifatte con i residenti ISTAT della pagina tornano con TAXILIC10000
   entro il 2%.
Storia: scritto per un capitolo della pagina Auto (auto/scripts/taxi.py), mai pubblicato; dal 4/12/2026 e' il primo capitolo
della pagina nuova Taxi e NCC. Il vecchio docs/auto/data/taxi.json non e' piu' aggiornato da questo programma.
Uso: python -I -X utf8 taxi/scripts/taxi.py   (dalla radice del repo)
"""
import csv, json, os

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'istat_scarico_2026-12', 'raw')
OUT = os.path.join(R, 'bozze-grafici', 'taxi-v2', 'data', 'taxi.json')   # pagina nuova: i dati stanno accanto alla bozza
FILES = ['609_1_DF_DCCV_URBANENV_13__mi.csv', '609_1_DF_DCCV_URBANENV_13__6terr_058091.csv']
CITTA = {'015146': 'Milano', '058091': 'Roma', '001272': 'Torino', '063049': 'Napoli',
         '037006': 'Bologna', '048017': 'Firenze', '010025': 'Genova'}
VOCI = {'TAXILIC', 'TAXILIC10000', 'LICHYB', 'LICHYB10000', 'FULELHYB', 'BUSES', 'FULEL100BUS'}

# ---------- lettura ----------
V, STATO = {}, {}
for f in FILES:
    with open(os.path.join(RAW, f), encoding='utf-8', newline='') as fh:
        for r in csv.DictReader(fh):
            if r['DATA_TYPE'] in VOCI and r['OBS_VALUE'] != '':
                k = (r['REF_AREA'], r['DATA_TYPE'], int(r['TIME_PERIOD']))
                assert k not in V, 'riga doppia %s' % (k,)
                V[k] = float(r['OBS_VALUE'])
                if r['OBS_STATUS']:
                    STATO[k] = r['OBS_STATUS']
assert {k[0] for k in V} == set(CITTA), 'citta inattese'


def g(c, voce, a):
    return V.get((c, voce, a))


# ---------- controlli su LICHYB ----------
coppie = [(c, a) for c in CITTA for a in range(2020, 2025)]
assert all(g(c, 'LICHYB', a) is not None for c, a in coppie), 'LICHYB mancante'
# 1. mai sopra il totale
sopra = [(CITTA[c], a) for c, a in coppie if g(c, 'LICHYB', a) > g(c, 'TAXILIC', a)]
assert not sopra, 'LICHYB supera TAXILIC: %s' % sopra
# 2. stessa popolazione implicita
scarti2 = []
for c, a in coppie:
    pop = g(c, 'TAXILIC', a) / g(c, 'TAXILIC10000', a) * 10000
    rifatto = g(c, 'LICHYB', a) / pop * 10000
    scarti2.append(abs(rifatto - g(c, 'LICHYB10000', a)))
assert max(scarti2) <= 0.1 + 1e-9, 'LICHYB10000 non torna: %.3f' % max(scarti2)
# 3. sigla HYB nei bus
scarti3 = [abs(g(c, 'FULELHYB', a) / g(c, 'BUSES', a) * 100 - g(c, 'FULEL100BUS', a))
           for c in CITTA for a in range(2013, 2025) if g(c, 'FULELHYB', a) is not None and g(c, 'BUSES', a)]
ok3 = sum(x <= 0.1 + 1e-9 for x in scarti3)  # solo un indizio: si conta quante volte torna
assert ok3 / len(scarti3) > 0.9, 'FULEL100BUS non torna quasi mai'

# ---------- residenti (secondo file) ----------
POP = {}
with open(os.path.join(R, 'docs', 'auto', 'data', 'confronto_citta.csv'), encoding='utf-8', newline='') as fh:
    for r in csv.DictReader(fh, delimiter=';'):
        if r['anno'] == '2024' and r['tipo'] == 'comune':
            POP[r['territorio']] = int(r['popolazione'])
assert set(CITTA.values()) <= set(POP), 'residenti mancanti'

citta, scarti4 = [], []
for c, nome in CITTA.items():
    lic12, lic24, ib24 = g(c, 'TAXILIC', 2012), g(c, 'TAXILIC', 2024), g(c, 'LICHYB', 2024)
    p10k = lic24 / POP[nome] * 10000
    sc = abs(p10k / g(c, 'TAXILIC10000', 2024) - 1)
    scarti4.append(sc)
    citta.append({'nome': nome, 'cod': c, 'lic2012': int(lic12), 'lic2024': int(lic24), 'ibride2024': int(ib24),
                  'residenti': POP[nome], 'per1000': round(lic24 / POP[nome] * 1000, 2),
                  'istat_per10000': g(c, 'TAXILIC10000', 2024),
                  'quota_ibride': round(ib24 / lic24 * 100, 1),
                  'lic_min': int(min(g(c, 'TAXILIC', a) for a in range(2012, 2025))),
                  'lic_max': int(max(g(c, 'TAXILIC', a) for a in range(2012, 2025))),
                  'serie_lic': {str(a): int(g(c, 'TAXILIC', a)) for a in range(2012, 2025)},
                  'serie_ibride': {str(a): int(g(c, 'LICHYB', a)) for a in range(2020, 2025)}})
assert max(scarti4) < 0.02, 'licenze per abitante non tornano con ISTAT: %.3f' % max(scarti4)
citta.sort(key=lambda x: -x['quota_ibride'])

mi = '015146'
serie_lic = [{'a': a, 'lic': int(g(mi, 'TAXILIC', a))} for a in range(2012, 2025)]
serie_ib = [{'a': a, 'n': int(g(mi, 'LICHYB', a)), 'pct': round(g(mi, 'LICHYB', a) / g(mi, 'TAXILIC', a) * 100, 1)}
            for a in range(2020, 2025)]

# ---------- tariffe (pagina costo-vita) ----------
cv = json.load(open(os.path.join(R, 'docs', 'costo-vita', 'data', 'voci_annue_2005_100_v3.json'), encoding='utf-8'))
anni = cv['anni']
tx = [v for v in cv['voci'] if v['id'] == 'taxi'][0]['serie']
i12, i24 = anni.index(2012), anni.index(2024)
tariffe = {'anni': [2012, 2024], 'taxi': [tx[i12], tx[i24]], 'generale': [cv['generale'][i12], cv['generale'][i24]],
           'var_taxi_pct': round((tx[i24] / tx[i12] - 1) * 100, 1),
           'var_generale_pct': round((cv['generale'][i24] / cv['generale'][i12] - 1) * 100, 1),
           'fonte': cv['fonte']}

# ---------- auto private della provincia (pagina auto) ----------
with open(os.path.join(R, 'docs', 'auto', 'data', 'carburante_province.csv'), encoding='utf-8', newline='') as fh:
    pr = [r for r in csv.DictReader(fh, delimiter=';') if r['anno'] == '2024' and r['provincia'] == 'Milano'][0]
private = {'anno': 2024, 'ibrido': int(pr['ibrido']), 'elettrico': int(pr['elettrico']), 'totale': int(pr['totale']),
           'pct_ibride_elettriche': round((int(pr['ibrido']) + int(pr['elettrico'])) / int(pr['totale']) * 100, 1)}

out = {
    'generato_da': 'taxi/scripts/taxi.py', 'scaricato': '2026-12-02',
    'fonte': 'ISTAT, Dati ambientali nelle citta, 609_1_DF_DCCV_URBANENV_13, voci TAXILIC, TAXILIC10000, LICHYB (CC BY 4.0); residenti ISTAT al 1/1/2025',
    'citta': citta, 'milano_licenze': serie_lic, 'milano_ibride': serie_ib,
    'tariffe': tariffe, 'auto_private_provincia': private,
    'stime_istat': ['%s %s %d' % (CITTA[k[0]], k[1], k[2]) for k, s in sorted(STATO.items()) if s == 'e'],
    'controlli': {
        'lichyb_sopra_taxilic': len(sopra), 'coppie_citta_anno': len(coppie),
        'lichyb10000_scarto_max': round(max(scarti2), 3),
        'fulel100bus_tornano': '%d su %d' % (ok3, len(scarti3)),
        'per10000_vs_istat_scarto_max_pct': round(max(scarti4) * 100, 2)}}
with open(OUT, 'w', encoding='utf-8', newline='') as fh:
    json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))

for c in citta:
    print('%-8s lic 2012 %5d  2024 %5d  (min %d max %d)  %.2f ogni 1.000  ibride %5d = %.1f%%' % (
        c['nome'], c['lic2012'], c['lic2024'], c['lic_min'], c['lic_max'], c['per1000'], c['ibride2024'], c['quota_ibride']))
print('Milano ibride:', serie_ib)
print('tariffe:', tariffe)
print('private:', private)
print('controlli:', out['controlli'], 'stime:', out['stime_istat'])
print('scritto', OUT, os.path.getsize(OUT), 'byte')
