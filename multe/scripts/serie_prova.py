"""Mette in un'unica tabellina di PROVA i numeri sulle multe di Milano trovati in fase 1,
ognuno con la sua fonte. Non scarica nulla: legge i file gia' in multe/raw/ e la tabella
dei capitoli del Comune (bilancio-comune/pulito). Uso: python -I -X utf8 serie_prova.py <cartella milano-in-dati>"""
import csv, re, sys, html, os, glob

base = sys.argv[1]
raw = os.path.join(base, "multe", "raw")
out = []

def num(s):
    return float(s.replace(".", "").replace(",", "."))

# 1. Ministero dell'Interno - certificato al conto consuntivo, Quadro 2, riga della polizia municipale
for fn in sorted(glob.glob(os.path.join(raw, "ministero_certificati", "cons_*_E_02.html"))):
    anno = int(re.search(r"cons_(\d{4})_", fn).group(1))
    s = open(fn, encoding="utf-8", errors="replace").read()
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
    t = re.sub(r"</t[dh]>", " | ", t); t = re.sub(r"</tr>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    for l in t.split("\n"):
        if re.search(r"Polizia municipale - Risorse finalizzate codice della strada", l, re.I):
            v = [x.strip() for x in l.split("|")[1:4]]
            f = "Ministero Interno, certificato conto consuntivo, quadro 2"
            out.append((anno, "accertato_cds_polizia_municipale", num(v[0]), f, "voce 'Polizia municipale - Risorse finalizzate codice della strada'"))
            out.append((anno, "incassato_in_competenza", num(v[1]), f, "riscossioni in conto competenza"))
            out.append((anno, "incassato_su_residui", num(v[2]), f, "riscossioni in conto residui (multe di anni prima)"))

# 2. Relazioni art. 142 c.12-quater (Ministero dell'Interno, pagina 'Rendiconto proventi violazioni codice della strada')
for fn in sorted(glob.glob(os.path.join(raw, "relazioni_ministero", "anno20*.txt"))):
    anno = int(re.search(r"anno(\d{4})", fn).group(1))
    t = open(fn, encoding="utf-8", errors="replace").read()
    tot = num(re.search(r"TOTALE PROVENTI VIOLAZIONI AL CODICE DELLA STRADA\s+([\d.,]+)", t).group(1))
    vel = num(re.search(r"TOTALE PROVENTI VIOLAZIONI LIMITI MASSIMI VELOCITA' EX ART.142, COMMA 12-BIS\s+([\d.,]+)", t).group(1))
    f = "Relazione art. 142 c.12-quater, Comune di Milano, pubblicata dal Ministero dell'Interno"
    out.append((anno, "proventi_relazione_art142_totale", tot, f, "coincide con gli incassi SIOPE (2024: 204.576.770)"))
    out.append((anno, "proventi_relazione_art142_di_cui_velocita", vel, f, "solo violazioni dei limiti di velocita' (art. 142 c.12-bis)"))

# 3. Open data del Comune di Milano: accertamenti a rendiconto (gia' usati dalla pagina bilancio-comune)
cap = os.path.join(base, "docs", "bilancio-comune", "data", "capitoli_usati.csv")
acc = {}
for r in csv.reader(open(cap, encoding="utf-8-sig"), delimiter=";"):
    if r[0] in ("multe_cds", "multe_cds_esercizi_precedenti"):
        acc.setdefault((int(r[1]), r[0]), 0.0)
        acc[(int(r[1]), r[0])] += float(r[4])
for (anno, k), v in sorted(acc.items()):
    nome = "accertato_cds_anno_corrente" if k == "multe_cds" else "accertato_cds_esercizi_precedenti"
    out.append((anno, nome, round(v, 2), "Comune di Milano, bilancio (dati.comune.milano.it, CC BY), capitoli scelti dal nome", "accertamenti, non incassi"))
for anno in sorted({a for a, _ in acc}):
    out.append((anno, "accertato_cds_totale_corrente_piu_precedenti", round(acc.get((anno, "multe_cds"), 0) + acc.get((anno, "multe_cds_esercizi_precedenti"), 0), 2),
                "calcolo da capitoli_usati.csv", "2015: coincide al centesimo con il certificato del Ministero (392.742.549,63)"))

out.sort(key=lambda r: (r[0], r[1]))
dst = os.path.join(base, "multe", "serie_prova.csv")
with open(dst, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["anno", "misura", "euro", "fonte", "nota"])
    w.writerows(out)
print("scritto", dst, len(out), "righe")
