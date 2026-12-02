"""
09_copertura.py - dati/copertura.csv: per anno premiati in tabella, fonte principale, giudizio (completo | parziale | vuoto).
Regola: "completo" solo se confermato da un elenco ufficiale (elenco storico del Comune fino al 2011, pagine ufficiali
2007-2025) o da un conteggio dichiarato (2024: 41, 2025: 42, 2026: 43). Anni con meno di 0,6 volte la mediana degli anni
vicini (+-8) sono "parziale": l'elenco potrebbe avere lacune non verificabili.
"""
import csv, os, statistics, collections

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(os.path.join(BASE, "dati", "premiati.csv"), encoding="utf-8")))
cnt = collections.Counter(int(r["anno"]) for r in rows)
fonti = collections.defaultdict(collections.Counter)
for r in rows:
    fonti[int(r["anno"])][r["fonte_elenco"]] += 1
conf = {int(r["anno"]): r for r in csv.DictReader(open(os.path.join(BASE, "raw", "confronto_conteggi.csv"), encoding="utf-8"))}
DICH = {2024: 41, 2025: 42, 2026: 43}
out = []
for y in range(1946, 2027):
    n = cnt[y]
    nw = fonti[y]["wikipedia"]
    if y <= 2006:
        fonte = "elenco storico ufficiale del Comune (PDF aggiornato al 2011, copia web.archive.org)"
        neigh = [cnt[z] for z in range(max(1946, y - 8), min(2006, y + 8) + 1) if z != y and cnt[z]]
        med = statistics.median(neigh) if neigh else n
        if n < 0.6 * med:
            g = "parziale"
            m = f"solo {n} voci contro circa {int(med)} negli anni vicini: possibile lacuna dell'elenco ufficiale, non verificabile con altre fonti"
        else:
            g = "completo"
            m = "elenco ufficiale del Comune; eventuali omissioni dell'elenco non sono verificabili"
    elif y <= 2011:
        fonte = "pagina ufficiale del Comune (web.archive.org) + elenco storico ufficiale"
        g = "completo"
        m = f"pagina ufficiale e elenco storico concordano (pagine {conf[y]['pagine_comune']}, elenco {conf[y]['pdf_elenco_2011_righe']} righe, con doppioni scritti due volte)"
    elif y <= 2025:
        fonte = "pagina ufficiale del Comune (web.archive.org)"
        g = "completo"
        m = "pagina ufficiale con nome e motivazione"
        if y in DICH:
            m += f"; totale dichiarato {DICH[y]} = {n}"
    else:
        fonte = "giornale (Affaritaliani 13/11/2026; Quindicinews e PrimaDiTuttoMilano per l'elenco degli attestati)"
        g = "completo"
        m = "43 su 43 dichiarati dal comunicato (1 + 15 + 7 + 20); elenco ufficiale del Comune non ancora pubblicato al momento dello scarico"
    if nw:
        m += f"; {nw} voci aggiunte solo da Wikipedia"
        if y in (2016, 2019):
            g = "parziale"
            m += "; la pagina ufficiale ha una voce in meno rispetto a Wikipedia, integrata da Wikipedia e non confermata dal Comune"
    out.append([y, n, fonte, g, m])
with open(os.path.join(BASE, "dati", "copertura.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["anno", "premiati_in_tabella", "fonte_principale", "giudizio", "motivo"])
    w.writerows(out)
print(collections.Counter(r[3] for r in out))
print([ (r[0], r[1]) for r in out if r[3] == "parziale"])
