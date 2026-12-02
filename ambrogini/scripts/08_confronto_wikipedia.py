"""
08_confronto_wikipedia.py

Confronta la tabella finale (dati/premiati.csv, da elenco storico del Comune + pagine ufficiali + giornali 2026)
con la voce Wikipedia it "Ambrogino d'oro" (_idee/ambrogini_raw/wp_ambrogino_wikitext.txt, CC BY-SA).
Uscite:
  raw/wp_estratto.csv            voci della pagina Wikipedia (anno, categoria, nome pulito, descrizione)
  raw/wp_non_trovati.csv         voci di Wikipedia senza corrispondenza in tabella (stesso anno)
  raw/confronto_conteggi.csv     conteggi per anno: tabella / Wikipedia / PDF / pagine del Comune
"""
import csv, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ambrlib as L

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "raw")
WP = os.path.join(os.path.dirname(BASE), "_idee", "ambrogini_raw", "wp_ambrogino_wikitext.txt")

txt = open(WP, encoding="utf-8").read()
txt = re.sub(r"<ref[^>]*?/>", "", txt)
txt = re.sub(r"<ref.*?</ref>", "", txt, flags=re.S)
txt = re.sub(r"\{\{C\|.*?\}\}", "", txt, flags=re.S)
year = None
cat = ""
rows = []
for line in txt.split("\n"):
    m = re.match(r"==\s*Onorificenze\s+(\d{4})", line)
    if m:
        year = int(m.group(1))
        continue
    if re.match(r"==[^=]", line) and not re.match(r"==\s*Onorificenze", line):
        year = None
        continue
    m = re.match(r"===\s*(.*?)\s*===", line)
    if m and year:
        cat = re.sub(r"\[\[|\]\]", "", m.group(1))
        continue
    if year and line.strip().startswith("*"):
        v = line.strip().lstrip("*").strip()
        v = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", v)
        v = re.sub(r"<[^>]*>", "", v)
        v = re.sub(r"\{\{[^}]*\}\}", "", v).strip()
        if not v:
            continue
        desc = ""
        if "," in v and year < 2000:
            nm, desc = v.split(",", 1)
        elif " - " in v and year < 2000:
            nm, desc = v.split(" - ", 1)
        else:
            nm = v
        rows.append([year, cat, nm.strip(), desc.strip()])
with open(os.path.join(RAW, "wp_estratto.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["anno", "categoria_wp", "nome", "descrizione"])
    w.writerows(rows)

final = list(csv.DictReader(open(os.path.join(BASE, "dati", "premiati.csv"), encoding="utf-8")))
fk = collections.defaultdict(list)
for r in final:
    fk[int(r["anno"])].append((L.norm_key(r["nome"] + " " + r["nome_fonte"]), r))


def jacc(a, b):
    a, b = set(a.split()), set(b.split())
    if not a or not b:
        return 0.0
    return max(len(a & b) / len(a | b), 0.9 * len(a & b) / min(len(a), len(b)))


nontrov = []
variant = 0
for y, c, nm, desc in rows:
    k = L.norm_key(nm)
    best, bs = None, 0
    for kk, r in fk.get(y, []):
        s = jacc(k, kk)
        if s > bs:
            best, bs = r, s
    if bs < 0.6:
        nontrov.append([y, c, nm, desc, best["nome"] if best else "", f"{bs:.2f}"])
    elif bs < 1.0:
        variant += 1
with open(os.path.join(RAW, "wp_non_trovati.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["anno", "categoria_wp", "nome_wp", "descrizione_wp", "migliore_in_tabella", "somiglianza"])
    w.writerows(sorted(nontrov))
print(len(rows), "voci Wikipedia;", len(nontrov), "senza corrispondenza;", variant, "con scrittura diversa")

# conteggi
cw = collections.Counter(r[0] for r in rows)
cf = collections.Counter(int(r["anno"]) for r in final)
pdf = collections.Counter()
for r in csv.DictReader(open(os.path.join(RAW, "elenco_storico_2011_parsed.csv"), encoding="utf-8")):
    pdf[int(r["anno"])] += 1
pag = collections.Counter(int(r["anno"]) for r in csv.DictReader(open(os.path.join(RAW, "archivio_comune_parsed.csv"), encoding="utf-8")))
with open(os.path.join(RAW, "confronto_conteggi.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["anno", "tabella", "wikipedia", "pdf_elenco_2011_righe", "pagine_comune"])
    for y in range(1946, 2027):
        w.writerow([y, cf[y], cw[y], pdf[y] or "", pag[y] or ""])
