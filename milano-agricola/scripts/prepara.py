"""prepara.py - fa i file di dati della pagina «Milano agricola» (riso e vino).
Uso (dalla radice del progetto):
  python -I -X utf8 milano-agricola/scripts/scarica.py
  python -I -X utf8 milano-agricola/scripts/prepara.py
Scrive in bozze-grafici/milano-agricola-v2/data/ : agricola.json, agricola_anni.csv, agricola_comuni.csv.
Metodo e fonti: milano-agricola/NOTE.md."""
import os, csv, glob, json, re, unicodedata, collections, warnings
import geopandas as gpd
from shapely.geometry import shape, Point, box
from shapely.ops import unary_union

warnings.filterwarnings("ignore", message=".*winding order.*")
QUI = os.path.dirname(os.path.abspath(__file__))
FILONE = os.path.dirname(QUI)
R = os.path.dirname(FILONE)
RAW = os.path.join(FILONE, "raw")
OUT = os.path.join(R, "bozze-grafici", "milano-agricola-v2", "data")
ISTAT = os.path.join(R, "istat_scarico_2026-12", "raw", "101_1015_DF_DCSP_COLTIVAZIONI_2__4terr_015146.csv")
ANNO = "2025"
EPSG = 3003  # quello della mappa regionale: metri


def leggi(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def chiave(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z]", "", s)


def e_vite(p):
    p = p.upper()
    if "VIGNA CINESE" in p or "UVA SPINA" in p or "URSINA" in p:
        return False
    return p.startswith(("VITE", "UVA DA", "VIGNETO"))


# gruppi di colture (per la mappa e la tabella)
def gruppo(p):
    p = p.upper()
    if p.startswith("RISONE"):
        return "riso"
    if e_vite(p):
        return "vite"
    if p.startswith(("USO NON AGRICOLO", "MANUFATTI", "FOSSATI", "MACERI", "SERRE")):
        return None
    if p.startswith("GRANTURCO"):
        return "mais"
    if p.startswith(("GRANO", "ORZO", "TRITICALE", "FRUMENTO", "SEGALE", "AVENA", "FARRO", "SORGO")):
        return "cereali"
    if p.startswith(("PRATO", "ERBA", "LOIETTO", "PASCOLO", "VECCE")):
        return "prati"
    if p.startswith(("BOSCO", "PIOPP", "GRUPPI DI ALBERI", "SIEPI", "ALBERI")):
        return "bosco"
    return "altro"


NOMI = {"riso": "riso", "mais": "mais", "prati": "prati ed erbe da foraggio",
        "cereali": "frumento, orzo e altri cereali", "bosco": "boschi, siepi e filari", "altro": "altre colture"}


# ---------------------------------------------------------------- disegno: tracciati SVG compatti
class Tela:
    """Da metri a unità intere di un foglio largo W (10 unità = 1 px su uno schermo di 375)."""

    def __init__(s, bounds, W=3430, pad=30):
        x0, y0, x1, y1 = bounds
        s.s = (W - 2 * pad) / (x1 - x0)
        s.x0, s.y1, s.pad, s.W = x0, y1, pad, W
        s.H = int(round((y1 - y0) * s.s + 2 * pad))

    def p(s, x, y):
        return (int(round((x - s.x0) * s.s + s.pad)), int(round((s.y1 - y) * s.s + s.pad)))

    def d(s, g):
        if g.geom_type == "Polygon":
            polys = [g]
        elif hasattr(g, "geoms"):
            polys = [q for q in g.geoms if q.geom_type == "Polygon"]
        else:
            return ""
        out = []
        for poly in polys:
            for ring in [poly.exterior] + list(poly.interiors):
                pts = []
                for c in ring.coords:
                    q = s.p(c[0], c[1])
                    if not pts or q != pts[-1]:
                        pts.append(q)
                if len(pts) > 1 and pts[0] == pts[-1]:
                    pts.pop()
                if len(pts) < 3:
                    continue
                t = "M%d %d" % pts[0]
                prev = pts[0]
                rel = []
                for q in pts[1:]:
                    rel.append("%d %d" % (q[0] - prev[0], q[1] - prev[1]))
                    prev = q
                out.append(t + "l" + " ".join(rel).replace(" -", "-") + "z")
        return "".join(out)


def main():
    os.makedirs(OUT, exist_ok=True)
    # ------------------------------------------------------------ 1. serie 2013-2025 (somme regionali)
    vite_agg = [r for r in leggi(os.path.join(RAW, "vite_comune_anno.csv")) if e_vite(r["des_prodotto"])]
    riso_agg = leggi(os.path.join(RAW, "riso_comune_anno.csv"))
    anni = sorted({r["anno"] for r in riso_agg})
    assert anni[0] == "2013" and anni[-1] == ANNO, anni
    riso_cm, vite_cm, riso_mi, vite_mi = (collections.defaultdict(float) for _ in range(4))
    riso_com, vite_com = collections.defaultdict(float), collections.defaultdict(float)
    uva_mensa_mi = collections.defaultdict(float)
    for r in riso_agg:
        v = num(r["m2"]) / 1e4
        riso_cm[r["anno"]] += v
        if r["comune"] == "MILANO":
            riso_mi[r["anno"]] += v
        if r["anno"] == ANNO:
            riso_com[r["comune"]] += v
    for r in vite_agg:
        v = num(r["m2"]) / 1e4
        vite_cm[r["anno"]] += v
        if r["comune"] == "MILANO":
            vite_mi[r["anno"]] += v
            if "MENSA" in r["des_prodotto"].upper():
                uva_mensa_mi[r["anno"]] += num(r["m2"])
        if r["anno"] == ANNO:
            vite_com[r["comune"]] += v

    # ------------------------------------------------------------ 2. righe del comune di Milano
    righe = []
    for f in sorted(glob.glob(os.path.join(RAW, "milano_righe_*.csv"))):
        righe += leggi(f)
    righe25 = [r for r in righe if r["anno"] == ANNO]
    colt = collections.defaultdict(collections.Counter)   # id particella -> {gruppo: m2}
    tot_gr = collections.Counter()
    for r in righe25:
        g = gruppo(r["des_prodotto"])
        if not g:
            continue
        m2 = num(r["sup_utilizzata"])
        # le seconde colture dello stesso anno (rotazione 2 e 3) non si sommano alle prime
        if r["progressivo_rotazione"] == "1":
            tot_gr[g] += m2
            colt[r["id"]][g] += m2
    assert abs(tot_gr["riso"] / 1e4 - riso_mi[ANNO]) < 0.5, (tot_gr["riso"] / 1e4, riso_mi[ANNO])
    mais_ha = tot_gr["mais"] / 1e4
    assert riso_mi[ANNO] > mais_ha

    vigna = [r for r in righe25 if e_vite(r["des_prodotto"])]
    assert {r["foglio"] for r in vigna} == {"286"} and len(vigna) == 7, vigna
    vigna_m2 = sum(num(r["sup_utilizzata"]) for r in vigna)
    assert round(vigna_m2) == round(vite_mi[ANNO] * 1e4)

    # ------------------------------------------------------------ 3. mappa dei campi
    comuni = json.load(open(os.path.join(R, "docs", "hinterland", "data", "comuni.geojson"), encoding="utf-8"))
    F = [f for f in comuni["features"] if f["properties"]["g"] in ("MI", "MILANO")]
    G = gpd.GeoSeries([shape(f["geometry"]) for f in F], crs=4326).to_crs(EPSG)
    milano_i = [k for k, f in enumerate(F) if f["properties"]["i"] == "015146"][0]
    conf = G.iloc[milano_i]
    tela = Tela(conf.bounds)

    shp = os.path.join(RAW, "shape", "MILANO", "particelle_MILANO.shp")
    d = gpd.read_file(shp, where="COD_NAZION = 'F205'").set_crs(EPSG, allow_override=True)
    d["id"] = d["ID_PARTICE"].map(lambda x: str(int(x)) if x == x else "")
    # dentro una particella la mappa distingue anche fabbricati, acque e suolo non agricolo: fuori
    agr = d[~d["DESC_ELEG"].isin(["MANUFATTI", "ACQUE"]) & (d["DESC_COD_U"] != "USO NON AGRICOLO")].copy()
    agr["geometry"] = agr.geometry.make_valid()

    nil = json.load(open(os.path.join(R, "docs", "suolo", "data", "nil.geojson"), encoding="utf-8"))
    NG = gpd.GeoSeries([shape(f["geometry"]) for f in nil["features"]], crs=4326).to_crs(EPSG)
    quartieri = [f["properties"]["n"] for f in nil["features"]]

    def quartiere(pt):
        for k, g in enumerate(NG):
            if g.contains(pt):
                return k
        return int(NG.distance(pt).idxmin())

    ORD = ["riso", "mais", "cereali", "prati", "bosco", "altro"]
    campi, disegnate = [], collections.Counter()
    q_riso = collections.defaultdict(float)
    mappati = set()
    area_poligoni = collections.Counter()
    for pid, gg in agr.groupby("id"):
        c = {k: v for k, v in colt.get(pid, {}).items() if k != "vite" and v > 0}
        if not c:
            continue
        g = max(c, key=c.get)
        u = unary_union(list(gg.geometry))
        pt = u.representative_point()
        q = quartiere(pt)
        mappati.add(pid)
        area_poligoni[g] += u.area / 1e4
        us = u.simplify(5).buffer(0)
        t = tela.d(us)
        if not t:
            continue
        cx, cy = tela.p(pt.x, pt.y)
        # [gruppo, ettari dichiarati della coltura principale, quartiere, x, y, tracciato]
        campi.append([ORD.index(g), round(c[g] / 1e4, 2), q, cx, cy, t])
        disegnate[g] += 1
    for pid, c in colt.items():
        if c.get("riso"):
            gg = d[d["id"] == pid]
            k = quartiere(unary_union(list(gg.geometry.make_valid())).representative_point()) if len(gg) else -1
            q_riso[k] += c["riso"] / 1e4
    riso_mappato = sum(colt[p]["riso"] for p in mappati) / 1e4
    print("campi disegnati:", len(campi), dict(disegnate))
    print("riso: dichiarato %.1f ha, su particelle disegnate %.1f, area dei poligoni colorati riso %.1f"
          % (riso_mi[ANNO], riso_mappato, area_poligoni["riso"]))

    # zoom: riquadri attorno ai campi del sud e dell'ovest
    duomo = gpd.GeoSeries([Point(9.1900, 45.4642)], crs=4326).to_crs(EPSG).iloc[0]
    dux, duy = tela.p(duomo.x, duomo.y)

    def riquadro(sel):
        xs = sorted(c[3] for c in campi if c[0] == 0 and sel(c))
        ys = sorted(c[4] for c in campi if c[0] == 0 and sel(c))
        cx, cy = (xs[0] + xs[-1]) / 2, (ys[0] + ys[-1]) / 2
        lato = max((xs[-1] - xs[0]) * 1.12, (ys[-1] - ys[0]) * 1.12 * tela.W / tela.H)
        alto = lato * tela.H / tela.W
        return [round(cx - lato / 2), round(cy - alto / 2), round(lato), round(alto)]

    zoom = {"sud": riquadro(lambda c: c[4] > duy + 250), "ovest": riquadro(lambda c: c[3] < dux - 350 and c[4] <= duy + 250)}

    # la vigna
    fg = d[(d["FOGLIO"] == 286) & d["PARTICELLA"].astype(str).str.lstrip("0").isin([str(n) for n in range(227, 234)])]
    assert len(fg) >= 7
    uv = unary_union(list(fg.geometry.buffer(1)))
    assert uv.geom_type == "Polygon", "le sette particelle non sono un solo pezzo"
    vx, vy = tela.p(uv.centroid.x, uv.centroid.y)
    vigna_out = {"x": vx, "y": vy, "m2": round(vigna_m2), "particelle": len(vigna),
                 "min": round(min(num(r["sup_utilizzata"]) for r in vigna)),
                 "max": round(max(num(r["sup_utilizzata"]) for r in vigna)),
                 "km_duomo": round(uv.centroid.distance(duomo) / 1000, 1),
                 "mensa": {a: round(v) for a, v in sorted(uva_mensa_mi.items())}}

    # ------------------------------------------------------------ 4. i 133 comuni
    U = gpd.GeoSeries([shape(f["geometry"]) for f in F], crs=4326).to_crs(32632)
    riso_k = {chiave(c): v for c, v in riso_com.items()}
    vite_k = {chiave(c): v for c, v in vite_com.items()}
    nomi = {chiave(f["properties"]["n"]) for f in F}
    manca = [k for k in list(riso_k) + list(vite_k) if k not in nomi]
    assert not manca, manca
    tc = Tela(tuple(G.total_bounds))
    lista = []
    for k, f in enumerate(F):
        nome = f["properties"]["n"]
        a = U.iloc[k].area / 1e4
        rr, vv = riso_k.get(chiave(nome), 0), vite_k.get(chiave(nome), 0)
        pt = G.iloc[k].representative_point()
        x, y = tc.p(pt.x, pt.y)
        lista.append({"n": nome, "r": round(rr, 1), "v": round(vv, 4), "a": round(a), "x": x, "y": y,
                      "d": tc.d(G.iloc[k].simplify(40))})
    milano_ha = next(c["a"] for c in lista if c["n"] == "Milano")
    ordine = sorted([c for c in lista if c["r"] > 0], key=lambda c: -c["r"])
    posto = [c["n"] for c in ordine].index("Milano") + 1

    # ------------------------------------------------------------ 5. ISTAT: vendemmia e vino
    T = collections.defaultdict(dict)
    for r in leggi(ISTAT):
        if r["REF_AREA"] == "ITC45" and r["DESTINATION_WINEGRAPES"] == "ALL":
            T[(r["TYPE_OF_CROP"], r["DATA_TYPE"])][int(r["TIME_PERIOD"])] = num(r["OBS_VALUE"])
    yy = list(range(2010, 2026))

    def serie(c, t):
        return [None if T[(c, t)].get(a) is None else round(T[(c, t)][a]) for a in yy]

    istat = {"anni": yy, "uva_ha": serie("WINEES", "ART"), "uva_q": serie("WINEES", "TP_QUIN_EXT"),
             "vino_hl": serie("WINE", "TP_HECT_EXT"), "dop_hl": serie("REGDESWINE", "TP_HECT_EXT"),
             "igp_hl": serie("TYPGEOWINE", "TP_HECT_EXT"), "riso_ha": serie("RICE", "ART")}
    # il vino in ettolitri c'è solo dal 2020
    for k in ("vino_hl", "dop_hl", "igp_hl"):
        istat[k] = [v if a >= 2020 else None for a, v in zip(yy, istat[k])]
    assert istat["uva_q"][-1] and istat["vino_hl"][-1]

    J = {
        "meta": {"anno": int(ANNO), "estrazione": righe25[0]["dt_estrazione"][:10], "milano_ha": milano_ha},
        "anni": [int(a) for a in anni],
        "riso_cm": [round(riso_cm[a], 1) for a in anni],
        "riso_mi": [round(riso_mi[a], 1) for a in anni],
        "vite_cm": [round(vite_cm[a], 2) for a in anni],
        "vite_mi_m2": [round(vite_mi[a] * 1e4) for a in anni],
        "colture_mi": [[NOMI[g], round(tot_gr[g] / 1e4, 1), disegnate[g]] for g in ORD],
        "poligoni_riso_ha": round(area_poligoni["riso"]),
        "mappa": {"W": tela.W, "H": tela.H, "confine": tela.d(conf.simplify(15)), "duomo": [dux, duy],
                  "zoom": zoom, "campi": campi},
        "gruppi": [NOMI[g] for g in ORD],
        "quartieri": quartieri,
        "riso_quartieri": sorted([[quartieri[k] if k >= 0 else "non collocato", round(v, 1)] for k, v in q_riso.items() if v > 0.05],
                                 key=lambda x: -x[1]),
        "vigna": vigna_out,
        "comuni": {"W": tc.W, "H": tc.H, "lista": lista, "posto_milano": posto, "con_riso": len(ordine),
                   "con_vite": len(vite_com)},
        "istat": istat,
    }
    path = os.path.join(OUT, "agricola.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(J, f, ensure_ascii=False, separators=(",", ":"))

    with open(os.path.join(OUT, "agricola_anni.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["anno", "riso_citta_metropolitana_ha", "riso_comune_milano_ha", "vite_citta_metropolitana_ha",
                    "vite_comune_milano_m2", "istat_uva_da_vino_ha", "istat_uva_da_vino_quintali", "istat_vino_ettolitri",
                    "istat_vino_dop_ettolitri", "istat_vino_igp_ettolitri"])
        for a in yy:
            i = J["anni"].index(a) if a in J["anni"] else None
            reg = [J[k][i] if i is not None else "" for k in ("riso_cm", "riso_mi", "vite_cm", "vite_mi_m2")]
            j = yy.index(a)
            w.writerow([a] + reg + ["" if istat[k][j] is None else istat[k][j] for k in ("uva_ha", "uva_q", "vino_hl", "dop_hl", "igp_hl")])
    with open(os.path.join(OUT, "agricola_comuni.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["comune", "riso_2025_ha", "vite_2025_ha", "superficie_comune_ha"])
        for c in sorted(lista, key=lambda c: c["n"]):
            w.writerow([c["n"], c["r"], c["v"], c["a"]])

    print("riso Milano %s ha (2013: %s); riso città metr. %s (2013: %s)" % (J["riso_mi"][-1], J["riso_mi"][0], J["riso_cm"][-1], J["riso_cm"][0]))
    print("vite città metr. %s ha (2013: %s); vite Milano %s m2" % (J["vite_cm"][-1], J["vite_cm"][0], J["vite_mi_m2"][-1]))
    print("Milano %d° su %d comuni del riso; comuni con vite %d; superficie Milano %d ha" % (posto, len(ordine), len(vite_com), milano_ha))
    print("ISTAT riso provincia 2010 %s, 2013 %s, 2025 %s" % (istat["riso_ha"][0], istat["riso_ha"][3], istat["riso_ha"][-1]))
    print("vigna:", vigna_out)
    print("quartieri del riso:", J["riso_quartieri"][:6])
    for n in os.listdir(OUT):
        print(n, os.path.getsize(os.path.join(OUT, n)), "byte")


if __name__ == "__main__":
    main()
