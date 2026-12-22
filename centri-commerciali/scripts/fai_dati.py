# -*- coding: utf-8 -*-
"""fai_dati.py - dati della pagina «La cintura dei centri commerciali».
Entrate (in ../raw, restano sul PC): verifica_osm.csv (da verifica_osm.py), gsv_serie_j96c-s4w7.csv (Regione, CC0).
Decisioni a mano, con le fonti: esiti.json (aperta / solo sulla carta / dubbia) e nomi.csv (nome mostrato, per id_pdv).
Confini: docs/hinterland/data/comuni.geojson (ISTAT, gia' nel sito).
Uscite: bozze-grafici/centri-commerciali-v2/data/centri.json, comuni.json, grandi_strutture.csv.
Uso: python -I -X utf8 centri-commerciali/scripts/fai_dati.py"""
import csv, json, math, os, sys
sys.stdout.reconfigure(encoding="utf-8")
QUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(QUI); REPO = os.path.dirname(BASE)
OUT = os.path.join(REPO, "bozze-grafici", "centri-commerciali-v2", "data"); os.makedirs(OUT, exist_ok=True)
DUOMO = (9.1900, 45.4642)

def dist(x1, y1, x2, y2):
    kx = 111320 * math.cos(math.radians((y1 + y2) / 2))
    return math.hypot((x1 - x2) * kx, (y1 - y2) * 110540)

V = list(csv.DictReader(open(os.path.join(BASE, "raw", "verifica_osm.csv"), encoding="utf-8")))
E = json.load(open(os.path.join(QUI, "esiti.json"), encoding="utf-8"))
N = {r["id_pdv"]: r for r in csv.DictReader(open(os.path.join(QUI, "nomi.csv"), encoding="utf-8"), delimiter=";")}
ids = [r["id_pdv"] for r in V]
assert len(ids) == len(set(ids)), "id_pdv ripetuti"
assert set(N) == set(ids), "nomi.csv non combacia: mancano %s, in piu' %s" % (set(ids) - set(N), set(N) - set(ids))
assert set(E) <= set(ids), "esiti.json con id sconosciuti"

S = []
for r in V:
    i = r["id_pdv"]; x, y = float(r["long"]), float(r["lat"])
    e = E.get(i)
    if e: stato = e["esito"]
    elif r["osm_esito"] == "trovata": stato = "aperta"
    else: sys.exit("struttura senza esito: %s %s" % (i, r["comune"]))
    s = {"comune": r["comune"], "nome": N[i]["nome"], "breve": N[i]["breve"], "mq": int(r["sup_totale"]),
         "lat": round(y, 5), "lon": round(x, 5), "km": round(dist(x, y, *DUOMO) / 1000, 1), "stato": stato,
         "milano": r["comune"].strip().upper() == "MILANO", "cc": r["c_c"] == "SI"}
    if e:
        s["nota"] = e["nota"]; s["fonti"] = e["fonti"]
        if "breve" in e: s["nota_breve"] = e["breve"]
    s["_ind"] = r["indirizzo"]
    S.append(s)
S.sort(key=lambda s: (-s["mq"], s["comune"]))

som = lambda f: sum(s["mq"] for s in S if f(s))
tot = som(lambda s: True)
ap_mi = som(lambda s: s["milano"] and s["stato"] == "aperta")
ap_fu = som(lambda s: not s["milano"] and s["stato"] == "aperta")
dub = som(lambda s: s["stato"] == "dubbia")
dub_mi = som(lambda s: s["stato"] == "dubbia" and s["milano"])
carta = som(lambda s: s["stato"] == "carta")

FASCE = [(0, 5, "0-5"), (5, 10, "5-10"), (10, 15, "10-15"), (15, 20, "15-20"), (20, 25, "20-25"), (25, 999, "oltre 25")]
fasce = []
for a, b, nome in FASCE:
    sel = [s for s in S if s["stato"] == "aperta" and a <= s["km"] < b]
    fasce.append({"da": a, "nome": nome, "mq": sum(s["mq"] for s in sel), "n": len(sel),
                  "mq_milano": sum(s["mq"] for s in sel if s["milano"])})
q515 = (fasce[1]["mq"] + fasce[2]["mq"]) / (ap_mi + ap_fu)
dub515 = sum(s["mq"] for s in S if s["stato"] == "dubbia" and 5 <= s["km"] < 15)
q515_d = (fasce[1]["mq"] + fasce[2]["mq"] + dub515) / (ap_mi + ap_fu + dub)

# serie 2005-2026 (autorizzati)
R = [r for r in csv.DictReader(open(os.path.join(BASE, "raw", "gsv_serie_j96c-s4w7.csv"), encoding="utf-8", newline="")) if r["provincia"] == "MI"]
anni = sorted({r["anno"] for r in R}); n = lambda x: float(x or 0)
mi = lambda r: r["comune"].upper() == "MILANO"
serie = {"anni": [int(a) for a in anni],
         "milano": [round(sum(n(r["sup_totale"]) for r in R if r["anno"] == a and mi(r))) for a in anni],
         "fuori": [round(sum(n(r["sup_totale"]) for r in R if r["anno"] == a and not mi(r))) for a in anni]}
ind = lambda r: (r["comune"], "".join(c for c in r["indirizzo"].upper() if c.isalpha())[:10])
ultimi = {ind(r) for r in R if r["anno"] == anni[-1]}
usc = sorted(([r["comune"], r["titolare"], r["indirizzo"], int(n(r["sup_totale"]))] for r in R
              if r["anno"] == anni[-2] and ind(r) not in ultimi), key=lambda u: -u[3])
assert [u[0] for u in usc] == ["SESTO SAN GIOVANNI", "SAN VITTORE OLONA"], usc   # il testo della pagina li nomina
serie["uscite"] = [u[3] for u in usc]

meta = {"n_osm": sum(r["osm_esito"] == "trovata" for r in V), "n_tot": len(S), "mq_tot": tot, "n_aperte": sum(s["stato"] == "aperta" for s in S),
        "ap_milano": ap_mi, "ap_fuori": ap_fu, "rapporto": round(ap_fu / ap_mi, 1),
        "rapporto_con_dubbie": round((ap_fu + dub - dub_mi) / (ap_mi + dub_mi), 1),
        "quota_5_15": round(100 * q515, 1), "quota_5_15_con_dubbie": round(100 * q515_d, 1),
        "n_carta": sum(s["stato"] == "carta" for s in S), "mq_carta": carta,
        "n_dubbie": sum(s["stato"] == "dubbia" for s in S), "mq_dubbie": dub,
        "n_milano": sum(s["milano"] for s in S), "comuni_fuori": 132}
assert meta["ap_milano"] + meta["ap_fuori"] + dub + carta == tot
assert abs(serie["milano"][-1] + serie["fuori"][-1] - tot) <= 2, "serie 2026 diversa dall'elenco"

with open(os.path.join(OUT, "grandi_strutture.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["comune", "nome", "indirizzo_elenco", "mq_autorizzati", "km_dal_duomo", "stato", "lat", "lon"])
    for s in S:
        w.writerow([s["comune"], s["nome"], s["_ind"], s["mq"], str(s["km"]).replace(".", ","),
                    {"aperta": "aperta", "dubbia": "dubbia", "carta": "solo sulla carta"}[s["stato"]], s["lat"], s["lon"]])
for s in S: del s["_ind"]
json.dump({"meta": meta, "strutture": S, "fasce": fasce, "serie": serie}, open(os.path.join(OUT, "centri.json"), "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))

G = json.load(open(os.path.join(REPO, "docs", "hinterland", "data", "comuni.geojson"), encoding="utf-8"))
def arr(c):
    return [round(c[0], 4), round(c[1], 4)] if isinstance(c[0], (int, float)) else [arr(x) for x in c]
feat = [{"type": "Feature", "properties": f["properties"], "geometry": {"type": f["geometry"]["type"], "coordinates": arr(f["geometry"]["coordinates"])}}
        for f in G["features"]]
json.dump({"type": "FeatureCollection", "features": feat}, open(os.path.join(OUT, "comuni.json"), "w", encoding="utf-8"), separators=(",", ":"))
print(json.dumps(meta, ensure_ascii=False, indent=1))
print("fasce", [(f["nome"], f["mq"], f["n"]) for f in fasce])
print("serie", serie["milano"][0], serie["fuori"][0], serie["fuori"][8], serie["fuori"][-2], serie["fuori"][-1], usc)
for f in os.listdir(OUT): print(f, os.path.getsize(os.path.join(OUT, f)), "byte")
