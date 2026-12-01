"""Capitolo "Gli orti" della pagina Parchi e verde: scrive i file nuovi in docs/verde/data/ (non modifica quelli esistenti).

Uso (percorsi assoluti, si puo' rilanciare):
  python -I -X utf8 orti.py <milano_in_dati_dir>

Fonti (tutte CC BY / CC BY 4.0, gia' scaricate in _esplorazione/dati_nuovi/orti_urbani/):
 - Politecnico di Milano (DAStU), "Mappatura degli orti urbani nella Citta' Metropolitana di Milano", Gambino, Manfredini, Longo,
   Zenodo 10.5281/zenodo.3635463, V1, 4/2/2020, CC BY 4.0. Mappatura da foto satellitari giugno 2016 - giugno 2017 (shapefile UTM 32N).
 - Comune di Milano: orti comunali (ds2186), giardini condivisi (ds2187), verde urbano 2011-2024 (ds1323, gia' in docs/verde/data/ds1323_pulito.csv).
 - Confini dei quartieri: ds964 (citta-15-minuti/raw/comune_milano/nil_vigenti/), residenti 2024 da docs/verde/data/nil_verde.csv.
Scrive:
  orti_colonie.json   punti (uno per colonia o area), tipo, ettari, municipio, quartiere
  orti_nil.csv        una riga per quartiere
  orti_municipi.csv   una riga per municipio
  orti_serie.csv      orti urbani nelle statistiche del verde, 2011-2023, in ettari
  orti_riepilogo.json tutti i numeri del capitolo, con l'origine
Nessun nome di persone: si usano solo tipo, gestore (categoria), municipio, superficie e il nome della localita' delle aree comunali.
"""
import sys, os, json, collections, warnings
import numpy as np, pandas as pd
import shapefile
import shapely
from shapely.geometry import shape, mapping, Point
from shapely.ops import transform, unary_union
from shapely.strtree import STRtree
from pyproj import Transformer

warnings.filterwarnings("ignore")
P = sys.argv[1]
RAW = os.path.join(P, "_esplorazione", "dati_nuovi", "orti_urbani")
OUT = os.path.join(P, "docs", "verde", "data")
AVV = []


def check(nome, calc, atteso, tol=0.0):
    ok = abs(calc - atteso) <= tol
    if not ok:
        AVV.append(nome)
    print(("ok  " if ok else "!!  ") + f"{nome}: {calc} (atteso {atteso})")


# ---------- quartieri ----------
nilgeo = json.load(open(os.path.join(P, "citta-15-minuti", "raw", "comune_milano", "nil_vigenti", "ds964_nil_wm.geojson"), encoding="utf8"))
NIL = {int(f["properties"]["ID_NIL"]): shape(f["geometry"]) for f in nilgeo["features"]}
assert len(NIL) == 88
nv = pd.read_csv(os.path.join(OUT, "nil_verde.csv"), sep=";")
print(nv.columns.tolist()[:8])
NOME = dict(zip(nv.iloc[:, 0].astype(int), nv.iloc[:, 1]))
tree = STRtree(list(NIL.values()))
ids = list(NIL.keys())


def nil_di(pt):
    for k in tree.query(pt, predicate="intersects"):
        return ids[k]
    # punto appena fuori dai confini: il quartiere piu' vicino se a meno di 150 m (0,0015 gradi circa)
    k = tree.nearest(pt)
    return ids[k] if NIL[ids[k]].distance(pt) < 0.0015 else None


# ---------- Politecnico ----------
t = Transformer.from_crs(32632, 4326, always_xy=True)
sf = shapefile.Reader(os.path.join(RAW, "zenodo_3635463_polimi", "Orti_urbani_completo_V1", "Orti_urbani_completo_V1.shp"), encoding="utf-8")
col = []
for sh, rec in zip(sf.shapes(), sf.records()):
    d = rec.as_dict()
    if d["COMUNE"] != "Milano":
        continue
    g = shape(sh.__geo_interface__)
    g = shapely.make_valid(g)
    col.append({"d": d, "g": g, "g4": transform(t.transform, g)})
print("colonie Milano", len(col))
check("colonie nel comune di Milano", len(col), 327)
ha_tot = sum(c["d"]["AREA"] for c in col) / 1e4
ha_suo = sum(c["d"]["SUO_STIMA"] for c in col) / 1e4
check("ettari mappati", round(ha_tot, 1), 133.4, 0.05)
check("ettari utili stimati", round(ha_suo, 1), 84.8, 0.05)
# controllo area del campo AREA contro la geometria
dif = max(abs(c["g"].area - c["d"]["AREA"]) / c["d"]["AREA"] for c in col)
print("scarto massimo AREA vs geometria", round(dif, 4))

print(collections.Counter(c["d"]["GESTORE"] for c in col))
print(collections.Counter(c["d"]["CLASS"] for c in col))
print(collections.Counter(c["d"]["MUNICIPIO"] for c in col))

# ---------- Comune: ds2186 e ds2187 ----------
def leggi_comune(nome):
    gj = json.load(open(os.path.join(RAW, "comune_milano", nome), encoding="utf8"))
    rs = collections.defaultdict(list)
    for f in gj["features"]:
        rs[f["properties"]["id_area"]].append(f)
    out = []
    for k, fs in rs.items():
        g = unary_union([shape(f["geometry"]) for f in fs])
        mq = sum(f["properties"]["area_mq"] for f in fs)
        out.append({"id": k, "mun": int(fs[0]["properties"]["municipio"]), "loc": fs[0]["properties"]["località"], "mq": mq,
                    "n": len(fs), "g": g, "ini": min(f["properties"]["data_ini"] for f in fs)})
    return out, len(gj["features"])

OC, npol = leggi_comune("ds2186_aree_orti_comunali.geojson")
GC, npol2 = leggi_comune("ds2187_giardini_condivisi.geojson")
print("ds2186 aree", len(OC), "poligoni", npol, "ettari", round(sum(o["mq"] for o in OC) / 1e4, 2))
print("ds2187 aree", len(GC), "poligoni", npol2, "ettari", round(sum(o["mq"] for o in GC) / 1e4, 2))
check("aree orti comunali ds2186", len(OC), 26)
check("giardini condivisi ds2187", len(GC), 13)
check("ettari orti comunali ds2186", round(sum(o["mq"] for o in OC) / 1e4, 1), 7.7, 0.05)
check("ettari giardini condivisi ds2187", round(sum(o["mq"] for o in GC) / 1e4, 1), 4.4, 0.05)

# collegamento colonie Polimi "Comune" <-> aree ds2186 (sovrapposizione o vicinanza)
polc = [c for c in col if c["d"]["GESTORE"] == "Comune"]
print("colonie gestore Comune", len(polc))
tr = STRtree([c["g4"] for c in col])
leg = {}
for o in OC:
    cand = [k for k in tr.query(o["g"].buffer(0.0004), predicate="intersects")]
    leg[o["id"]] = cand
nm = collections.Counter(len(v) for v in leg.values())
print("per ogni area ds2186: quante colonie Polimi vicine", nm)
usate = set()
mancanti = []
for o in OC:
    cand = leg[o["id"]]
    com = [k for k in cand if col[k]["d"]["GESTORE"] == "Comune"]
    if not com:
        mancanti.append(o["id"])
    usate.update(com)
print("aree ds2186 senza colonia Polimi 'Comune' vicina:", mancanti)
print("colonie Polimi 'Comune' agganciate a un'area ds2186:", len(usate), "su", len(polc))
# giardini condivisi: quante toccano una colonia Polimi
gdl = 0
for o in GC:
    cand = [k for k in tr.query(o["g"].buffer(0.0004), predicate="intersects")]
    if cand:
        gdl += 1
        print("  giardino condiviso", o["id"], o["loc"], "vicino a colonie:", [(col[k]["d"]["GESTORE"], round(col[k]["d"]["AREA"])) for k in cand])
print("giardini condivisi vicini a una colonia Polimi:", gdl)



# ---------- classi ----------
def classe_gestore(g):
    if g == "Comune":
        return 0
    if g in ("Privato", "Associazione", "Parco"):
        return 1
    return 2  # Non disponibile, Non individuato


def mun(s):
    return int(s.strip()[-1])


R4 = lambda v: round(float(v), 5)
colonie = []
for c in col:
    d = c["d"]
    pt = c["g4"].representative_point()
    n = nil_di(pt)
    colonie.append({"x": R4(pt.x), "y": R4(pt.y), "ha": round(d["AREA"] / 1e4, 3), "suo": round(d["SUO_STIMA"] / 1e4, 3),
                    "g": classe_gestore(d["GESTORE"]), "gestore": d["GESTORE"], "c": d["CLASS"], "m": mun(d["MUNICIPIO"]), "n": n})
senza_nil = [c for c in colonie if c["n"] is None]
print("colonie senza quartiere:", len(senza_nil))
assert not senza_nil


def punti_comune(L, tipo):
    out = []
    for o in L:
        pt = o["g"].representative_point()
        out.append({"id": o["id"], "loc": o["loc"], "x": R4(pt.x), "y": R4(pt.y), "ha": round(o["mq"] / 1e4, 3), "m": o["mun"],
                    "n": nil_di(pt), "anno": int(o["ini"][:4]), "poligoni": o["n"]})
    return out


com = punti_comune(OC, "orti")
con = punti_comune(GC, "condivisi")
assert all(x["n"] is not None for x in com + con)
check("somma ettari colonie nel file", round(sum(c["ha"] for c in colonie), 1), 133.4, 0.05)

# ---------- serie ufficiale (ds1323) ----------
d = pd.read_csv(os.path.join(OUT, "ds1323_pulito.csv"), sep=";")
o = d[d.tipo == "Orti urbani"].copy()
o = o[o.mq.notna()]  # il 2024 e' vuoto nel file
piv = o.pivot_table(index="anno", columns="gestione", values="mq", aggfunc="sum")
piv = piv.rename(columns={"Gestione Comunale": "comune_mq", "Gestione di altri enti pubblici": "altri_enti_mq"})
piv["totale_mq"] = piv.comune_mq + piv.altri_enti_mq
piv = piv.reset_index()
serie = pd.DataFrame({"anno": piv.anno.astype(int), "comune_ha": (piv.comune_mq / 1e4).round(4), "altri_enti_ha": (piv.altri_enti_mq / 1e4).round(4),
                      "totale_ha": (piv.totale_mq / 1e4).round(4)})
serie.to_csv(os.path.join(OUT, "orti_serie.csv"), sep=";", index=False)
print(serie.to_string())
s11 = serie[serie.anno == 2011].totale_ha.iloc[0]
s17 = serie[serie.anno == 2017].totale_ha.iloc[0]
s23 = serie[serie.anno == 2023].totale_ha.iloc[0]
check("orti statistiche 2011 (ha)", round(s11, 2), 3.75, 0.006)
check("orti statistiche 2023 (ha)", round(s23, 2), 8.19, 0.006)
assert serie.anno.max() == 2023 and serie.anno.min() == 2011 and len(serie) == 13

# ---------- per quartiere ----------
rows = []
for k, nome in NOME.items():
    cs = [c for c in colonie if c["n"] == k]
    oc = [x for x in com if x["n"] == k]
    gc = [x for x in con if x["n"] == k]
    ab = int(nv.loc[nv.id_nil == k, "abitanti_2024"].iloc[0])
    rows.append({"id_nil": k, "nome": nome, "abitanti_2024": ab, "colonie_2017": len(cs), "ettari_mappati_2017": round(sum(c["ha"] for c in cs), 2),
                 "ettari_utili_2017": round(sum(c["suo"] for c in cs), 2), "orti_comunali_aree": len(oc), "orti_comunali_ettari": round(sum(x["ha"] for x in oc), 2),
                 "giardini_condivisi_aree": len(gc), "giardini_condivisi_ettari": round(sum(x["ha"] for x in gc), 2)})
nildf = pd.DataFrame(rows).sort_values("ettari_mappati_2017", ascending=False)
nildf.to_csv(os.path.join(OUT, "orti_nil.csv"), sep=";", index=False)
check("colonie sommate sui quartieri", int(nildf.colonie_2017.sum()), 327)
check("ettari sommati sui quartieri", round(nildf.ettari_mappati_2017.sum(), 1), 133.4, 0.15)  # somma di valori arrotondati a 2 decimali
check("aree comunali sommate sui quartieri", int(nildf.orti_comunali_aree.sum()), 26)
check("giardini condivisi sommati sui quartieri", int(nildf.giardini_condivisi_aree.sum()), 13)
print("quartieri con almeno una colonia:", int((nildf.colonie_2017 > 0).sum()), "su 88")
print(nildf.head(8).to_string())

# ---------- per municipio ----------
mr = []
for m in range(1, 10):
    cs = [c for c in colonie if c["m"] == m]
    oc = [x for x in com if x["m"] == m]
    gc = [x for x in con if x["m"] == m]
    r = {"municipio": m, "colonie": len(cs), "ettari_mappati": round(sum(c["ha"] for c in cs), 2), "ettari_utili": round(sum(c["suo"] for c in cs), 2),
         "ha_gestore_comune": round(sum(c["ha"] for c in cs if c["g"] == 0), 2), "ha_privato_assoc_parco": round(sum(c["ha"] for c in cs if c["g"] == 1), 2),
         "ha_gestore_non_noto": round(sum(c["ha"] for c in cs if c["g"] == 2), 2), "orti_comunali_aree": len(oc), "orti_comunali_ettari": round(sum(x["ha"] for x in oc), 2),
         "giardini_condivisi_aree": len(gc), "giardini_condivisi_ettari": round(sum(x["ha"] for x in gc), 2)}
    mr.append(r)
mdf = pd.DataFrame(mr)
mdf.to_csv(os.path.join(OUT, "orti_municipi.csv"), sep=";", index=False)
print(mdf.to_string())
check("colonie sommate sui municipi", int(mdf.colonie.sum()), 327)
m7 = mdf[mdf.municipio == 7].iloc[0]
check("quota Municipio 7 (%)", round(m7.ettari_mappati / mdf.ettari_mappati.sum() * 100, 1), 35.1, 0.15)
check("Municipio 7 colonie", int(m7.colonie), 64)
check("Municipio 7 ettari", round(m7.ettari_mappati, 1), 46.8, 0.06)
check("Municipio 7: aree comunali", int(m7.orti_comunali_aree), 5)
check("Municipio 7: ettari comunali", round(m7.orti_comunali_ettari, 1), 3.1, 0.06)

# ---------- file dei punti ----------
json.dump({"colonie": colonie, "comunali": com, "condivisi": con}, open(os.path.join(OUT, "orti_colonie.json"), "w", encoding="utf8"),
          ensure_ascii=False, separators=(",", ":"))

# ---------- aggancio colonie Politecnico / elenco comunale (distanze in metri, UTM 32N) ----------
tc = Transformer.from_crs(4326, 32632, always_xy=True)
for o_ in OC:
    o_["gm"] = transform(tc.transform, o_["g"])
AG5_AREE = sum(1 for o_ in OC if any(c["g"].distance(o_["gm"]) <= 5 for c in col))
AG5_COL = sum(1 for c in col if any(c["g"].distance(o_["gm"]) <= 5 for o_ in OC))
print("aree ds2186 che toccano una colonia (5 m):", AG5_AREE, "su 26; colonie che toccano un'area:", AG5_COL)
check("aree ds2186 con colonia entro 5 m", AG5_AREE, 21)
check("colonie vicine a ds2186 entro 5 m", AG5_COL, 29)

# ---------- riepilogo ----------
cnt_g = collections.Counter(c["g"] for c in colonie)
ha_g = {k: round(sum(c["ha"] for c in colonie if c["g"] == k), 2) for k in (0, 1, 2)}
cl = collections.Counter(c["c"] for c in colonie)
cl_ha = {k: round(sum(c["ha"] for c in colonie if c["c"] == k), 1) for k in cl}
big = max(colonie, key=lambda c: c["ha"])
vol17 = ha_tot / s17
vol23 = ha_tot / s23
R = {
    "meta": {"colonie_politecnico": len(colonie), "mappatura": "foto satellitari giugno 2016 - giugno 2017", "campo_calcio_ha": 0.714},
    "mappato": {"ettari": round(ha_tot, 2), "ettari_utili": round(ha_suo, 2), "quartieri_con_colonie": int((nildf.colonie_2017 > 0).sum()),
                "per_gestore_colonie": {"comune": cnt_g[0], "privato_associazione_parco": cnt_g[1], "non_noto": cnt_g[2]},
                "per_gestore_ettari": {"comune": ha_g[0], "privato_associazione_parco": ha_g[1], "non_noto": ha_g[2]},
                "gestori_dettaglio": dict(collections.Counter(c["gestore"] for c in colonie)),
                "per_classe_colonie": dict(cl), "per_classe_ettari": cl_ha, "colonia_piu_grande_ha": big["ha"],
                "mediana_ha": round(float(np.median([c["ha"] for c in colonie])), 3)},
    "ufficiale": {"serie_ha": {"2011": round(s11, 3), "2017": round(s17, 3), "2023": round(s23, 3)}, "crescita_2011_2023_pct": round((s23 / s11 - 1) * 100, 0),
                  "orti_comunali_aree": len(com), "orti_comunali_ettari": round(sum(x["ha"] for x in com), 2), "orti_comunali_poligoni": npol,
                  "giardini_condivisi_aree": len(con), "giardini_condivisi_ettari": round(sum(x["ha"] for x in con), 2)},
    "confronto": {"volte_su_2017": round(vol17, 1), "volte_su_2023": round(vol23, 1), "volte_utili_su_2017": round(ha_suo / s17, 1),
                  "campi_mappati": round(ha_tot / 0.714), "campi_ufficiali_2023": round(s23 / 0.714),
                  "quota_territorio_pct": round(ha_tot / (nv.area_m2.sum() / 1e4) * 100, 2)},
    "municipio_7": {"colonie": int(m7.colonie), "ettari": round(m7.ettari_mappati, 1), "quota_pct": round(m7.ettari_mappati / mdf.ettari_mappati.sum() * 100, 1),
                    "aree_comunali": int(m7.orti_comunali_aree), "ettari_comunali": round(m7.orti_comunali_ettari, 1)},
    "aggancio_elenco_comune": {"aree_ds2186_con_colonia_entro_5m": AG5_AREE, "colonie_vicine_a_ds2186_entro_5m": AG5_COL, "colonie_gestore_comune_politecnico": cnt_g[0],
        "nota": "Le colonie del Politecnico con gestore Comune e le aree di ds2186 sono lo stesso numero (26) ma non gli stessi oggetti."},
}
json.dump(R, open(os.path.join(OUT, "orti_riepilogo.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False, indent=1))
print("AVVISI:", AVV)
