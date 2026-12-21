"""Copiato il 21/12/2026 dalla cartella di lavoro: legge i PDF First Cisl salvati in raw/banche e scrive data/banche.json (fuori da docs/).
Sportelli bancari nelle grandi città: estrae dai report First Cisl (Fondazione Fiba, dati Banca d'Italia)
le tabelle «Andamento della diminuzione degli sportelli nelle principali città».
Fonti (PDF in raw/banche/, solo da CITARE, nessuna licenza di riuso):
 - XVI report, dati al 30/6/2026: https://www.cisl.it/wp-content/uploads/2026/07/FirstCisl_20260731_Osservatorio_desertificazione_bancaria_dati_al_30giugno2026.pdf
 - XV report, dati al 31/12/2025: https://www.cisl.it/wp-content/uploads/2026/01/FirstCisl_20260130_Osservatorio_desertificazione_bancaria_dati_al_31dicembre2025.pdf
 - report dati al 30/9/2025: https://www.firstcisl.it/wp-content/uploads/2025/10/FirstCisl_20251031_Osservatorio_desertificazione_bancaria_dati_al_30settembre2025.pdf
Uscita: data/banche_citta.csv, data/banche_milano_serie.csv, data/banche.json (per le bozze)."""
import os, re, json, csv
import pypdf

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
BOZZA = os.path.join(R, "_idee", "fonti_2026-12-21", "bozze", "soldi-sport")  # i grezzi e i risultati intermedi stanno fuori da docs/ (non si ripubblicano)
RAW = os.path.join(BOZZA, "raw", "banche")
OUT = os.path.join(BOZZA, "data")
os.makedirs(OUT, exist_ok=True)

def testo(nome):
    t = os.path.join(RAW, nome + ".txt")
    if not os.path.exists(t):
        r = pypdf.PdfReader(os.path.join(RAW, nome + ".pdf"))
        open(t, "w", encoding="utf-8").write("\n".join(p.extract_text() or "" for p in r.pages))
    return open(t, encoding="utf-8").read()

def tabella(t):
    i = t.find("Città 31 dicembre 2021")
    blocco = t[i:i + 1500]
    righe = re.findall(r"^([A-Z][a-zà]+|ITALIA) ([\d.]+) ([\d.]+) ", blocco, re.M)
    return {c: (int(a.replace(".", "")), int(b.replace(".", ""))) for c, a, b in righe if c != "Italia"}

rep = {"2026-06-30": tabella(testo("firstcisl_202606")),
       "2025-12-31": tabella(testo("firstcisl_202512")),
       "2025-09-30": tabella(testo("firstcisl_202509"))}
ult = rep["2026-06-30"]
citta = []
for c, (a, b) in ult.items():
    citta.append({"citta": c, "fine_2021": a, "giugno_2026": b, "chiusi": a - b, "var_pct": round(100 * (b - a) / a, 2)})
citta.sort(key=lambda r: r["var_pct"])
with open(os.path.join(OUT, "banche_citta.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(citta[0])); w.writeheader(); w.writerows(citta)
for r in citta:
    print(f"{r['citta']:10s} {r['fine_2021']:6d} -> {r['giugno_2026']:6d}  {r['var_pct']:+.2f}%  chiusi {r['chiusi']}")

serie = [("2021-12-31", ult["Milano"][0], ult["ITALIA"][0])]
for d in sorted(rep):
    serie.append((d, rep[d]["Milano"][1], rep[d]["ITALIA"][1]))
with open(os.path.join(OUT, "banche_milano_serie.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["data", "milano", "italia"]); w.writerows(serie)
print("Serie Milano:", serie)

# densità dichiarata nel testo del XVI report (sportelli ogni 100mila abitanti, 30/6/2026)
dens = {"Padova": 52.75, "Verona": 50.78, "Milano": 42.52, "Roma": 30.81, "Catania": 24.58, "Napoli": 21.28, "Palermo": 19.51, "Messina": 17.18}
t6 = testo("firstcisl_202606")
for c, v in dens.items():
    assert ("{:.2f}".format(v).replace(".", ",")) in t6, c
assert "contro i 32 dell" in t6
km2 = {"Milano": 3.16, "Napoli": 1.68, "Palermo": 0.77, "Roma": 0.66, "Catania": 0.40, "Messina": 0.18}
for c, v in km2.items():
    assert ("{:.2f}".format(v).replace(".", ",")) in t6, c
json.dump({"citta": citta, "serie_milano": serie, "per_100mila_ab": dens, "italia_per_100mila": 32,
           "per_km2": km2,
           "fonte": "Fondazione Fiba di First Cisl, Osservatorio sulla desertificazione bancaria (dati Banca d'Italia)"},
          open(os.path.join(OUT, "banche.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
