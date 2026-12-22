"""scarica.py - mette in milano-agricola/raw/ i file grezzi della pagina «Milano agricola».
Uso (dalla radice del progetto):  python -I -X utf8 milano-agricola/scripts/scarica.py

Fonte: Regione Lombardia, archivio SIARL/SISCO, licenza CC0
 - «Particelle agricole Provincia di Milano (dati generali)»  https://www.dati.lombardia.it/d/8t7w-8tqw
 - «Particelle Agricole Provincia di Milano» (mappa)          https://www.dati.lombardia.it/d/68w7-gci9
robots.txt del sito letto il 22/12/2026: /resource/ e /download/ permessi. Pausa tra le richieste.

Se un file c'è già non si scarica di nuovo (il lavoro può ripartire). Se c'è già nelle cartelle delle bozze
del 22/12 (_idee/fonti_2026-12-22/) lo si copia da lì."""
import os, shutil, time, zipfile, urllib.request, urllib.parse

UA = "ricerca-dati-pubblici/1.0 (scarico occasionale di open data)"
QUI = os.path.dirname(os.path.abspath(__file__))
FILONE = os.path.dirname(QUI)
R = os.path.dirname(FILONE)
RAW = os.path.join(FILONE, "raw")
BOZZE = os.path.join(R, "_idee", "fonti_2026-12-22")
API = "https://www.dati.lombardia.it/resource/8t7w-8tqw.csv?"


def soda(**q):
    q.setdefault("$limit", 50000)
    return API + urllib.parse.urlencode(q)


# nome del file -> (copia già sul PC, indirizzo)
FILE = {
    "vite_comune_anno.csv": (
        os.path.join(BOZZE, "bozze", "agricola", "raw", "vite_comune_anno.csv"),
        soda(**{"$select": "comune,anno,des_prodotto,sum(sup_utilizzata) as m2,count(*) as righe",
                "$where": "upper(des_prodotto) like '%VITE%' OR upper(des_prodotto) like '%UVA%' OR upper(des_prodotto) like '%VIGN%'",
                "$group": "comune,anno,des_prodotto", "$order": "comune,anno,des_prodotto"})),
    "riso_comune_anno.csv": (
        os.path.join(BOZZE, "bozze", "agricola", "raw", "riso_comune_anno.csv"),
        soda(**{"$select": "comune,anno,sum(sup_utilizzata) as m2,count(*) as righe",
                "$where": "upper(des_prodotto) like 'RISONE%'", "$group": "comune,anno", "$order": "comune,anno"})),
    "milano_righe_1.csv": (
        os.path.join(BOZZE, "raw", "lombardia_agricole", "8t7w-8tqw_0000.csv"),
        soda(**{"$where": "comune='MILANO'", "$order": ":id"})),
    "milano_righe_2.csv": (
        os.path.join(BOZZE, "raw", "lombardia_agricole", "8t7w-8tqw_0001.csv"),
        soda(**{"$where": "comune='MILANO'", "$order": ":id", "$offset": 50000})),
    "MILANO.zip": (
        os.path.join(BOZZE, "bozze", "agricola", "raw", "shape", "MILANO.zip"),
        "https://www.dati.lombardia.it/download/68w7-gci9/application%2Fzip"),
}


def main():
    os.makedirs(RAW, exist_ok=True)
    for nome, (copia, url) in FILE.items():
        dest = os.path.join(RAW, nome)
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            print("c'è già", nome)
        elif os.path.exists(copia):
            shutil.copyfile(copia, dest)
            print("copiato", nome)
        else:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=600) as r, open(dest + ".parte", "wb") as f:
                shutil.copyfileobj(r, f)
            os.replace(dest + ".parte", dest)
            print("scaricato", nome, os.path.getsize(dest))
            time.sleep(2)
    estratto = os.path.join(RAW, "shape")
    if not os.path.exists(os.path.join(estratto, "MILANO", "particelle_MILANO.shp")):
        with zipfile.ZipFile(os.path.join(RAW, "MILANO.zip")) as z:
            z.extractall(estratto)
        print("estratto MILANO.zip")


if __name__ == "__main__":
    main()
