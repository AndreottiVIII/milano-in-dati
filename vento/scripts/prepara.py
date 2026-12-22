# -*- coding: utf-8 -*-
"""prepara.py - fa il file dei dati della pagina «Il vento che non c'è» (Milano in dati).

Uso:  python -I -X utf8 vento/scripts/prepara.py
Scrive bozze-grafici/vento-v2/data/vento.json (e docs/vento/data/vento.json se la pagina è già pubblicata).
Fonti, metodo e limiti: vento/NOTE.md. Legge solo i file grezzi già scaricati; si può rilanciare quando si vuole."""
import collections, csv, datetime, glob, json, os, statistics, sys

sys.stdout.reconfigure(encoding="utf-8")
RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(RADICE, "_idee", "fonti_2026-12-22")
DL = os.path.join(F, "raw", "lombardia_vento")            # Lambrate (vento, direzione), PM10 dal 2018
DB = os.path.join(F, "bozze", "vento", "raw", "brera_vento")
DP = os.path.join(F, "bozze", "vento", "raw", "pm10_storico")  # PM10 2010-2017
INIZIO, FINE = "2013-01-01", "2025-11-18"                 # periodo pulito di Lambrate (vedi NOTE.md)
ANNI = range(2013, 2025)                                  # anni interi, per le medie annue
SOGLIA_VENTO = 3.0                                        # m/s: giorno di vento vero (circa 11 km/h)
NOMI = ["N", "NE", "E", "SE", "S", "SO", "O", "NO"]


def misure(cartella, prefissi, sensore, vmax):
    for pref in prefissi:
        files = sorted(glob.glob(os.path.join(cartella, pref + "_*.csv")))
        if not files:
            sys.exit("Mancano i file grezzi %s in %s" % (pref, cartella))
        for f in files:
            for r in csv.DictReader(open(f, encoding="utf-8", newline="")):
                if r["idsensore"] != sensore or r.get("stato") == "NA":
                    continue
                try:
                    x = float(r["valore"])
                except ValueError:
                    continue
                if 0 <= x <= vmax:
                    yield r["data"][:16], x


def settore(gradi):
    return NOMI[int(((gradi + 22.5) % 360) // 45)]


def medie_giorno(V):
    g = collections.defaultdict(list)
    for t, v in V.items():
        g[t[:10]].append(v)
    return {d: statistics.mean(v) for d, v in g.items() if len(v) >= 108}   # almeno 75% delle 144 misure


def kmh(ms, d=1):
    return round(3.6 * ms, d)


print("leggo il vento e il PM10…")
VL = {t: v for t, v in misure(DL, ("x9gp-z9xx", "hu5q-68e3"), "2003", 60) if INIZIO <= t[:10] <= FINE}
VB = {t: v for t, v in misure(DB, ("x9gp-z9xx", "hu5q-68e3"), "19007", 60) if "2016-01-01" <= t[:10] <= "2025-12-31"}
DIR = {t: v for t, v in misure(DL, ("ypty-e75m", "purm-rsjf"), "2005", 360) if INIZIO <= t[:10] <= FINE}
PM = {}
for cartella, pref in ((DP, "nr8w-tj77"), (DL, "g2hp-ar79"), (DL, "nicp-bhqi")):
    for t, v in misure(cartella, (pref,), "10273", 2000):
        PM[t[:10]] = v
GL, GB = medie_giorno(VL), medie_giorno(VB)

# medie di lungo periodo
tutteL = [v for t, v in VL.items() if int(t[:4]) in ANNI]
tutteB = [v for t, v in VB.items() if 2016 <= int(t[:4]) <= 2024]
oraL, oraB, moL = (collections.defaultdict(list) for _ in range(3))
for t, v in VL.items():
    if int(t[:4]) in ANNI:
        oraL[int(t[11:13])].append(v)
        moL[(int(t[5:7]), int(t[11:13]))].append(v)
for t, v in VB.items():
    if int(t[:4]) <= 2024:
        oraB[int(t[11:13])].append(v)
mese = collections.defaultdict(list)
for d, v in GL.items():
    if int(d[:4]) in ANNI:
        mese[int(d[5:7])].append(v)

# direzioni: vento debole (0,5-2 m/s) e forte (almeno 5 m/s)
deb, forte = collections.Counter(), collections.Counter()
for t, v in VL.items():
    if t in DIR:
        if 0.5 <= v < 2:
            deb[settore(DIR[t])] += 1
        elif v >= 5:
            forte[settore(DIR[t])] += 1


# inverno (novembre-febbraio): giorni in fila dal più calmo al più ventoso
def inverno(d):
    return d[5:7] in ("11", "12", "01", "02")


def ordinati(G):
    return sorted((d for d in G if inverno(d) and d in PM), key=lambda d: (G[d], d))


def quarti(G, giorni):
    n, out = len(giorni), []
    for i in range(4):
        q = giorni[i * n // 4:(i + 1) * n // 4]
        p = [PM[d] for d in q]
        out.append({"da": kmh(G[q[0]]), "a": kmh(G[q[-1]]), "giorni": len(q), "pm10": round(statistics.mean(p), 1),
                    "oltre": sum(x > 50 for x in p), "pct": round(100 * sum(x > 50 for x in p) / len(p), 1)})
    return out


invL, invB = ordinati(GL), ordinati(GB)

# l'inverno 2024-25 giorno per giorno
giorni = []
d = datetime.date(2024, 11, 1)
while d <= datetime.date(2025, 2, 28):
    s = d.isoformat()
    giorni.append([s, kmh(GL[s]) if s in GL else None, int(PM[s]) if s in PM else None, 1 if GL.get(s, 0) >= SOGLIA_VENTO else 0])
    d += datetime.timedelta(1)

# giorni di vento vero
ventosi = sorted(d for d, v in GL.items() if v >= SOGLIA_VENTO)


# punte: la misura più alta di ogni giorno, senza le misure isolate (nessuna delle due vicine arriva alla metà)
def vicine(t):
    d = datetime.datetime.fromisoformat(t)
    return [VL.get((d + datetime.timedelta(minutes=k)).isoformat()[:16]) for k in (-10, 10)]


isolate = sorted((t, v) for t, v in VL.items() if v >= 8 and all((x or 0) < v / 2 for x in vicine(t)))
fuori = {t for t, _ in isolate}
massimo = {}
for t, v in VL.items():
    if t not in fuori and t[:10] in GL and v > massimo.get(t[:10], 0):
        massimo[t[:10]] = v
punte = []
for giorno, v in sorted(massimo.items(), key=lambda x: (-x[1], x[0]))[:10]:
    c = collections.Counter(settore(DIR[t]) for t in DIR if t[:10] == giorno and VL.get(t, 0) >= 5)
    punte.append([giorno, round(3.6 * v), c.most_common(1)[0][0], kmh(GL[giorno])])

comuni = [d for d in GL if d in GB]
D = {
    "meta": {"da": INIZIO, "a": FINE, "soglia_kmh": kmh(SOGLIA_VENTO), "limite_pm10": 50,
             "isolate_scartate": [[t, v] for t, v in isolate]},
    "medie": {"lambrate": kmh(statistics.mean(tutteL)), "brera": kmh(statistics.mean(tutteB)),
              "brera_su_lambrate_pct": round(100 * (statistics.mean(GB[d] for d in comuni) / statistics.mean(GL[d] for d in comuni) - 1)),
              "pct_oltre_18": round(100 * sum(v >= 5 for v in tutteL) / len(tutteL), 1)},
    "inverno": giorni,
    "ventosi": ventosi,
    "punte": punte,
    "nuvola": [[kmh(GL[d]), int(PM[d]), d] for d in invL],
    "quarti": {"lambrate": quarti(GL, invL), "brera": quarti(GB, invB)},
    "ora": {"lambrate": [kmh(statistics.mean(oraL[h]), 2) for h in range(24)],
            "brera": [kmh(statistics.mean(oraB[h]), 2) for h in range(24)]},
    "mese_ora": [[kmh(statistics.mean(moL[(m, h)]), 2) for h in range(24)] for m in range(1, 13)],
    "mese": [kmh(statistics.mean(mese[m])) for m in range(1, 13)],
    "direzioni": {"debole": [round(100 * deb[k] / sum(deb.values()), 1) for k in NOMI],
                  "forte": [round(100 * forte[k] / sum(forte.values()), 1) for k in NOMI],
                  "n_debole": sum(deb.values()), "n_forte": sum(forte.values()),
                  "forte_n_no_pct": round(100 * (forte["N"] + forte["NO"]) / sum(forte.values()), 1)},
}

uscite = [os.path.join(RADICE, "bozze-grafici", "vento-v2", "data", "vento.json")]
if os.path.isdir(os.path.join(RADICE, "docs", "vento")):
    uscite.append(os.path.join(RADICE, "docs", "vento", "data", "vento.json"))
for u in uscite:
    os.makedirs(os.path.dirname(u), exist_ok=True)
    with open(u, "w", encoding="utf-8", newline="\n") as f:
        json.dump(D, f, ensure_ascii=False, separators=(",", ":"))
    print("scritto", u, os.path.getsize(u), "byte")

# controllo a schermo dei numeri della pagina
print("medie", D["medie"])
print("inverno 24-25: giorni con vento", sum(1 for x in giorni if x[1] is not None), "con PM10", sum(1 for x in giorni if x[2] is not None),
      "oltre 50:", sum(1 for x in giorni if x[2] and x[2] > 50))
print("PM10 più alti:", sorted(((x[2], x[0]) for x in giorni if x[2]), reverse=True)[:3])
print("PM10 più bassi:", sorted((x[2], x[0]) for x in giorni if x[2])[:5])
print("più ventosi:", sorted(((x[1], x[0]) for x in giorni if x[1]), reverse=True)[:5])
anni = collections.Counter(int(d[:4]) for d in ventosi if int(d[:4]) in ANNI)
print("giorni di vento vero 2013-2024:", sum(anni.values()), "media", round(sum(anni.values()) / 12, 1), dict(sorted(anni.items())))
pm = collections.Counter(int(d[5:7]) for d in ventosi if int(d[:4]) in ANNI)
print("per mese:", sorted(pm.items()), "dic-apr:", sum(pm[m] for m in (12, 1, 2, 3, 4)))
print("punte:", punte)
for k in ("lambrate", "brera"):
    print("quarti", k, D["quarti"][k])
print("ora L", D["ora"]["lambrate"]); print("ora B", D["ora"]["brera"])
v = sorted(x for r in D["mese_ora"] for x in r); print("mese x ora, quantili:", [v[int(len(v) * q)] for q in (0, .2, .4, .6, .8)], v[-1])
print("direzioni", D["direzioni"])
