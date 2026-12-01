"""Capitolo "Le fabbriche che restano" della pagina Rigenerazione.

Legge (solo lettura):
  - archeologia industriale del Comune (geoportale, CC BY 4.0): sagome, schede 2001 gia' lette dalla raccolta
    P/_esplorazione/dati_nuovi/archeologia_industriale/{archeologia_industriale.geojson, archeologia_industriale_schede.csv}
  - ambiti di trasformazione (PGT R02, livello 10): R/raw/pgt/r02_provvedimenti_in_itinere.geojson
  - quartieri: P/docs/rigenerazione/data/nil.geojson (solo per controllare gli identificativi)
Scrive FILE NUOVI in P/docs/rigenerazione/data/:
  fabbriche.geojson (sagome semplificate + campi), fabbriche.csv, fabbriche_riepilogo.json

Uso:  python -I -X utf8 fabbriche.py <R = .../milano-in-dati/rigenerazione> <P = .../milano-in-dati>
Tutti i numeri della pagina vengono da qui; il programma stampa i controlli.
"""
import sys, os, json, csv, re, collections
import numpy as np, pyproj, shapely
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

R, P = sys.argv[1], sys.argv[2]
AI = os.path.join(P, "_esplorazione", "dati_nuovi", "archeologia_industriale")
OUT = os.path.join(P, "docs", "rigenerazione", "data")

t_utm = pyproj.Transformer.from_crs(4326, 32632, always_xy=True)
t_ll = pyproj.Transformer.from_crs(32632, 4326, always_xy=True)
def tr(t):
    return lambda g: shapely.transform(g, lambda a: np.column_stack(t.transform(a[:, 0], a[:, 1])))
utm, ll = tr(t_utm), tr(t_ll)

def say(*a): print(*a)

# ---------- tabelle ----------
geo = json.load(open(os.path.join(AI, "archeologia_industriale.geojson"), encoding="utf8"))["features"]
rows = {r["scheda"]: r for r in csv.DictReader(open(os.path.join(AI, "archeologia_industriale_schede.csv"), encoding="utf8"), delimiter=";")}
nil_ids = {f["properties"]["i"] for f in json.load(open(os.path.join(OUT, "nil.geojson"), encoding="utf8"))["features"]}
assert len(geo) == 203 and len(rows) == 203

# ---------- tipo: fabbrica o servizio/rete ----------
SERV_CAT = {"servizi", "servizio", "acquedotto", "aquedotto", "elettricità", "stazione", "fermata ferroviaria", "trasporti", "infrastruttura"}
def categoria(att):
    return att.split("/")[0].strip().lower()
def tipo(r):
    c = categoria(r["attivita_originale"])
    nm = r["nome"].lower()
    if r["tipologia"] == "Edifici Pubblici": return "servizio"          # Castello Sforzesco
    if c in SERV_CAT: return "servizio"
    if "a.t.m." in nm or "atm" in nm.split() or nm.startswith("stazione") or "cabina elettrica" in nm or nm.startswith("deposito ferroviario"): return "servizio"
    return "fabbrica"

# ---------- epoca ----------
def epoca(r):
    e = re.sub(r"\s+", "", r["epoca"]); a = r["anno"]
    if e in ("1800-1850", "1750-1850"): return "fino al 1850"
    if e == "1850-1900": return "1850-1900"
    if e in ("1900-1915", "1912"): return "1900-1915"
    if e == "1915-1955": return "1915-1955"
    if a:                                   # fasce doppie ("1900-1955"): decide l'anno scritto nella scheda
        y = int(a)
        return "fino al 1850" if y < 1850 else "1850-1900" if y < 1900 else "1900-1915" if y < 1915 else "1915-1955"
    return "non indicata"
EPOCHE = ["fino al 1850", "1850-1900", "1900-1915", "1915-1955", "non indicata"]

# ---------- uso nel 2001 (classi nostre, dalla raccolta) ----------
USO = {"terziario e uffici": "terziario e uffici", "reti e trasporti": "reti e trasporti", "dismessa": "dismesso",
       "artigianato e produzione": "artigianato e produzione", "commercio": "commercio", "residenza": "residenza",
       "scuola e università": "scuola e università", "altro/misto": "altro o misto", "non indicato": "non indicato"}

def pulisci_att(a):
    parts = [p.strip() for p in a.split("/")]
    parts = [p for p in parts if p and not p.isdigit() and not p.lower().startswith("carta tecnica")]
    fix = {"pruduzione": "produzione", "aquedotto": "acquedotto", "elettica": "elettrica", "cabina elettica": "cabina elettrica"}
    parts = [fix.get(p.lower(), p) for p in parts]
    if not parts or parts[0].lower() in ("n.n.", "n. n."): return "non indicata"
    s = " · ".join(parts)
    return s[0].upper() + s[1:]

# ---------- ambiti ----------
am = json.load(open(os.path.join(R, "raw", "pgt", "r02_provvedimenti_in_itinere.geojson"), encoding="utf8"))["features"]
am = [f for f in am if f.get("geometry")]
AMB = []
for f in am:
    g = utm(shape(f["geometry"])); g = g if g.is_valid else g.buffer(0)
    p = f["properties"]
    AMB.append({"g": g, "nome": (p["nome"] or "").strip(), "tipo": p["tipopianif"], "stato": p["tipoarea"]})
U = unary_union([a["g"] for a in AMB])
say("ambiti: poligoni", len(AMB), "unione ha", round(U.area / 1e4, 1))

# ---------- costruzione ----------
feats, table = [], []
for f in geo:
    p = f["properties"]; s = p["SCHEDA"]; r = rows[s]
    g = utm(shape(f["geometry"])); g = g if g.is_valid else g.buffer(0)
    ha = g.area / 1e4
    inside = g.intersection(U).area / g.area if g.area else 0
    best = None; bi = 0
    for a in AMB:
        if a["g"].intersects(g):
            x = a["g"].intersection(g).area
            if x > bi: bi, best = x, a
    assert p["id_nil"] in nil_ids, p["id_nil"]
    t = tipo(r); ep = epoca(r)
    nome = re.sub(r"\s+", " ", r["nome"]).strip()
    ind = re.sub(r"\s+", " ", r["indirizzo"]).strip()
    o = {"id": int(s), "n": nome, "t": t, "e": 1 if p["ESISTENTE"] == "Si" else 0, "ep": ep,
         "a": int(r["anno"]) if r["anno"] else None, "u": USO[r["uso_oggi_gruppo"]], "o": pulisci_att(r["attivita_originale"]),
         "ind": ind, "qi": int(p["id_nil"]), "ha": round(ha, 3), "pr": r["proprieta"],
         "am": round(100 * inside, 1), "an": best["nome"] if best and bi / g.area > 0.2 else "", "as": best["stato"] if best and bi / g.area > 0.2 else ""}
    table.append(o)
    gs = g.simplify(1.5, preserve_topology=True)
    gs = gs if not gs.is_empty else g
    gj = mapping(ll(gs))
    def rnd(c):
        return [rnd(x) for x in c] if isinstance(c[0], (list, tuple)) else [round(c[0], 5), round(c[1], 5)]
    gj = {"type": gj["type"], "coordinates": rnd(gj["coordinates"])}
    feats.append({"type": "Feature", "properties": o, "geometry": gj})

# ordine: i grandi sotto, i piccoli sopra
feats.sort(key=lambda x: -x["properties"]["ha"])
json.dump({"type": "FeatureCollection", "features": feats}, open(os.path.join(OUT, "fabbriche.geojson"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
cols = ["id", "n", "t", "e", "ep", "a", "u", "o", "ind", "qi", "ha", "pr", "am", "an", "as"]
head = ["scheda", "nome", "tipo", "esiste_ancora", "epoca", "anno", "uso_nel_2001", "attivita_originaria", "indirizzo", "id_quartiere", "ettari", "proprieta", "quota_in_ambiti_pct", "ambito_principale", "stato_ambito_2020"]
with open(os.path.join(OUT, "fabbriche.csv"), "w", newline="", encoding="utf8") as fh:
    w = csv.writer(fh, delimiter=";"); w.writerow(head)
    for o in sorted(table, key=lambda x: x["id"]):
        w.writerow([("" if o[c] is None else ("si" if c == "e" and o[c] == 1 else "no" if c == "e" else ("fabbrica o officina" if o[c] == "fabbrica" else "servizio o rete") if c == "t" else o[c])) for c in cols])

# ---------- riepilogo ----------
T = table
def S(sel): return sum(o["ha"] for o in sel)
fab = [o for o in T if o["t"] == "fabbrica"]; ser = [o for o in T if o["t"] == "servizio"]
vivi = [o for o in T if o["e"]]; morti = [o for o in T if not o["e"]]
morti_s = sorted(morti, key=lambda o: -o["ha"])
top3 = morti_s[:3]; altri = morti_s[3:]
ha_persi = S(morti)
say("siti", len(T), "ettari", round(S(T), 1), "fabbriche", len(fab), "servizi", len(ser))
say("esistono", len(vivi), "demoliti", len(morti), "ettari persi", round(ha_persi, 1))
say("top3", [(o["n"], o["ha"]) for o in top3], "quota", round(100 * S(top3) / ha_persi, 1), "altri", len(altri), round(S(altri), 1))
say("demolite per tipo", collections.Counter(o["t"] for o in morti))

ep_tab = []
for ep in EPOCHE:
    sel = [o for o in T if o["ep"] == ep]
    ep_tab.append({"ep": ep, "n": len(sel),
                   "fab_in_piedi": sum(1 for o in sel if o["t"] == "fabbrica" and o["e"]),
                   "ser_in_piedi": sum(1 for o in sel if o["t"] == "servizio" and o["e"]),
                   "demoliti": sum(1 for o in sel if not o["e"]),
                   "ha": round(S(sel), 1), "in_piedi": sum(1 for o in sel if o["e"])})
say("epoche", ep_tab)
anni = [o["a"] for o in T if o["a"]]
say("con anno", len(anni), "min", min(anni), "max", max(anni))

dentro = [o for o in T if o["am"] > 50]
def sh(sel): return {"n": len(sel), "ha": round(S(sel), 1)}
amb_info = {
    "siti_oltre_meta_in_ambiti": len(dentro),
    "fabbriche_oltre_meta_in_ambiti": sum(1 for o in dentro if o["t"] == "fabbrica"),
    "servizi_oltre_meta_in_ambiti": sum(1 for o in dentro if o["t"] == "servizio"),
    "in_piedi_oltre_meta_in_ambiti": sum(1 for o in dentro if o["e"]),
    "fabbriche_in_piedi_oltre_meta_in_ambiti": sum(1 for o in dentro if o["e"] and o["t"] == "fabbrica"),
    "demoliti_oltre_meta_in_ambiti": sum(1 for o in dentro if not o["e"]),
    "ha_siti_oltre_meta_in_ambiti": round(S(dentro), 1),
    "quota_ha_siti_oltre_meta_pct": round(100 * S(dentro) / S(T), 1),
    "siti_che_toccano_ambiti": sum(1 for o in T if o["am"] > 5),
    "ha_siti_dentro_ambiti": round(sum(o["ha"] * o["am"] / 100 for o in T), 1),
    "quota_ha_siti_dentro_ambiti_pct": round(100 * sum(o["ha"] * o["am"] / 100 for o in T) / S(T), 1),
    "top3_quota_in_ambiti": [(o["n"], o["am"], o["an"], o["as"]) for o in top3],
    "ha_persi_dentro_ambiti": round(sum(o["ha"] * o["am"] / 100 for o in morti), 1),
    "demoliti_oltre_meta": [(o["n"], o["ha"], o["am"], o["an"]) for o in morti if o["am"] > 50],
}
say("ambiti", json.dumps(amb_info, ensure_ascii=False, indent=1))

uso_vivi = collections.Counter(o["u"] for o in vivi)
uso_vivi_fab = collections.Counter(o["u"] for o in vivi if o["t"] == "fabbrica")
nilc = collections.Counter(o["qi"] for o in T)
say("uso 2001 (esistenti)", uso_vivi.most_common()); say("uso 2001 (fabbriche esistenti)", uso_vivi_fab.most_common())
say("quartieri", len(nilc), nilc.most_common(5))
pubbl = collections.Counter(o["pr"] for o in T)
say("proprieta", pubbl)

riep = {
    "fonte": "Comune di Milano, Direzione Rigenerazione Urbana, geoportale, livello Archeologia industriale (CC BY 4.0); schede 2001",
    "n_siti": len(T), "ha_siti": round(S(T), 2), "n_fabbriche": len(fab), "n_servizi": len(ser),
    "n_fabbriche_in_piedi": sum(1 for o in fab if o["e"]), "n_servizi_in_piedi": sum(1 for o in ser if o["e"]),
    "n_in_piedi": len(vivi), "n_demoliti": len(morti), "ha_persi": round(ha_persi, 2),
    "demoliti_fabbriche": sum(1 for o in morti if o["t"] == "fabbrica"), "demoliti_servizi": sum(1 for o in morti if o["t"] == "servizio"),
    "top3": [{"n": o["n"], "ha": o["ha"], "am": o["am"], "an": o["an"], "as": o["as"], "id": o["id"]} for o in top3],
    "top3_ha": round(S(top3), 2), "top3_quota_pct": round(100 * S(top3) / ha_persi, 2),
    "altri": {"n": len(altri), "ha": round(S(altri), 2), "elenco": [{"n": o["n"], "ha": o["ha"], "ep": o["ep"], "t": o["t"]} for o in altri]},
    "epoche": ep_tab, "n_con_anno": len(anni),
    "ambiti": amb_info,
    "uso_2001_in_piedi": dict(uso_vivi), "uso_2001_fabbriche_in_piedi": dict(uso_vivi_fab),
    "n_quartieri_con_siti": len(nilc),
    "pubblici": pubbl.get("pubblica", 0), "privati": pubbl.get("privata", 0),
    "senza_epoca": sum(1 for o in T if o["ep"] == "non indicata"), "senza_uso": uso_vivi.get("non indicato", 0),
}
json.dump(riep, open(os.path.join(OUT, "fabbriche_riepilogo.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
for n in ("fabbriche.geojson", "fabbriche.csv", "fabbriche_riepilogo.json"):
    say(n, round(os.path.getsize(os.path.join(OUT, n)) / 1024), "KB")
