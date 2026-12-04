"""Scuole private (paritarie): quota di iscritti per tipo di scuola, provincia di Milano contro le grandi province e l'Italia.

Uso (si puo' rilanciare, legge solo file locali, nessuna richiesta online):
  python -I -X utf8 scuole/scripts/private_istat.py

FONTE
  ISTAT, dataflow 52_1045 «Scuole» (struttura DCIS_SCUOLE1), scaricati il 2 dicembre 2026 in istat_scarico_2026-12/raw/,
  tavole «scuole, classi e alunni» per tipo di gestione (TYPE_SCHOOL_MANAGEMENT = ALL tutte, PUB pubbliche, PRI private):
    52_1045_DF_DCIS_SCUOLE1_2   infanzia
    52_1045_DF_DCIS_SCUOLE1_5   primaria
    52_1045_DF_DCIS_SCUOLE1_8   secondaria di I grado (medie)
    52_1045_DF_DCIS_SCUOLE1_11  secondaria di II grado (superiori), anche per tipo: LIC licei, TEC tecnici, VOC professionali
  Due file per tavola: __4terr_015146 (ITC45 Citta' metropolitana di Milano, ITC4 Lombardia, IT Italia) e
  __15terr_058091 (altre nove province: Torino, Genova, Bergamo, Brescia, Monza e Brianza, Bologna, Firenze, Roma, Napoli).
  Si usano solo DATA_TYPE=ENR (iscritti), SEX=T, CITIZENSHIP=TOTAL, SCHOOL_YEAR=ALL.
  Secondo file per il controllo: 52_1044_DF_DCIS_SCUOLE_2/5/8/11 (dataflow gemello, stesse tavole).
  Ministero (scuole/raw/miur, scaricati il 1 novembre 2026): ALUCORSOINDCLASTA/PAR (alunni per scuola, statali e paritarie)
  e SCUANAGRAFESTAT/PAR (anagrafe: provincia e comune di ogni scuola), anni scolastici 2015/16-2024/25.

METODO
  quota privata = iscritti PRI / iscritti ALL x 100, per territorio, tipo di scuola e anno. Mai somme tra livelli diversi:
  le superiori di tutti i tipi (TYPE_SCHOOL=ALL) sono una riga del file, non la somma di licei, tecnici e professionali.
  Peso della provincia sull'Italia = iscritti PRI ITC45 / iscritti PRI IT.
  Dove la riga PRI manca ma PUB = ALL, le private sono 0 (controllato); se manca anche quello, il valore resta vuoto.

CONTROLLI (lo script si ferma se non tornano)
  1) PUB + PRI = ALL per ogni tipo di scuola, territorio e anno (scarto 0).
  2) 52_1044 da' gli stessi iscritti di 52_1045 dove ci sono tutti e due.
  3) Anno: TIME_PERIOD N = anno scolastico (N-1)/N. Gli iscritti ISTAT della provincia, separati in pubbliche e private,
     si confrontano con il Ministero (scuole della provincia di Milano secondo l'anagrafe dello stesso anno) per l'anno
     scolastico che finisce in N e per quello che comincia in N: per le pubbliche il primo deve tornare meglio (entro l'1,5%),
     le private devono tornare con le paritarie entro il 2,5% (cambiano poco da un anno all'altro, l'anno non lo decidono).
     Cosi' si controlla anche che «privato» in ISTAT voglia dire «paritario» (il Ministero non ha le non paritarie).
     Si confronta dal 2019/20: prima l'anagrafe mette le scuole di Monza sotto la provincia di Milano in alcuni anni.
     Infanzia: ISTAT mette le scuole comunali tra le pubbliche (PUB_NSTA), il Ministero tra le paritarie; si controlla
     solo il 2024/25: paritarie del Ministero = private + comunali di ISTAT, entro il 3%.
     Superiori: ISTAT conta le scuole civiche del Comune di Milano (paritarie per il Ministero) tra le pubbliche
     (TYPE_SCHOOL_MANAGEMENT=PUB_NSTA). Si riconoscono nell'anagrafe del Ministero dal nome («civico», «civica», comune
     di Milano), si spostano tra le pubbliche e si controlla che siano quanto PUB_NSTA di ISTAT, entro il 2%.
  4) Superiori paritarie del solo comune di Milano nei file del Ministero = quelle della pagina (riepilogo.json).
Scrive docs/scuole/data/private_istat.json (piccolo).
"""
import csv, glob, json, os, pathlib

P = pathlib.Path(__file__).resolve().parents[2]
RAW = P / "istat_scarico_2026-12" / "raw"
MIUR = P / "scuole" / "raw" / "miur"
OUT = P / "docs" / "scuole" / "data" / "private_istat.json"
RIEP = P / "docs" / "scuole" / "data" / "riepilogo.json"

ORDINI = [  # chiave, nome, tavola, TYPE_SCHOOL, ordine nei file del Ministero
    ("infanzia", "Infanzia", "2", "ALL", None),
    ("primaria", "Primaria", "5", "ALL", "SCUOLA PRIMARIA"),
    ("medie", "Medie", "8", "ALL", "SCUOLA SECONDARIA I GRADO"),
    ("superiori", "Superiori, tutte", "11", "ALL", "SCUOLA SECONDARIA II GRADO"),
    ("licei", "Licei", "11", "LIC", None),
    ("tecnici", "Istituti tecnici", "11", "TEC", None),
    ("professionali", "Istituti professionali", "11", "VOC", None),
]
AREE = [("ITC45", "Milano"), ("IT108", "Monza e Brianza"), ("ITC47", "Brescia"), ("ITC46", "Bergamo"),
        ("ITE43", "Roma"), ("ITF33", "Napoli"), ("ITD55", "Bologna"), ("ITC11", "Torino"), ("ITC33", "Genova"),
        ("ITE14", "Firenze"), ("ITC4", "Lombardia"), ("IT", "Italia")]
ANNI = list(range(2015, 2026))  # TIME_PERIOD; anno scolastico = (N-1)/N


def leggi(prefisso, tav):
    d = {}
    for f in sorted(glob.glob(str(RAW / f"{prefisso}{tav}__*.csv"))):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["DATA_TYPE"] != "ENR" or r["SEX"] != "T" or r["CITIZENSHIP"] != "TOTAL" or r["SCHOOL_YEAR"] != "ALL":
                continue
            k = (r["REF_AREA"], r["TYPE_SCHOOL"], r["TYPE_SCHOOL_MANAGEMENT"], int(r["TIME_PERIOD"]))
            v = float(r["OBS_VALUE"])
            assert d.get(k, v) == v, ("valori diversi per la stessa chiave", f, k)
            d[k] = v
    assert d, ("nessun dato", prefisso, tav)
    return d


errori, note = [], []
dati = {}
for key, nome, tav, ts, _ in ORDINI:
    A = leggi("52_1045_DF_DCIS_SCUOLE1_", tav)
    B = leggi("52_1044_DF_DCIS_SCUOLE_", tav)
    n2 = 0
    for k, v in B.items():
        if k in A:
            n2 += 1
            if A[k] != v:
                errori.append(f"{key} {k}: 52_1045={A[k]} 52_1044={v}")
    if n2 == 0:
        errori.append(f"{key}: il secondo file non ha valori in comune")
    o = {"tutte": {}, "private": {}, "quota": {}}
    for a, _n in AREE:
        tt, pp, qq = [], [], []
        for n in ANNI:
            al, pu, pr = A.get((a, ts, "ALL", n)), A.get((a, ts, "PUB", n)), A.get((a, ts, "PRI", n))
            if pr is None and al is not None and pu == al:
                pr = 0.0
            if None not in (al, pu, pr) and pu + pr != al:
                errori.append(f"{key} {a} {n}: PUB {pu} + PRI {pr} != ALL {al}")
            if al is None or pr is None:
                tt.append(None); pp.append(None); qq.append(None)
            else:
                tt.append(int(al)); pp.append(int(pr)); qq.append(round(pr / al * 100, 2))
        o["tutte"][a], o["private"][a], o["quota"][a] = tt, pp, qq
    i0 = next(i for i, x in enumerate(o["quota"]["ITC45"]) if x is not None)
    o["primo"] = i0
    dati[key] = o
    note.append(f"{key}: 52_1044 controllato su {n2} valori")

# peso della provincia sull'Italia, ultimo anno
peso = {k: round(dati[k]["private"]["ITC45"][-1] / dati[k]["private"]["IT"][-1] * 100, 2) for k, *_ in ORDINI}

# ---- controllo dell'anno e del significato di «privato» con il Ministero ----
def provincia_scuole(inizio):
    """codice scuola -> (provincia, codice comune) dall'anagrafe statali e paritarie dell'anno scolastico che comincia in 'inizio'."""
    m = {}
    for tipo in ("STAT", "PAR"):
        fs = glob.glob(str(MIUR / f"SCUANAGRAFE{tipo}{inizio}{str(inizio + 1)[2:]}*.csv"))
        assert len(fs) == 1, ("anagrafe", tipo, inizio, fs)
        for r in csv.DictReader(open(fs[0], encoding="utf-8-sig")):
            m[r["CODICESCUOLA"]] = (r["PROVINCIA"], r["CODICECOMUNESCUOLA"], "CIVIC" in r["DENOMINAZIONESCUOLA"])
    return m

mim, comune_sec2, civiche = {}, {}, {}
for inizio in range(2019, 2025):
    ana = provincia_scuole(inizio)
    for tipo, gest in (("STA", "PUB"), ("PAR", "PRI")):
        fs = glob.glob(str(MIUR / f"ALUCORSOINDCLA{tipo}{inizio}{str(inizio + 1)[2:]}*.csv"))
        assert len(fs) == 1, (tipo, inizio, fs)
        senza = 0
        for r in csv.DictReader(open(fs[0], encoding="utf-8-sig")):
            c = r["CODICESCUOLA"]
            pr, com, civ = ana.get(c, (None, None, False))
            if pr is None:
                if c[:2] == "MI":
                    senza += 1
                continue
            if pr != "MILANO":
                continue
            al = int(r["ALUNNIMASCHI"] or 0) + int(r["ALUNNIFEMMINE"] or 0)
            k = (r["ORDINESCUOLA"], gest, inizio)
            mim[k] = mim.get(k, 0) + al
            if r["ORDINESCUOLA"] == "SCUOLA SECONDARIA II GRADO" and com == "F205":
                kk = (gest, inizio)
                comune_sec2[kk] = comune_sec2.get(kk, 0) + al
                if gest == "PRI" and civ:  # scuole civiche del Comune: paritarie per il Ministero, pubbliche per ISTAT
                    civiche[inizio] = civiche.get(inizio, 0) + al
        if senza:
            note.append(f"Ministero {tipo} {inizio}: {senza} righe con codice MI non trovate nell'anagrafe (escluse)")

# superiori: ISTAT conta le scuole civiche del Comune di Milano tra le pubbliche (PUB_NSTA), il Ministero tra le paritarie.
# Si tolgono dalle paritarie del Ministero e si controlla che siano quanto PUB_NSTA di ISTAT (entro il 2%).
NSTA = leggi("52_1045_DF_DCIS_SCUOLE1_", "11")
for inizio in range(2019, 2025):
    ns = NSTA.get(("ITC45", "ALL", "PUB_NSTA", inizio + 1))
    cv = civiche.get(inizio, 0)
    if not ns or abs(cv / ns - 1) > 0.02:
        errori.append(f"civiche {inizio}: Ministero {cv} contro ISTAT PUB_NSTA {ns}")
    mim[("SCUOLA SECONDARIA II GRADO", "PRI", inizio)] -= cv
    mim[("SCUOLA SECONDARIA II GRADO", "PUB", inizio)] += cv

anno = {}
for key, nome, tav, ts, om in ORDINI:
    if not om:
        continue
    sf, si = {"PUB": 0.0, "PRI": 0.0}, {"PUB": 0.0, "PRI": 0.0}
    for inizio in range(2019, 2025):
        for g, lab in (("PUB", "tutte"), ("PRI", "private")):
            m = mim.get((om, g, inizio))
            if not m:
                errori.append(f"Ministero: manca {om} {g} {inizio}")
                continue
            if lab == "tutte":
                ef = dati[key]["tutte"]["ITC45"][ANNI.index(inizio + 1)] - dati[key]["private"]["ITC45"][ANNI.index(inizio + 1)]
                ei = dati[key]["tutte"]["ITC45"][ANNI.index(inizio)] - dati[key]["private"]["ITC45"][ANNI.index(inizio)]
            else:
                ef = dati[key]["private"]["ITC45"][ANNI.index(inizio + 1)]
                ei = dati[key]["private"]["ITC45"][ANNI.index(inizio)]
            sf[g] = max(sf[g], abs(ef / m - 1) * 100)
            si[g] = max(si[g], abs(ei / m - 1) * 100)
    anno[key] = {"pubbliche": [round(sf["PUB"], 2), round(si["PUB"], 2)], "private": [round(sf["PRI"], 2), round(si["PRI"], 2)]}
    # l'anno lo decidono le pubbliche (cambiano di piu' da un anno all'altro); le private devono essere le paritarie: entro il 2,5%
    if sf["PRI"] > 2.5:
        errori.append(f"{key}: private ISTAT contro paritarie del Ministero, scarto {sf['PRI']:.2f}%")
    if sf["PUB"] >= si["PUB"] or sf["PUB"] > 1.5:
        errori.append(f"anno {key}: pubbliche ISTAT N contro Ministero (N-1)/N scarto {sf['PUB']:.2f}% (contro {si['PUB']:.2f}% con N/N+1)")

# infanzia: ISTAT mette le comunali tra le pubbliche (PUB_NSTA); il Ministero tra le paritarie. Controllo dell'ultimo anno:
# paritarie del Ministero = PRI + PUB_NSTA di ISTAT, statali del Ministero = STA di ISTAT (entro il 3%).
ana = provincia_scuole(2024)
inf = {}
for tipo in ("STA", "PAR"):
    fs = glob.glob(str(MIUR / f"INFANZIACLA{tipo}202425*.csv"))
    assert len(fs) == 1, fs
    inf[tipo] = sum(int(r["BAMBINIMASCHI"] or 0) + int(r["BAMBINIFEMMINE"] or 0)
                    for r in csv.DictReader(open(fs[0], encoding="utf-8-sig")) if ana.get(r["CODICESCUOLA"], ("",))[0] == "MILANO")
I2 = leggi("52_1045_DF_DCIS_SCUOLE1_", "2")
ist_par = I2[("ITC45", "ALL", "PRI", 2025)] + I2[("ITC45", "ALL", "PUB_NSTA", 2025)]
ist_sta = I2[("ITC45", "ALL", "STA", 2025)]
note.append(f"infanzia 2024/25: Ministero paritarie {inf['PAR']} contro ISTAT private+comunali {ist_par:.0f}; statali {inf['STA']} contro {ist_sta:.0f}")
if abs(inf["PAR"] / ist_par - 1) > 0.03 or abs(inf["STA"] / ist_sta - 1) > 0.03:
    errori.append("infanzia: Ministero e ISTAT non tornano (vedi nota)")

# superiori: comune di Milano contro resto della provincia, solo Ministero, 2024/25
R = json.load(open(RIEP, encoding="utf-8"))
g2 = R["gestione"]["sec2"]
if comune_sec2[("PRI", 2024)] != g2["paritaria_mim"][-1] or comune_sec2[("PUB", 2024)] != g2["statale"][-1]:
    errori.append(f"superiori del comune: Ministero {comune_sec2[('PRI', 2024)]}/{comune_sec2[('PUB', 2024)]} contro pagina {g2['paritaria_mim'][-1]}/{g2['statale'][-1]}")
# (nel dizionario mim le civiche sono gia' passate dalle paritarie alle pubbliche; qui si rimettono per avere i totali del Ministero)
sup_mim = {
    "anno": "2024/25",
    "nota": "paritarie e statali come le conta il Ministero; civiche = scuole civiche del Comune di Milano, comprese nelle paritarie del Ministero e tra le pubbliche per ISTAT",
    "comune": {"paritarie": comune_sec2[("PRI", 2024)], "statali": comune_sec2[("PUB", 2024)], "civiche": civiche[2024]},
    "provincia": {"paritarie": mim[("SCUOLA SECONDARIA II GRADO", "PRI", 2024)] + civiche[2024], "statali": mim[("SCUOLA SECONDARIA II GRADO", "PUB", 2024)] - civiche[2024], "civiche": civiche[2024]},
}

print("\n".join(note))
print("anno (scarto max % ISTAT N contro Ministero, a.s. che finisce in N / che comincia in N, 2019/20-2024/25):")
for k, v in anno.items():
    print(f"  {k}: pubbliche {v['pubbliche']}, private {v['private']}")
for key, nome, *_ in ORDINI:
    q = dati[key]["quota"]
    ordine = sorted([a for a, _ in AREE[:10] if q[a][-1] is not None], key=lambda a: -q[a][-1])
    print(f"{nome:24s} Milano {q['ITC45'][dati[key]['primo']]} -> {q['ITC45'][-1]}  Italia {q['IT'][-1]}  peso Milano su Italia {peso[key]}%  primo: {ordine[0]}  ordine: {' '.join(ordine)}")
print("superiori Ministero 2024/25:", sup_mim)
if errori:
    raise SystemExit("ERRORI:\n" + "\n".join(errori))

out = {
    "fonte": "ISTAT, dati sulle scuole, tavole di scuole, classi e alunni per tipo di gestione (dataflow 52_1045), scaricati il 2 dicembre 2026. Controllo: Ministero dell'Istruzione e del Merito.",
    "anni_scolastici": [f"{n - 1}/{str(n)[2:]}" for n in ANNI],
    "anno_inizio": [n - 1 for n in ANNI],
    "aree": [{"id": a, "nome": n} for a, n in AREE],
    "ordini": [{"id": k, "nome": n} for k, n, *_ in ORDINI],
    "dati": dati,
    "peso_milano_su_italia_ultimo_anno": peso,
    "superiori_ministero": sup_mim,
    "controlli": {"pub_piu_pri_uguale_all": "scarto 0", "anno_scarto_max_pct": anno},
}
s = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
with open(OUT, "w", encoding="utf-8", newline="") as f:
    f.write(s)
print("scritto", OUT, len(s), "byte")
