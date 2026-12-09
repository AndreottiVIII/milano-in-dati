"""Scarica da ISTAT (SDMX, CSV) le tabelle dei pensionati che mancano: per sesso, tutte le province, per tipo di pensione.
Una richiesta ogni 90 secondi (altri programmi lavorano insieme e ISTAT blocca oltre ~5 al minuto). Riprende da dove si e' fermato.
Uso: python -I -X utf8 scarica.py <cartella_pensioni>
Dataflow: 46_812_DF_DCAR_PENSIONATI2_2 (Casellario dei pensionati, ISTAT-INPS)."""
import sys, os, time, hashlib, urllib.request, urllib.error, datetime
base = sys.argv[1]
raw = os.path.join(base, "raw"); os.makedirs(raw, exist_ok=True)
log = os.path.join(raw, "download_log.csv")
if not os.path.exists(log):
    open(log, "w", encoding="utf-8").write("quando,file,url,esito,byte,sha256\n")
DF = "IT1,46_812_DF_DCAR_PENSIONATI2_2,1.0"
A12 = "IT+ITC45+ITE43+ITC11+ITF33+ITD55+ITE14+ITC33+ITD35+ITF42+ITG12+ITC4"
JOBS = [
 # 1. dodici aree, tutte le classi, uomini donne e totale
 ("pens_sesso_12aree.csv", f"A.{A12}.P_RSNU+AMEP_RS.ALL..1+2+9.", "startPeriod=2015"),
 # 2. tutte le aree (province, regioni...), solo le classi che servono, totale
 ("pens_tutte_aree.csv", "A..P_RSNU+AMEP_RS.ALL.TOTAL+E_GE3000+E_UN249_99+E250-499_99+E500-749_99+E750-999_99.9.", "startPeriod=2015"),
 # 3. Milano, Roma e Italia: tutti i tipi di pensione, uomini e donne, tutte le classi (la prima chiave con classe TOTAL e sesso 1+2 dava 404)
 ("pens_tipo_sesso.csv", "A.ITC45+IT+ITE43.P_RSNU+AMEP_RS....", "startPeriod=2022"),
]
for nome, chiave, par in JOBS:
    out = os.path.join(raw, nome)
    if os.path.exists(out) and os.path.getsize(out) > 0:
        continue
    url = f"https://esploradati.istat.it/SDMXWS/rest/data/{DF}/{chiave}?{par}"
    quando = datetime.datetime.now().isoformat(timespec="seconds")
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0", "User-Agent": "milanoindati-ricerca/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            body = r.read(); st = r.status
    except urllib.error.HTTPError as e:
        body = b""; st = e.code
    except Exception as e:
        body = str(e).encode(); st = -1
    if st == 200:
        open(out, "wb").write(body)
        l = (quando, nome, url, "ok", len(body), hashlib.sha256(body).hexdigest())
    else:
        l = (quando, nome, url, "errore %s" % st, len(body), "")
    open(log, "a", encoding="utf-8").write(",".join(str(x).replace(",", ";") for x in l) + "\n")
    print(l[1], l[3], l[4], flush=True)
    if st in (429, -1) or st >= 500:
        print("mi fermo", flush=True); sys.exit(1)
    time.sleep(90)
print("finito", flush=True)
