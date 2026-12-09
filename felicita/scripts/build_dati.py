"""Costruisce i dati della pagina «I milanesi sono felici?» (bozza felicita).

Fonte: file ISTAT gia' scaricati il 9/12/2026 in _idee/istat_esplorazione/vita/raw/ (letti, mai eseguiti):
- best_ppc2_soddisfazione.csv  = DF_DCSS_BEST_PPC_2_GC «Persone di 14 anni e più per livello di soddisfazione
  della vita - province e grandi comuni» (censimento permanente, stime dell'indagine Aspetti della vita quotidiana), 2022-2024.
- avq141_soddisfazione_tipo_comune.csv = 83_63_DF_DCCV_AVQ_PERSONE_141 «Grado di soddisfazione per la vita nel complesso
  - regioni e tipo di comune», 2010-2025.
- avq227_spettacoli.csv (AVQ_PERSONE_227 spettacoli), avq235_quotidiani_libri.csv (AVQ_PERSONE_235),
  avq107_incontri_amici.csv (AVQ_PERSONE_107), avq136_pratica_religiosa.csv (AVQ_PERSONE_136), 2001-2025.
Licenza CC BY 4.0.

Metodo:
- PPC_2: per ogni citta', anno e sesso, quota di ogni voto 0-10 sulle sole risposte valide (senza «non risponde»),
  voto medio = somma(voto x persone) / risposte valide. Controllo: la somma dei voti 0-10 piu' «non risponde» = totale.
- AVQ: valori «per 100 persone con le stesse caratteristiche» (MEASURE=HSC) cosi' come pubblicati da ISTAT;
  il voto medio per tipo di comune e' calcolato sulla distribuzione 0-10 riportata a 100 (senza chi non risponde).
- Peso di Milano nel gruppo «centro area metropolitana»: popolazione di 14 anni e più del 2024 (PPC_2) dei 14 capoluoghi
  delle citta' metropolitane.
Scrive bozze-grafici/felicita-v2/data/felicita.json, felicita.csv e italia.json (contorno per la mappa). Uso: python -I -X utf8 build_dati.py
"""
import csv, json, os, collections

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V = os.path.join(R, '_idee', 'istat_esplorazione', 'vita', 'raw')
OUT = os.path.join(R, 'bozze-grafici', 'felicita-v2', 'data')
os.makedirs(OUT, exist_ok=True)

CITTA = {"001272": "Torino", "010025": "Genova", "015146": "Milano", "017029": "Brescia", "023091": "Verona",
         "027042": "Venezia", "028060": "Padova", "032006": "Trieste", "034027": "Parma", "035033": "Reggio Emilia",
         "036023": "Modena", "037006": "Bologna", "039014": "Ravenna", "048017": "Firenze", "049009": "Livorno",
         "054039": "Perugia", "058091": "Roma", "063049": "Napoli", "072006": "Bari", "073027": "Taranto",
         "080063": "Reggio Calabria", "082053": "Palermo", "083048": "Messina", "087015": "Catania",
         "092009": "Cagliari", "099014": "Rimini", "100005": "Prato"}
ALTRE = {"IT": "Italia", "ITC4": "Lombardia", "ITC45": "Città metropolitana di Milano"}
# 14 capoluoghi delle citta' metropolitane (gruppo ISTAT «centro area metropolitana»)
CAPO_METRO = ["001272", "010025", "015146", "027042", "037006", "048017", "058091", "063049", "072006",
              "080063", "082053", "083048", "087015", "092009"]
ANNI = ["2022", "2023", "2024"]

# ---------------- PPC_2: 27 citta' ----------------
cell = {}
for r in csv.DictReader(open(os.path.join(V, 'best_ppc2_soddisfazione.csv'), encoding='utf-8')):
    a = r['REF_AREA']
    if a not in CITTA and a not in ALTRE:
        continue
    k = (a, r['TIME_PERIOD'], r['GENDER'], r['LIFE_SATISF'])
    if k in cell and abs(cell[k] - float(r['OBS_VALUE'])) > 1e-6:
        raise SystemExit('valore doppio diverso: %s' % (k,))
    cell[k] = float(r['OBS_VALUE'])


def sintesi(a, y, g):
    tot = cell.get((a, y, g, 'ALL'))
    if tot is None:
        return None
    nr = cell.get((a, y, g, 'NO_ANSWER'), 0.0)
    sc = [cell.get((a, y, g, 'SA_%d' % i), 0.0) for i in range(11)]
    s = sum(sc)
    if abs(s + nr - tot) > max(2, tot * 1e-6):
        raise SystemExit('somma non torna %s %s %s: %s + %s != %s' % (a, y, g, s, nr, tot))
    return {"pop": round(tot), "nr": round(nr / tot * 100, 2),
            "voti": [round(x / s * 100, 2) for x in sc],
            "media": round(sum(i * x for i, x in enumerate(sc)) / s, 3),
            "p10": round(sc[10] / s * 100, 2), "p810": round(sum(sc[8:]) / s * 100, 2),
            "p05": round(sum(sc[:6]) / s * 100, 2)}


COORD = json.load(open(os.path.join(R, 'felicita', 'raw', 'coordinate_citta.json'), encoding='utf-8'))  # da coordinate_citta.py (Wikidata)
citta = []
for a, n in CITTA.items():
    o = {"cod": a, "nome": n, "lonlat": COORD[a], "anni": {}}
    for y in ANNI:
        t = sintesi(a, y, 'T')
        if t is None:
            continue
        t["F"] = sintesi(a, y, 'F'); t["M"] = sintesi(a, y, 'M')
        t["F"] = {k: t["F"][k] for k in ("media", "p10", "p810")} if t["F"] else None
        t["M"] = {k: t["M"][k] for k in ("media", "p10", "p810")} if t["M"] else None
        o["anni"][y] = t
    citta.append(o)
altre = {}
for a, n in ALTRE.items():
    altre[a] = {"nome": n, "anni": {y: sintesi(a, y, 'T') for y in ANNI}}

# ranghi (1 = valore piu' alto) tra le citta' presenti in quell'anno
ranghi = {}
for y in ANNI:
    pres = [c for c in citta if y in c["anni"]]
    ranghi[y] = {"n": len(pres)}
    for m in ("media", "p10", "p810", "p05"):
        srt = sorted(pres, key=lambda c: -c["anni"][y][m])
        for i, c in enumerate(srt):
            c["anni"][y]["r_" + m] = i + 1
        ranghi[y][m] = [c["nome"] for c in srt]

pop24 = {c["cod"]: c["anni"]["2024"]["pop"] for c in citta}
peso_mi = pop24["015146"] / sum(pop24[c] for c in CAPO_METRO) * 100

# ---------------- AVQ per tipo di comune ----------------
AREE = {"2": "Grandi città", "3": "Periferia delle grandi città", "9": "Comuni oltre 50.000 abitanti",
        "8": "Da 10.001 a 50.000", "7": "Da 2.001 a 10.000", "6": "Paesi fino a 2.000 abitanti",
        "ITC4": "Lombardia", "IT": "Italia"}


def leggi(fn, tipi):
    d = collections.defaultdict(dict)
    for r in csv.DictReader(open(os.path.join(V, fn), encoding='utf-8')):
        if r['MEASURE'] != 'HSC' or r['SEX'] != '9' or r['DATA_TYPE'] not in tipi or r['REF_AREA'] not in AREE:
            continue
        if r.get('EDU_LEV_HIGHEST', '99') != '99' or r.get('LABOUR_PROFESS_STATUS_B', '99') != '99':
            continue
        if r['OBS_VALUE'] == '':
            continue
        k = (r['DATA_TYPE'], r['REF_AREA'])
        y = r['TIME_PERIOD']
        v = float(r['OBS_VALUE'])
        if y in d[k] and d[k][y] != v:
            raise SystemExit('doppio %s %s %s' % (fn, k, y))
        d[k][y] = v
    return d


SAT = ['14_SAT_LIFE_%d' % i for i in range(11)]
d141 = leggi('avq141_soddisfazione_tipo_comune.csv', set(SAT))
tipi = {}
for a, n in AREE.items():
    anni = sorted(d141[(SAT[10], a)].keys())
    serie = []
    for y in anni:
        sc = [d141[(s, a)].get(y) for s in SAT]
        if None in sc:
            continue
        som = sum(sc)
        serie.append({"anno": int(y), "p10": sc[10], "p810": round(sum(sc[8:]), 1), "p05": round(sum(sc[:6]), 1),
                      "media": round(sum(i * x for i, x in enumerate(sc)) / som, 2), "somma": round(som, 1), "voti": sc})
    tipi[a] = {"nome": n, "serie": serie}

ABIT = {"6_MUS_SHOW": ("avq227_spettacoli.csv", "musei e mostre", "è andato almeno una volta in un museo o a una mostra"),
        "6_THEATR": ("avq227_spettacoli.csv", "teatro", "è andato almeno una volta a teatro"),
        "6_CONCER_CLAS_OPE": ("avq227_spettacoli.csv", "concerti di musica classica e opera", "è andato almeno una volta a un concerto di musica classica o all’opera"),
        "6_CINEMA": ("avq227_spettacoli.csv", "cinema", "è andato almeno una volta al cinema"),
        "6_BOOK_W": ("avq235_quotidiani_libri.csv", "libri", "ha letto almeno un libro"),
        "6_NEWP_5": ("avq235_quotidiani_libri.csv", "quotidiani", "legge un quotidiano cinque giorni a settimana o più"),
        "6_EVERYD": ("avq107_incontri_amici.csv", "amici ogni giorno", "vede gli amici tutti i giorni nel tempo libero"),
        "6_NEVER": ("avq107_incontri_amici.csv", "amici mai", "non vede mai gli amici nel tempo libero"),
        "6_WEEK_RELIG": ("avq136_pratica_religiosa.csv", "ogni settimana", "va in un luogo di culto almeno una volta a settimana"),
        "6_NEVER_RELIG": ("avq136_pratica_religiosa.csv", "mai", "non è mai andato in un luogo di culto in 12 mesi")}
abit = {}
per_file = collections.defaultdict(set)
for k, (fn, _, _) in ABIT.items():
    per_file[fn].add(k)
lette = {}
for fn, ks in per_file.items():
    lette.update(leggi(fn, ks))
for k, (fn, corto, lungo) in ABIT.items():
    abit[k] = {"corto": corto, "lungo": lungo, "aree": {}}
    for a in AREE:
        s = lette.get((k, a), {})
        abit[k]["aree"][a] = [[int(y), s[y]] for y in sorted(s)]

J = {"aggiornato": "2026-12-09",
     "citta": citta, "altre": altre, "ranghi": ranghi,
     "peso_milano_centro_metro": round(peso_mi, 1),
     "peso_roma_centro_metro": round(pop24["058091"] / sum(pop24[c] for c in CAPO_METRO) * 100, 1),
     "capoluoghi_metro": [CITTA[c] for c in CAPO_METRO],
     "pop14_capoluoghi_metro_2024": round(sum(pop24[c] for c in CAPO_METRO)),
     "tipi_comune": tipi, "abitudini": abit}
json.dump(J, open(os.path.join(OUT, 'felicita.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# confini d'Italia semplificati (ISTAT, limiti amministrativi, via openpolis), gia' usati dalla pagina «Chi arriva e chi lascia»:
# copiati con un nome nuovo, uniti in un solo contorno (solo per lo sfondo della mappa delle 27 citta')
import shutil
shutil.copyfile(os.path.join(R, 'docs', 'arrivi-partenze', 'data', 'mappa_aree_italia.json'), os.path.join(OUT, 'italia.json'))

# CSV in chiaro (punto e virgola, virgola decimale)
def fx(v):
    return ('%.2f' % v).replace('.', ',') if isinstance(v, float) else str(v)
with open(os.path.join(OUT, 'felicita.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['tabella', 'territorio', 'anno', 'misura', 'valore'])
    for c in citta:
        for y, t in c["anni"].items():
            for m in ("media", "p10", "p810", "p05", "nr"):
                w.writerow(['soddisfazione 27 città (PPC_2)', c["nome"], y, m, fx(float(t[m]))])
            for i, v in enumerate(t["voti"]):
                w.writerow(['soddisfazione 27 città (PPC_2)', c["nome"], y, 'voto %d (%% risposte valide)' % i, fx(float(v))])
    for a, o in altre.items():
        for y, t in o["anni"].items():
            for m in ("media", "p10", "p810", "p05", "nr"):
                w.writerow(['soddisfazione 27 città (PPC_2)', o["nome"], y, m, fx(float(t[m]))])
    for a, o in tipi.items():
        for s in o["serie"]:
            for m in ("p10", "media"):
                w.writerow(['soddisfazione per tipo di comune (AVQ 141)', o["nome"], s["anno"], m, fx(float(s[m]))])
    for k, o in abit.items():
        for a, ser in o["aree"].items():
            for y, v in ser:
                w.writerow(['abitudini per tipo di comune (AVQ)', AREE[a], y, o["lungo"], fx(float(v))])

# stampa di controllo
mi = [c for c in citta if c["nome"] == "Milano"][0]
for y in ANNI:
    t = mi["anni"][y]
    print(y, 'Milano media %.2f (r %d/%d) p10 %.1f (r %d) p810 %.1f nr %.1f F %.2f M %.2f' % (t["media"], t["r_media"], ranghi[y]["n"], t["p10"], t["r_p10"], t["p810"], t["nr"], t["F"]["media"], t["M"]["media"]))
print('assenti 2022:', [c["nome"] for c in citta if "2022" not in c["anni"]])
print('peso Milano', round(peso_mi, 1))
print('2024 per p10:', [(n, [c for c in citta if c["nome"] == n][0]["anni"]["2024"]["p10"]) for n in ranghi["2024"]["p10"]])
print('2024 per media:', [(n, round([c for c in citta if c["nome"] == n][0]["anni"]["2024"]["media"], 2)) for n in ranghi["2024"]["media"]])
for a in AREE:
    s = tipi[a]["serie"]
    print(AREE[a], [(x["anno"], x["p10"], x["media"], x["somma"]) for x in (s[0], s[-1])])
for k in ABIT:
    print(k, {a: (v[0], v[-1]) for a, v in abit[k]["aree"].items() if a in ("2", "6", "ITC4", "IT")})
print('Italia/Lombardia 2024', {a: (o["anni"]["2024"]["media"], o["anni"]["2024"]["p10"]) for a, o in altre.items()})
