"""
01_parse_elenco_storico.py

FONTE: "Benemerenze civiche - elenco aggiornato all'anno 2011" (PDF del Comune di Milano,
  http://www.comune.milano.it/dseserver/ambrogini/attach/elenco%20CIVICHE%20BENEMERENZE_storiche.pdf),
  letto dalla copia di web.archive.org del 4/3/2016 (raw/comune_storiche_2011.pdf).
  E' l'elenco alfabetico di TUTTI i premiati dal 1920 circa al 2011 (nome, tipo di premio, anno).
METODO: pymupdf, parole con coordinate. Le colonne a destra (categoria, anno) sono le "ancore"
  di riga; le righe di nome (a sinistra, anche su 2 righe) sono assegnate all'ancora piu' vicina.
  Se una ancora non ha nome (secondo premio della stessa persona) eredita il nome precedente.
USCITA: raw/elenco_storico_2011_parsed.csv (nome_grezzo, tipo_grezzo, anno, pagina)
Riprendibile: se l'uscita esiste non rifa' nulla (cancellarla per rifare).
"""
import csv, os, re, sys
import pymupdf

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(BASE, "raw", "comune_storiche_2011.pdf")
OUT = os.path.join(BASE, "raw", "elenco_storico_2011_parsed.csv")

if os.path.exists(OUT) and "--force" not in sys.argv:
    print("gia' fatto:", OUT)
    sys.exit(0)

doc = pymupdf.open(PDF)
rows = []
last_name = ""
year_re = re.compile(r"^(19|20)\d\d$")

for pno, page in enumerate(doc, start=1):
    words = page.get_text("words")  # x0,y0,x1,y1,word,block,line,wordno
    # righe: raggruppa per y centrale
    lines = {}
    for w in words:
        yc = round((w[1] + w[3]) / 2, 0)
        # unisci y vicine (+-2)
        key = None
        for k in lines:
            if abs(k - yc) <= 2:
                key = k
                break
        if key is None:
            key = yc
            lines[key] = []
        lines[key].append(w)
    # sposta in lista di righe ordinate
    L = []
    for y in sorted(lines):
        ws = sorted(lines[y], key=lambda w: w[0])
        L.append((y, ws))
    # ancore: righe che hanno un anno nell'ultima colonna (x0 > 500)
    anchors = []  # (y, tipo, anno)
    namelines = []  # (y, testo)
    for y, ws in L:
        if y > 800:  # numero di pagina
            continue
        if pno == 1 and y < 110:  # intestazione
            continue
        right = [w for w in ws if w[0] >= 384]
        left = [w for w in ws if w[0] < 384]
        yr = [w for w in right if year_re.match(w[4]) and w[0] > 505]
        if yr:
            tipo = " ".join(w[4] for w in right if w is not yr[-1] and w[0] < 505)
            anchors.append((y, tipo.strip(), yr[-1][4]))
        else:
            # eventuale tipo senza anno (raro)
            if right:
                anchors.append((y, " ".join(w[4] for w in right), ""))
        if left:
            namelines.append((y, " ".join(w[4] for w in left)))
    # assegna nomi alle ancore
    anchors.sort()
    ay = [a[0] for a in anchors]
    assigned = {i: [] for i in range(len(anchors))}
    orphans = []
    for y, txt in namelines:
        if not ay:
            orphans.append((y, txt))
            continue
        best = min(range(len(ay)), key=lambda i: abs(ay[i] - y))
        if abs(ay[best] - y) > 22:
            orphans.append((y, txt))
            continue
        assigned[best].append((y, txt))
    for i, (y, tipo, anno) in enumerate(anchors):
        nm = " ".join(t for _, t in sorted(assigned[i]))
        nm = re.sub(r"\s+", " ", nm).strip()
        if nm:
            last_name = nm
        else:
            nm = last_name
        rows.append([nm, tipo, anno, pno, "" if assigned[i] else "nome_ereditato"])
    for y, txt in orphans:
        rows.append([txt, "", "", pno, "nome_orfano"])

with open(OUT, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["nome_grezzo", "tipo_grezzo", "anno", "pagina", "flag"])
    w.writerows(rows)
print(len(rows), "righe ->", OUT)
