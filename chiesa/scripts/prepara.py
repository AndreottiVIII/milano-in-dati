# -*- coding: utf-8 -*-
"""prepara.py - fa i dati e la pagina «Milano e la Chiesa» (Milano in dati, /chiesa/).

Uso:  python -I -X utf8 chiesa/scripts/prepara.py
Scrive:
  bozze-grafici/chiesa-v2/data/*.json  solo dati con licenza libera (si possono scaricare)
  bozze-grafici/chiesa-v2/index.html   dal modello chiesa/scripts/modello.html
I numeri della diocesi e dell'Annuario pontificio si possono SOLO CITARE: finiscono scritti nella pagina,
mai in un file di dati. Fonti, metodo e limiti: chiesa/NOTE.md. Legge solo file già sul PC; si può rilanciare."""
import collections, csv, json, math, os, re, sys
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")
QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(os.path.dirname(QUI))
F = os.path.join(RADICE, "_idee", "fonti_2026-12-22")
C = os.path.join(F, "chiesa")
D = os.path.join(C, "dati")
U = os.path.join(C, "raw", "uaar")
OUT = os.path.join(RADICE, "bozze-grafici", "chiesa-v2")
ANNI_IRC = ["2018/19", "2019/20", "2020/21", "2021/22", "2022/23", "2023/24", "2024/25"]
ANNI_PRETI = [1950, 1970, 1980, 1990, 2000, 2009, 2016, 2023]   # anni dell'Annuario disegnati (circa uno per decennio)
ZONE = ["I Milano", "II Varese", "III Lecco", "IV Rho", "V Monza", "VI Melegnano", "VII Sesto"]


def leggi(p, sep=","):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader((l for l in f if not l.startswith("#")), delimiter=sep))


def scrivi(nome, dati):
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    p = os.path.join(OUT, "data", nome)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, separators=(",", ":"))
    n = os.path.getsize(p)
    assert n < 2_000_000, "file sopra i 2 MB: " + p
    print("scritto data/%s %d KB" % (nome, n // 1024 + 1))


def it(v, d=0):
    s = f"{v:,.{d}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


# ---------------- ora di religione (MIM via UAAR, CC BY 4.0) ----------------
def irc():
    citta = collections.defaultdict(dict)
    milano = []
    for r in leggi(os.path.join(D, "irc_citta_anno.csv")):
        citta[r["comune"]][r["anno"]] = float(r["pct"])
        if r["comune"] == "Milano":
            milano.append([r["anno"], int(r["alunni"]), int(r["non_religione"]), float(r["pct"])])
    ordine = collections.defaultdict(dict)
    for r in leggi(os.path.join(D, "irc_milano_ordine.csv")):
        ordine[r["ordine"]][r["anno"]] = float(r["pct"])
    # Italia (sole statali) e provincia senza Milano: dai file grezzi del 2024/25
    statali = {}
    for f in ("SCUANAGRAFESTAT20212220220831.csv", "SCUANAGRAFESTAT20232420230901.csv"):
        for r in csv.DictReader(open(os.path.join(U, f), encoding="utf-8", errors="replace")):
            statali[r["CODICESCUOLA"]] = (r["CODICECOMUNESCUOLA"], r["PROVINCIA"])
    paritarie = set()
    for f in ("SCUANAGRAFEPAR20212220220831.csv", "SCUANAGRAFEPAR20232420230901.csv"):
        paritarie.update(r["CODICESCUOLA"] for r in csv.DictReader(open(os.path.join(U, f), encoding="utf-8", errors="replace")))
    ws = openpyxl.load_workbook(os.path.join(U, "Alunni_che_frequentano_Rel_Catt_2024-25.xlsx"), read_only=True).worksheets[0]
    somme = {"italia": [0, 0], "hinterland": [0, 0]}
    for k, r in enumerate(ws.iter_rows(values_only=True)):
        if k < 2 or not r[1]:
            continue
        try:
            t, i = int(str(r[2]).strip()), int(str(r[3]).strip())
        except ValueError:
            continue
        if t <= 0 or i > t:
            continue
        cod = str(r[1]).strip()
        an = statali.get(cod)
        # Italia: tutte le statali, anche quelle non ancora in anagrafe (le paritarie hanno «1» al terzo posto del codice)
        chiavi = ["italia"] if cod not in paritarie and cod[2] != "1" else []
        if an and an[1] == "MILANO" and an[0] != "F205":
            chiavi.append("hinterland")
        for c in chiavi:
            somme[c][0] += t
            somme[c][1] += t - i
    quart = {str(int(float(r["id_nil"]))): [float(r["pct"]), int(r["alunni"])]
             for r in leggi(os.path.join(D, "irc_milano_quartieri.csv"))}
    return {"citta": citta, "milano": milano, "ordine": ordine, "quartieri": quart,
            "italia_statali_2425": round(100 * somme["italia"][1] / somme["italia"][0], 1),
            "hinterland_2425": round(100 * somme["hinterland"][1] / somme["hinterland"][0], 1)}


# ---------------- pratica religiosa (ISTAT, CC BY 4.0) ----------------
def pratica():
    pr = collections.defaultdict(list)
    for r in leggi(os.path.join(D, "pratica_religiosa.csv")):
        nome = "Grandi città italiane" if r["territorio"].startswith("Grandi citt") else r["territorio"]
        pr[nome].append([int(r["anno"]), float(r["ogni_settimana_pct"]), float(r["mai_pct"])])
    return {k: sorted(v) for k, v in pr.items()}


# ---------------- matrimoni (Comune di Milano CC BY, ISTAT CC BY 4.0) ----------------
def matrimoni():
    mm = collections.defaultdict(dict)
    for r in leggi(os.path.join(RADICE, "matrimoni", "pulito", "rito_milano_1948_2024.csv"), ";"):
        mm[int(r["anno"])][r["rito"]] = int(float(r["n_usato"]))
    mi = [[a, v["religioso"], v["civile"], round(100 * v["religioso"] / (v["religioso"] + v["civile"]), 1)]
          for a, v in sorted(mm.items()) if "religioso" in v and "civile" in v]
    ita = [[int(r["anno"]), round(100 - float(r["quota_civili_pct"]), 1)]
           for r in leggi(os.path.join(RADICE, "matrimoni", "pulito", "istat_italia_rito_1930_2024.csv"), ";")
           if int(r["anno"]) >= mi[0][0] and r["quota_civili_pct"]]
    return {"milano": mi, "italia": ita}


# ---------------- otto per mille (MEF, CC BY 3.0 IT) ----------------
def ottoxmille():
    reg = collections.defaultdict(list)
    for r in leggi(os.path.join(D, "8xmille_regioni.csv")):
        nome = r["regione"]
        if nome == "Non indicata":
            continue
        nome = {"TOTALE": "Italia", "Emilia Romagna": "Emilia-Romagna", "Friuli Venezia Giulia": "Friuli-Venezia Giulia",
                "Trentino Alto Adige (P.A. Bolzano)": "Bolzano", "Trentino Alto Adige (P.A. Trento)": "Trento"}.get(nome, nome)
        reg[nome].append([int(r["anno_redditi"]), float(r["pct_cattolica_su_scelte"]),
                          int(r["chiesa_cattolica"]), int(r["contribuenti"])])
    return {k: sorted(v) for k, v in reg.items()}


# ---------------- quartieri (Comune di Milano) e luoghi di culto (OpenStreetMap, ODbL) ----------------
def mappa_e_culto():
    g = json.load(open(os.path.join(RADICE, "docs", "scuole", "data", "nil.geojson"), encoding="utf-8"))

    def anelli(geom):
        if geom["type"] == "Polygon":
            return geom["coordinates"]
        return [r for p in geom["coordinates"] for r in p]

    xs = [x for f in g["features"] for r in anelli(f["geometry"]) for x, y in r]
    ys = [y for f in g["features"] for r in anelli(f["geometry"]) for x, y in r]
    k = math.cos(math.radians(45.46))
    W = 343.0
    sc = W / ((max(xs) - min(xs)) * k)
    H = (max(ys) - min(ys)) * sc

    def pr(x, y):
        return (round((x - min(xs)) * k * sc, 1), round((max(ys) - y) * sc, 1))

    quart = []
    for f in g["features"]:
        d = ""
        tutti = []
        for r in anelli(f["geometry"]):
            pts = []
            for x, y in r:
                p = pr(x, y)
                if not pts or abs(p[0] - pts[-1][0]) + abs(p[1] - pts[-1][1]) >= 1.2:
                    pts.append(p)
            if len(pts) >= 3:
                d += "M" + "L".join("%g,%g" % p for p in pts) + "Z"
                tutti.append(pts)
        # centro: baricentro dell'anello più grande
        def area_centro(p):
            a = cx = cy = 0
            for i in range(len(p)):
                x0, y0 = p[i - 1]
                x1, y1 = p[i]
                q = x0 * y1 - x1 * y0
                a += q
                cx += (x0 + x1) * q
                cy += (y0 + y1) * q
            return (abs(a), round(cx / (3 * a), 1), round(cy / (3 * a), 1)) if a else (0, *p[0])
        grande = max(area_centro(p) for p in tutti)
        quart.append([str(int(f["properties"]["i"])), f["properties"]["n"], d, grande[1], grande[2]])
    mappa = {"fonte": "Comune di Milano, Nuclei di identità locale (CC BY), semplificati", "w": W, "h": round(H, 1), "q": quart}
    punti = []
    for r in leggi(os.path.join(D, "culto_osm.csv")):
        x, y = pr(float(r["lon"]), float(r["lat"]))
        punti.append([r["gruppo"], x, y, r["nome"], r["quartiere"]])
    return mappa, punti


# ---------------- numeri SOLO DA CITARE (diocesi, Annuario pontificio) ----------------
def citati():
    B = collections.defaultdict(dict)
    righe = csv.reader(l for l in open(os.path.join(D, "bilancio_missione_trascritto.csv"), encoding="utf-8")
                       if not l.startswith("#"))
    for r in righe:
        if r[0] != "voce":
            B[r[0], int(r[1])][r[2]] = float(r[3])
    zone = [{"z": z, "ab": round(B["abitanti", 2025][z] / B["parrocchie", 2025][z]),
             "o22": B["offerta_per_abitante_euro", 2022][z], "o24": B["offerta_per_abitante_euro", 2024][z]} for z in ZONE]
    testo = open(os.path.join(C, "raw", "diocesi", "BdM_2026.txt"), encoding="utf-8", errors="replace").read()
    eta_media = float(re.search(r"Et. media:\s*(\d+,\d)", testo).group(1).replace(",", "."))
    eta = [[k, int(v)] for k, v in B["preti_eta", 2025].items()]
    assert sum(v for _, v in eta) == B["preti", 2025]["Diocesi"]
    t = open(os.path.join(F, "raw", "diocesi", "dmila.html"), encoding="utf-8", errors="replace").read()
    R = {}
    for m in re.finditer(r"<tr[^>]*>(.*?)</tr>", t[t.find("Statistics"):], re.S):
        v = [re.sub(r"<[^>]+>", "", x.split(">", 1)[1] if ">" in x else x).strip().replace(",", "")
             for x in re.split(r"<td", m.group(1))[1:]]
        if v and re.fullmatch(r"(19|20)\d\d", v[0]) and len(v) >= 12:
            R[int(v[0])] = v
    preti = [[a, int(R[a][4])] for a in ANNI_PRETI]
    assert max(int(R[a][4]) for a in R if R[a][4].isdigit()) == dict(preti)[1970]
    return {"zone": zone, "eta": eta, "etaMedia": eta_media, "preti": preti,
            "suore": [int(R[1970][10]), int(R[2023][10])],
            "parrocchieMi": int(B["parrocchie", 2025]["I Milano"]), "abitantiMi": int(B["abitanti", 2025]["I Milano"]),
            "pretiMi": [int(B["preti", 2023]["I Milano"]), int(B["preti", 2025]["I Milano"])]}


# ---------------- numeri in alto e testo senza JavaScript ----------------
def statico(I, P, M, X, culto, CIT):
    mi = I["milano"][-1]
    lo = {r[0]: r for r in P["Lombardia"]}
    mat = {r[0]: r for r in M["milano"]}
    ita = dict(M["italia"])
    xlo = X["Lombardia"]
    eta = dict(CIT["eta"])
    preti = dict(CIT["preti"])
    altre = [p for p in culto if p[0] not in ("cattolica", "cristiana, confessione non indicata")]
    voci = [
        ("t-eta", it(CIT["etaMedia"], 1) + " anni", "l’età media dei preti della diocesi nel 2025; %d hanno più di 75 anni" % eta["oltre 75"]),
        ("t-preti", it(preti[2023]), "i preti diocesani nel 2023 nella diocesi di Milano; erano %s nel 1970" % it(preti[1970])),
        ("t-mappa", "%d%%" % round(mi[3]), "degli alunni delle scuole statali di Milano non fa l’ora di religione; in Italia il %d%%" % round(I["italia_statali_2425"])),
        ("t-messa", "%d%%" % round(lo[2025][1]), "dei lombardi va ogni settimana in un luogo di culto; nel 2001 il %d%%" % round(lo[2001][1])),
        ("t-nozze", "%d%%" % round(mat[2024][3]), "dei matrimoni a Milano in chiesa nel 2024; in Italia il %d%%" % round(ita[2024])),
        ("t-8x", "%d%%" % round(xlo[-1][1]), "delle firme dell’otto per mille in Lombardia va alla Chiesa cattolica; nel 2004 il %d%%" % round(xlo[0][1])),
        ("t-zone", "%d €" % round(CIT["zone"][0]["o24"]), "di offerte a testa alle parrocchie di Milano nel 2024: ultima delle sette zone della diocesi"),
        ("t-fedi", str(len(altre)), "luoghi di culto di altre fedi mappati a Milano, in %d quartieri su 88: almeno" % len({p[4] for p in altre}))]
    return ('<div class="statico"><ul>' + "".join('<li><a href="#%s"><strong>%s</strong> %s.</a></li>' % v for v in voci)
            + "</ul></div>")


def main():
    I, P, M, X = irc(), pratica(), matrimoni(), ottoxmille()
    mappa, culto = mappa_e_culto()
    CIT = citati()
    scrivi("chiesa.json", {
        "licenze": {
            "irc": "Ministero dell’Istruzione e del Merito, dati raccolti da UAAR (2018/19-2020/21 con onData), CC BY 4.0",
            "pratica": "ISTAT, Aspetti della vita quotidiana, CC BY 4.0",
            "matrimoni": "Comune di Milano (CC BY) e ISTAT (CC BY 4.0)",
            "ottoxmille": "MEF - Dipartimento delle Finanze, CC BY 3.0 IT"},
        "irc": I, "pratica": P, "matrimoni": M, "ottoxmille": X})
    scrivi("quartieri.json", mappa)
    scrivi("luoghi_di_culto_osm.json", {"fonte": "© i contributori di OpenStreetMap, licenza ODbL; estratto del 29/10/2026. È un minimo, non un censimento.",
                                        "colonne": ["gruppo", "x", "y", "nome", "quartiere"], "punti": culto})
    h = open(os.path.join(QUI, "modello.html"), encoding="utf-8").read()
    h = h.replace("<!--STATICO-->", statico(I, P, M, X, culto, CIT))
    h = h.replace("/*CITATI*/null", json.dumps(CIT, ensure_ascii=False, separators=(",", ":")))
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n").write(h)
    print("scritta index.html %d KB" % (os.path.getsize(os.path.join(OUT, "index.html")) // 1024 + 1))

    # riscontri
    pl = P["Lombardia"]
    sorp = next(a for i, (a, s, m) in enumerate(pl) if all(x[2] > x[1] for x in pl[i:]))
    mat = M["milano"]
    sm = next(r[0] for i, r in enumerate(mat) if all(x[3] < 50 for x in mat[i:]))
    ita = M["italia"]
    si = next(r[0] for i, r in enumerate(ita) if all(x[1] < 50 for x in ita[i:]))
    print("Italia statali", I["italia_statali_2425"], "| provincia senza Milano", I["hinterland_2425"])
    print("sorpasso dei «mai» in Lombardia:", sorp, "| più nozze civili a Milano dal", sm, "| in Italia dal", si)
    print("8xmille Lombardia", X["Lombardia"][0], X["Lombardia"][-1])
    print("zone", CIT["zone"])
    print("preti", CIT["preti"], "suore", CIT["suore"], "età media", CIT["etaMedia"])


if __name__ == "__main__":
    main()
