"""
ambrlib.py - funzioni comuni (nomi, titoli, tipo persona/ente, sesso, normalizzazione).
Nessuna fonte esterna: regole scritte a mano + elenco di nomi propri italiani (dati/ in questa cartella).
"""
import re, unicodedata

PARTICLES = {"di", "de", "del", "della", "dello", "degli", "dei", "delle", "da", "dal", "dalla", "dai",
             "d", "la", "le", "lo", "van", "von", "der", "den", "ten", "el", "al", "bin", "ben", "e", "y", "du", "des"}

# titoli e onorifici che precedono/seguono il nome (tolti dal nome, salvati in note)
TITLE_TOKENS = {
    "dr", "dott", "dottor", "prof", "avv", "ing", "rag", "arch", "geom", "comm", "cav", "uff", "gr", "on",
    "sen", "gen", "col", "mons", "card", "sig", "ved", "mar", "magg", "lav", "maestro", "don", "padre", "suor",
    "madre", "fra", "frate", "rev", "cap", "ten", "comandante", "cardinale", "rabbino", "imam", "pastore",
    "mons", "monsignor", "monsignore", "p", "e", "pe", "pi", "ssa", "drssa", "dssa", "profssa", "cte", "csa",
    "dottssa", "sigra", "gran", "cavlav", "vu", "ispettore", "commissario", "maresciallo", "brigadiere",
    "generale", "colonnello", "capitano", "tenente", "sottotenente", "maggiore", "il", "sua", "eminenza",
    "ammiraglio", "amm", "ten", "col", "dott", "dr", "ph", "d", "cav", "grand", "uff", "ufficiale", "cav", "ssa",
    "sacerdote", "rabbi", "pm", "dc", "sa", "sc", "m", "nob", "pr", "prssa", "cssa", "per", "ser", "serg", "brig", "fratel", "siga", "i", "nobile", "conte", "contessa", "visconte", "principe", "duca", "marchese", "marchesa", "barone", "baronessa", "avvocato", "dottore", "professor", "professore", "ingegner", "ingegnere", "architetto", "cavaliere", "commendatore", "senatore", "onorevole",
}
FEMALE_TITLES = {"suor", "madre", "ssa", "drssa", "dssa", "profssa", "csa", "dottssa", "sigra", "ved", "sorella", "dame"}
RELIGIOUS_TITLES = {"mons", "card", "don", "padre", "suor", "madre", "fra", "frate", "rabbino", "imam", "pastore",
                    "monsignor", "monsignore", "cardinale", "sacerdote", "rabbi", "rev", "sorella", "eminenza", "vescovo",
                    "arcivescovo", "patriarca", "pontefice", "papa", "abate", "prevosto", "parroco", "monaco", "monache"}

ENTITY_WORDS = {
    "ass", "associazione", "associazioni", "cooperativa", "cooperative", "coop", "fondazione", "istituto",
    "comitato", "societa", "soc", "club", "gruppo", "coro", "banda", "scuola", "liceo", "universita", "ospedale",
    "clinica", "azienda", "comune", "camera", "circolo", "centro", "federazione", "unione", "sezione", "ordine",
    "corpo", "polizia", "carabinieri", "guardia", "vigili", "movimento", "opera", "parrocchia", "orchestra", "teatro",
    "museo", "biblioteca", "ditta", "banca", "onlus", "spa", "srl", "fratelli", "flli", "polisportiva", "consorzio",
    "edizioni", "editrice", "giornale", "quotidiano", "rivista", "radio", "tv", "gazzetta", "accademia", "compagnia",
    "commissariato", "commissariati", "comando", "reparto", "squadra", "reggimento", "brigata", "battaglione", "ods",
    "odv", "ets", "aps", "fai", "acli", "cgil", "cisl", "uil", "cai", "anpi", "avis", "airc", "unicef", "inps",
    "ordine", "collegio", "famiglie", "dipendenti", "volontari", "operatori", "lavoratori", "caduti", "vittime",
    "redazione", "ragazzi", "personale", "protezione", "servizio", "ufficio", "presidio", "reparto", "scouts",
    "giovani", "donne", "cittadini", "studenti", "medici", "infermieri", "militari", "equipe", "team", "festival",
    "premio", "teatri", "sinagoga", "comunita", "chiesa", "basilica", "duomo", "congregazione", "missionarie",
    "missionari", "suore", "frati", "salesiani", "gesuiti", "confraternita", "archivio", "arcidiocesi", "diocesi",
    "curia", "ente", "enti", "agenzia", "autorita", "fiera", "fieramilano", "borsa", "politecnico", "conservatorio",
    "casa", "residenza", "ricovero", "pio", "istituzione", "organizzazione", "lega", "partito", "sindacato", "stampa",
    "sede", "ambulatorio", "nucleo", "gruppi", "club", "squadre", "calcio", "basket", "rugby", "milan", "inter",
    "associazione", "universita", "ateneo", "scuole", "licei", "asilo", "nido", "mensa", "pronto", "soccorso",
    "croce", "rossa", "azzurra", "verde", "bianca", "gialla", "protezione", "civile", "fabbrica", "officine",
    "stabilimento", "gruppo", "holding", "group", "company", "inc", "ltd", "gmbh", "ag", "sas", "snc", "sapa",
    "aeroporto", "ferrovie", "atm", "sea", "amsa", "a2a", "snam", "rai", "mediaset", "pirelli", "edison",
    "dell", "dello", "della", "degli", "delle", "comunicazione", "progetto", "iniziativa", "rete", "network",
    "laboratorio", "laboratori", "osservatorio", "planetario", "orto", "giardino", "giardini", "parco", "oasi",
    "cinema", "libreria", "libraccio", "birrificio", "ristorante", "trattoria", "osteria", "pasticceria", "caffe",
    "hotel", "albergo", "negozio", "bottega", "panificio", "laboratorio", "studio", "tipografia", "stamperia",
    "cantine", "cantina", "autodromo", "stadio", "palazzetto", "piscina", "palestra", "centro", "sportivo",
}
# parole che da sole decidono "ente" (parole forti, meno ambigue di quelle sopra)
STRONG_ENTITY = {
    "ass", "associazione", "associazioni", "cooperativa", "coop", "fondazione", "istituto", "comitato", "societa", "club",
    "coro", "banda", "scuola", "liceo", "universita", "ospedale", "clinica", "azienda", "comune", "circolo", "centro",
    "federazione", "unione", "sezione", "ordine", "corpo", "polizia", "carabinieri", "movimento", "parrocchia",
    "orchestra", "teatro", "museo", "biblioteca", "ditta", "banca", "onlus", "spa", "srl", "fratelli", "flli",
    "polisportiva", "consorzio", "edizioni", "editrice", "giornale", "quotidiano", "rivista", "radio", "tv",
    "accademia", "compagnia", "commissariato", "commissariati", "comando", "reparto", "squadra", "reggimento",
    "brigata", "battaglione", "odv", "ets", "aps", "acli", "cgil", "cisl", "uil", "famiglie", "dipendenti",
    "volontari", "operatori", "lavoratori", "caduti", "vittime", "redazione", "personale", "protezione", "ufficio",
    "giovani", "donne", "cittadini", "studenti", "medici", "militari", "equipe", "premio", "comunita",
    "congregazione", "missionarie", "missionari", "suore", "confraternita", "archivio", "diocesi", "curia",
    "agenzia", "politecnico", "conservatorio", "ateneo", "scuole", "licei", "libraccio", "birrificio",
    "fabbrica", "gruppo", "associazioni", "sinagoga", "progetto", "rete", "ragazzi", "osservatorio", "planetario",
    "pronto", "soccorso", "quartiere", "gazzetta", "scouts", "festival", "stampa",
    "dipartimento", "struttura", "unita", "divisione", "coniugi", "complessa", "operativa", "istituti", "cardiochirurgia",
    "chirurgia", "neonatologia", "servizi", "casa", "complesso", "conservatorio", "borsa", "ordinariato",
}


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def words(s):
    s = strip_accents(s).lower().replace("’", "'")
    return re.findall(r"[a-z0-9']+", s)


KEY_DROP = {"associazione", "ass", "onlus", "odv", "ets", "aps", "srl", "spa", "snc", "scrl", "sede", "sezione", "il", "la", "lo", "le", "i", "gli", "un", "una", "c", "s", "a", "p", "n"}


def norm_key(s):
    """chiave di confronto: parole minuscole senza accenti/titoli, ordinate."""
    w = [x.replace("'", "") for x in words(s)]
    w = [x for x in w if x not in TITLE_TOKENS and x not in PARTICLES and x not in KEY_DROP]
    return " ".join(sorted(w))


def tok_is_upper(t):
    letters = [c for c in t if c.isalpha()]
    return bool(letters) and all(c.isupper() for c in letters)


def title_key(tok):
    return re.sub(r"[^a-z]", "", strip_accents(tok).lower())


def is_title_token(tok):
    t = tok.strip("()")
    # token tipo "Prof.Ing." o "Dr.ssa" o "Cav.Lav.Dr."
    if "." in t:
        parts = [p for p in re.split(r"\.", t) if p]
        if parts and all(title_key(p) in TITLE_TOKENS for p in parts):
            return True
    return title_key(t) in TITLE_TOKENS and len(title_key(t)) > 0 and t.lower().rstrip(".") != "e"


def smart_title(tokens):
    out = []
    for i, t in enumerate(tokens):
        lo = t.lower()
        if i > 0 and lo in PARTICLES and lo != "e":
            out.append(lo)
        else:
            # d'arco -> D'Arco ; mc/mac lasciati
            parts = re.split(r"(['’\-])", lo)
            out.append("".join(p.capitalize() if p not in ("'", "’", "-") else p for p in parts))
    return " ".join(out)


def split_pdf_name(raw):
    """Nome in formato Comune 'COGNOME Nome' -> dict(surname, given, titles, flags)."""
    s = re.sub(r"\s+", " ", raw).strip()
    s = re.sub(r"((?:Dr|dr|Prof|prof|Avv|avv|Ing|ing|Rag|rag|Arch|arch|Cav|Comm|Uff|Gr|On|Sen|Gen|Mons|Geom|Dott|dott|Nob)\.)(?=[A-Za-zÀ-ÿ])", lambda m: m.group(1) + " ", s)
    flags = set()
    # annotazioni tra parentesi
    notes = re.findall(r"\(([^)]*)\)", s)
    s = re.sub(r"\([^)]*\)", "", s).strip()
    toks = s.split(" ")
    sur, rest = [], []
    i = 0
    while i < len(toks) and (tok_is_upper(toks[i]) or toks[i].lower() in PARTICLES) and (i == 0 or not is_title_token(toks[i])):
        sur.append(toks[i])
        i += 1
    rest = toks[i:]
    titles = [t for t in rest if is_title_token(t)]
    given = [t for t in rest if not is_title_token(t)]
    return {"surname": sur, "given": given, "titles": titles, "notes": notes}


def entity_score(raw):
    """True se sembra un ente (non una persona)."""
    s = raw.strip()
    if re.search(r"s\.?\s?p\.?\s?a\.?(\s|$)|s\.?\s?r\.?\s?l\.?(\s|$)|s\.?n\.?c\.?(\s|$)|s\.?a\.?s\.?(\s|$)|&\s*c\.|f\.?lli\b|\beditori\b|\bautomobili\b|\bfoundation\b|\bmaglificio\b", s.lower()):
        return True
    ws = set(words(s))
    if ws & STRONG_ENTITY:
        return True
    toks = s.split()
    # tutto maiuscolo (senza parte nome in minuscolo) -> ente
    mixed = [t for t in toks if not tok_is_upper(t) and not is_title_token(t) and t.lower() not in PARTICLES]
    if not mixed:
        return True
    return False
