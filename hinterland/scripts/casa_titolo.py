"""Famiglie in affitto e in proprieta' nei comuni intorno a Milano e nelle grandi citta', censimento permanente 2021.

Fonte: ISTAT, esploradati, flusso IT1,DF_DCSS_HUDW_1_COM (famiglie per titolo di godimento dell'abitazione, per comune), indicatore NPHH_AV,
anno 2021, CC BY 4.0. Copia scaricata il 30/11/2026 in _esplorazione/dati_nuovi/istat_titolo_godimento_comuni/hudw_tutti_i_comuni_2021.csv.
Elenco dei comuni (188 = Milano + 187): docs/hinterland/data/comuni.csv (solo lettura).

Scrive FILE NUOVI in docs/hinterland/data/:
  casa_comuni.csv     Milano + 187 comuni: famiglie, in affitto, in proprieta', altro titolo, quote
  casa_confronto.csv  Milano, altre 9 grandi citta', Citta' metropolitana, hinterland, Lombardia, Italia
Uso: python -I -X utf8 hinterland/scripts/casa_titolo.py [percorso assoluto di milano-in-dati]"""
import csv, os, sys, statistics as st

R = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\davide\Desktop\ClaudeTower\milano-in-dati"
SRC = os.path.join(R, "_esplorazione", "dati_nuovi", "istat_titolo_godimento_comuni", "hudw_tutti_i_comuni_2021.csv")
D = os.path.join(R, "docs", "hinterland", "data")

d = {}
for r in csv.DictReader(open(SRC, encoding="utf-8")):
    if (r["NUMBER_OCCUPANTS"] == "TOT" and r["PERIOD_CONSTRUCT"] == "ALL" and r["OCC_STATUS_CDW"] == "ALL" and r["USE_FLOOR_SPACEGROUP"] == "ALL"
            and r["DENSITY_STANDARD"] == "ALL" and r["HEATING_SYSTEM_TYPE"] == "ALL" and r["INDICATOR"] == "NPHH_AV" and r["TIME_PERIOD"] == "2021"):
        d.setdefault(r["REF_AREA"], {})[r["TENURE_STATUS_HOU"]] = float(r["OBS_VALUE"])
d = {c: v for c, v in d.items() if c.isdigit() and len(c) == 6}
print("comuni nel file ISTAT:", len(d))
for c, v in d.items():   # proprieta' + affitto + altro = totale, a meno di arrotondamenti delle stime
    assert abs(v["OWN"] + v["RENT"] + v["OTH_OR"] - v["ALL"]) < 1.0, (c, v)

h = list(csv.DictReader(open(os.path.join(D, "comuni.csv"), encoding="utf-8")))
mancanti = [r["comune"] for r in h if r["cod"] not in d]
print("comuni di comuni.csv:", len(h), "mancanti nel file ISTAT:", mancanti)
assert not mancanti and len(h) == 188

rows = []
for r in h:
    t = d[r["cod"]]
    rows.append([r["cod"], r["comune"], r["gruppo"], round(t["ALL"]), round(t["RENT"]), round(t["OWN"]), round(t["OTH_OR"]),
                 round(100 * t["RENT"] / t["ALL"], 3), round(100 * t["OWN"] / t["ALL"], 3), round(100 * t["OTH_OR"] / t["ALL"], 3)])
with open(os.path.join(D, "casa_comuni.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["cod", "comune", "gruppo", "famiglie", "in_affitto", "in_proprieta", "altro_titolo", "quota_affitto_pc", "quota_proprieta_pc", "quota_altro_pc"])
    w.writerows(rows)

def agg(codes):
    t = sum(d[c]["ALL"] for c in codes); a = sum(d[c]["RENT"] for c in codes)
    return t, a, 100 * a / t

# aree di confronto
CITTA = [("Napoli", "063049"), ("Milano", "015146"), ("Bologna", "037006"), ("Torino", "001272"), ("Venezia", "027042"), ("Firenze", "048017"),
         ("Bari", "072006"), ("Roma", "058091"), ("Palermo", "082053"), ("Genova", "010025")]
for n, c in CITTA:
    assert c in d, (n, c)
mi_prov = [c for c in d if c.startswith("015")]                         # codici di provincia 015 = Citta' metropolitana di Milano
lomb = [c for c in d if c[:3] in ("012", "013", "014", "015", "016", "017", "018", "019", "020", "097", "098", "108")]
hint = [r["cod"] for r in h if r["cod"] != "015146"]
out = []
for n, c in CITTA:
    t, a, q = agg([c]); out.append(["citta", n, round(t), round(a), round(q, 3)])
for n, codes, tipo in [("Città metropolitana di Milano", mi_prov, "area"), ("I 187 comuni intorno a Milano", hint, "area"), ("Lombardia", lomb, "area"), ("Italia", list(d), "area")]:
    t, a, q = agg(codes); out.append([tipo, n, round(t), round(a), round(q, 3)])
with open(os.path.join(D, "casa_confronto.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, delimiter=";"); w.writerow(["tipo", "nome", "famiglie", "in_affitto", "quota_affitto_pc"]); w.writerows(out)

# ---------- controlli a video ----------
print("\nconfronto:")
for o in out: print("  %-34s %9d famiglie, %8d in affitto = %5.1f%%" % (o[1], o[2], o[3], o[4]))
mi = next(r for r in rows if r[0] == "015146")
print("\nMilano:", mi)
oth = [r for r in rows if r[0] != "015146"]
q = [r[7] for r in oth]
print("hinterland: mediana %.1f min %.1f max %.1f | sopra Milano: %d | sopra 25%%: %d | sotto 15%%: %d" % (st.median(q), min(q), max(q), sum(1 for x in q if x > mi[7]), sum(1 for x in q if x > 25), sum(1 for x in q if x < 15)))
top = sorted(oth, key=lambda r: -r[7])[:8]
print("primi:", [(r[1], r[7]) for r in top])
bot = sorted(oth, key=lambda r: r[7])[:5]
print("ultimi:", [(r[1], r[7], r[3]) for r in bot])
print("comuni con meno di 2.000 famiglie:", sum(1 for r in oth if r[3] < 2000), "su", len(oth))

# confronto qualitativo citato nella pagina ("si affitta di piu' dove ci sono piu' stranieri e piu' abitanti"): controllo con gruppi, senza coefficienti in pagina
hh = {r["cod"]: r for r in h}
def mediana_gruppi(col):
    v = sorted(((float(hh[r[0]][col]), r[7]) for r in oth if hh[r[0]][col] not in ("", "None")))
    n = len(v) // 2
    return st.median([x[1] for x in v[:n]]), st.median([x[1] for x in v[n:]])
for col in ("stranieri_2026_pc", "pop_2026_stima"):
    a, b = mediana_gruppi(col)
    print("quota affitto mediana, meta' dei comuni con %s piu' bassa: %.1f, piu' alta: %.1f" % (col, a, b))
