"""
04_parse_pagine_comune.py

FONTE: pagine ufficiali del Comune di Milano "benemerenzeciviche/ambroginiANNO" (copie di
  web.archive.org salvate in raw/comune_ambroginiANNO.html dal programma 02).
METODO: nell'HTML ogni categoria e' un blocco div.sfondoRed (titolo rosso) e ogni premiato un blocco
  div.panel-default con panel-heading (nome) e panel-body (motivazione). Si scorrono in ordine di
  documento. La motivazione e' salvata SOLO in raw/ (qui sotto, nel file motivazioni) e non va nel sito.
USCITA: raw/archivio_comune_parsed.csv  (anno, categoria_grezza, nome, motivazione, file)
"""
import csv, glob, os, re
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "raw")
OUT = os.path.join(RAW, "archivio_comune_parsed.csv")


def clean(s):
    s = s.replace("\xa0", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s


rows = []
files = sorted(glob.glob(os.path.join(RAW, "comune_ambrogini20??.html")))
for f in files:
    y = int(re.search(r"ambrogini(\d{4})", f).group(1))
    soup = BeautifulSoup(open(f, encoding="utf-8", errors="replace").read(), "lxml")
    cat = ""
    n = 0
    for el in soup.select("div.sfondoRed, div.panel-default"):
        cls = el.get("class") or []
        if "sfondoRed" in cls:
            cat = clean(el.get_text(" "))
            cat = re.sub(r"il titolo$", "", cat).strip()
            continue
        head = el.select_one(".panel-heading")
        body = el.select_one(".panel-body")
        name = clean(head.get_text(" ")) if head else ""
        mot = clean(body.get_text(" ")) if body else ""
        if not name:
            continue
        rows.append([y, cat, name, mot, os.path.basename(f)])
        n += 1
    print(y, n)

with open(OUT, "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["anno", "categoria_grezza", "nome", "motivazione", "file"])
    w.writerows(rows)
print(len(rows), "righe ->", OUT)
