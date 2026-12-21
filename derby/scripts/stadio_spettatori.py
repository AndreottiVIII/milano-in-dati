"""Copiato il 21/12/2026 dalla cartella di lavoro: legge le pagine salvate in raw/stadio e scrive data/stadio.json (fuori da docs/: fonte senza licenza, i numeri si citano).
Spettatori medi in casa di serie A, club per club, dalla stagione 1962-63 alla 2025-26.
Fonte: european-football-statistics.co.uk (pagine d'archivio attn/archive/ita/aveitaXX.htm e pagina corrente
attn/aveita.htm, salvate in raw/stadio/ da scarica_stadio.py). Sito privato senza licenza: i numeri si CITANO.
Mancano le stagioni 2020-21 e 2021-22 (porte chiuse o capienza ridotta per il Covid: pagine assenti).
Uscita: data/stadio_club.csv (stagione, posizione, club, media), data/stadio_stagioni.csv, data/stadio.json"""
import os, re, html, csv, json

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
BOZZA = os.path.join(R, "_idee", "fonti_2026-12-21", "bozze", "soldi-sport")  # i grezzi e i risultati intermedi stanno fuori da docs/ (non si ripubblicano)
RAW = os.path.join(BOZZA, "raw", "stadio")
OUT = os.path.join(BOZZA, "data")
os.makedirs(OUT, exist_ok=True)

def testo(f):
    s = open(f, encoding="latin-1").read()
    t = re.sub(r"<[^>]+>", " ", s)
    return html.unescape(re.sub(r"\s+", " ", t)).replace("\xa0", " ")

club_righe, stagioni = [], []
for f in sorted(os.listdir(RAW)):
    m = re.match(r"aveita(\d\d)\.htm$", f)
    if not m:
        continue
    yy = int(m.group(1)); fine = 1900 + yy if yy > 50 else 2000 + yy
    t = testo(os.path.join(RAW, f))
    i = t.find("Serie A"); j = t.find("Total", i)
    blocco = t[i:j]
    righe = re.findall(r"(?:^|\s)(\d{1,2}) ([A-Z][^\d]+?(?: \d{4})?) (\d{1,3}(?:\.\d{3})?) ", blocco)
    tot = re.match(r"Total (\d{1,3}(?:\.\d{3})?)", t[j:j + 30]).group(1)
    clubs = [(int(p), c.strip(), int(v.replace(".", ""))) for p, c, v in righe]
    # controllo: posizioni 1..n consecutive
    assert [c[0] for c in clubs] == list(range(1, len(clubs) + 1)), (f, [c[0] for c in clubs])
    for p, c, v in clubs:
        club_righe.append({"stagione": f"{fine-1}-{str(fine)[2:]}", "fine": fine, "pos": p, "club": c, "media": v})
    d = {c: (p, v) for p, c, v in clubs}
    mil = d.get("AC Milan", (None, None)); inte = d.get("FC Internazionale Milano", (None, None))
    stagioni.append({"stagione": f"{fine-1}-{str(fine)[2:]}", "fine": fine, "serie_a": int(tot.replace(".", "")),
                     "n_club": len(clubs), "primo": clubs[0][1], "primo_media": clubs[0][2],
                     "milan": mil[1], "milan_pos": mil[0], "inter": inte[1], "inter_pos": inte[0]})
stagioni.sort(key=lambda r: r["fine"])
with open(os.path.join(OUT, "stadio_club.csv"), "w", newline="", encoding="utf-8") as fo:
    w = csv.DictWriter(fo, fieldnames=list(club_righe[0])); w.writeheader(); w.writerows(club_righe)
with open(os.path.join(OUT, "stadio_stagioni.csv"), "w", newline="", encoding="utf-8") as fo:
    w = csv.DictWriter(fo, fieldnames=list(stagioni[0])); w.writeheader(); w.writerows(stagioni)

MIL = ("AC Milan", "FC Internazionale Milano")
dal92 = [s for s in stagioni if s["fine"] >= 1992]
print("stagioni totali:", len(stagioni), " dal 1991-92:", len(dal92),
      " prima una milanese:", sum(s["primo"] in MIL for s in dal92))
print("dal 1991-92, non milanesi prime:", [(s["stagione"], s["primo"]) for s in dal92 if s["primo"] not in MIL])
dal89 = [s for s in stagioni if s["fine"] >= 1989]
print("dal 1988-89:", len(dal89), "prime milanesi:", sum(s["primo"] in MIL for s in dal89))
# entrambe nelle prime 2
both = [s for s in stagioni if s["milan_pos"] in (1, 2) and s["inter_pos"] in (1, 2)]
print("stagioni con Milan e Inter prime due:", len(both), [s["stagione"] for s in both][-12:])
# per decennio: chi è primo
from collections import Counter
print("primi per club (tutte):", Counter(s["primo"] for s in stagioni).most_common(6))
for s in stagioni:
    if s["fine"] in (1963, 1985, 1992, 1993, 2007, 2012, 2015, 2017, 2019, 2020, 2023, 2024, 2025, 2026):
        print(s)
# San Siro: somma delle due medie contro la media di serie A (rapporto)
for s in stagioni:
    if s["milan"] and s["inter"]:
        s["rapporto"] = round(max(s["milan"], s["inter"]) / s["serie_a"], 2)
mx = max((s for s in stagioni if s.get("rapporto")), key=lambda s: s["rapporto"])
print("massimo rapporto primo milanese / media A:", mx["stagione"], mx["rapporto"])
json.dump({"stagioni": stagioni, "club": club_righe}, open(os.path.join(OUT, "stadio.json"), "w", encoding="utf-8"), ensure_ascii=False)
