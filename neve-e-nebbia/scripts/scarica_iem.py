"""Scarica i rapporti METAR/SPECI di Linate (LIML) e Malpensa (LIMC) dall'archivio dell'Iowa Environmental Mesonet (IEM).
PERCHE: l'archivio ISD di NOAA (usato dalla pagina) non e' piu' aggiornato dal 24/08/2025 (verificato il 21/12/2026: nessun dato
dopo quella data nemmeno per Heathrow, JFK, Parigi). L'IEM raccoglie i METAR di tutto il mondo e li rende scaricabili.
Fonte: https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py  (robots.txt dell'IEM: /cgi-bin/ non e' vietato)
Un file per stazione e anno in <cartella>/raw/iem/<STAZ>_<anno>.csv. RIPRENDIBILE: gli anni gia' scaricati e chiusi si saltano;
l'anno in corso (o l'ultimo file) si riscarica sempre per intero.
Uso: python -I scarica_iem.py <cartella_di_lavoro> [anno_da]   (anno_da: default 2006)
Al massimo una richiesta ogni 3 secondi."""
import sys, os, time, datetime, urllib.request, urllib.parse

base = os.path.abspath(sys.argv[1])
anno_da = int(sys.argv[2]) if len(sys.argv) > 2 else 2006
out = os.path.join(base, "raw", "iem")
os.makedirs(out, exist_ok=True)
oggi = datetime.datetime.now(datetime.timezone.utc).date()
UA = "milano-in-dati research (dati aperti su Milano)"
URL = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"


def scarica(staz, anno):
    dest = os.path.join(out, "%s_%d.csv" % (staz, anno))
    chiuso = anno < oggi.year
    if chiuso and os.path.exists(dest) and os.path.getsize(dest) > 1000:
        return "gia"
    d1 = datetime.date(anno, 1, 1)
    d2 = min(datetime.date(anno + 1, 1, 1), oggi + datetime.timedelta(days=1))
    q = [("station", staz), ("data", "metar"), ("data", "wxcodes"), ("data", "vsby"),
         ("year1", d1.year), ("month1", d1.month), ("day1", d1.day),
         ("year2", d2.year), ("month2", d2.month), ("day2", d2.day),
         ("tz", "Etc/UTC"), ("format", "onlycomma"), ("latlon", "no"), ("elev", "no"),
         ("missing", "M"), ("trace", "T"), ("direct", "no"), ("report_type", "3"), ("report_type", "4")]
    err = ""
    for t in range(4):
        try:
            req = urllib.request.Request(URL + "?" + urllib.parse.urlencode(q), headers={"User-Agent": UA})
            b = urllib.request.urlopen(req, timeout=120).read()
            if not b.startswith(b"station,valid,metar"):
                raise RuntimeError("risposta strana: %r" % b[:80])
            tmp = dest + ".tmp"
            open(tmp, "wb").write(b)
            os.replace(tmp, dest)
            return "ok %d righe" % (b.count(b"\n") - 1)
        except Exception as e:
            err = str(e)
            time.sleep(10 * (t + 1))
    return "ERRORE " + err


for staz in ("LIML", "LIMC"):
    for anno in range(anno_da, oggi.year + 1):
        r = scarica(staz, anno)
        print(staz, anno, r, flush=True)
        if r != "gia":
            time.sleep(3)
