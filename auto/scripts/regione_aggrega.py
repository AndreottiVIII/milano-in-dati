"""Le auto dei lombardi 2012-2018 - passo 1: dal file regionale (un veicolo per riga) ai conteggi per comune.

Fonte: Regione Lombardia, "Parco Veicoli Circolanti" (open data; edizioni compresse CC BY 4.0, dataset ottobre 2018 CC0 1.0).
  edizioni 2012-2017: http://supportsiss.lispa.it/opendata/<file>
  L'edizione "ottobre 2018" (https://www.dati.lombardia.it/d/mb9s-97xn) e' la stessa estrazione di luglio 2017
  (stessi totali: 6.477.923 auto, 809.491 a Milano): non si usa. L'ultima fotografia vera e' luglio 2017.
  I file si scaricano una volta con scarica_regione.sh in auto/raw/regione/ (fuori da git) e si leggono dentro gli archivi.

Metodo:
  - solo autovetture (DESTINAZIONE = "A");
  - comune = COD_ISTAT_PROVINCIA + COD_ISTAT_COMUNE (comune dell'intestatario, codici dell'anno dell'edizione);
  - gruppo d'uso: "0" uso proprio, "N" noleggio (USO 1 con conducente, 2 senza conducente), "X" altri usi;
  - potenza: KW tra 5 e 1000 (fuori = non valido, escluso dalla media); "kw130" = auto con almeno 130 kW (circa 177 CV);
  - eta': data dell'edizione meno meta' dell'anno di prima immatricolazione (il file ha solo l'anno); anni vuoti o
    impossibili esclusi; "eta15" = auto con almeno 15 anni;
  - alimentazione: B benzina, G gasolio, gas = GPL, GP, M (benzina/metano), ME (metano); ibride = B-E e G-E; ELE elettriche;
    tutto il resto (vuoti compresi) = altro;
  - classe Euro: e03 = EURO0-EURO3; ena = vuota o non valida.
Uscita: auto/pulito/regione/agg_<edizione>.csv, una riga per comune e gruppo d'uso, solo conteggi e somme (mai il singolo veicolo);
  auto/pulito/regione/anni_<edizione>.csv, auto per comune, gruppo d'uso e anno di immatricolazione (-1 = anno mancante),
  per calcolare l'eta' mediana.
Riprende da dove si ferma: un'edizione gia' scritta non si rifa'.
Uso: python -I -X utf8 <percorso assoluto>/auto/scripts/regione_aggrega.py
"""
import os
import subprocess
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
AUTO = os.path.dirname(HERE)
RAW = os.path.join(AUTO, "raw", "regione")
OUT = os.path.join(AUTO, "pulito", "regione")
TAR = r"C:\Windows\System32\tar.exe"

# edizione: (file, data dell'edizione in anni decimali)
EDIZIONI = {
    "2012-10": ("parco_veicoli_ottobre_2012.7z", 2012 + 9.5 / 12),
    "2014-01": ("parco_veicoli_gennaio_2014.7z", 2014 + 0.5 / 12),
    "2014-10": ("parco_veicoli_ottobre_2014.zip", 2014 + 9.5 / 12),
    "2015-10": ("parco_veicoli_Ottobre_2015.zip", 2015 + 9.5 / 12),
    "2016-10": ("parco_veicoli_Ottobre_2016.zip", 2016 + 9.5 / 12),
    "2017-04": ("parco_veicoli_Aprile_2017.zip", 2017 + 3.5 / 12),
    "2017-07": ("parco_veicoli_Luglio_2017.zip", 2017 + 6.5 / 12),
}
COLS = ["USO", "DESTINAZIONE", "ALIMENTAZIONE", "KW", "DT_PRIMA_IMMATRICOLAZIONE", "COD_SIGLA_EURO",
        "COD_ISTAT_COMUNE", "COD_ISTAT_PROVINCIA"]
MIS = ["n", "kw_n", "kw_s", "kw130", "eta_n", "eta_s", "eta15", "a_b", "a_g", "a_gas", "a_ibr", "a_ele", "a_alt", "e03", "ena"]


def blocchi(path):
    """Restituisce pezzi (DataFrame di stringhe) del file, qualunque sia l'archivio."""
    kw = dict(usecols=lambda c: c.strip().upper() in COLS, dtype=str, keep_default_na=False)
    if path.endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                if n.lower().endswith(".csv"):
                    with z.open(n) as f:
                        yield pd.read_csv(f, **kw)
    elif path.endswith(".7z"):
        p = subprocess.Popen([TAR, "-xOf", path], stdout=subprocess.PIPE, bufsize=1 << 20)
        testa = p.stdout.peek(4096).split(b"\n")[0]
        sep = ";" if testa.count(b";") > testa.count(b",") else ","   # l'edizione 2012 usa il punto e virgola
        for d in pd.read_csv(p.stdout, chunksize=1_000_000, sep=sep, **kw):
            yield d
        p.wait()
    else:
        for d in pd.read_csv(path, chunksize=1_000_000, **kw):
            yield d


def conta(d, ref):
    d.columns = [c.strip().upper() for c in d.columns]
    d = d[d["DESTINAZIONE"].str.strip() == "A"]
    o = pd.DataFrame(index=d.index)
    o["prov"] = d["COD_ISTAT_PROVINCIA"].str.strip().str.zfill(3)
    o["com"] = d["COD_ISTAT_COMUNE"].str.strip().str.zfill(3)
    u = d["USO"].str.strip()
    o["uso"] = "X"
    o.loc[u == "0", "uso"] = "0"
    o.loc[u.isin(["1", "2"]), "uso"] = "N"
    o["n"] = 1
    kw = pd.to_numeric(d["KW"].str.strip().str.replace(",", ".", regex=False), errors="coerce")
    ok = (kw > 5) & (kw < 1000)
    o["kw_n"] = ok.astype(int)
    o["kw_s"] = kw.where(ok, 0.0)
    o["kw130"] = (ok & (kw >= 130)).astype(int)
    y = pd.to_numeric(d["DT_PRIMA_IMMATRICOLAZIONE"].str.strip().str[:4], errors="coerce")
    oky = (y >= 1900) & (y <= int(ref))
    eta = (ref - (y + 0.5)).clip(lower=0)
    o["eta_n"] = oky.astype(int)
    o["eta_s"] = eta.where(oky, 0.0)
    o["eta15"] = (oky & (eta >= 15)).astype(int)
    a = d["ALIMENTAZIONE"].str.strip().str.upper()
    o["a_b"] = (a == "B").astype(int)
    o["a_g"] = (a == "G").astype(int)
    o["a_gas"] = a.isin(["GPL", "GP", "M", "ME"]).astype(int)
    o["a_ibr"] = a.isin(["B-E", "G-E"]).astype(int)
    o["a_ele"] = (a == "ELE").astype(int)
    o["a_alt"] = 1 - o[["a_b", "a_g", "a_gas", "a_ibr", "a_ele"]].sum(axis=1)
    e = d["COD_SIGLA_EURO"].str.strip().str.upper()
    o["e03"] = e.isin(["EURO0", "EURO1", "EURO2", "EURO3"]).astype(int)
    o["ena"] = (~e.isin(["EURO%d" % i for i in range(7)])).astype(int)
    o["anno"] = y.where(oky, -1).fillna(-1).astype(int)
    h = o.groupby(["prov", "com", "uso", "anno"])["n"].sum()
    return o.groupby(["prov", "com", "uso"])[MIS].sum(), h


def edizione(ed):
    f, ref = EDIZIONI[ed]
    dest = os.path.join(OUT, "agg_%s.csv" % ed)
    if os.path.exists(dest):
        return ed, "gia' fatta"
    src = os.path.join(RAW, f)
    if not os.path.exists(src + ".ok"):
        return ed, "file non ancora scaricato"
    parti, isto, righe = [], [], 0
    for d in blocchi(src):
        righe += len(d)
        a, h = conta(d, ref)
        parti.append(a)
        isto.append(h)
    h = pd.concat(isto).groupby(level=[0, 1, 2, 3]).sum().reset_index()
    h.to_csv(os.path.join(OUT, "anni_%s.csv" % ed), index=False, sep=";", lineterminator="\n")
    t = pd.concat(parti).groupby(level=[0, 1, 2]).sum().reset_index()
    t["eta_s"] = t["eta_s"].round(1)
    t["kw_s"] = t["kw_s"].round(1)
    tmp = dest + ".tmp"
    t.to_csv(tmp, index=False, sep=";", lineterminator="\n")
    os.replace(tmp, dest)
    return ed, "righe lette %d, autovetture %d" % (righe, int(t["n"].sum()))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    eds = sys.argv[1:] or list(EDIZIONI)
    with ProcessPoolExecutor(max_workers=4) as ex:
        for ed, msg in ex.map(edizione, eds):
            print(ed, msg, flush=True)
