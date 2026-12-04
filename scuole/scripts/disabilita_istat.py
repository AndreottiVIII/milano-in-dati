"""Alunni con disabilita' ogni 1.000 iscritti, per ordine di scuola: Citta' metropolitana di Milano, Lombardia, Italia.

Uso (si puo' rilanciare, legge solo file locali, nessuna richiesta online):
  python -I -X utf8 scuole/scripts/disabilita_istat.py

FONTE
  ISTAT, dataflow 52_1045 «Scuole» (struttura DCIS_SCUOLE1), scaricati il 2 dicembre 2026 in istat_scarico_2026-12/raw/:
    52_1045_DF_DCIS_SCUOLE1_4  infanzia - indicatori scolastici        (DATA_TYPE=DISAB, FOR, ENROL, ...)
    52_1045_DF_DCIS_SCUOLE1_7  primaria - indicatori scolastici
    52_1045_DF_DCIS_SCUOLE1_10 secondaria I grado - indicatori scolastici
    52_1045_DF_DCIS_SCUOLE1_13 secondaria II grado - indicatori scolastici
    52_1045_DF_DCIS_SCUOLE1_2/5/8/11  scuole, classi e alunni (conteggi: ENR iscritti, CLAS classi)
  Secondo file per il controllo: 52_1044_DF_DCIS_SCUOLE_4/7/10/13 (dataflow gemello, stessi indicatori).
  Si usa sempre TYPE_SCHOOL_MANAGEMENT=ALL, SEX=T, CITIZENSHIP=TOTAL, TYPE_SCHOOL=ALL, SCHOOL_YEAR=ALL:
  mai somme tra livelli diversi.
  Territori: ITC45 Citta' metropolitana (= provincia) di Milano, ITC4 Lombardia, IT Italia. Il comune non c'e'.

METODO E DUBBI RISOLTI (con i soli file locali)
  1) Unita' di misura. UFFICIALE (verificato il 4/12/2026, elenco ISTAT CL_TIPO_DATO_ISTR): DISAB = «iscritti disabili
     per 1000 iscritti». Il passaggio che segue e' il controllo fatto prima della conferma. I file non la scrivono (UNIT_MEAS vuoto, nessuna nota) e non contengono il numero assoluto
     di alunni con disabilita', quindi non si puo' fare «alunni con disabilita' / iscritti». Si ricava cosi':
     a) nella stessa tavola FOR = stranieri / iscritti x 100 e ENROL = iscritti / classi (controllati qui sotto):
        la tavola mescola unita' diverse, quindi DISAB va ricavato a parte;
     b) DISAB e' un rapporto sugli ISCRITTI, non sulle classi: il valore di tutte le scuole (ALL) e' la media dei
        valori di scuole pubbliche (PUB) e paritarie (PRI) pesata con gli iscritti (scarto massimo stampato qui sotto),
        molto meglio che pesata con le classi;
     c) il moltiplicatore e' 1.000: «per 100» darebbe il 73,6% degli alunni delle medie, impossibile; «per 1.000»
        da' in Italia, sommando i quattro ordini, circa il 4-5% degli iscritti, l'ordine di grandezza dei rapporti
        ISTAT sull'inclusione scolastica. Confermata poi dall'etichetta ufficiale: nei limiti della pagina si scrive che e' ufficiale.
  2) Anno. TIME_PERIOD N = anno scolastico (N-1)/N. Controllo: gli iscritti ISTAT della provincia coincidono con quelli
     dei file del Ministero (scuole/raw/miur, ALUCORSOINDCLA*, codici scuola che iniziano per MI, statali+paritarie)
     dell'anno scolastico che FINISCE in N (scarto entro 0,5% dal 2019/20 per primaria e medie), non di quello che comincia in N.
     Prima del 2019/20 i file del Ministero contano con il codice MI anche le scuole di Monza e Brianza: non si confronta.
Scrive docs/scuole/data/disabilita_istat.json (piccolo).
"""
import csv, glob, json, os, pathlib, sys

P = pathlib.Path(__file__).resolve().parents[2]
RAW = P / "istat_scarico_2026-12" / "raw"
MIUR = P / "scuole" / "raw" / "miur"
OUT = P / "docs" / "scuole" / "data" / "disabilita_istat.json"

ORDINI = [  # chiave, nome, file indicatori, file conteggi, ordine nei file del Ministero
    ("infanzia", "Infanzia", "4", "2", None),
    ("primaria", "Primaria", "7", "5", "SCUOLA PRIMARIA"),
    ("medie", "Medie", "10", "8", "SCUOLA SECONDARIA I GRADO"),
    ("superiori", "Superiori", "13", "11", "SCUOLA SECONDARIA II GRADO"),
]
AREE = ["ITC45", "ITC4", "IT"]
ANNI = list(range(2015, 2026))  # TIME_PERIOD; anno scolastico = (N-1)/N
BASE = dict(SEX="T", CITIZENSHIP="TOTAL", TYPE_SCHOOL_MANAGEMENT="ALL", SCHOOL_YEAR="ALL", TYPE_SCHOOL="ALL")


def leggi(nome):
    f = RAW / f"{nome}__4terr_015146.csv"
    d = {}
    for r in csv.DictReader(open(f, encoding="utf-8")):
        k = (r["REF_AREA"], r["DATA_TYPE"], r["SEX"], r["CITIZENSHIP"], r["TYPE_SCHOOL_MANAGEMENT"], r["SCHOOL_YEAR"], r["TYPE_SCHOOL"], int(r["TIME_PERIOD"]))
        assert k not in d, ("doppione", nome, k)
        assert not r["UNIT_MEAS"] and not r["UNIT_MULT"], "il file ora scrive l'unita': rivedere il metodo"
        d[k] = float(r["OBS_VALUE"])
    return d


def v(d, area, dt, anno, **o):
    b = dict(BASE, **o)
    return d.get((area, dt, b["SEX"], b["CITIZENSHIP"], b["TYPE_SCHOOL_MANAGEMENT"], b["SCHOOL_YEAR"], b["TYPE_SCHOOL"], anno))


errori = []
serie, iscritti, pubpri, stime = {}, {}, {}, {}
max_for = max_enrol = 0.0
scarto_iscr, scarto_cla = [], []
for key, nome, fi, fc, _ in ORDINI:
    I = leggi(f"52_1045_DF_DCIS_SCUOLE1_{fi}")
    I2 = leggi(f"52_1044_DF_DCIS_SCUOLE_{fi}")
    C = leggi(f"52_1045_DF_DCIS_SCUOLE1_{fc}")
    serie[key], iscritti[key], pubpri[key] = {}, {}, {}
    for a in AREE:
        s, e = [], []
        for n in ANNI:
            dis, enr = v(I, a, "DISAB", n), v(C, a, "ENR", n)
            s.append(dis); e.append(int(enr))
            # secondo file: stessi valori dove c'e'
            d2 = v(I2, a, "DISAB", n)
            if d2 is not None and d2 != dis:
                errori.append(f"{key} {a} {n}: DISAB 52_1045={dis} 52_1044={d2}")
            # FOR = stranieri/iscritti x100 ; ENROL = iscritti/classi
            frg, cla = v(C, a, "ENR", n, CITIZENSHIP="FRG"), v(C, a, "CLAS", n)
            max_for = max(max_for, abs(v(I, a, "FOR", n) - frg / enr * 100))
            max_enrol = max(max_enrol, abs(v(I, a, "ENROL", n) - enr / cla))
            # ALL = media di PUB e PRI pesata con gli iscritti (o con le classi?)
            dp, dq = v(I, a, "DISAB", n, TYPE_SCHOOL_MANAGEMENT="PUB"), v(I, a, "DISAB", n, TYPE_SCHOOL_MANAGEMENT="PRI")
            ep, eq = v(C, a, "ENR", n, TYPE_SCHOOL_MANAGEMENT="PUB"), v(C, a, "ENR", n, TYPE_SCHOOL_MANAGEMENT="PRI")
            cp, cq = v(C, a, "CLAS", n, TYPE_SCHOOL_MANAGEMENT="PUB"), v(C, a, "CLAS", n, TYPE_SCHOOL_MANAGEMENT="PRI")
            if None not in (dp, dq, ep, eq, cp, cq):
                scarto_iscr.append(abs((dp * ep + dq * eq) / (ep + eq) - dis))
                scarto_cla.append(abs((dp * cp + dq * cq) / (cp + cq) - dis))
            if not (0 < dis < 100):
                errori.append(f"{key} {a} {n}: DISAB fuori scala {dis}")
        serie[key][a], iscritti[key][a] = s, e
        n = ANNI[-1]
        pubpri[key][a] = {"pubbliche": v(I, a, "DISAB", n, TYPE_SCHOOL_MANAGEMENT="PUB"), "paritarie": v(I, a, "DISAB", n, TYPE_SCHOOL_MANAGEMENT="PRI")}
        stime.setdefault(a, {})[key] = [round(x / 1000 * y) for x, y in zip(s, e)]

if max_for > 0.15: errori.append(f"FOR non e' stranieri per 100 iscritti (scarto {max_for:.2f})")
if max_enrol > 0.15: errori.append(f"ENROL non e' iscritti per classe (scarto {max_enrol:.2f})")
mi, mc = max(scarto_iscr), max(scarto_cla)
mi_m, mc_m = sum(scarto_iscr) / len(scarto_iscr), sum(scarto_cla) / len(scarto_cla)
meglio = sum(1 for x, y in zip(scarto_iscr, scarto_cla) if x <= y)
# i valori PUB e PRI sono arrotondati a un decimale: con poche paritarie lo scarto puo' arrivare a qualche decimo
if mi > 0.3 or mi_m >= mc_m: errori.append(f"ALL non e' la media pesata con gli iscritti (scarto max {mi:.2f}, medio {mi_m:.3f} contro {mc_m:.3f})")

# quota implicita in Italia, quattro ordini insieme, se l'unita' e' per 1.000
quota_it = []
for i, n in enumerate(ANNI):
    num = sum(stime["IT"][k][i] for k, *_ in ORDINI)
    den = sum(iscritti[k]["IT"][i] for k, *_ in ORDINI)
    quota_it.append(round(num / den * 100, 2))
if not all(2 < q < 8 for q in quota_it): errori.append(f"quota implicita in Italia fuori dal 2-8%: {quota_it}")

# anno: iscritti ISTAT della provincia contro i file del Ministero (anno scolastico che finisce in N)
mim = {}
for f in glob.glob(str(MIUR / "ALUCORSOINDCLA*.csv")):
    inizio = int(os.path.basename(f)[17:21])
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        if r["CODICESCUOLA"][:2] == "MI":
            k = (r["ORDINESCUOLA"], inizio)
            mim[k] = mim.get(k, 0) + int(r["ALUNNIMASCHI"] or 0) + int(r["ALUNNIFEMMINE"] or 0)
anno_fine, anno_inizio, anno_per_ordine = [], [], {}
for key, nome, fi, fc, om in ORDINI:
    if not om: continue
    for inizio in range(2019, 2025):
        m = mim.get((om, inizio))
        if not m: continue
        e_fine = iscritti[key]["ITC45"][ANNI.index(inizio + 1)]
        e_iniz = iscritti[key]["ITC45"][ANNI.index(inizio)]
        anno_fine.append(abs(e_fine / m - 1) * 100); anno_inizio.append(abs(e_iniz / m - 1) * 100)
        o = anno_per_ordine.setdefault(key, [0.0, 0.0])
        o[0] = max(o[0], abs(e_fine / m - 1) * 100); o[1] = max(o[1], abs(e_iniz / m - 1) * 100)
# primaria e medie devono tornare entro lo 0,5% con l'anno che finisce in N; per tutti gli ordini meglio che con l'anno che comincia
# (le superiori ISTAT restano sempre un po' sopra il Ministero, circa +0,9%, anche nell'anno giusto)
for key, (fi_, in_) in anno_per_ordine.items():
    if fi_ >= in_ or (key in ("primaria", "medie") and fi_ > 0.5):
        errori.append(f"anno {key}: TIME_PERIOD N non torna con l'a.s. (N-1)/N (scarto {fi_:.2f}% contro {in_:.2f}%)")

print(f"FOR = stranieri/iscritti x100: scarto max {max_for:.3f}")
print(f"ENROL = iscritti/classi: scarto max {max_enrol:.3f}")
print(f"DISAB di tutte le scuole = media pesata PUB/PRI: con gli iscritti scarto max {mi:.3f} medio {mi_m:.3f}, con le classi max {mc:.3f} medio {mc_m:.3f}; iscritti meglio in {meglio} casi su {len(scarto_iscr)}")
print("quota implicita in Italia (4 ordini, per 1.000):", quota_it)
print("anno: scarto max % iscritti ISTAT N contro Ministero a.s. (N-1)/N e a.s. N/N+1, 2019/20-2024/25:", {k: (round(a, 2), round(b, 2)) for k, (a, b) in anno_per_ordine.items()})
for k, *_ in ORDINI:
    print(k, {a: (serie[k][a][0], serie[k][a][-1]) for a in AREE})
if errori:
    print("ERRORI:"); [print(" ", e) for e in errori]; sys.exit(1)

out = {
    "fonte": "ISTAT, dataflow 52_1045 Scuole (indicatori scolastici e scuole, classi e alunni), scaricati il 2/12/2026",
    "unita": "alunni con disabilita' ogni 1.000 iscritti (etichetta ISTAT: iscritti disabili per 1000 iscritti)",
    "anni_scolastici": [f"{n-1}/{str(n)[2:]}" for n in ANNI],
    "anno_inizio": [n - 1 for n in ANNI],
    "aree": {"ITC45": "Città metropolitana di Milano", "ITC4": "Lombardia", "IT": "Italia"},
    "ordini": [{"id": k, "nome": nm} for k, nm, *_ in ORDINI],
    "per_mille": serie,
    "iscritti": iscritti,
    "stima_alunni": stime,
    "pubbliche_paritarie_ultimo_anno": pubpri,
    "quota_italia_4_ordini": quota_it,
    "controlli": {
        "secondo_file_uguale": True,
        "for_per_100_scarto_max": round(max_for, 3),
        "media_pesata_iscritti_scarto_max": round(mi, 3),
        "media_pesata_classi_scarto_max": round(mc, 3),
        "media_pesata_iscritti_scarto_medio": round(mi_m, 3),
        "media_pesata_classi_scarto_medio": round(mc_m, 3),
        "anno_scarto_max_pct_per_ordine_fine_inizio": {k: [round(a, 2), round(b, 2)] for k, (a, b) in anno_per_ordine.items()},
    },
}
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
print("scritto", OUT, os.path.getsize(OUT), "byte")
