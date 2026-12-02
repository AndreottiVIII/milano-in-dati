"""
07_prepara_batch.py - prepara i file per la lettura delle motivazioni 2007-2026 (5 lotti per anno).
Entrata: raw/base_premiati.csv ; uscita: raw/classificazione/in_N.csv (id, anno, categoria, nome_pulito, tipo_provvisorio, motivazione)
Le motivazioni restano in raw/ (fuori dal sito).
"""
import csv, os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "raw")
D = os.path.join(RAW, "classificazione"); os.makedirs(D, exist_ok=True)
rows = [r for r in csv.DictReader(open(os.path.join(RAW, "base_premiati.csv"), encoding="utf-8")) if int(r["anno"]) >= 2007]
groups = {1: (2007, 2010), 2: (2011, 2014), 3: (2015, 2018), 4: (2019, 2022), 5: (2023, 2026)}
for n, (a, b) in groups.items():
    sel = [r for r in rows if a <= int(r["anno"]) <= b]
    with open(os.path.join(D, f"in_{n}.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "anno", "categoria", "nome_pulito", "tipo_provvisorio", "motivazione"])
        for r in sel:
            w.writerow([r["id"], r["anno"], r["categoria"], (r["nome_pulito"] or r["nome_fonte"]), r["tipo"], r["motivazione"]])
    print(n, a, b, len(sel))
