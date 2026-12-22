# -*- coding: utf-8 -*-
"""fai_dati.py - il file dei dati della pagina «Come si scalda Milano» (Milano in dati).

Fonte: Regione Lombardia / ARIA, «Catasto Unico Regionale Impianti Termici - Impianti Targati» (CURIT),
https://www.dati.lombardia.it/d/d7i4-7rpy , licenza CC0, solo comune di Milano (una riga = un generatore).
Le righe grezze (con gli indirizzi) NON vanno online: si leggono da caldaie/raw/ o, se li' non ci sono,
da _idee/fonti_2026-12-22/raw/lombardia_curit/ (scarico del 22/12/2026).
Quartieri: civici del Comune gia' elaborati in citta-15-minuti/out/civici_tempi.csv; confini in
docs/altezze/data/nil.geojson (Comune di Milano). Metodo in caldaie/NOTE.md.

Uscita: bozze-grafici/caldaie-v2/data/caldaie.json (solo conteggi e, per le caldaie a gasolio, una riga
per caldaia senza indirizzo). Si rilancia senza problemi (~30 s).
Uso: python -I -X utf8 caldaie/scripts/fai_dati.py"""
import collections, csv, glob, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
QUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(os.path.dirname(QUI))
RAW = [os.path.join(PROG, "caldaie", "raw"), os.path.join(PROG, "_idee", "fonti_2026-12-22", "raw", "lombardia_curit")]
CIV = os.path.join(PROG, "citta-15-minuti", "out", "civici_tempi.csv")
NILG = os.path.join(PROG, "docs", "altezze", "data", "nil.geojson")
OUT = os.path.join(PROG, "bozze-grafici", "caldaie-v2", "data", "caldaie.json")
SCARICATO = "2026-12-22"
C = collections.Counter


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def chiave(via):
    """Nome della via come «parole in ordine alfabetico»: «SALICI (DEI)» = «DEI SALICI»."""
    v = re.sub(r"[^A-Z0-9 ]", " ", (via or "").upper().replace("'", " "))
    return " ".join(sorted(v.split()))


def civ(n):
    m = re.match(r"\s*(\d+)", n or "")
    return m.group(1) if m else ""


files = []
for d in RAW:
    files = sorted(glob.glob(os.path.join(d, "d7i4-7rpy_*.csv")))
    if files:
        break
if not files:
    sys.exit("Mancano i file del catasto: vedi caldaie/NOTE.md per riscaricarli.")
R = []
for f in files:
    R += list(csv.DictReader(open(f, encoding="utf-8", newline="")))
print("righe:", len(R))

# --- indirizzi -> quartieri
pos, vianil = {}, collections.defaultdict(C)
for r in csv.DictReader(open(CIV, encoding="utf-8", newline="")):
    k = chiave(r["DENOMINAZIONE"])
    n = civ(r["NUMEROCOMPLETO"])
    try:
        nil = int(float(r["ID_NIL"]))
    except ValueError:
        continue
    pos.setdefault((k, n), (nil, float(r["lon"]), float(r["lat"])))
    vianil[k][nil] += 1
viaunica = {k: c.most_common(1)[0][0] for k, c in vianil.items() if c.most_common(1)[0][1] >= 0.8 * sum(c.values())}
stato = C()
for r in R:
    k = chiave(r["ubicazione_indirizzo"])
    n = civ(r["ubicazione_civico"])
    if (k, n) in pos:
        r["nil"], r["lon"], r["lat"] = pos[(k, n)]
        stato["civico"] += 1
    elif k in viaunica:
        r["nil"], r["lon"], r["lat"] = viaunica[k], None, None
        stato["via"] += 1
    else:
        r["nil"], r["lon"], r["lat"] = None, None, None
        stato["nessuno"] += 1
print("abbinamento:", dict(stato))

categoria = lambda r: r["generatore_categoria"]
cald = [r for r in R if categoria(r).startswith("Gruppi termici")]
pdc = [r for r in R if categoria(r).startswith("Macchine frigorifere") and "Invernale" in r["generatore_servizi"]]
tlr = [r for r in R if "teleriscaldamento" in categoria(r)]
gasolio = [r for r in cald if "GASOLIO" in r["generatore_combustibile"]]
anno = lambda r: int(num(r["generatore_anno_inst"]))
kw = lambda r: num(r["generatore_potenza"])
ctrl = lambda r: int(r["rapporto_di_controllo_anno"] or 0)
cond = lambda r: r["generatore_tecnologia"] == "A Condensazione"
ULTIMO = 2026


def edificio(r):
    """Categorie degli edifici del DPR 412/1993 (E.1(1) e' scritta «E11»)."""
    e = r["edificio_categoria"]
    if e in ("E1", "E11", "E12"):
        return "case"
    if e == "E13":
        return "alberghi"
    if e == "E2":
        return "uffici"
    if e == "E8":
        return "industria"
    if e == "E5":
        return "commercio"
    if e.startswith("E6"):
        return "sport"
    if e == "E7":
        return "scuole"
    return "altro"


rec = [r for r in cald if ctrl(r) >= 2022]
eta = [anno(r) for r in rec if 0 < anno(r) <= ULTIMO]
J = {"scaricato": SCARICATO}
J["num"] = dict(
    generatori=len(R),
    caldaie=len(cald),
    gas=sum(r["generatore_combustibile"].startswith("GAS NATURA") for r in cald),
    controllo_dal_2022=len(rec),
    prima_2000_recenti=sum(a < 2000 for a in eta),
    recenti_con_anno=len(eta),
    recenti_dal_2015=sum(a >= 2015 for a in eta),
    mediana_anno=sorted(eta)[len(eta) // 2],
    pompe_scaldano=len(pdc),
    pompe_grandi=sum(kw(r) >= 12 for r in pdc),
    pompe_5_12=sum(5 <= kw(r) < 12 for r in pdc),
    caldaie_oltre_35=sum(kw(r) > 35 for r in cald),
    pompe_grandi_uffici_negozi=sum(kw(r) >= 12 and edificio(r) in ("uffici", "commercio") for r in pdc),
    caldaie_2000=sum(anno(r) == 2000 for r in cald),
    tlr=len(tlr),
    tlr_vuote=sum(kw(r) <= 1 for r in tlr),  # 1 kW o meno (quasi sempre 0,1 o 1): valore di comodo
    gasolio=len(gasolio),
    gasolio_impianti=len({r["identificativo_impianto"] for r in gasolio}),
    gasolio_dal_2024=sum(ctrl(r) >= 2024 for r in gasolio),
    gasolio_oltre_35=sum(kw(r) > 35 for r in gasolio),
    gasolio_condensazione=sum(cond(r) for r in gasolio),
    senza_quartiere_pct=round(100 * stato["nessuno"] / len(R), 1),
)

# condensazione: quota tra le caldaie di ogni anno d'installazione (il 2000 e' una data di comodo, il 2025 e' incompleto)
ca = C(anno(r) for r in cald)
co = C(anno(r) for r in cald if cond(r))
J["cond"] = [[a, ca[a], co[a]] for a in range(2001, 2025)]
# eta' delle caldaie controllate dal 2022
ce = C(eta)
J["eta"] = [[a, ce[a]] for a in range(1970, ULTIMO + 1)]
J["eta_prima_1970"] = sum(a < 1970 for a in eta)
# pompe di calore di almeno 12 kW che scaldano, per anno d'installazione
pa = C(anno(r) for r in pdc if kw(r) >= 12)
J["pompe"] = [[a, pa[a]] for a in range(2001, 2026)]
# tipi di edificio delle caldaie a gasolio
te = C(edificio(r) for r in gasolio)
J["gasolio_edifici"] = [[k, te[k]] for k in sorted(te, key=lambda k: (k == "altro", -te[k]))]

# --- quartieri
geo = json.load(open(NILG, encoding="utf-8"))["features"]
per = collections.defaultdict(C)
for r in R:
    if r["nil"] is None:
        continue
    q = per[r["nil"]]
    if categoria(r).startswith("Gruppi termici"):
        q["caldaie"] += 1
        q["kw_cald"] += kw(r) if kw(r) < 20000 else 0
        if "GASOLIO" in r["generatore_combustibile"]:
            q["gasolio"] += 1
            q["gasolio_2024"] += ctrl(r) >= 2024
    elif "teleriscaldamento" in categoria(r):
        q["tlr"] += 1
        q["kw_tlr"] += kw(r)
        q["tlr_vuote"] += kw(r) <= 1
J["nil"] = []
for f in geo:
    i, n = f["properties"]["i"], f["properties"]["n"]
    q = per.get(i, C())
    tot = q["kw_cald"] + q["kw_tlr"]
    J["nil"].append(dict(i=i, n=n, caldaie=q["caldaie"], tlr=q["tlr"], tlr_vuote=q["tlr_vuote"], mw_tlr=round(q["kw_tlr"] / 1000, 1),
                         pct=round(100 * q["kw_tlr"] / tot, 2) if tot else None,
                         gasolio=q["gasolio"], gasolio_2024=q["gasolio_2024"]))
J["nil"].sort(key=lambda x: x["n"])

# --- caldaie a gasolio, una per riga: anno, ultimo controllo, kW, quartiere, condensazione, lon, lat, tipo di edificio
J["gasolio"] = sorted(
    ([anno(r), ctrl(r), round(kw(r)), r["nil"] or 0, int(cond(r)),
      round(r["lon"], 4) if r["lon"] else None, round(r["lat"], 4) if r["lat"] else None, edificio(r)] for r in gasolio),
    key=lambda x: (x[0], -x[1], x[2]))


def anelli(f):
    g = f["geometry"]
    for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
        for ring in p:
            out = []
            for lo, la in ring:
                c = [round(lo, 4), round(la, 4)]
                if not out or out[-1] != c:
                    out.append(c)
            yield out


J["contorni"] = [dict(i=f["properties"]["i"], p=list(anelli(f))) for f in geo]

os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(J, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(J["num"])
print("condensazione 2015/2024:", [round(100 * c / n, 2) for a, n, c in J["cond"] if a in (2015, 2024)])
print("pompe 2005/2023/2024:", [pa[a] for a in (2005, 2023, 2024)])
print("edifici gasolio:", J["gasolio_edifici"])
print("teleriscaldamento, primi:", [(x["n"], x["pct"]) for x in sorted(J["nil"], key=lambda x: -(x["pct"] or 0))[:6]])
print("quartieri senza sottostazioni:", sum(x["tlr"] == 0 for x in J["nil"]), "| senza dato:", sum(x["pct"] is None for x in J["nil"]))
print("gasolio, primi:", [(x["n"], x["gasolio"], x["gasolio_2024"]) for x in sorted(J["nil"], key=lambda x: -x["gasolio"])[:11]])
print("gasolio senza punto:", sum(g[5] is None for g in J["gasolio"]), "| senza quartiere:", sum(g[3] == 0 for g in J["gasolio"]),
      "| anni:", min(g[0] for g in J["gasolio"]), max(g[0] for g in J["gasolio"]))
grossi = [(r["nil"], kw(r)) for r in tlr if kw(r) >= 10000]
print("sottostazioni da 10 MW o piu':", grossi)
print("scritto", OUT, os.path.getsize(OUT), "byte")
