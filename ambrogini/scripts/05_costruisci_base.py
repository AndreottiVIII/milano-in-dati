"""
05_costruisci_base.py

Unisce le fonti in una tabella di base (una riga per premiato) SENZA ancora la classificazione fine
(ambito/imprenditore per le righe con motivazione: la fa il passo 06 con le letture delle motivazioni).

FONTI (vedi NOTE.md):
  1946-2006  PDF ufficiale del Comune "Benemerenze civiche, elenco aggiornato all'anno 2011" (copia web.archive.org)
  2007-2025  pagine ufficiali del Comune (copie web.archive.org) con motivazione; per 2007-2011 confronto con il PDF
  2026       comunicati ripresi da Affaritaliani (13/11/2026)
  Wikipedia it "Ambrogino d'oro" (CC BY-SA): solo confronto (controlli) e, dove serve, forma del nome.
USCITE: raw/base_premiati.csv (con motivazione, resta in raw/), raw/da_classificare.csv
Riprendibile: tutti gli input sono file locali gia' scaricati.
"""
import csv, os, re, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ambrlib as L
import anagrafica as A
from overrides import NOME_FIX, TIPO_OVERRIDE, PDF_NOME_FIX, MATCH_FORCE, SESSO_OVERRIDE

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "raw")

PDF_URL = ("https://web.archive.org/web/20160304030347/http://www.comune.milano.it/dseserver/ambrogini/attach/"
           "elenco%20CIVICHE%20BENEMERENZE_storiche.pdf")
AFF_URL = ("https://www.affaritaliani.it/milano/ambrogini-doro-2026-tutti-i-43-premiati-albertini-antonacci-"
           "versace-esclusi-fiano-e-san-siro.html")

ACRONYMS = {"onlus", "odv", "ets", "aps", "asd", "ssd", "srl", "spa", "snc", "sas", "fc", "ac", "us", "cus", "ail",
            "avis", "airc", "acli", "cgil", "cisl", "uil", "anpi", "cai", "fai", "csrc", "cisom", "ciai", "gils",
            "ipsia", "cdi", "clo", "cnr", "irccs", "nitp", "aias", "ais", "anesv", "acra", "aivis", "cna", "afi",
            "mab", "tsrm", "pstrp", "ssd", "api", "aip", "arci", "agesci", "fimaa", "ciessevi", "cidiesse", "caf",
            "acp", "cig", "ofs", "gea", "oms", "unicef", "sos", "aspes", "apm", "lapiss", "cisgem", "fico", "dj", "tv",
            "ctm", "milan", "cai", "ssd", "a.s.d.", "s.r.l.", "s.n.c.", "a.s.d.v.", "p.a.", "ii", "iii", "iv"}


def fix_chars(s):
    s = s.replace("‚", "è").replace("…", "à")
    s = re.sub(r"\bSOCIETA'", "SOCIETÀ", s)
    s = re.sub(r"\bCOMUNITA'", "COMUNITÀ", s)
    s = re.sub(r"\bUNIVERSITA'", "UNIVERSITÀ", s)
    s = re.sub(r"\bCITTA'", "CITTÀ", s)
    s = re.sub(r"\bSocieta'", "Società", s)
    return s


def title_entity(name):
    """ente scritto tutto maiuscolo -> maiuscola iniziale, sigle e numeri lasciati."""
    letters = [c for c in name if c.isalpha()]
    if not letters or not all(c.isupper() for c in letters):
        return name
    out = []
    for i, t in enumerate(name.split(" ")):
        core = re.sub(r"[^A-Za-zÀ-ÿ.]", "", t)
        low = core.lower().replace(".", "")
        if low in ACRONYMS or re.fullmatch(r"([A-Z]\.)+", core) or (len(low) <= 2 and low not in L.PARTICLES and low not in {"il", "la", "lo", "le", "un"}):
            out.append(t)
        elif i > 0 and t.lower() in L.PARTICLES | {"il", "la", "lo", "le", "e", "ed", "per", "in", "con", "a", "al", "alla", "dei", "del", "della", "delle", "degli", "dell'", "d'"}:
            out.append(t.lower())
        else:
            out.append(re.sub(r"([A-Za-zÀ-ÿ])([A-Za-zÀ-ÿ’']*)", lambda m: m.group(1).upper() + m.group(2).lower(), t))
    return " ".join(out)


def cat_pdf(t):
    s = t.lower().replace(" ", "")
    mem = "a.m" in s
    if "grande" in s:
        return "grande_medaglia", mem
    if "oro" in s:
        return ("medaglia_memoria" if mem else "medaglia_oro"), mem
    if "arg" in s or "bronz" in s:
        return "altro", mem
    return "attestato", mem


def cat_page(h):
    s = h.lower()
    s = re.sub(r"^inserire il\s*", "", s)
    mem = "memoria" in s
    if "grand" in s:
        return "grande_medaglia", mem
    if "medagli" in s:
        return ("medaglia_memoria" if mem else "medaglia_oro"), mem
    if "attestat" in s:
        return "attestato", mem
    return None, mem


# ------------------------------------------------------------------ PDF
def pdf_person(raw):
    d = L.split_pdf_name(raw)
    sur = L.smart_title(d["surname"]) if d["surname"] else ""
    given = " ".join(d["given"])
    return sur, given, d["titles"], d["notes"]


def tidy_apostrophes(tok):
    if tok.endswith("'") and len(tok) > 2 and tok[-2].lower() in "aeiou":
        return tok[:-1] + {"a": "à", "e": "è", "i": "ì", "o": "ò", "u": "ù"}[tok[-2].lower()]
    return tok


def make_pdf_records():
    rows = [r for r in csv.DictReader(open(os.path.join(RAW, "elenco_storico_2011_parsed.csv"), encoding="utf-8"))]
    out = []
    for r in rows:
        y = int(r["anno"])
        if y < 1946:
            continue
        raw = fix_chars(r["nome_grezzo"]).strip()
        raw = PDF_NOME_FIX.get(raw, raw)
        cat, mem = cat_pdf(r["tipo_grezzo"])
        note = []
        if "arg" in r["tipo_grezzo"].lower():
            note.append("medaglia d'argento")
        if "bronz" in r["tipo_grezzo"].lower():
            note.append("medaglia di bronzo")
        titles = []
        override = TIPO_OVERRIDE.get(raw.upper())
        is_ent = L.entity_score(raw)
        has_person_title = False
        if is_ent:
            ws = L.split_pdf_name(raw)
            if any(L.title_key(t) in {"maestro", "suor", "ved", "don", "padre"} for t in raw.split()) and not (set(L.words(raw)) & L.STRONG_ENTITY):
                is_ent = False
                has_person_title = True
        if override == "ente":
            is_ent = True
        elif override == "persona":
            is_ent = False
        rec = dict(anno=y, categoria=cat, alla_memoria=1 if mem else 0, nome_fonte=r["nome_grezzo"].strip(),
                   fonte_elenco="archivio_comune", fonte_url=PDF_URL, ha_motivazione=0, motivazione="",
                   classificazione="", note=[*note], titoli=[], tipo="", sesso="", ambito="",
                   imprenditore="", religioso="")
        if is_ent:
            nm = title_entity(raw)
            nm = re.sub(r"\s+", " ", nm)
            rec.update(nome=nm, tipo="ente", sesso="")
            amb = A.ambito_ente(raw)
            rec["ambito"] = amb or ""
            rec["classificazione"] = "nome" if amb else "incerta"
            rec["religioso"] = 1 if amb == "religione" else 0
            rec["imprenditore"] = ""
        else:
            # coppie / gruppi
            pair = re.split(r"\s+(?:-|e)\s+(?=[A-ZÀ-Ý]{2})", raw)
            if len(pair) == 2 or re.search(r",\s*[A-Z]{3,}.*\be\b", raw) and False:
                names = []
                tit = []
                for p in pair:
                    s_, g_, t_, n_ = pdf_person(p)
                    names.append((" ".join(tidy_apostrophes(x) for x in g_.split()) + " " + s_).strip())
                    tit += t_
                nm = " e ".join(names)
                rec.update(nome=nm, tipo="persona", sesso="coppia_gruppo", titoli=tit)
                rec["note"].append("due persone nella stessa riga")
            else:
                s_, g_, t_, n_ = pdf_person(raw)
                g_ = " ".join(tidy_apostrophes(x) for x in g_.split())
                g_ = " ".join(x.capitalize() if x.isupper() and len(x) > 1 else x for x in g_.split())
                nm = (g_ + " " + s_).strip()
                nm = re.sub(r"\s+", " ", nm)
                rec.update(nome=nm, tipo="persona", titoli=t_)
                if n_:
                    rec["note"].append("in fonte: " + "; ".join(n_))
                sx = A.sex_from_titles(t_ + [w for w in raw.split() if L.title_key(w) in A.FEMALE_TITLE_KEYS])
                first = g_.split()[0] if g_ else ""
                sg = A.sex_from_given(first) if first else None
                if sx and sg and sx != sg:
                    rec["note"].append("titolo e nome in contrasto sul sesso")
                rec["sesso"] = sx or sg or "incerto"
                if raw.upper() in SESSO_OVERRIDE:
                    rec["sesso"] = SESSO_OVERRIDE[raw.upper()]
                    rec["note"].append("sesso dedotto da conoscenza generale")
                rec["_sesso_da"] = "titolo" if sx else ("nome" if sg else "")
                amb, rel = A.ambito_persona_da_titoli(t_, raw.split())
                rec["ambito"] = amb or ""
                rec["religioso"] = rel
                rec["classificazione"] = "nome" if amb else "incerta"
            if rec["titoli"]:
                rec["note"].append("titoli in fonte: " + " ".join(rec["titoli"]))
        out.append(rec)
    return out


# ------------------------------------------------------------------ pagine del Comune
PAGE_TITLES = {"don", "padre", "suor", "madre", "beato", "monsignore", "mons", "card", "cardinale", "prof", "dott",
               "dr", "m°", "maestro", "maresciallo", "maggiore", "gen", "col", "avv", "ing", "arch", "rabbino", "imam",
               "sua", "eminenza", "santo", "san", "mons.", "prof.", "dott.", "dr.", "avv.", "ing.", "arch.", "ssa",
               "prof.ssa", "dott.ssa", "dr.ssa", "on.", "sen.", "p.", "fra", "frate", "reverendo", "rev.",
               "capitano", "comandante", "generale", "colonnello", "brigadiere", "ispettore", "commissario",
               "sottotenente", "tenente", "sergente", "luogotenente", "cav.", "comm.", "cav", "comm", "madre"}
REL_TITLES = {"don", "padre", "suor", "madre", "beato", "monsignore", "mons", "card", "cardinale", "rabbino", "imam",
              "fra", "frate", "reverendo", "rev.", "mons.", "santo", "san", "p."}


def page_name_clean(n):
    n = re.sub(r"^Inserire il\s*", "", n)
    n = re.sub(r"\s*(il nome|il nom|il no|il n)$", "", n).strip()
    n = re.sub(r"^(I|In)(?=[A-ZÀ-Ý][a-zà-ÿ])", "", n)
    n = re.sub(r"\s+", " ", n).strip()
    return n


def page_person(n, year):
    """ritorna (display, titoli, religioso, coppia). Accetta 'Nome COGNOME' e, 2015-2016, 'Cognome Nome'."""
    parts = [n]
    if re.search(r"\s+(e|–|-|&)\s+", n):
        cand = re.split(r"\s+(?:e|–|-|&)\s+", n)
        if len(cand) == 2 and all(len(c.split()) >= 2 for c in cand):
            parts = cand
    outs, tits, rel = [], [], 0
    for p in parts:
        toks = p.split()
        t_here = []
        body = []
        for i, t in enumerate(toks):
            if t.lower().strip(".") in {x.strip(".") for x in PAGE_TITLES} or t.lower() in PAGE_TITLES:
                t_here.append(t)
                if t.lower().strip(".") in {x.strip(".") for x in REL_TITLES}:
                    rel = 1
            elif t in ("S.J.", "SJ", "O.P.", "OFM", "S.D.B.", "O.F.M.", "S.D.B"):
                t_here.append(t)
                rel = 1
            else:
                body.append(t)
        tits += t_here
        # ordine: 'Nome COGNOME' (cognome maiuscolo) -> maiuscole solo il cognome
        up = [i for i, t in enumerate(body) if L.tok_is_upper(t) and len(re.sub(r"[^A-Za-zÀ-ÿ]", "", t)) > 1]
        if up and len(up) < len(body):
            given = [t for i, t in enumerate(body) if i not in up]
            sur = [t for i, t in enumerate(body) if i in up]
            if up[0] < len([1 for _ in body]) and up[0] == 0 and year in (2015, 2016):
                pass
            disp = " ".join(given + [L.smart_title(sur)])
            if sur and up[0] == 0:  # cognome davanti, nome dopo (Surname Given)
                disp = " ".join(given + [L.smart_title(sur)])
        elif year in (2015, 2016) and len(body) >= 2 and not (set(L.words(p)) & L.STRONG_ENTITY):
            disp = " ".join([body[-1]] + body[:-1])
        else:
            disp = " ".join(body)
        outs.append(re.sub(r"\s+", " ", disp).strip())
    return " e ".join(outs), tits, rel, len(parts) == 2


def make_page_records():
    log = {}
    lg = os.path.join(RAW, "wayback_log.csv")
    if os.path.exists(lg):
        for r in csv.DictReader(open(lg, encoding="utf-8")):
            log[int(r["anno"])] = r["url_copia"].replace("id_/", "/")
    pages = list(csv.DictReader(open(os.path.join(RAW, "archivio_comune_parsed.csv"), encoding="utf-8")))
    out = []
    for p in pages:
        y = int(p["anno"])
        raw0 = p["nome"]
        raw = page_name_clean(raw0)
        raw = NOME_FIX.get((y, raw), raw)
        cat, mem = cat_page(p["categoria_grezza"])
        if cat is None:
            cat = "medaglia_oro"  # 2018: blocco senza titolo = medaglie d'oro (verificato: 15 nomi)
        rec = dict(anno=y, categoria=cat, alla_memoria=1 if mem else 0, nome_fonte=raw0.strip(), nome_pulito=raw,
                   fonte_elenco="archivio_comune", fonte_url=log.get(y, ""), ha_motivazione=1 if p["motivazione"] else 0,
                   motivazione=p["motivazione"], classificazione="", note=[], titoli=[], tipo="", sesso="",
                   ambito="", imprenditore="", religioso="")
        if raw0.strip() != raw and raw0.replace("Inserire il ", "").strip() != raw:
            rec["note"].append("nome ripulito da residui di impaginazione della pagina")
        key_up = raw.upper()
        ov = TIPO_OVERRIDE.get(key_up)
        is_ent = L.entity_score(raw) if not re.search(r"[a-zà-ÿ]", raw) else bool(set(L.words(raw)) & L.STRONG_ENTITY)
        if ov == "persona":
            is_ent = False
        elif ov == "ente":
            is_ent = True
        if is_ent:
            rec.update(nome=title_entity(raw), tipo="ente")
        else:
            disp, tits, rel, pair = page_person(raw, y)
            rec.update(nome=disp, tipo="persona", titoli=tits, religioso=rel)
            if pair:
                rec["sesso"] = "coppia_gruppo"
                rec["note"].append("due persone nella stessa riga")
            if tits:
                rec["note"].append("titoli in fonte: " + " ".join(tits))
        out.append(rec)
    return out


# ------------------------------------------------------------------ 2026
def make_2026():
    G = "grande_medaglia"
    M = "medaglia_oro"
    Mm = "medaglia_memoria"
    At = "attestato"
    lst = [
        (G, "Famiglie di Crans-Montana, Centro Grandi Ustioni del Niguarda, operatori sanitari e personale scolastico", "ente",
         "unica Grande Medaglia, assegnata a piu' soggetti collettivi"),
        (M, "Antonio Acunzo", "persona", ""), (M, "Gabriele Albertini", "persona", ""), (M, "Biagio Antonacci", "persona", ""),
        (M, "Aurora Balzani", "persona", ""), (M, "Luca Barabino", "persona", ""),
        (M, "Franz Wilhelm Baruffaldi Preis", "persona", ""), (M, "Franco Beccari", "persona", ""),
        (M, "Anna Bini", "persona", ""), (M, "Ernesto Luciano Leva", "persona", ""), (M, "Giovanni Meola", "persona", ""),
        (M, "Antonio Monzino", "persona", ""), (M, "Francesco Muraro", "persona", ""),
        (M, "Venanzio Postiglione", "persona", ""), (M, "Donatella Versace", "persona", ""),
        (M, "Elena Zambon", "persona", ""),
        (Mm, "Luca Attanasio", "persona", ""), (Mm, "Achille Barosi", "persona", ""), (Mm, "Chiara Costanzo", "persona", ""),
        (Mm, "Francesco Imprezzabile", "persona", ""), (Mm, "Carlo Monguzzi", "persona", ""),
        (Mm, "Elena Pero", "persona", ""), (Mm, "Enrico Rizzi", "persona", ""),
        (At, "ABIEMMECI ODV", "ente", ""), (At, "Claudio Antonioli", "persona", ""),
        (At, "A.M.A. - Associazione Auto Mutuo Aiuto Milano Monza e Brianza", "ente", ""),
        (At, "ASD Rugby Parco Sempione", "ente", ""),
        (At, "Associazione Lions e Amici della Basilica di Sant'Ambrogio ETS", "ente", ""),
        (At, "Associazione Or.Me Ortica Memoria", "ente", ""), (At, "Roberto Bezzi", "persona", ""),
        (At, "Birrificio Lambrate", "ente", ""), (At, "CDI - Centro Diagnostico Italiano", "ente", ""),
        (At, "CISL Milano Metropoli", "ente", ""),
        (At, "CLO - Cooperativa Lavoratori Ortomercato S.c.r.l.", "ente", ""),
        (At, "Comitato Pietre d'Inciampo Milano", "ente", ""), (At, "Comitato Provinciale UNICEF Milano", "ente", ""),
        (At, "Commissariato di Polizia Garibaldi-Venezia", "ente",
         "Affaritaliani lo riporta in una riga con Lorenteggio; due righe separate in Quindicinews e PrimaDiTuttoMilano (20 attestati)"),
        (At, "Commissariato di Polizia Lorenteggio", "ente", "vedi nota Garibaldi-Venezia"),
        (At, "Premio Bagutta", "ente", ""), (At, "Progetto Qloud Scuola ETS", "ente", ""),
        (At, "Santeria SpA Societa' Benefit", "ente", ""), (At, "Damiano Spera", "persona", ""),
        (At, "Carlo Valtolina", "persona", ""),
    ]
    out = []
    for cat, nm, tipo, note in lst:
        rec = dict(anno=2026, categoria=cat, alla_memoria=1 if cat == "medaglia_memoria" else 0, nome=nm, nome_fonte=nm, nome_pulito=nm,
                   fonte_elenco="giornale", fonte_url=AFF_URL, ha_motivazione=0, motivazione="", classificazione="",
                   note=[note] if note else [], titoli=[], tipo=tipo, sesso="", ambito="", imprenditore="", religioso="")
        out.append(rec)
    return out


# ------------------------------------------------------------------ unione
def jacc(a, b):
    a, b = set(a.split()), set(b.split())
    if not a or not b:
        return 0.0
    return max(len(a & b) / len(a | b), 0.9 * len(a & b) / min(len(a), len(b)))


def merge_pdf_pages(pdf, pages):
    """2007-2011: pagine primarie; righe del PDF senza corrispondenza nelle pagine -> aggiunte (nota)."""
    extra, matched_pairs = [], []
    global dups
    dups = []
    for y in range(2007, 2012):
        P = [r for r in pages if r["anno"] == y]
        D = [r for r in pdf if r["anno"] == y]
        pk = {id(r): L.norm_key(r["nome"] + " " + r["nome_fonte"]) for r in P}
        # nelle pagine con nome 'Nome COGNOME' e nel pdf 'COGNOME Nome' le parole coincidono
        free = set(id(r) for r in P)
        un = []
        for d in D:
            dk = L.norm_key(d["nome_fonte"])
            best, bs = None, 0
            forced = MATCH_FORCE.get((y, d["nome_fonte"]))
            for p in P:
                if id(p) not in free:
                    continue
                s = jacc(dk, pk[id(p)])
                if forced and p["nome"].lower() == forced.lower() or forced and p["nome"].lower().replace("’","'") == forced.lower().replace("’","'"):
                    s = 1.0
                if s > bs:
                    best, bs = p, s
            if best is not None and bs >= 0.6:
                free.discard(id(best))
                matched_pairs.append((y, d, best, bs))
            else:
                # doppione dentro il PDF (stessa realta' scritta due volte)? confronto con tutte le righe pagina
                dup = None
                for p in P:
                    if jacc(dk, pk[id(p)]) >= 0.6 or (MATCH_FORCE.get((y, d["nome_fonte"])) or "").lower() == p["nome"].lower():
                        dup = p
                        break
                if dup is not None:
                    dups.append((y, d, dup))
                else:
                    un.append((d, best, bs))
        # doppioni tra le righe aggiunte
        seen = []
        for d, best, bs in un:
            k = L.norm_key(d["nome_fonte"])
            if any(jacc(k, k2) >= 0.8 for k2 in seen):
                dups.append((y, d, None))
                continue
            seen.append(k)
            extra.append((y, d, best, bs))
        # righe di pagina non abbinate
        for p in P:
            if id(p) in free:
                p["_solo_pagina"] = True
    return extra, matched_pairs


def main():
    pdf = make_pdf_records()
    pages = make_page_records()
    p26 = make_2026()
    pdf_hist = [r for r in pdf if r["anno"] <= 2006]
    pdf_ov = [r for r in pdf if 2007 <= r["anno"] <= 2011]
    extra, pairs = merge_pdf_pages(pdf_ov, pages)
    rep = []
    for y, d, best, bs in extra:
        d["note"].append("presente nell'elenco storico del Comune ma non trovato nella pagina ufficiale dell'anno")
        d["_confronto"] = f"best={best['nome'] if best else ''}|{bs:.2f}"
        pdf_hist.append(d)
    allr = pdf_hist + pages + p26
    # doppioni (stesso anno, stessa categoria, stesse parole del nome): il PDF elenca alcune persone due volte
    # (es. donne con cognome del marito e cognome da nubile); si tiene la prima riga
    seen, kept, scartati = {}, [], []
    for r in allr:
        k = (r["anno"], r["categoria"], L.norm_key(r["nome"]))
        if k in seen:
            scartati.append((r, seen[k]))
            continue
        seen[k] = r
        kept.append(r)
    allr = kept
    with open(os.path.join(RAW, "doppioni_scartati.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["anno", "categoria", "riga_scartata", "riga_tenuta"])
        for r, t in scartati:
            w.writerow([r["anno"], r["categoria"], r["nome_fonte"], t["nome_fonte"]])
    print(len(scartati), "doppioni scartati (stesso anno/categoria/nome)")
    # id
    for i, r in enumerate(sorted(allr, key=lambda r: (r["anno"], r["categoria"], r["nome"])), 1):
        r["id"] = i
    allr.sort(key=lambda r: r["id"])
    cols = ["id", "anno", "categoria", "nome", "nome_fonte", "tipo", "sesso", "ambito", "imprenditore", "religioso",
            "alla_memoria", "fonte_elenco", "fonte_url", "ha_motivazione", "classificazione", "note", "titoli",
            "motivazione", "nome_pulito", "_sesso_da", "_confronto", "_solo_pagina"]
    with open(os.path.join(RAW, "base_premiati.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in allr:
            row = []
            for c in cols:
                v = r.get(c, "")
                if isinstance(v, list):
                    v = " | ".join(v)
                row.append(v)
            w.writerow(row)
    print(len(dups), "doppioni PDF 2007-2011 scartati")
    print(len(allr), "righe in raw/base_premiati.csv;", len(extra), "righe PDF 2007-2011 senza pagina;",
          sum(1 for r in pages if r.get("_solo_pagina")), "righe pagina senza PDF (2007-2011)")
    c = collections.Counter(r["anno"] for r in allr)
    print({y: c[y] for y in sorted(c) if y >= 2005})


if __name__ == "__main__":
    main()
