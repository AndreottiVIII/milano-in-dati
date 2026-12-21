"""Aggiorna docs/neve-e-nebbia/data/ultima_nevicata.json: «L'ultima nevicata a Milano» (riquadro in cima alla pagina Neve e nebbia).

FONTE: rapporti METAR/SPECI di Milano Linate (LIML) e Milano Malpensa (LIMC) dell'Iowa Environmental Mesonet (IEM),
  https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py  (robots.txt dell'IEM: /cgi-bin/ non e' vietato). Una richiesta per stazione
  (gli ultimi 120 giorni), al massimo una al giorno. Si usa l'IEM e non NOAA perche' l'archivio NOAA ISD e' fermo al 24/08/2025.
STATO: il file JSON stesso. Contiene l'elenco dei giorni con neve dal 2011 (da quando l'archivio IEM e' completo) per le due stazioni;
  ogni esecuzione sostituisce gli ultimi 120 giorni e ricalcola. Si puo' rilanciare quante volte si vuole (idempotente).
  Prima volta (o se il file manca): `--semina <cartella raw/iem>` legge i file annuali di scarica_iem.py invece di usare la rete.
DEFINIZIONI (scritte anche nella pagina):
  - giorno con neve = giorno UTC con almeno un rapporto con neve in atto sulla stazione (SN o SG nel testo METAR, anche mista a pioggia;
    non conta la neve vicina VC ne' la neve sollevata dal vento BL/DR);
  - nevicata «vera» = giorno UTC con neve in atto in almeno ORE_VERA (6) ore diverse a Linate.
SE LA FONTE SALTA: lo script esce con codice 2 e NON modifica il file; la pagina continua a mostrare l'ultimo stato, con la data
  «dati fino al ...» e un avviso quando i dati hanno piu' di 20 giorni (si aggiorna il 2 e il 17 del mese).
Uso: python -I -X utf8 aggiorna_ultima_nevicata.py <file_json> [--semina <cartella_raw_iem>]"""
import sys, os, json, datetime, urllib.request, urllib.parse, csv, glob, io

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from iem_giorni import giorni_da_righe, leggi_csv_iem          # noqa: E402

ORE_VERA = 6
FINESTRA = 120               # giorni riscaricati a ogni esecuzione
DA = "2011-01-01"            # prima l'archivio IEM e' incompleto
UA = "milano-in-dati research (dati aperti su Milano)"
URL = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"
STAZ = {"LIML": "LINATE", "LIMC": "MALPENSA"}
RECORD_PREC = {"giorni": 685, "da": "1989-01-22", "a": "1990-12-08",
               "nota": "i periodi più lunghi tra due giorni con neve a Linate, tra quelli con dati quasi completi dal 1952 (record_digiuno.py); giorni = differenza tra le due date",
               "classifica": [{"da": "1989-01-22", "a": "1990-12-08", "giorni": 685}, {"da": "2016-01-04", "a": "2017-01-10", "giorni": 372},
                              {"da": "2006-01-28", "a": "2007-01-25", "giorni": 362}, {"da": "2022-12-13", "a": "2023-12-04", "giorni": 356},
                              {"da": "1988-02-02", "a": "1989-01-22", "giorni": 355}]}


def scarica(icao, da, a):
    q = [("station", icao), ("data", "metar"), ("data", "vsby"),
         ("year1", da.year), ("month1", da.month), ("day1", da.day), ("year2", a.year), ("month2", a.month), ("day2", a.day),
         ("tz", "Etc/UTC"), ("format", "onlycomma"), ("latlon", "no"), ("elev", "no"), ("missing", "M"), ("trace", "T"),
         ("direct", "no"), ("report_type", "3"), ("report_type", "4")]
    req = urllib.request.Request(URL + "?" + urllib.parse.urlencode(q), headers={"User-Agent": UA})
    b = urllib.request.urlopen(req, timeout=120).read().decode("utf-8", "replace")
    if not b.startswith("station,valid,metar"):
        raise RuntimeError("risposta inattesa dall'IEM: %r" % b[:80])
    return [(STAZ[icao], r["valid"], r["metar"]) for r in csv.DictReader(io.StringIO(b))]


def main():
    dest = os.path.abspath(sys.argv[1])
    semina = sys.argv[sys.argv.index("--semina") + 1] if "--semina" in sys.argv else None
    stato = {}
    if os.path.exists(dest):
        stato = json.load(open(dest, encoding="utf-8"))
    oggi = datetime.datetime.now(datetime.timezone.utc).date()
    if semina:
        righe = []
        for fn in sorted(glob.glob(os.path.join(semina, "*_*.csv"))):
            if int(os.path.basename(fn).split("_")[1][:4]) >= int(DA[:4]):
                righe.extend(leggi_csv_iem(fn))
        inizio = DA
        vecchi = {"LINATE": [], "MALPENSA": []}
    else:
        da = oggi - datetime.timedelta(days=FINESTRA)
        righe = []
        for icao in STAZ:
            righe.extend(scarica(icao, da, oggi + datetime.timedelta(days=1)))
            time_pause()
        inizio = da.isoformat()
        vecchi = {s: [g for g in stato.get("giorni", {}).get(s, []) if g[0] < inizio] for s in ("LINATE", "MALPENSA")}
    giorni = giorni_da_righe(righe)
    for s in ("LINATE", "MALPENSA"):
        n = sum(1 for (st, d) in giorni if st == s)
        if n < (300 if semina else 60):
            raise RuntimeError("troppo pochi giorni per %s (%d): fonte incompleta, non aggiorno" % (s, n))
    nuovi = {"LINATE": [], "MALPENSA": []}
    for (st, d), x in sorted(giorni.items()):
        if d >= inizio and x["atto"]:
            nuovi[st].append([d, len(x["sh"]), 0 if x["pura"] else 1, x["forte"]])      # data, ore con neve, 1 = solo mista a pioggia, neve forte
    elenco = {s: sorted(vecchi[s] + nuovi[s]) for s in vecchi}
    ultimo_rapporto = max(v for (_, v, _) in righe)
    fino_al = ultimo_rapporto[:10]
    out = {
        "aggiornato": oggi.isoformat(),
        "dati_fino_al": fino_al,
        "fonte": "Rapporti METAR di Milano Linate (LIML) e Milano Malpensa (LIMC), Iowa Environmental Mesonet",
        "criterio": {"ore_vera": ORE_VERA,
                     "neve": "giorno (UTC) con almeno un rapporto con neve in atto sulla stazione, anche mista a pioggia",
                     "vera": "giorno (UTC) con neve in atto in almeno %d ore diverse a Linate" % ORE_VERA},
        "record": RECORD_PREC,
        "giorni": elenco,
    }
    for s in ("LINATE", "MALPENSA"):
        g = elenco[s]
        u = g[-1] if g else None
        v = [x for x in g if x[1] >= ORE_VERA]
        f = [x for x in g if x[3]]
        out[s] = {"ultima": None if not u else {"data": u[0], "ore": u[1], "mista": u[2]},
                  "vera": None if not v else {"data": v[-1][0], "ore": v[-1][1]},
                  "forte": None if not f else {"data": f[-1][0]}}
    # inverno in corso (novembre-marzo): giorni di neve a Linate dal 1 novembre
    d0 = datetime.date.fromisoformat(fino_al)
    y = d0.year if d0.month >= 11 else (d0.year - 1 if d0.month <= 3 else None)
    if y is not None:
        ini = "%d-11-01" % y
        out["inverno_in_corso"] = {"etichetta": y + 1, "dal": ini,
                                   "linate": sum(1 for x in elenco["LINATE"] if x[0] >= ini),
                                   "malpensa": sum(1 for x in elenco["MALPENSA"] if x[0] >= ini)}
    tmp = dest + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, dest)
    print("scritto", dest, os.path.getsize(dest), "byte;", "Linate ultima:", out["LINATE"]["ultima"], "vera:", out["LINATE"]["vera"], "dati fino al", fino_al)


def time_pause():
    import time
    time.sleep(3)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:                  # la fonte e' saltata: il file resta com'e'
        print("ERRORE, file non modificato:", e, file=sys.stderr)
        sys.exit(2)
