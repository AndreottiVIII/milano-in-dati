"""
anagrafica.py - sesso dal nome proprio e dai titoli, parole-chiave per ambito (solo per le righe senza motivazione).
Elenchi scritti a mano dalla conoscenza generale dei nomi italiani/stranieri: la classificazione risultante e'
marcata classificazione="nome" e i casi ambigui "incerta".
"""
import re
from ambrlib import strip_accents, title_key

# nomi in -a maschili (o di uso prevalentemente maschile)
MALE_A = {"andrea", "luca", "nicola", "mattia", "gianluca", "battista", "gianbattista", "giosue", "noe", "elia",
          "geremia", "tobia", "zaccaria", "leonida", "attila", "fidia", "saba", "costa", "pina_m", "gae", "iosa",
          "enea", "alberico_m", "sasha", "nikita", "ilia", "jona", "baldassarre_m", "gian", "pier", "gianandrea",
          "gianmaria", "gianpiero_m", "carlomagno", "tommaso_m", "bartolomeo_m", "ciro_m", "elisha", "joshua", "mustafa",
          "gaetana_m", "dida_m", "kosta", "salah", "ahmed_m", "luigia_m", "alfa_m", "rea_m", "aldo_m", "peppe_m"}
MALE_A -= {x for x in MALE_A if x.endswith("_m")}
# nomi non terminanti in -a ma femminili
FEMALE_OTHER = {"adele", "adelaide", "irene", "ines", "bice", "iris", "ester", "carmen", "isabel", "mary", "vivian",
                "sally", "tilde", "elide", "jole", "agnese", "iride", "niny", "mimmy", "milly", "merile", "beatrice",
                "alice", "noemi", "ruth", "miriam", "rachele", "denise", "dominique", "annalori", "edith", "ingrid",
                "ilse", "lilian", "liliane", "eleonor", "marlene", "yvonne", "simone_f", "michelle", "nicole",
                "doris", "gertrud", "gertrude", "hilde", "heidi", "ginevra", "rosalba", "ilona", "chantal", "jacqueline",
                "marie", "anne", "claire", "monique", "mireille", "sylvie", "nadine", "jolanda", "ariel", "joan",
                "carol", "karen", "sharon", "lydie", "andrée", "andree", "elsa", "ottavia", "rina", "dolores",
                "mercedes", "concepcion", "consuelo", "pilar", "inge", "ilse", "anneliese", "beate", "ute", "gerda",
                "sabine", "ulrike", "renate", "monika", "petra", "sonja", "svetlana", "tatiana", "natascha",
                "alganesh", "moni", "rosa,", "arjola", "ulianova", "samantha", "iliass_x"}
FEMALE_OTHER = {x for x in FEMALE_OTHER if not x.endswith("_f") and not x.endswith("_x")}
# nomi in -a/-e/-i che sono certamente M anche se ambigui
MALE_EXCEPT = {"simone", "andrea", "luca", "nicola", "mattia", "elia", "michele", "emanuele", "gabriele", "daniele",
               "raffaele", "samuele", "natale", "felice", "achille", "ettore", "cesare", "dante", "salvatore", "pasquale",
               "aristide", "vittore", "ercole", "gastone", "agenore", "sante", "fedele", "annibale", "gaspare",
               "clemente", "leone", "amilcare", "oreste", "fioravante", "adone", "innocente", "pericle", "dionigi",
               "saul", "saulle", "ermete", "paride", "carmine", "alvise", "enore", "santi", "ermes", "alcide", "mentore",
               "elide_m", "scipione", "napoleone", "aligi", "rubens", "athos", "elias", "eros", "walter", "davide",
               "mahmoud", "magdi", "fawzi", "khaled", "ibrahim", "emad", "sami", "iliass", "momcilo", "ahmed",
               "andriy", "franz", "tony", "peter", "james", "edward", "mike", "joe", "joseph", "marx", "fulton",
               "lionel", "arnold", "manfred", "bob", "olivier", "henri", "herbert", "patrick", "malcom", "ricky",
               "vince", "christian", "raul", "gianluigi", "gigi", "beppe", "vanni", "pinin", "gianni", "giuseppe",
               "luigi", "giovanni", "lambros", "jost", "edgar", "johannes", "tomas", "ivan", "mae_x", "noe", "noè"}
MALE_EXCEPT = {x for x in MALE_EXCEPT if not x.endswith("_m") and not x.endswith("_x")}

FEMALE_TITLE_KEYS = {"prssa", "cssa", "suor", "madre", "ssa", "drssa", "dssa", "profssa", "csa", "dottssa", "sigra", "siga", "ved",
                     "sorella", "contessa", "baronessa", "marchesa", "donna", "prssa", "sig.a"}
MALE_TITLE_KEYS = {"marchese", "barone", "nob", "conte", "visconte", "duca", "principe", "nob", "padre", "don", "fra", "frate", "mons",
                   "monsignore", "monsignor", "card", "cardinale", "rabbino", "imam", "fratel", "generale"}


def sex_from_given(tok):
    t = strip_accents(tok).lower().strip(".,;:()-'\"")
    t = t.replace("‚", "e")
    if not t:
        return None
    if t in MALE_EXCEPT or t in MALE_A:
        return "M"
    if t in FEMALE_OTHER:
        return "F"
    if t.endswith("a"):
        return "F"
    if t.endswith(("o", "i", "u", "k", "s", "l", "n", "r", "d", "t", "z", "h", "x", "y", "b", "c", "g", "p", "m", "v", "j")):
        # in -i possibile F rara (es. Mimmi); si accetta M
        return "M"
    if t.endswith("e"):
        return None  # ambiguo -> lasciato incerto salvo elenchi
    return None


def sex_from_titles(titles):
    keys = set()
    for t in titles:
        keys.add(title_key(t))
        for p in re.split(r"\.", t):
            if p:
                keys.add(title_key(p))
    if keys & FEMALE_TITLE_KEYS or any(k.endswith("ssa") and len(k) > 3 for k in keys):
        return "F"
    if keys & MALE_TITLE_KEYS:
        return "M"
    return None


# ---------- ambito per enti (solo righe senza motivazione) ----------
ENTE_AMBITO = [
    ("sicurezza_soccorso", r"\b(vigili del fuoco|polizia|carabinieri|guardia di finanza|protezione civile|croce (rossa|bianca|verde|azzurra|d'oro)|pubblica assistenza|soccorso|guardie ecologiche|alpini|bersaglieri|commissariato|questura|aeronautica|esercito|marina militare|paracadutisti|nucleo|reparto|comando|fanfara)\b"),
    ("religione", r"\b(parrocchia|chiesa|curia|diocesi|suore|figlie|piccol[ea] serv|missionari|salesian|congregazione|sinagoga|comunita israelitica|cottolengo|cappella|basilica|oratori|opera (don|cardinal|san)|cardinal|caritas|fraternita|confraternita|frati|gesuiti|monastero|arcidiocesi|ordine di malta)\b"),
    ("sanita_medicina", r"\b(ospedale|ospedali|clinica|policlinico|medic[oai]|sanit|sangue|avis|airc|tumori|malattie|trapianti|ammalati|talassemia|dialisi|oncolog|chirurgia|ambulatorio|pronto soccorso|neurolog|infermier|ospedaliera|istituti clinici|cura|lotta contro|fegato|diabet|cardio|alzheimer|aids|lila|ail)\b"),
    ("scienza_universita", r"\b(universita|politecnico|ateneo|ricerca|osservatorio|planetario|bocconi|cnr|accademia scientifica|scientifica|laboratorio)\b"),
    ("scuola_educazione", r"\b(scuol[ae]|liceo|licei|asilo|educativ|educazione|istituto (tecnico|professionale|comprensivo|magistrale|statale|d'arte)|oratorio|giovani|ragazzi|studenti|collegio|convitto|nido|doposcuola)\b"),
    ("sport", r"\b(sport|sportiv|calcio|football|tennis|basket|pallacanestro|canottier|nuoto|atletica|ginnastica|sci|ciclis|rugby|hockey|pallavolo|scherma|bocce|polisportiva|a\.?s\.?d\.?|cus|milan|internazionale|boxe|judo|karate|palestra|canottaggio|pattinaggio|golf|vela|alpinismo|cai|tiro|scacchist|u\.?s\.?|s\.?s\.?|ippic|equestre|atleti|lega nazionale)\b"),
    ("informazione_giornalismo", r"\b(giornale|quotidiano|corriere|gazzetta|radio|tv|televisi|telelombardia|telenova|rivista|stampa|redazione|il giorno|la repubblica|il sole|avvenire|il giornale|periodico|mensile|settimanale|trasmissione|canale|telegiornale|rai|selezione|reader)\b"),
    ("arte_design_moda", r"\b(moda|design|mobile|atelier|galleria|pittor|scultor|artisti|belle arti|arte|artigian|fotograf|stilista|sartoria)\b"),
    ("cultura_spettacolo", r"\b(teatro|coro|corale|orchestra|music|cinema|museo|biblioteca|edit(ore|rice|oriale|rici|ori)|libreria|accademia|banda|filarmonica|compagnia|danza|festival|cultura|culturale|polifonica|complesso|quartet|jazz|discoteca|opera lirica|lirica|scala|pomeridiani|serate|dialetto|filodrammatic|cineteca|premio|concerto|canto)\b"),
    ("impresa_lavoro", r"\b(ditta|spa|s\.?p\.?a\.?|srl|s\.?r\.?l\.?|s\.?n\.?c\.?|s\.?a\.?s\.?|banca|fabbrica|trattoria|ristorante|enoteca|confetteria|pasticceria|falegnameria|carrozzeria|camera di commercio|confcommercio|confartigianato|sindacato|cgil|cisl|uil|maestri del lavoro|collegio dei periti|impresa|azienda|industria|societa (agraria|commerciale)|bar|osteria|caffe|negozio|bottega|fornace|telerie|fiera|salone|borsa|commercianti|esercenti|artigiani|lavoratori|imprenditori|ordine|dopolavoro|librerie|hotel|albergo|cooperativa (di lavoro|agricola|edilizia))\b"),
    ("politica_istituzioni", r"\b(comune|partito|consiglio|comitato (antifascista|permanente)|reduci|combattenti|resistenza|partigian|anpi|ente autonomo|prefettura|regione|provincia|municipio|amministrazione|dipendenti comunali|lega|c\.l\.n\.|cln|deportati|internati|mutilati|invalidi di guerra|caduti)\b"),
    ("volontariato_sociale", r"\b(associazione|ass\.?|onlus|comunita|casa famiglia|cooperativa|volontari|anziani|handicap|disabili|sordomuti|ciechi|non vedenti|poveri|bambini|carita|accoglienza|solidarieta|aiuto|amici|mondo x|nomadi|saman|city angels|telefono|assistenza|mutua|benefic|pro |donne|donna|famiglie|famiglia|gruppo|sezione|circolo|club|societa)\b"),
]


def ambito_ente(raw):
    s = strip_accents(raw).lower().replace("’", "'")
    s = re.sub(r"[^a-z0-9' .]", " ", s)
    for amb, pat in ENTE_AMBITO:
        if re.search(pat, s):
            return amb
    return None


def ambito_persona_da_titoli(titles, raw_tokens):
    """ambito dedotto dai soli titoli (Mons., Don, Suor, On., Gen. ...)."""
    keys = set()
    for t in titles:
        keys.add(title_key(t))
        for p in re.split(r"\.", t):
            if p:
                keys.add(title_key(p))
    if keys & {"mons", "card", "don", "padre", "suor", "madre", "fra", "frate", "monsignore", "monsignor", "rabbino", "imam", "pastore", "fratel"}:
        return "religione", 1
    if keys & {"on", "sen"}:
        return "politica_istituzioni", 0
    if keys & {"gen", "col", "mar", "magg", "cap", "ten", "brig", "serg", "generale", "colonnello", "maresciallo", "comandante", "ispettore", "commissario", "amm"}:
        return "sicurezza_soccorso", 0
    if keys & {"maestro", "m"}:
        return "cultura_spettacolo", 0
    return None, 0
