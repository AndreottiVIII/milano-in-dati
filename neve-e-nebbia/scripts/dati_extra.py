"""Dati in piu' per la pagina «Neve e nebbia» (capitolo sul gennaio 1985, «Quando nevica»): scrive in <uscita>/
  nevicata_1985.json  giorno per giorno di gennaio 1985 (Brera: minima e massima; Linate e Malpensa: neve si/no, neve forte si/no),
                      giorni «di ghiaccio» (massima di Brera sotto zero) per anno, le otto serie piu' lunghe di giorni di neve di fila a Linate
                      con la temperatura di Brera, numeri di Brera di gennaio 1985 (controllati contro ARPA Lombardia);
  mesi.json           giorni di neve a Linate e Malpensa per mese (novembre-marzo + ottobre/aprile), medie sugli inverni completi.
  classifica_digiuni  (stampata) i periodi piu' lunghi senza neve a Linate, da copiare in aggiorna_ultima_nevicata.py (RECORD_PREC).
Solo conteggi derivati (Risoluzione 40 WMO): niente osservazioni grezze.
Uso: python -I -X utf8 dati_extra.py <cartella_di_lavoro> <serie_unica_brera.csv> <cartella_uscita>"""
import sys, os, json
import pandas as pd
import numpy as np

lav, serie, out = [os.path.abspath(a) for a in sys.argv[1:4]]
os.makedirs(out, exist_ok=True)
giorni = pd.read_csv(os.path.join(lav, "pulito", "giorni_neve_nebbia.csv"), dtype={"date": str},
                     usecols=["date", "station", "isd_n_hours", "snow_obs_strict", "snow_heavy_obs", "snow_metar_text"])
B = pd.read_csv(serie, parse_dates=["date"]).set_index("date")


def dump(nome, obj):
    p = os.path.join(out, nome)
    json.dump(obj, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("scritto", nome, os.path.getsize(p), "byte")


def flag(v):
    return None if pd.isna(v) else int(v)


# ---------------- gennaio 1985
G = {}
for st in ("LINATE", "MALPENSA"):
    G[st] = giorni[(giorni.station == st) & giorni.date.between("1985-01-01", "1985-01-31")].set_index("date")
gg = []
for d in pd.date_range("1985-01-01", "1985-01-31"):
    s = d.strftime("%Y-%m-%d")
    r = dict(d=s, tmin=float(B.loc[d, "tmin"]), tmax=float(B.loc[d, "tmax"]))
    for st, k in (("LINATE", "li"), ("MALPENSA", "ma")):
        r[k] = flag(G[st].loc[s, "snow_obs_strict"]) if s in G[st].index else None
        r[k + "h"] = flag(G[st].loc[s, "snow_heavy_obs"]) if s in G[st].index else None
    gg.append(r)
jan = B.loc["1985-01-01":"1985-01-31"]
b = B.copy(); b["y"] = b.index.year; b["m"] = b.index.month
jm = b[b.m == 1].groupby("y").tmean.agg(["mean", "count"]); jm = jm[jm["count"] >= 28]
r50 = jm[jm.index >= 1950].sort_values("mean"); r00 = jm[jm.index >= 1900].sort_values("mean")
gelo = b[b.tmax < 0].groupby("y").size().reindex(range(1951, 2027)).fillna(0).astype(int)
# serie di giorni consecutivi con massima sotto zero in gennaio 1985
run = []
cur = []
for d, tm in zip(jan.index, jan.tmax):
    if tm < 0: cur.append(d)
    else:
        if cur: run.append(cur)
        cur = []
if cur: run.append(cur)
lung = max(run, key=len)
brera = dict(
    gen_medio=round(float(jm.loc[1985, "mean"]), 2), gen_rank_dal_1950=int(list(r50.index).index(1985) + 1), gen_rank_dal_1900=int(list(r00.index).index(1985) + 1),
    gen_dal_1900_n=int(len(r00)), minima=float(jan.tmin.min()), minima_data=str(jan.tmin.idxmin().date()),
    giorni_max_sotto_zero=int((jan.tmax < 0).sum()), serie_gelo=len(lung), gelo_da=str(lung[0].date()), gelo_a=str(lung[-1].date()),
    max_sotto_zero_ultimo_anno=int(gelo[gelo > 0].index.max()), gelo_dal_1986_max=int(gelo.loc[1986:].max()),
    gelo_dal_2013=int(gelo.loc[2013:].sum()), serie_fino_al=str(B.index.max().date()))
# periodi di neve di fila a Linate (da ricordi.json pubblicato) con la temperatura di Brera
ric = json.load(open(os.path.join(os.path.dirname(lav), "..", "docs", "neve-e-nebbia", "data", "ricordi.json"), encoding="utf-8"))
ev = []
for q in ric["serie"]["LINATE"]:
    x = B.loc[q["da"]:q["a"]]
    ev.append(dict(da=q["da"], a=q["a"], n=q["n"], h=q["h"], tmin=round(float(x.tmin.mean()), 1), tmax=round(float(x.tmax.mean()), 1)))
dump("nevicata_1985.json", dict(giorni=gg, brera=brera, ghiaccio=[dict(y=int(y), n=int(n)) for y, n in gelo.items()], eventi=ev,
                                nota="Brera: serie unica della pagina Temperature. Neve: codici di neve in atto (definizione principale della pagina)."))

# ---------------- mesi
d = giorni.copy()
d["y"] = d.date.str[:4].astype(int); d["m"] = d.date.str[5:7].astype(int)
d["w"] = np.where(d.m >= 7, d.y + 1, d.y)       # inverno-stagione: luglio-giugno
inv = pd.read_csv(os.path.join(out, "inverni.json".replace("inverni.json", "inverni_tmp.csv")), dtype=str) if False else None
Iv = json.load(open(os.path.join(out, "inverni.json"), encoding="utf-8"))["inverni"]
mesi = {}
for st in ("LINATE", "MALPENSA"):
    ok = {r["w"] for r in Iv[st] if r["c"]}
    x = d[(d.station == st) & d.w.isin(ok) & (d.snow_obs_strict == 1)]
    tot = x.groupby("m").size()
    mesi[st] = dict(inverni=len(ok), mesi={int(m): dict(n=int(tot.get(m, 0)), media=round(float(tot.get(m, 0)) / len(ok), 2)) for m in (10, 11, 12, 1, 2, 3, 4)})
    # solo dal 2000
    ok2 = {w for w in ok if w >= 2000}
    x2 = d[(d.station == st) & d.w.isin(ok2) & (d.snow_obs_strict == 1)]
    t2 = x2.groupby("m").size()
    mesi[st]["dal_2000"] = dict(inverni=len(ok2), mesi={int(m): dict(n=int(t2.get(m, 0)), media=round(float(t2.get(m, 0)) / len(ok2), 2)) for m in (10, 11, 12, 1, 2, 3, 4)})
dump("mesi.json", mesi)
print("quota dic-feb Linate:", sum(mesi["LINATE"]["mesi"][m]["n"] for m in (12, 1, 2)) / sum(v["n"] for v in mesi["LINATE"]["mesi"].values()))
print("brera:", json.dumps(brera, ensure_ascii=False))
