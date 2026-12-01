"""Edifici delle scuole statali di Milano (Ministero dell'Istruzione e del Merito, anagrafe dell'edilizia scolastica, IODL 2.0).

Uso (percorsi assoluti, si puo' rilanciare):
  python -I -X utf8 edifici_mim.py <scuole_dir> <progetto_milano_in_dati_dir>

Legge (non modifica):
  _esplorazione/dati_nuovi/mim_edilizia_completa/*.csv           anno scolastico 2024/25, Italia intera, scaricati il 1/12/2026
  _esplorazione/dati_nuovi/mim_edilizia_completa/anni_precedenti agibilita' 2020/21 e 2023/24
  scuole/pulito/miur_scuole_anagrafica.csv                       coordinate delle scuole (aggancio per indirizzo, vedi NOTE.md)
  docs/scuole/data/nil.geojson                                   confini dei quartieri (punto in poligono)
Scrive FILE NUOVI in docs/scuole/data/:
  edifici_riepilogo.json   conteggi per decennio, dotazioni, agibilita' per anno, 14 grandi citta'
  edifici_punti.json       un punto per edificio con coordinate (edifici di Milano)
  edifici_dotazioni.csv    tabella delle dotazioni, Milano e Italia
Una riga delle tabelle del Ministero e' una coppia scuola-edificio: si conta un edificio una volta sola (codice edificio).
Tutti i conti sono sugli edifici delle scuole statali (piu' la Valle d'Aosta): niente scuole paritarie ne' infanzie comunali.
"""
import sys, os, csv, json, glob, collections as C
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

S, P = sys.argv[1], sys.argv[2]
D = f"{P}/_esplorazione/dati_nuovi/mim_edilizia_completa"
DP = f"{D}/anni_precedenti"
OUT = f"{P}/docs/scuole/data"
os.makedirs(OUT, exist_ok=True)
MI = "015146"  # codice ISTAT del comune di Milano


def rd(p, **k):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, **k))


def f1(nome):
    return glob.glob(f"{D}/{nome}STA*.csv")[0]


def uno(rows):
    """un edificio una volta sola (le righe dello stesso edificio hanno gli stessi valori: controllato)"""
    o = {}
    for r in rows:
        o.setdefault(r["CODICEEDIFICIO"], r)
    return o


def controlla_uguali(rows, col):
    d = {}
    for r in rows:
        d.setdefault(r["CODICEEDIFICIO"], set()).add(r[col])
    n = sum(1 for v in d.values() if len(v) > 1)
    assert n == 0, f"{col}: {n} edifici con valori diversi nelle loro righe"


ana_rows = rd(f1("EDIANAGRAFE"))
assert {r["ANNOSCOLASTICO"] for r in ana_rows} == {"202425"}
ana = uno(ana_rows)
mil = {b for b, r in ana.items() if r["CODICECOMUNE"] == MI}
scuole_mi = {r["CODICESCUOLA"] for r in ana_rows if r["CODICECOMUNE"] == MI}
print("edifici Italia", len(ana), "edifici Milano", len(mil), "scuole di Milano", len(scuole_mi))
assert len(mil) == 330 and len(ana) == 39351

eta_rows = rd(f1("EDIETAORIGINE"))
fun_rows = rd(f1("EDIAMBFUNZ"))
bar_rows = rd(f1("EDISUPBARARC"))
sic_rows = rd(f1("EDICONSICUREZZA"))
for rows, col in ((eta_rows, "ANNOCOSTRUZIONE"), (eta_rows, "PERIODOCOSTRUZIONE"), (fun_rows, "PALESTRA"), (fun_rows, "MENSA"),
                  (bar_rows, "ASCENSORETRASPORTODISABILI"), (sic_rows, "CERTIFICATOSEGNALAZIONEAGIBILITA")):
    controlla_uguali(rows, col)
eta, fun, bar, sic = uno(eta_rows), uno(fun_rows), uno(bar_rows), uno(sic_rows)

# ------------------------------------------------------------ anno di costruzione
PRE = ("prima del 1800", "tra il 1800 e il 1899", "tra il 1900 e il 1933", "tra il 1934 e il 1949")
TRA = ("tra il 1950 e il 1970", "tra il 1971 e il 1975")
DOPO = ("tra il 1976 e il 1992", "tra il 1993 e il 1996", "tra il 1997 e il 2008", "tra il 2009 e il 2017", "dal 2018 in poi")


def classe_periodo(b):
    p = eta[b]["PERIODOCOSTRUZIONE"]
    return 0 if p in PRE else 1 if p in TRA else 2 if p in DOPO else None


BIN = ["prima del 1900"] + [str(a) for a in range(1900, 2030, 10)]  # 1900 ... 2020


def bin_anno(a):
    return 0 if a < 1900 else 1 + (a - 1900) // 10


def istogramma(insieme):
    h, senza, strani = [0] * len(BIN), 0, 0
    for b in insieme:
        a = eta[b]["ANNOCOSTRUZIONE"]
        if not a.isdigit():
            senza += 1
            continue
        a = int(a)
        if a < 1500 or a > 2025:  # anni scritti male (50, 77, 19, 5 in Italia): non si usano
            strani += 1
            continue
        h[bin_anno(a)] += 1
    return h, senza, strani


hm, sm, xm = istogramma(mil)
hi, si, xi = istogramma(ana)
print("istogramma Milano", hm, "senza anno", sm, "anni strani", xm, "| Italia con anno", sum(hi), "senza", si, "strani", xi)
cp = C.Counter(eta[b]["PERIODOCOSTRUZIONE"] for b in mil)
cls_mi = C.Counter(classe_periodo(b) for b in mil)
cls_it = C.Counter(classe_periodo(b) for b in ana)
anni_mi = sorted(int(eta[b]["ANNOCOSTRUZIONE"]) for b in mil if eta[b]["ANNOCOSTRUZIONE"].isdigit())
mediana = anni_mi[len(anni_mi) // 2] if len(anni_mi) % 2 else (anni_mi[len(anni_mi) // 2 - 1] + anni_mi[len(anni_mi) // 2]) / 2
print("classi di periodo Milano (prima 1950, 1950-75, dopo 1975, non def.)", cls_mi, "Italia", cls_it, "mediana anno", mediana)

eta_out = {
    "bin": BIN, "milano": hm, "italia": hi,
    "milano_con_anno": sum(hm), "milano_senza_anno": sm + xm, "italia_con_anno": sum(hi), "italia_senza_anno": si + xi,
    "milano_periodi": dict(cp),
    "classi_periodo": {"milano": [cls_mi[0], cls_mi[1], cls_mi[2], cls_mi[None]], "italia": [cls_it[0], cls_it[1], cls_it[2], cls_it[None]]},
    "mediana_anno_milano": mediana,
}

# ------------------------------------------------------------ dotazioni (sì / no / non definito)
DOT = [
    ("palestra", "Palestra", fun, "PALESTRA"),
    ("mensa", "Mensa", fun, "MENSA"),
    ("auditorium", "Auditorium", fun, "AUDITORIUM"),
    ("informatica", "Aula di informatica", fun, "AULEINFORMATICHE"),
    ("ascensore", "Ascensore per disabili", bar, "ASCENSORETRASPORTODISABILI"),
    ("bagni", "Bagni per disabili", bar, "SERVIZIIGIENICISPECIFICINORMADISABILI"),
    ("rampe", "Rampe all’ingresso", bar, "ACCESSODAESTERNOCONRAMPE"),
]
K = {"SI": "si", "NO": "no", "NON DEFINITO": "nd", "IN PARTE": "parte"}


def conta(insieme, tab, col):
    c = C.Counter(K[tab[b][col]] for b in insieme if b in tab)
    return {"si": c["si"], "no": c["no"], "nd": c["nd"], "parte": c["parte"], "tot": sum(c.values())}


dot_out = []
for k, nome, tab, col in DOT:
    m, i = conta(mil, tab, col), conta(ana, tab, col)
    assert m["tot"] == 330 and i["tot"] == 39351, (k, m, i)
    dot_out.append({"id": k, "nome": nome, "milano": m, "italia": i})
    print(f"{nome:26s} Milano si {m['si']}/{m['tot']} = {100*m['si']/m['tot']:.1f}% (nd {m['nd']}) | Italia si {100*i['si']/i['tot']:.1f}% (nd {100*i['nd']/i['tot']:.1f}%)")

# ------------------------------------------------------------ 14 grandi citta': palestra e ascensore
CITTA = {"015146": "Milano", "001272": "Torino", "010025": "Genova", "027042": "Venezia", "037006": "Bologna", "048017": "Firenze",
         "058091": "Roma", "063049": "Napoli", "072006": "Bari", "080063": "Reggio Calabria", "082053": "Palermo", "083048": "Messina",
         "087015": "Catania", "092009": "Cagliari"}
c14 = []
for cod, nome in CITTA.items():
    bs = [b for b, r in ana.items() if r["CODICECOMUNE"] == cod]
    pal = conta(bs, fun, "PALESTRA")
    asc = conta(bs, bar, "ASCENSORETRASPORTODISABILI")
    c14.append({"citta": nome, "edifici": len(bs), "palestra_si": pal["si"], "palestra_nd": pal["nd"], "ascensore_si": asc["si"], "ascensore_nd": asc["nd"]})
c14.sort(key=lambda x: -x["palestra_si"] / x["edifici"])
print("14 citta', palestra:", [(x["citta"], round(100 * x["palestra_si"] / x["edifici"], 1)) for x in c14])
assert c14[0]["citta"] == "Milano"

# ------------------------------------------------------------ certificato di agibilita' nel tempo
def anno(lab, fa, fs):
    a = uno(rd(fa)) if fa else ana
    s = uno(rd(fs)) if fs else sic
    m = [b for b, r in a.items() if r["CODICECOMUNE"] == MI]
    cm = C.Counter(K[s[b]["CERTIFICATOSEGNALAZIONEAGIBILITA"]] for b in m if b in s)
    ci = C.Counter(K[s[b]["CERTIFICATOSEGNALAZIONEAGIBILITA"]] for b in a if b in s)
    cpi_m = C.Counter(K[s[b]["CERTIFICATOPREVENZIONEINCENDI"]] for b in m if b in s)
    cpi_i = C.Counter(K[s[b]["CERTIFICATOPREVENZIONEINCENDI"]] for b in a if b in s)
    return {"anno": lab, "milano": {"si": cm["si"], "parte": cm["parte"], "nd": cm["nd"], "tot": sum(cm.values())},
            "italia": {"si": ci["si"], "parte": ci["parte"], "nd": ci["nd"], "tot": sum(ci.values())},
            "cpi_milano": {"si": cpi_m["si"], "tot": sum(cpi_m.values())}, "cpi_italia": {"si": cpi_i["si"], "tot": sum(cpi_i.values())}}


agi = [anno("2020/21", f"{DP}/EDIANAGRAFESTA202120202120211116.csv", f"{DP}/EDICONSICUREZZASTA202120202120211116.csv"),
       anno("2023/24", f"{DP}/EDIANAGRAFESTA202120232420250714.csv", f"{DP}/EDICONSICUREZZASTA202120232420250714.csv"),
       anno("2024/25", None, None)]
for x in agi:
    m, i = x["milano"], x["italia"]
    print(x["anno"], f"Milano agibilita' si {m['si']}/{m['tot']} = {100*m['si']/m['tot']:.1f}% | Italia {100*i['si']/i['tot']:.1f}% ({i['si']}/{i['tot']}) | CPI Milano {x['cpi_milano']['si']}/{x['cpi_milano']['tot']}")
rec = [b for b in mil if eta[b]["ANNOCOSTRUZIONE"].isdigit() and int(eta[b]["ANNOCOSTRUZIONE"]) >= 2000]
rec_agi = sum(1 for b in rec if sic[b]["CERTIFICATOSEGNALAZIONEAGIBILITA"] == "SI")
print("costruiti dal 2000:", len(rec), "con agibilita'", rec_agi)

# ------------------------------------------------------------ punti sulla mappa
miur = {r["codice_mecc"]: r for r in rd(f"{S}/pulito/miur_scuole_anagrafica.csv", delimiter=";") if r["lon"]}
geo = json.load(open(f"{OUT}/nil.geojson", encoding="utf-8"))
polis = [shape(f["geometry"]) for f in geo["features"]]
tree = STRtree(polis)
ids = [f["properties"]["i"] for f in geo["features"]]
nomi = {f["properties"]["i"]: f["properties"]["n"] for f in geo["features"]}
per_ed = C.defaultdict(list)
for r in ana_rows:
    if r["CODICECOMUNE"] == MI:
        per_ed[r["CODICEEDIFICIO"]].append(r)
import re, unicodedata


def norm(t):
    """nome della via senza tipo (via, viale...), articoli, numeri e punteggiatura, per confrontare due indirizzi"""
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"\d+", " ", t)
    t = re.sub(r"\b(via|viale|piazza|piazzale|corso|largo|vicolo|v\.le|c\.so|p\.zza|p\.le|strada|cso|vle|ord|succ|suc)\b", " ", t)
    t = re.sub(r"\b(di|del|della|dei|delle|da|d|de|dello|dell|s|san|santa)\b", " ", t)
    return " ".join(re.sub(r"[^a-z]+", " ", t).split())


def dist_m(a, b):
    return ((a[0] - b[0]) * 78000) ** 2 + ((a[1] - b[1]) * 111000) ** 2


punti, senza_coord, incerti = [], 0, 0
for b, rs in sorted(per_ed.items()):
    r0 = rs[0]
    via_ed = norm(r0["DENOMINAZIONEINDIRIZZO"])
    cand = [(float(miur[r["CODICESCUOLA"]]["lon"]), float(miur[r["CODICESCUOLA"]]["lat"]), norm(miur[r["CODICESCUOLA"]]["indirizzo"]))
            for r in rs if r["CODICESCUOLA"] in miur]
    if not cand:
        senza_coord += 1
        continue
    # si tengono solo le coordinate di una scuola il cui indirizzo (trovato dal Comune) contiene la via dell'edificio
    buone = [c for c in cand if via_ed and (via_ed in c[2] or c[2] in via_ed and c[2])]
    if not buone:
        # nessuna scuola con la stessa via: si accetta solo se tutte le scuole dell'edificio cadono entro 150 m l'una dall'altra
        if all(dist_m(c, cand[0]) < 150 ** 2 for c in cand):
            buone = cand
        else:
            incerti += 1
            continue
    x, y = buone[0][0], buone[0][1]
    nil = None
    for j in tree.query(Point(x, y)):
        if polis[j].contains(Point(x, y)):
            nil = ids[j]
    a = eta[b]["ANNOCOSTRUZIONE"]
    via = f"{r0['TIPOLOGIAINDIRIZZO']} {r0['DENOMINAZIONEINDIRIZZO']}".strip()
    via = " ".join(w if re.fullmatch(r"[IVXL]+", w) else w.capitalize() if w.isupper() or w.islower() else w for w in via.split())
    num = r0["NUMEROCIVICO"].strip()
    punti.append({"x": round(x, 5), "y": round(y, 5), "a": int(a) if a.isdigit() and 1500 <= int(a) <= 2025 else None,
                  "c": classe_periodo(b), "v": via + (f" {num}" if num and num.lower() not in ("snc", "-") else ""), "n": nil})
discordi = incerti
print("punti sulla mappa", len(punti), "edifici senza coordinate", senza_coord, "scartati perche' incerti", incerti,
      "fuori da ogni quartiere", sum(1 for p in punti if p["n"] is None))
cl_punti = C.Counter(p["c"] for p in punti)
print("classi sulla mappa (prima 1950, 1950-75, dopo 1975, non def.)", cl_punti)

# ascensore secondo il Comune nel 2020/21 (file gia' pubblicato sulla pagina, solo letto): per il confronto nei limiti dei dati
asc_comune = {}
for r in rd(f"{OUT}/ascensori_2020_21.csv", delimiter=";"):
    if r["unita"] == "edifici":
        asc_comune = {"si": int(r["si"]), "no": int(r["no"]), "nd": int(r["non_definito"]), "tot": int(r["totale"])}
print("ascensore, Comune 2020/21 (edifici):", asc_comune)
adatt = sum(1 for b in mil if eta[b]["ANNOADATTAMENTO"].isdigit())
print("edifici di Milano con anno di adattamento:", adatt)

out = {
    "anno_scolastico": "2024/25", "edifici_milano": len(mil), "scuole_milano": len(scuole_mi), "edifici_italia": len(ana),
    "eta": eta_out, "dotazioni": dot_out, "agibilita": agi, "citta14": c14,
    "mappa": {"con_coordinate": len(punti), "senza_coordinate": senza_coord, "incerti": incerti, "per_classe": [cl_punti[0], cl_punti[1], cl_punti[2], cl_punti[None]]},
    "dopo_2000_con_agibilita": [len(rec), rec_agi],
    "ascensore_comune_2020_21": asc_comune, "con_anno_adattamento": adatt,
}
json.dump(out, open(f"{OUT}/edifici_riepilogo.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump(punti, open(f"{OUT}/edifici_punti.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
with open(f"{OUT}/edifici_dotazioni.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["dotazione", "territorio", "edifici_si", "edifici_no", "edifici_non_definito", "edifici_in_parte", "edifici_totale", "si_su_100"])
    for d in dot_out:
        for t in ("milano", "italia"):
            v = d[t]
            w.writerow([d["nome"], "Milano" if t == "milano" else "Italia", v["si"], v["no"], v["nd"], v["parte"], v["tot"], round(100 * v["si"] / v["tot"], 1)])
for n in ("edifici_riepilogo.json", "edifici_punti.json", "edifici_dotazioni.csv"):
    print(n, os.path.getsize(f"{OUT}/{n}"), "byte")
