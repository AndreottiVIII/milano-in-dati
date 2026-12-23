# -*- coding: utf-8 -*-
"""prepara.py - dati della pagina «Milano prima di Milano» (prima-di-milano).

Legge i campioni già trascritti dalle prove ISTAT del 23/12/2026 (cartelle _idee/istat-carta_2026-12-23/<persone|lavoro|vita|novecento|case-voto|giro2-industria|giro2-avanzi>/dati/),
rifà i controlli delle somme contro i totali stampati e scrive un solo file:
    bozze-grafici/prima-di-milano-v2/data/prima.json
Con --pubblica lo copia anche nella pagina pubblicata (docs/prima-di-milano/data/); senza, non tocca docs/.
Nessun numero nuovo: tutto viene dai csv trascritti dalle immagini delle pagine (volumi ISTAT, CC BY 4.0).
Si può rilanciare quante volte si vuole: riscrive il file da capo.
Uso: python -I -X utf8 prima-di-milano/scripts/prepara.py"""
import csv, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(R, "_idee", "istat-carta_2026-12-23")
OUT = os.path.join(R, "bozze-grafici", "prima-di-milano-v2", "data", "prima.json")


def leggi(rel, sep=","):
    with open(os.path.join(P, rel), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=sep))


def i(x):
    x = (x or "").strip()
    return int(x) if x else None


def fl(x):
    x = (x or "").strip()
    return float(x) if x else None


D = {}

# ---------- 1. mutuo soccorso 1862 ----------
M = leggi("case-voto/dati/mutuo_soccorso_1862_milano.csv")
nel_comune = [r for r in M if r["sede"] == "Milano"]
con_soci = [r for r in nel_comune if i(r["totale_effettivi"])]
soci = sum(i(r["totale_effettivi"]) for r in con_soci)
donne = sum(i(r["donne"]) or 0 for r in con_soci)
# Il volume (PDF 16) dice 38 società e 9.924 soci nel comune di Milano. Il Consolato è un coordinamento senza soci
# e i macellai non danno né anno né soci: si contano fra le 38 ma senza numeri.
assert len(nel_comune) == 38, len(nel_comune)
assert soci == 9924, soci
prima = [r for r in nel_comune if i(r["anno_fondazione"]) and i(r["anno_fondazione"]) < 1859]
dopo = [r for r in nel_comune if i(r["anno_fondazione"]) and i(r["anno_fondazione"]) >= 1859]
D["mutuo"] = {
    "societa": [[r["denominazione"], i(r["anno_fondazione"]), i(r["totale_effettivi"]), i(r["donne"]) or 0]
                for r in nel_comune],
    "n": len(nel_comune), "soci": soci, "donne": donne,
    "prima_1859": len(prima), "dal_1859": len(dopo),
    "nel_1860": sum(1 for r in nel_comune if r["anno_fondazione"] == "1860"),
    "torino_societa": 13, "torino_soci_media": 1129,
}

# ---------- 2. ruota degli esposti ----------
E = leggi("vita/dati/esposti_decenni_1791_1870.csv")
dec = []
for r in E:
    v = [i(r[k]) for k in ("entrati_torno_milano", "provenienti_varese_legnano", "trovati_abbandonati_altrove",
                           "presentati_ospizio_o_nati_ospedali", "totale_esposti", "morti_pia_casa_e_fuori")]
    assert sum(v[:4]) == v[4], r["periodo"]
    dec.append([r["periodo"]] + v)
acc = sum(d[5] for d in dec if d[0] != "1861-1870")
assert acc == 179992, acc
ruota_tot = sum(d[1] for d in dec if d[0] != "1861-1870")
RIP = leggi("vita/dati/esposti_ripresi_eta_1843_1854.csv")
rip = [[r["anno_di_eta"], i(r["ripresi"])] for r in RIP]
assert sum(x[1] for x in rip) == 13881
LEG = leggi("vita/dati/esposti_legittimi_1845_1854.csv")
D["ruota"] = {
    "decenni": dec, "accolti_1791_1860": acc, "ruota_1791_1860": ruota_tot,
    "ruota_al_giorno_1851_60": round(dec[6][1] / 3653, 1),
    "tutti_al_giorno_1851_60": round(dec[6][5] / 3653, 1),
    "ripresi": rip, "ripresi_tot": 13881, "ripresi_legittimi": 13063,
    "legittimi": [[i(r["anno"]), i(r["esposti_vivi_torno_milano"]), i(r["presunti_legittimi"])] for r in LEG],
    "parigi_1861": 3768, "milano_1861": 5363,
    "ricevuti_mortalita": 5674, "morti_primo_anno": 2778, "morti_famiglia_pct": 16,
    "dopo_chiusura_prima": 6000, "dopo_chiusura": 1600,
}

# ---------- 3. colera e inchiesta 1885 ----------
I = {r["voce"]: r["valore"] for r in leggi("vita/dati/inchiesta1885_milano_numeri.csv")}
col = []
for a in (1836, 1849, 1854, 1855, 1867, 1873, 1884):
    col.append([a, i(I["colera %d casi" % a]), i(I["colera %d morti" % a])])
assert I["vaccinati 1884"] == "5436"
D["colera"] = {
    "epidemie": col,
    "difterite": [i(I["difterite 1873-1884 casi"]), i(I["difterite 1873-1884 morti"])],
    "vaiolo": [i(I["vaiolo 1865-1884 casi"]), i(I["vaiolo 1865-1884 morti"])],
    "farmacie": 61, "levatrici": 263, "esposti_1884": 6774, "esposti_fuori_1884": 6616,
}
assert 853 + 5266 + 497 == 6616 and 22 + 60 + 76 + 6616 == 6774

# ---------- 4. fuori dalle mura ----------
B = leggi("persone/dati/s1_borghi_1871_1931.csv")
def somma(anno, filtro):
    return sum(i(r["presente"]) for r in B if r["anno"] == anno and filtro(r))
dentro = {1871: somma("1871", lambda r: r["tipo"] == "città"),
          1881: somma("1881", lambda r: r["tipo"] == "mandamento"),
          1901: somma("1901", lambda r: r["tipo"] == "mandamento" and r["nome"] in ("Mandamento I", "Mandamento II", "Mandamento III", "Mandamento IV", "Mandamento V", "Mandamento VI"))}
fuori = {1871: somma("1871", lambda r: r["tipo"].startswith("frazione")),
         1881: somma("1881", lambda r: r["tipo"] in ("sobborgo", "frazione esterna")),
         1901: somma("1901", lambda r: r["nome"] in ("Mandamento VII", "Mandamento VIII"))}
assert dentro == {1871: 199009, 1881: 214004, 1901: 234045}, dentro
assert fuori == {1871: 62976, 1881: 107835, 1901: 257415}, fuori
paesi12 = ("Affori", "Baggio", "Chiaravalle", "Crescenzago", "Gorla", "Greco", "Lambrate", "Musocco", "Niguarda",
           "Precotto", "Quintosole", "Vigentino", "Trenno")
# i 13 comuni annessi nel 1918-1923 (Turro compreso); nel 1931 Turro sta dentro «Milano» e gli ex comuni sono il totale
# stampato del comune (992.036) meno la frazione «Milano» (830.188): le righe stampate sommano 3 in più (errore del volume)
annessi = {1871: somma("1871", lambda r: r["tipo"] == "comune"),
           1901: somma("1901", lambda r: r["tipo"] == "comune"),
           1931: 992036 - 830188}
assert annessi == {1871: 30717, 1901: 48186, 1931: 161848}, annessi
paesi = []
for nome in ("Greco", "Affori", "Musocco", "Lambrate", "Crescenzago", "Baggio", "Vigentino", "Trenno", "Niguarda",
             "Chiaravalle", "Gorla", "Precotto"):
    v = []
    for a in ("1871", "1901", "1931"):
        x = [r for r in B if r["anno"] == a and r["nome"].startswith(nome if not (nome == "Vigentino" and a == "1871") else "Quintosole")
             and r["tipo"] in ("comune", "frazione di censimento")]
        v.append(i(x[0]["presente"]))
    paesi.append([nome, v])
D["mura"] = {"anni": [1871, 1881, 1901], "dentro": [dentro[a] for a in (1871, 1881, 1901)],
             "fuori": [fuori[a] for a in (1871, 1881, 1901)],
             "annessi": [[1871, annessi[1871]], [1901, annessi[1901]], [1931, annessi[1931]]],
             "milano_1931": 830188, "paesi": paesi,
             "borghi_1871": sorted([[r["nome"], i(r["presente"])] for r in B if r["anno"] == "1871" and r["tipo"].startswith("frazione")], key=lambda x: -x[1])}

# ---------- 5 e 6. cause di morte ----------
G = leggi("vita/dati/cause_milano_gruppi.csv")
cause = {}
for k in ("tubercolosi", "difterite", "febbre_tifoide", "morbillo", "vaiolo", "suicidi"):
    cause[k] = [[i(r["anno"]), i(r[k]), fl(r[k + "_per10000"])] for r in G if r[k] != ""]
tot = leggi("vita/dati/cause/totali_milano.csv")
D["cause"] = {"serie": cause, "abitanti": [[i(r["anno"]), i(r["abitanti_sito"])] for r in G],
              "totali": [[i(r["anno"]), i(r["totale_stampato"]), i(r["morti_sito_nascite"])] for r in tot],
              "tbc_1881": [[r["citta"], fl(r["tubercolosi_e_tisi"]), fl(r["difterite_e_crup"])] for r in leggi("vita/dati/cause_1881_tassi_12_citta.csv")],
              "difterite_1896": {"Milano": 274, "Napoli": 24}}
C = leggi("vita/dati/cause/cause_milano_campione.csv")
anni = {}
for r in C:
    if r["citta"] == "Milano" and r["anno"] in ("1917", "1918"):
        anni.setdefault(r["causa_come_stampata"], {})[r["anno"]] = i(r["valore"]) or 0
tg = anni.pop("Totale generale")
assert (tg["1917"], tg["1918"]) == (11788, 18409)
s17 = sum(v.get("1917", 0) for v in anni.values()); s18 = sum(v.get("1918", 0) for v in anni.values())
assert (s17, s18) == (11788, 18409), (s17, s18)
gruppi = [("Influenza", ["Influenza"]),
          ("Broncopolmonite", ["Bronco polmonite acuta"]),
          ("Polmonite", ["Polmonite crupale"]),
          ("Tubercolosi", ["Tubercolosi disseminata e polmonare", "Altre forme tubercolari"]),
          ("Malattie del cuore", ["Malattie del cuore"]),
          ("Apoplessia", ["Apoplessia e congestione cerebrale"]),
          ("Ferite di guerra", ["Morte violenta per ferite riportate in guerra"])]
usate = set(); righe = []
for nome, voci in gruppi:
    righe.append([nome, sum(anni[v].get("1917", 0) for v in voci), sum(anni[v].get("1918", 0) for v in voci)])
    usate |= set(voci)
righe.append(["Tutte le altre", sum(v.get("1917", 0) for k, v in anni.items() if k not in usate),
              sum(v.get("1918", 0) for k, v in anni.items() if k not in usate)])
assert sum(r[1] for r in righe) == 11788 and sum(r[2] for r in righe) == 18409
resp = sum(r[2] - r[1] for r in righe[:4])
D["spagnola"] = {"cause": righe, "tot1917": 11788, "tot1918": 18409, "in_piu_resp": resp,
                 "altre_citta_influenza_1918": [["Roma", 4716], ["Torino", 2793], ["Milano", 2780], ["Napoli", 2700]]}
print("spagnola: morti in più", 18409 - 11788, "di cui influenza, polmoniti, tubercolosi", resp)

# ---------- 7. fabbriche 1891 ----------
F = leggi("lavoro/dati/fabbriche_milano_1893_riepilogo.csv")
tot = F[-1]; F = F[:-1]
assert sum(i(r["opifici"]) for r in F) == 1564 and sum(i(r["lavoranti"]) for r in F) == 50561
nomi = {"IV": "Meccanica", "XV": "Varie: gomma, bottoni, cravatte, biancheria", "IX e": "Altre tessili: nastri, maglie",
        "XIII": "Tipografie e litografie", "VII": "Chimica", "X": "Pelli", "XI": "Legno", "VI.": "Fornaci",
        "III": "Metallurgia", "IX a": "Seta", "XII": "Carta", "VIII": "Alimentari", "IX f": "Tintoria e stampa dei tessuti",
        "XVI": "Manifattura tabacchi"}
fab = []; resto = [0, 0]
for r in F:
    k = r["industria"]
    if k.startswith("XVI"): chiave = "XVI"
    elif k.startswith("VI. Fornaci"): chiave = "VI."
    elif k.startswith("IX e"): chiave = "IX e"
    elif k.startswith("IX a"): chiave = "IX a"
    elif k.startswith("IX f"): chiave = "IX f"
    elif k.startswith("IV."): chiave = "IV"
    elif k.startswith("XV."): chiave = "XV"
    elif k.startswith("XIII."): chiave = "XIII"
    elif k.startswith("VII."): chiave = "VII"
    elif k.startswith("X."): chiave = "X"
    elif k.startswith("XI."): chiave = "XI"
    elif k.startswith("III."): chiave = "III"
    elif k.startswith("XII."): chiave = "XII"
    elif k.startswith("VIII."): chiave = "VIII"
    else: chiave = None
    if chiave:
        fab.append([nomi[chiave], i(r["opifici"]), i(r["lavoranti"])])
    else:
        resto[0] += i(r["opifici"]); resto[1] += i(r["lavoranti"])
fab.sort(key=lambda x: -x[2])
fab.append(["Altre (illuminazione, cotone, lino, lana, cave, cappelli, minerali)"] + resto)
assert sum(x[2] for x in fab) == 50561 and resto == [101, 2923], resto
D["fabbriche"] = {"industrie": fab, "opifici": 1564, "lavoranti": 50561, "abitanti_1891": 414575,
                  "locomotive": [5, 2750], "pirelli": 1350, "richard": 900, "biancheria": [19, 1438], "cravatte": [21, 1190],
                  "bottoni": [10, 1150], "velocipedi": [9, 60]}

# ---------- 8. dove erano nati ----------
N = leggi("persone/dati/s9_nati_nel_comune_citta_1901.csv")
D["nati"] = {"citta": sorted([[r["citta"], i(r["nati_nel_comune"]), i(r["presenti_totale"])] for r in N], key=lambda x: x[1] / x[2]),
             "adulti_1911": [133489, 425479], "bambini_1911": [111831, 144573],
             "milano_anni": [[1901, 43.4], [1911, 42.2], [1931, 41.4]],
             "pugliesi": [[1901, 1317], [1911, 4870], [1931, 22579]], "lombardi_1901": [195447, 491460]}
assert [r for r in N if r["citta"] == "Milano"][0]["nati_nel_comune"] == "213230"

# ---------- 9. mestieri ----------
S = leggi("persone/dati/s14_mestieri_1951.csv")
assert sum(i(r["totale"]) for r in S) == 605724 and sum(i(r["maschi"]) for r in S) == 404289
S.sort(key=lambda r: -i(r["totale"]))
brevi = {"Contabili, ragionieri, impiegati amministrativi, stenografi, dattilografi": "Impiegati, contabili, dattilografi",
         "Sarti, pellicciai, cappellai, camiciai, magliai, borsettieri, tappezzieri": "Sarti, cappellai, magliai",
         "Domestici presso famiglie private": "Domestici in famiglia",
         "Laminatori, trafilatori, fucinatori, saldatori": "Laminatori, saldatori",
         "Esercenti di negozio": "Negozianti",
         "Guardiani di fabbricati, uscieri, bidelli, sagrestani": "Custodi, uscieri, bidelli",
         "Montatori, collaudatori, riparatori, meccanici generici": "Montatori, meccanici",
         "Arti e mestieri vari o non specificati": "Mestieri vari",
         "Commessi di vendita, cassieri di negozio, fattorini": "Commessi, cassieri, fattorini",
         "Elettricisti, elettrotecnici, radiotecnici": "Elettricisti",
         "Amministratori titolari d'azienda e amministratori delegati": "Titolari e amministratori d’azienda",
         "Autisti, motoristi": "Autisti",
         "Utensilisti e attrezzisti di officina": "Utensilisti di officina",
         "Periti, ufficiali di macchina, piloti, disegnatori, telefonisti": "Periti, disegnatori, telefonisti",
         "Imbottigliatori, imballatori": "Imbottigliatori, imballatori",
         "Portieri di case di abitazione": "Portieri di casa"}
D["mestieri"] = {"top": [[brevi.get(r["professione"], r["professione"]), r["professione"], i(r["maschi"]), i(r["femmine"])] for r in S[:16]],
                 "attivi_1951": 605724, "donne_1951": 605724 - 404289,
                 "sarte_1901": [28260, 3596], "sarte_1951": [25679, 33817],
                 "servizio_1901": [26657, 21815], "occupati_1901": [276511, 98939],
                 "spariti_1901": [["Facchini pubblici, attacchini, acquaioli, accendifanali", 4776],
                                  ["Cavacessi, spazzaturai, accalappiacani", 1224],
                                  ["Saltimbanchi, prestigiatori, suonatori ambulanti", 682],
                                  ["Affittacamere (donne)", 309], ["Spazzacamini", 101], ["Lustrascarpe", 30]]}
V1901 = leggi("persone/dati/s14_mestieri_1901_voci.csv")
def voce(nome):
    return sum(i(r["femmine"]) for r in V1901 if r["voce"].startswith(nome))
sarte = voce("Sarti e modiste") + voce("Fabbricanti di oggetti di biancheria") + voce("Fabbricanti di cravatte") + voce("Cappellai")
assert sarte == 28260, sarte

# ---------- 10. Milano nel 1904 ----------
VC = [r for r in leggi("novecento/dati/veicoli_cani_1904_1907.csv", ";") if r["data_riferimento"] == "1904-01-01"]
POP = {r["citta"]: i(r["popolazione_presente_1lug1904"]) for r in leggi("novecento/dati/popolazione_1904.csv", ";")}
voci = [("automobili", "Automobili"), ("motociclette", "Motociclette"), ("biciclette", "Biciclette tassate"),
        ("cani_tassati", "Cani tassati"), ("vetture_private", "Carrozze private")]
righe = []
for k, nome in voci:
    mi = i([r for r in VC if r["citta"] == "Milano"][0][k])
    altre = [[r["citta"], i(r[k]) or 0] for r in VC if r["citta"] != "Milano"]
    righe.append([nome, mi, sum(x[1] for x in altre), altre])
pop_mi = POP["Milano"]; pop_tot = sum(POP.values())
assert righe[0][1] == 445 and righe[0][2] == 468
D["anno1904"] = {"voci": righe, "pop_milano": pop_mi, "pop_nove": pop_tot,
                 "bici_1907": 25358, "domestiche_1907": 20495, "domestici_1907": 2700}

# ---------- 11. carne, osterie, scioperi ----------
CA = leggi("novecento/dati/carne_a_testa_1904_1911.csv", ";")
citta = ["Milano", "Torino", "Genova", "Roma", "Bologna", "Firenze", "Venezia", "Palermo", "Napoli"]
D["carne"] = {"anni": [1904, 1906, 1908, 1911], "citta": citta,
              "kg": [[fl(next((r["totale_stampato"] for r in CA if r["citta"] == c and r["anno"] == str(a)), "")) for a in (1904, 1906, 1908, 1911)] for c in citta],
              "osterie_1907": 3180, "abitanti_per_osteria": 180, "caffe_1907": 460, "cinematografi_1907": 82,
              "scioperi": {"1906": [35, 4568, "Torino", 66, 24437], "1909": [50, 8557]},
              "vino_1908": 160, "polli_1908": 3777645}
SC = leggi("novecento/dati/scioperi_1906_1909.csv", ";")
s09 = sorted([[r["citta"], i(r["scioperi"])] for r in SC if r["anno"] == "1909" and r["scioperi"]], key=lambda x: -x[1])
assert s09[0] == ["Milano", 50], s09
D["carne"]["scioperi_1909_citta"] = s09

# ---------- 12. case strette ----------
T = leggi("case-voto/dati/stanze_persone_1911_centro.csv")
tot_row = T[-1]; T = T[:-1]
cols = ["p%d" % k for k in range(1, 21)] + ["p21piu"]
for r in T:
    assert sum(i(r[c]) for c in cols) == i(r["abitazioni"]), r["stanze"]
# raggruppo: stanze 1, 2, 3, 4, 5 e più; persone 1..8, 9 e più
st = [["1"], ["2"], ["3"], ["4"], ["5", "6", "7", "8", "9", "10", "11+"]]
pe = [["p%d" % k] for k in range(1, 9)] + [["p%d" % k for k in range(9, 21)] + ["p21piu"]]
mat = [[sum(i(r[c]) for r in T if r["stanze"] in s for c in p) for p in pe] for s in st]
assert sum(map(sum, mat)) == 153484
# le stesse caselle in persone: case per numero di persone (per «21 e più» si contano 21 persone, sono 4 case)
peso = {c: k for k, c in enumerate(cols, 1)}
matp = [[sum(i(r[c]) * peso[c] for r in T if r["stanze"] in s for c in p) for p in pe] for s in st]
assert abs(sum(map(sum, matp)) - 545535) < 100, sum(map(sum, matp))
# persone in case con più di 2 persone per stanza (calcolo sulla matrice intera, la cucina conta come stanza)
oltre = 0
for r in T:
    s = 11 if r["stanze"] == "11+" else int(r["stanze"])
    for k, c in enumerate(cols, 1):
        if r["stanze"] != "11+" and k > 2 * s:
            oltre += k * i(r[c]) if c != "p21piu" else 0
assert abs(100 * oltre / 545535 - 32.4) < 0.05, oltre   # il 32,4% del rapporto (righe 11+ stanze escluse qui: cambia di 0,01 punti)
Z = leggi("case-voto/dati/zone_1951_tav8.csv")
zone = [[r["zona"], r["nome"], i(r["occupanti"]), i(r["stanze_totale"]), i(r["occupanti_altri_alloggi"])] for r in Z if r["zona"] != "COMUNE"]
assert sum(z[2] for z in zone) == 1219957 and sum(z[3] for z in zone) == 1006256
assert sum(z[4] for z in zone) == 25218
D["case"] = {"stanze": ["1 stanza", "2 stanze", "3 stanze", "4 stanze", "5 o più"], "persone": ["1", "2", "3", "4", "5", "6", "7", "8", "9 e più"],
             "mat_1911": mat, "matp_1911": matp, "case_1911": 153484, "abitanti_1911": 545535,
             "oltre2": [[1911, 32.4, "centro principale"], [1931, 26.0, "comune"], [1951, 19.3, "comune"]],
             "una_stanza": [[1881, 26.4], [1911, 19.1], [1931, 17.2]],
             "zone_1951": zone, "fortuna_1951": [25218, 10938], "nove_in_una_1911": 50}

# ---------- 13. il bagno ----------
SE = leggi("case-voto/dati/serie_case_milano.csv")
bagno = [[i(r["anno"]), fl(r["quota_pct"]), i(r["valore"]), i(r["base"])] for r in SE if r["voce"] in ("case con bagno", "case con vasca o doccia")]
fuori = [[i(r["anno"]), fl(r["quota_pct"]), i(r["valore"]), i(r["base"])] for r in SE if r["voce"] == "gabinetto fuori casa"]
for b in bagno + fuori:
    assert abs(100 * b[2] / b[3] - b[1]) < 0.06, b
D["bagno"] = {"bagno": bagno, "fuori": fuori, "latrina_1931": 56.9, "cucina_no_1931": 28.8, "termo_1931": 19.0,
              "bagno_citta_1931": [["Roma", 28.4], ["Milano", 23.5], ["Firenze", 17.6], ["Genova", 17.0], ["Torino", 8.6], ["Napoli", 7.6]]}

# ---------- giro 2 (23/12/2026): meccanica, operai 1911, cascine, ruota dopo la chiusura, proprietari 1921 ----------
AV = "giro2-avanzi/dati/"
IN = "giro2-industria/dati/"

# meccanica 1891-1951: addetti di fabbrica (senza i cantieri edili)
with open(os.path.join(P, IN + "serie_industria_1891_1951.json"), encoding="utf-8") as f:
    SI = json.load(f)
assert [s["anno"] for s in SI] == [1891, 1911, 1927, 1937, 1951]
for s in SI:
    assert s["fabbriche"] == s["totale"] - (s["costruzioni"] or 0)
    assert abs(100 * s["metalli"] / s["fabbriche"] - s["quota_metalli_fabbriche"]) < 0.06
metallurgia = [x for x in fab if x[0] == "Metallurgia"][0][2]
meccanica = [x for x in fab if x[0] == "Meccanica"][0][2]
assert meccanica + metallurgia == SI[0]["metalli"] == 11394
D["meccanica"] = {
    "serie": [[s["anno"], s["fabbriche"], s["metalli"], s["tessile"]] for s in SI],
    "meccanica_1891": meccanica, "metallurgia_1891": metallurgia,
    "motori": [[1911, 12193], [1927, 45120], [1937, 107324]],
    "densita_1927": {"Milano": 287.5, "Torino": 290.2},
}

# operai e ragazzi, 1911
CL = leggi(IN + "1911_classi_comune_milano.csv", ";")
CT = [r for r in leggi(IN + "1911_categorie_comune_milano.csv", ";") if r["categoria"] == "Industrie in complesso"][0]
col_op = ("operai_m_sotto15", "operai_m_sopra15", "operai_f_sotto15", "operai_f_sopra15")
for r in CL:
    assert sum(i(r[c]) for c in col_op) == i(r["operai"]), r["classe"]
assert sum(i(r["operai"]) for r in CL) == 129060
# [nome del volume, operai, operaie, sotto i 15 anni (maschi), sotto i 15 anni (femmine)]
grandi = [[r["classe"], i(r["operai"]), i(r["operai_f_sotto15"]) + i(r["operai_f_sopra15"]),
           i(r["operai_m_sotto15"]), i(r["operai_f_sotto15"])] for r in CL if i(r["operai"]) >= 1000]
assert len(grandi) == 21, len(grandi)
tot_f = i(CT["operai_f_sotto15"]) + i(CT["operai_f_sopra15"])
assert (i(CT["operai"]), tot_f, i(CT["operai_m_sotto15"]), i(CT["operai_f_sotto15"])) == (129060, 37018, 7130, 4345)
DIM = leggi(IN + "1911_imprese_per_dimensione_comune_milano.csv", ";")
D["operai1911"] = {"classi": grandi, "operai": 129060, "operaie": 37018, "ragazzi_m": 7130, "ragazzi_f": 4345,
                   "imprese": 8238, "imprese_fino_5": 4531, "imprese_oltre_1000": 8}

# cascine: i 90 nomi elencati dal censimento del 1951 fuori dal centro «Milano», seguiti in otto censimenti
sys.path.insert(0, os.path.join(P, "giro2-avanzi", "script"))
from confronto_cascine import ALIAS, norm
ANNI = [1951, 1961, 1971, 1981, 1991, 2001, 2011, 2021]
per_anno = {}
for a in ANNI:
    voci = []
    for r in leggi(AV + "localita_%d.csv" % a):
        if r["tipo"] == "case_sparse":
            continue
        n = norm(r["nome"])
        voci.append((n, ALIAS.get(n, (n, ""))[0], i(r["residenti_%d" % a])))
    per_anno[a] = voci
nomi = []
for r in leggi(AV + "localita_1951.csv"):
    if r["tipo"] == "case_sparse" or norm(r["nome"]) == "milano":
        continue
    n = norm(r["nome"])
    k = ALIAS.get(n, (n, ""))[0]
    mostra = re.sub(r"^Cascina ", "", re.sub(r"\s*\(.*?\)|\*", "", r["nome"]).strip())
    valori, insieme = [], []
    for a in ANNI:
        righe_k = [v for v in per_anno[a] if v[1] == k]
        if not righe_k:
            valori.append(None)
            continue
        if k == "selvanesco e gaggiolo":
            # separati fino al 1971; dal 1991 l'ISTAT ne fa un nucleo solo
            proprie = [v for v in righe_k if v[0] == n]
            if proprie:
                valori.append(proprie[0][2])
            else:
                valori.append(sum(v[2] for v in righe_k))
                insieme.append(a)
        else:
            valori.append(sum(v[2] for v in righe_k))
    if r["tipo"] == "centro":
        tipo = "borgo"
    elif r["nome"].startswith(("Cascina ", "Cascinazza", "Cascinetta", "Cascinette", "Cassinazza", "Cassinetta")):
        tipo = "cascina"
    elif r["nome"].startswith("Molino "):
        tipo = "mulino"
    else:
        tipo = "altro"
    nomi.append([mostra, tipo, valori, insieme])
conta_tipi = {t: sum(1 for x in nomi if x[1] == t) for t in ("borgo", "cascina", "mulino", "altro")}
assert len(nomi) == 90 and conta_tipi == {"borgo": 7, "cascina": 71, "mulino": 6, "altro": 6}, conta_tipi
assert sum(x[2][0] for x in nomi) == 13755 - 415
RIE = leggi(AV + "riepilogo_localita.csv")
assert [i(r["anno"]) for r in RIE] == ANNI and [i(r["nuclei"]) for r in RIE] == [83, 78, 35, 10, 3, 5, 5, 6]
D["cascine"] = {
    "anni": ANNI, "nomi": nomi, "tipi": conta_tipi,
    "trovati": [sum(1 for x in nomi if x[2][k] is not None) for k in range(8)],
    # anno, nuclei abitati, abitanti dei nuclei, case sparse, tutti gli abitanti fuori dal centro «Milano»
    "riepilogo": [[i(r["anno"]), i(r["nuclei"]), i(r["residenti_nuclei"]), i(r["case_sparse"]), i(r["fuori_dal_centro_Milano"])] for r in RIE],
    "carcere_2021": 831, "campo_2021": 270,
}
assert D["cascine"]["trovati"][0] == 90 and D["cascine"]["trovati"][7] == 10, D["cascine"]["trovati"]
print("cascine: nomi del 1951 ritrovati a ogni censimento", D["cascine"]["trovati"])

# la ruota dopo la chiusura (1887)
RD = {r["voce"]: i(r["valore"]) for r in leggi(AV + "ruota_dopo_chiusura.csv")}
p = "brefotrofio_milano_1887_"
assert RD[p + "presenti_1_gennaio"] + RD[p + "ammessi"] - RD[p + "morti"] - RD[p + "cessati_altro"] == RD[p + "rimasti_31_dicembre"]
l54 = [r for r in D["ruota"]["legittimi"] if r[0] == 1854][0]
D["ruota"]["confronto"] = {"ruota_1854": [l54[2], l54[1]], "ammessi_1887": [RD[p + "ammessi_legittimi"], RD[p + "ammessi"]],
                           "presenti_1887": RD[p + "presenti_1_gennaio"], "morti_1887": RD[p + "morti"]}

# proprietari di case o terreni, censimento 1921, Lombardia, Tav. XXIV A (p. 647) e B (p. 650): [uomini, donne]
pr = {"solo terreni": [943, 591], "solo fabbricati": [3079, 2211], "terreni e fabbricati": [3908, 2173]}
uomini = sum(v[0] for v in pr.values())
donne_pr = sum(v[1] for v in pr.values())
assert (uomini, donne_pr, uomini + donne_pr) == (7930, 4975, 12905)
D["case"]["proprietari_1921"] = {"tutti": uomini + donne_pr, "donne": donne_pr, "per_mille": 17}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
txt = json.dumps(D, ensure_ascii=False, separators=(",", ":"))
open(OUT, "w", encoding="utf-8").write(txt)
print("scritto", OUT, len(txt.encode("utf-8")), "byte")
# La copia nella pagina pubblicata si fa solo alla pubblicazione, chiedendola: python ... prepara.py --pubblica
pub = os.path.join(R, "docs", "prima-di-milano", "data")
if "--pubblica" in sys.argv and os.path.isdir(os.path.dirname(pub)):
    os.makedirs(pub, exist_ok=True)
    open(os.path.join(pub, "prima.json"), "w", encoding="utf-8").write(txt)
    print("copiato anche in", pub)
