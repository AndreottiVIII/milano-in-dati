"""Le auto dei lombardi - passo 2: dai conteggi per comune ai numeri della pagina (docs/auto/data/lombardia.json).

Fonti (tutte gia' sul PC):
  - auto/pulito/regione/agg_*.csv e anni_*.csv: Regione Lombardia, Parco Veicoli Circolanti 2012-2017 (passo 1: regione_aggrega.py);
  - auto/raw/aci/: ACI Autoritratto 2019-2025, foglio "Comune_categoria" (auto per comune al 31 dicembre), CC BY 4.0;
  - auto/raw/regione_posas/posas_lombardia_comuni.csv: popolazione al 1 gennaio per comune 2010-2023
    (Regione Lombardia / PoliS-Lombardia su dati ISTAT, https://www.dati.lombardia.it/d/we6w-kh92, CC0 1.0);
  - hinterland/raw/posas/POSAS_<anno>_it_Comuni.zip: ISTAT, popolazione al 1 gennaio 2020-2026 (CC BY 4.0).

Metodo:
  - tre aree: Milano (015146), resto della citta' metropolitana di Milano (provincia 015 senza Milano), resto della Lombardia;
    i veicoli con provincia "000" (sconosciuta) sono scartati;
  - eta', potenza e carburante: solo auto a USO PROPRIO (si toglie il noleggio, con e senza conducente);
  - auto per 1.000 abitanti: tutte le auto, come fa ACI. Abitanti alla data dell'edizione: interpolati tra due 1 gennaio;
    per ACI (31 dicembre) abitanti al 1 gennaio dopo;
  - eta' media: solo auto con anno di immatricolazione noto. Eta' mediana: le auto senza anno (quasi tutte vecchie:
    senza classe Euro e poco potenti) sono messe in cima, tra le piu' vecchie;
  - classifiche: solo comuni con almeno SOGLIA auto a uso proprio; esclusi i comuni "sede di flotte" (vedi FLOTTE);
  - le due fonti non si saldano: la Regione conta piu' auto di ACI (archivio della Motorizzazione contro registro PRA);
    i numeri restano in due serie separate.
Controlli: i totali per area sommano la Lombardia; i totali ACI di Milano e della Lombardia tornano con la pagina.
Uso: python -I -X utf8 <percorso assoluto>/auto/scripts/regione_build.py
"""
import csv
import io
import json
import os
import re
import sys
import unicodedata
import zipfile
from collections import defaultdict

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
AUTO = os.path.dirname(HERE)
ROOT = os.path.dirname(AUTO)
sys.path.insert(0, HERE)
import aci  # noqa: E402

PUL = os.path.join(AUTO, "pulito", "regione")
DOCS = os.path.join(ROOT, "docs", "auto", "data")
EDIZ = [("2012-10", 2012 + 9.5 / 12, "ott 2012"), ("2014-01", 2014 + 0.5 / 12, "gen 2014"), ("2014-10", 2014 + 9.5 / 12, "ott 2014"),
        ("2015-10", 2015 + 9.5 / 12, "ott 2015"), ("2016-10", 2016 + 9.5 / 12, "ott 2016"), ("2017-07", 2017 + 6.5 / 12, "lug 2017")]
LOMB = {12, 13, 14, 15, 16, 17, 18, 19, 20, 97, 98, 108}
SIGLA = {12: "VA", 13: "CO", 14: "SO", 15: "MI", 16: "BG", 17: "BS", 18: "PV", 19: "CR", 20: "MN", 97: "LC", 98: "LO", 108: "MB"}
SOGLIA = 2000          # auto a uso proprio minime per entrare in una classifica
SOGLIA_SCHEDA = 300    # auto minime per mostrare un comune nella ricerca
AVV = []


def area(cod):
    if cod == 15146:
        return "mi"
    if cod // 1000 == 15:
        return "hi"
    if cod // 1000 in LOMB:
        return "lo"
    return None


def nz(s):
    s = unicodedata.normalize("NFD", str(s).upper())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^A-Z0-9]", "", s)


# ---------------------------------------------------------------- popolazione
def pop_regione():
    d = pd.read_csv(os.path.join(AUTO, "raw", "regione_posas", "posas_lombardia_comuni.csv"), dtype=str)
    d.columns = ["anno", "cp", "sigla", "cod", "nome", "eta"] + list(d.columns[6:])
    num = lambda s: pd.to_numeric(s.str.replace(",", "", regex=False))   # alcune righe hanno la virgola delle migliaia
    d["tot"] = num(d["Femmine in totale"]) + num(d["Maschi in totale"])
    d["cod"] = d["cod"].astype(int)
    d["anno"] = d["anno"].astype(int)
    p = d.groupby(["cod", "anno"])["tot"].sum()
    nomi = d.sort_values("anno").groupby("cod")["nome"].last()
    return {k: int(v) for k, v in p.items()}, nomi.to_dict()


def pop_istat(anno):
    z = zipfile.ZipFile(os.path.join(ROOT, "hinterland", "raw", "posas", "POSAS_%d_it_Comuni.zip" % anno))
    txt = z.read(z.namelist()[0]).decode("utf-8-sig", "replace")
    rd = csv.reader(io.StringIO(txt), delimiter=";")
    next(rd)
    next(rd)
    out, nomi = {}, {}
    for r in rd:
        if len(r) < 6 or r[2].strip() != "999":
            continue
        c = int(r[0])
        if c // 1000 in LOMB:
            out[c] = int(r[-1])   # ultima colonna = totale (i file 2019-2026 hanno colonne diverse)
            nomi[c] = r[1]
    return out, nomi


def interp(P, cod, t):
    """abitanti alla data t (anni decimali) tra due 1 gennaio"""
    a = int(t)
    p0, p1 = P.get((cod, a)), P.get((cod, a + 1))
    if p0 is None or p1 is None:
        return p0 or p1
    return p0 + (p1 - p0) * (t - a)


# ---------------------------------------------------------------- Regione
def leggi_ediz(ed):
    t = pd.read_csv(os.path.join(PUL, "agg_%s.csv" % ed), sep=";", dtype={"prov": str, "com": str})
    h = pd.read_csv(os.path.join(PUL, "anni_%s.csv" % ed), sep=";", dtype={"prov": str, "com": str})
    for x in (t, h):   # codici non numerici (es. "XX1"): comune sconosciuto, scartato come la provincia "000"
        x["cod"] = (pd.to_numeric(x["prov"], errors="coerce") * 1000 + pd.to_numeric(x["com"], errors="coerce")).fillna(-1).astype(int)
    return t, h


def mediana_eta(h, ref):
    """h: DataFrame (anno, n). Anni mancanti (-1) messi tra i piu' vecchi."""
    tot = h["n"].sum()
    if tot == 0:
        return None
    k = h[h["anno"] >= 0].sort_values("anno", ascending=False)
    cum = 0
    for a, n in zip(k["anno"], k["n"]):
        cum += n
        if cum >= tot / 2:
            return round(ref - (a + 0.5), 1)
    return None   # piu' di meta' senza anno


def misure(s):
    """s: somma delle colonne di agg (uso proprio)"""
    n = s["n"]
    return {"n": int(n), "kw": round(s["kw_s"] / s["kw_n"], 1) if s["kw_n"] else None,
            "eta": round(s["eta_s"] / s["eta_n"], 2) if s["eta_n"] else None,
            "g": round(100 * s["a_g"] / n, 2) if n else None, "ie": round(100 * (s["a_ibr"] + s["a_ele"]) / n, 3) if n else None,
            "gas": round(100 * s["a_gas"] / n, 2) if n else None, "k130": round(100 * s["kw130"] / s["kw_n"], 2) if s["kw_n"] else None,
            "e15": round(100 * s["eta15"] / s["eta_n"], 1) if s["eta_n"] else None,
            "senza_anno": round(100 * (1 - s["eta_n"] / n), 1) if n else None}


MIS = ["n", "kw_n", "kw_s", "kw130", "eta_n", "eta_s", "eta15", "a_b", "a_g", "a_gas", "a_ibr", "a_ele", "a_alt", "e03", "ena"]


# ---------------------------------------------------------------- ACI per comune
# nomi ACI abbreviati o di comuni fusi -> codice ISTAT del comune (di oggi); controllati a mano sui file POSAS
ALIAS = {nz(k): v for k, v in {
    "S.BARTOLOMEO VAL CAVARGNA": 13204, "CORTE DE' CORTESI CIGNONE": 19032, "GRUMELLO CREMONESE UNITI": 19051,
    "CASTIGLIONE STIVIERE": 20017, "SAN GIORGIO BIGARELLO": 20057, "MONTEBELLO BATTAGLIA": 18095,
    "S.MARGHERITA DI STAFFORA": 18142, "TORRE BERETTI CASTELLARO": 18156, "MACCAGNO PINO VEDDASCA": 12142,
    "PUEGNAGO DEL GARDA": 17158, "BREGANO": 12144, "MALGESSO": 12144, "BARDELLO MALGESSO BRE.": 12144,
    "ALBAREDO ARNABOLDI": 18026}.items()}
def aci_comuni(anno, nomi_istat):
    """{cod ISTAT: auto} per i comuni lombardi; abbinamento per nome dentro la provincia"""
    f = aci.fogli_anno(anno, "pv", ["comune categoria"])["comune categoria"]
    head = [h.strip().lower() for h in f[1]]
    ip, ic, ia = head.index("provincia"), head.index("comune"), head.index("autovetture")
    ir = head.index("regione")
    idx = defaultdict(dict)
    for c, n in nomi_istat.items():
        idx[c // 1000][nz(n)] = c
    PROVN = {"VARESE": 12, "COMO": 13, "SONDRIO": 14, "MILANO": 15, "BERGAMO": 16, "BRESCIA": 17, "PAVIA": 18, "CREMONA": 19,
             "MANTOVA": 20, "LECCO": 97, "LODI": 98, "MONZA E DELLA BRIANZA": 108, "MONZA E BRIANZA": 108, "MONZA BRIANZA": 108}
    out, reg, prov, mancati, tot_lomb, nondef = {}, "", "", [], 0, 0
    for r in f[2:]:
        r = list(r) + [""] * (len(head) - len(r))
        if r[ir].strip():
            reg = r[ir].strip().upper()
        if r[ip].strip():
            prov = r[ip].strip().upper()
        if reg != "LOMBARDIA" or not r[ic].strip():
            continue
        nome = r[ic].strip()
        if nome.upper().startswith("TOTALE") or nome.upper().startswith("NON "):
            continue
        p = PROVN.get(prov)
        a = int(aci.num(r[ia]))
        tot_lomb += a
        c = idx.get(p, {}).get(nz(nome)) or ALIAS.get(nz(nome))
        if c is None and nz(nome).startswith("ZZNONDEFINITO"):
            nondef += a   # comune non definito: conta nel totale lombardo, non in un'area
            continue
        if c is None:
            # varianti di grafia (accenti scritti con apostrofo, "San" abbreviato...)
            k = nz(nome)
            cand = [v for kk, v in idx.get(p, {}).items() if kk.startswith(k) or k.startswith(kk)]
            c = cand[0] if len(cand) == 1 else None
        if c is None:
            mancati.append((prov, nome, a))
            continue
        out[c] = out.get(c, 0) + a
    return out, mancati, tot_lomb, nondef


def main():
    PR, NOMI_R = pop_regione()
    PI, NOMI = {}, {}
    for a in range(2020, 2027):
        p, n = pop_istat(a)
        for c, v in p.items():
            PI[(c, a)] = v
        NOMI.update(n)
    for c, n in NOMI_R.items():
        NOMI.setdefault(c, n.title())
    # controllo: popolazione Regione 2020-2023 contro ISTAT
    for a in (2020, 2023):
        r, i = PR.get((15146, a)), PI.get((15146, a))
        print("controllo abitanti Milano 1/1/%d: Regione %s, ISTAT %s" % (a, r, i))

    # ---------------- Regione: aree
    serie = {k: [] for k in ("mi", "hi", "lo", "lom")}
    com = defaultdict(dict)     # cod -> ed -> misure
    for ed, ref, lab in EDIZ:
        t, h = leggi_ediz(ed)
        t["area"] = t["cod"].map(area)
        h["area"] = h["cod"].map(area)
        t = t[t["area"].notna()]
        h = h[h["area"].notna()]
        prop = t[t["uso"] == "0"]
        hp = h[h["uso"] == "0"]
        tot_lomb = int(t["n"].sum())
        somma_aree = 0
        for a in ("mi", "hi", "lo", "lom"):
            sel = prop if a == "lom" else prop[prop["area"] == a]
            m = misure(sel[MIS].sum())
            hh = hp if a == "lom" else hp[hp["area"] == a]
            m["med"] = mediana_eta(hh.groupby("anno")["n"].sum().reset_index(), ref)
            tutte = int((t if a == "lom" else t[t["area"] == a])["n"].sum())
            codici = set((t if a == "lom" else t[t["area"] == a])["cod"])
            ab = sum(interp(PR, c, ref) or 0 for c in codici)
            m["tutte"] = tutte
            m["ab"] = int(round(ab))
            m["p1000"] = round(tutte / ab * 1000, 1)
            m["ed"] = ed
            m["lab"] = lab
            m["t"] = round(ref, 3)
            serie[a].append(m)
            if a != "lom":
                somma_aree += tutte
        assert somma_aree == tot_lomb, (ed, somma_aree, tot_lomb)
        # comuni
        gp = prop.groupby("cod")[MIS].sum()
        ga = t.groupby("cod")["n"].sum()
        hg = hp.groupby(["cod", "anno"])["n"].sum()
        for c, s in gp.iterrows():
            m = misure(s)
            m["med"] = mediana_eta(hg.loc[c].reset_index(), ref) if c in hg.index.get_level_values(0) else None
            m["tutte"] = int(ga.get(c, 0))
            ab = interp(PR, c, ref)
            m["p1000"] = round(m["tutte"] / ab * 1000, 1) if ab else None
            com[c][ed] = m
        print(ed, "auto Lombardia", tot_lomb, "codici senza abitanti:", sum(1 for c in gp.index if interp(PR, c, ref) is None))

    # ---------------- ACI 2019-2025
    aci_s = {k: [] for k in ("mi", "hi", "lo", "lom")}
    aci_com = defaultdict(dict)
    for an in range(2019, 2026):
        nomi_an = pop_istat(an + 1)[1]
        A, manc, totl, nondef = aci_comuni(an, nomi_an)
        if manc:
            AVV.append("ACI %d: %d comuni non abbinati (%d auto): %s" % (an, len(manc), sum(x[2] for x in manc), manc[:5]))
        assert sum(A.values()) + sum(x[2] for x in manc) + nondef == totl
        senza_ab = [c for c in A if (c, an + 1) not in PI]
        if senza_ab:
            AVV.append("ACI %d: comuni senza abitanti %s" % (an, senza_ab))
        for a in ("mi", "hi", "lo", "lom"):
            cs = [c for c in A if a == "lom" or area(c) == a]
            au = sum(A[c] for c in cs)
            ab = sum(PI.get((c, an + 1), 0) for c in cs)
            aci_s[a].append({"a": an, "auto": au, "ab": ab, "p1000": round(au / ab * 1000, 1)})
        for c, v in A.items():
            ab = PI.get((c, an + 1))
            aci_com[c][an] = (v, ab)
        print("ACI", an, "Lombardia", totl, "Milano", A.get(15146), "non abbinati", len(manc))

    # ---------------- comuni sede di flotte
    # Regione luglio 2017 contro ACI fine 2019, stesso comune: se la Regione conta molte piu' auto, il comune ospita
    # flotte (aziende, leasing) che ACI non attribuisce li'. Oppure auto per abitante altissime.
    rap = {}
    for c, eds in com.items():
        m = eds.get("2017-07")
        if not m or c not in aci_com or 2019 not in aci_com[c]:
            continue
        r = m["tutte"] / aci_com[c][2019][0] if aci_com[c][2019][0] else None
        rap[c] = r
    lom_r = serie["lom"][-1]["tutte"] / aci_s["lom"][0]["auto"]
    mi_r = serie["mi"][-1]["tutte"] / aci_s["mi"][0]["auto"]
    print("rapporto Regione lug2017 / ACI 2019: Lombardia %.3f, Milano %.3f" % (lom_r, mi_r))
    big = sorted(((r, c) for c, r in rap.items() if com[c]["2017-07"]["n"] >= SOGLIA), reverse=True)[:25]
    for r, c in big:
        m = com[c]["2017-07"]
        print("  %-28s %5.2f  auto %6d  p1000 %s  kw %s" % (NOMI.get(c), r, m["tutte"], m["p1000"], m["kw"]))
    json.dump({"serie": serie, "aci": aci_s, "rap": {str(k): v for k, v in rap.items()}}, open(os.path.join(PUL, "_diag.json"), "w"))
    return PR, PI, NOMI, serie, com, aci_s, aci_com, rap


# ---------------------------------------------------------------- uscita per la pagina
FLOTTE_RAP = 1.3     # la Regione conta almeno il 30% di auto in piu' di ACI nello stesso comune
FLOTTE_P1000 = 900   # oppure piu' di 900 auto ogni 1.000 abitanti nel file regionale
INCOMPLETI_RAP = 0.85  # la Regione conta molte meno auto di ACI: codici divisi da una fusione di comuni


def stato(c, com, rap):
    m = com.get(c, {}).get("2017-07")
    if not m or m["p1000"] is None or c not in rap or rap[c] is None or rap[c] < INCOMPLETI_RAP:
        return "i"
    if rap[c] >= FLOTTE_RAP or m["p1000"] >= FLOTTE_P1000:
        return "f"
    return ""


def uscita(PR, PI, NOMI, serie, com, aci_s, aci_com, rap):
    E = "2017-07"
    eds = [e for e, _, _ in EDIZ]
    J = {"nota": "Auto dei comuni lombardi. Regione Lombardia, Parco Veicoli Circolanti 2012-2017 (eta', potenza, carburante: "
                 "auto a uso proprio); ACI Autoritratto 2019-2025 (auto al 31 dicembre); abitanti ISTAT. Solo aggregati per comune.",
         "ed": [{"k": e, "lab": l, "t": round(t, 3)} for e, t, l in EDIZ],
         "soglia": SOGLIA, "flotte_rap": FLOTTE_RAP, "flotte_p1000": FLOTTE_P1000}
    J["aree"] = {a: {k: [m[k] for m in serie[a]] for k in ("eta", "kw", "g", "ie", "gas", "k130", "p1000", "n", "tutte", "ab", "senza_anno")}
                 for a in serie}
    J["aci"] = {"anni": list(range(2019, 2026))}
    for a in aci_s:
        J["aci"][a] = {k: [m[k] for m in aci_s[a]] for k in ("auto", "ab", "p1000")}
    J["confronto"] = {a: {"regione_2017": serie[a][-1]["tutte"], "aci_2019": aci_s[a][0]["auto"],
                          "pct": round((serie[a][-1]["tutte"] / aci_s[a][0]["auto"] - 1) * 100, 1)} for a in ("mi", "lom")}
    # classifiche (luglio 2017)
    ok = [(c, e[E]) for c, e in com.items() if E in e and area(c) and e[E]["n"] >= SOGLIA]
    buoni = [(c, m) for c, m in ok if stato(c, com, rap) == ""]
    J["n_classificati"] = len(buoni)

    def primo_anno(c, soglia=1.0):
        for e, _, l in EDIZ:
            m = com[c].get(e)
            if m and m["n"] >= SOGLIA and m["ie"] is not None and m["ie"] >= soglia:
                return l
        return None

    def riga(c, m, k):
        r = {"c": "%06d" % c, "nome": NOMI.get(c, str(c)), "pr": SIGLA[c // 1000], "v": m[k], "n": m["n"]}
        if k == "ie":
            r["primo"] = primo_anno(c)
        return r
    J["rank"] = {}
    for k in ("kw", "eta", "ie"):
        J["rank"][k] = [riga(c, m, k) for c, m in sorted(buoni, key=lambda x: -x[1][k])[:10]]
        J["rank"][k + "_fondo"] = [riga(c, m, k) for c, m in sorted(buoni, key=lambda x: x[1][k])[:3]]
    J["rank"]["milano_pos"] = {k: 1 + sum(1 for c, m in buoni if m[k] > com[15146][E][k]) for k in ("kw", "eta", "ie")}
    J["flotte"] = [{"c": "%06d" % c, "nome": NOMI.get(c), "pr": SIGLA[c // 1000], "n": m["tutte"], "p1000": round(m["p1000"]),
                    "rap": round(rap[c], 2), "kw": m["kw"], "eta": m["eta"], "ie": m["ie"]}
                   for c, m in sorted(ok, key=lambda x: -x[1]["n"]) if stato(c, com, rap) == "f"]
    J["incompleti"] = sorted(NOMI.get(c, str(c)) for c, m in ok if stato(c, com, rap) == "i")
    # quante volte Milano supera / la soglia dell'1% di ibride ed elettriche
    J["primo_1pct"] = {"Milano": primo_anno(15146),
                       "comuni": sum(1 for c, m in buoni if primo_anno(c)), "comuni_2012": sum(1 for c, m in buoni if primo_anno(c) == EDIZ[0][2])}
    # ACI 2025: comuni con meno auto per abitante di Milano (tutti i comuni)
    mi25 = aci_com[15146][2025][0] / aci_com[15146][2025][1] * 1000
    l25 = [(c, v[2025][0] / v[2025][1] * 1000) for c, v in aci_com.items() if 2025 in v and v[2025][1]]
    J["aci2025"] = {"n_comuni": len(l25), "meno_di_milano": [{"nome": NOMI.get(c), "pr": SIGLA[c // 1000], "p1000": round(p, 1)}
                                                             for c, p in sorted(l25, key=lambda x: x[1]) if p < mi25]}
    # schede dei comuni (codici e nomi di oggi, 1 gennaio 2026)
    oggi = pop_istat(2026)[1]
    C = {}
    for c in sorted(oggi):
        st = stato(c, com, rap) if c in com else "i"
        reg = None
        if c in com and st != "i" and com[c].get(E, {}).get("n", 0) >= SOGLIA_SCHEDA:
            reg = [[(com[c][e][k] if e in com[c] and com[c][e]["n"] >= SOGLIA_SCHEDA else None) for e in eds] for k in ("eta", "kw", "g", "ie", "p1000")]
            # eta', gasolio e ibride con due decimali come le aree (l'arrotondamento a una cifra lo fa la pagina); kW con uno
            reg = [[(round(x, (2, 1, 2, 2, 0)[k]) if k < 4 else round(x)) if x is not None else None for x in row] for k, row in enumerate(reg)]
        ac = [round(aci_com[c][a][0] / aci_com[c][a][1] * 1000) if c in aci_com and a in aci_com[c] and aci_com[c][a][1] else None
              for a in range(2019, 2026)]
        C["%06d" % c] = [oggi[c], SIGLA[c // 1000], st, reg, ac]
    J["com"] = C
    out = os.path.join(DOCS, "lombardia.json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(J, f, ensure_ascii=False, separators=(",", ":"))
    print("scritto", out, os.path.getsize(out), "byte")
    # controlli
    assert os.path.getsize(out) < 2_000_000
    assert abs(J["aci"]["mi"]["auto"][0] - 690914) == 0 and J["aci"]["mi"]["auto"][-1] == 706764, "Milano ACI non torna con la pagina"
    for e in range(len(EDIZ)):
        assert sum(J["aree"][a]["tutte"][e] for a in ("mi", "hi", "lo")) == J["aree"]["lom"]["tutte"][e]
    return J


if __name__ == "__main__":
    J = uscita(*main())
    print(json.dumps({k: J[k] for k in ("confronto", "rank", "flotte", "incompleti", "primo_1pct", "aci2025", "n_classificati")}, ensure_ascii=False, indent=0)[:6000])
    for a in AVV:
        print("AVVISO", a)
