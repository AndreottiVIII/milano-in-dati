"""Aula 03 - dai testi delle delibere di Consiglio ai voti nome per nome.

FONTE
  - consiglio/pulito/testi/*.txt (aula_01, pdftotext) e *.ocr.txt (aula_02, 7 delibere 2023 lette con OCR)
    dai PDF di delibere.comune.milano.it (543 delibere di Consiglio, 15/11/2021 - 29/10/2026);
  - consiglio/raw/registro_delibere.csv (numero, data, titolo, indirizzo);
  - consiglio/pulito/serie_cumulata.csv (open data ds1643, CC BY: consiglieri e gruppo mese per mese, ott 2021 - mag 2026);
  - consiglio/scripts/aula_correzioni.csv (correzioni scritte a mano dei refusi che il programma non risolve da solo).

METODO
  1. Elenco dei consiglieri: nomi e gruppi da ds1643; chi entra dopo maggio 2026 (Bossi Moratti Emilia, surroga del
     27/7/2026) dalla tabella "CONSIGLIERI IN CARICA" dei PDF e dalla delibera di surroga. In ogni delibera la tabella
     dice chi e' in carica quel giorno (il confronto e' tollerante: "ROCCA ANNAROSA" = Racca, "TRUPPO RICCARCO" = Truppo).
  2. Il verbale si ferma alla prima riga "PROPOSTA DI DELIBERAZIONE" (dopo c'e' il testo della proposta e gli allegati,
     che non si leggono: contengono anche nomi di privati). Si tolgono i piedi di pagina.
  3. Ogni votazione comincia con "Risultano presenti ... in numero di N:". Si leggono: presenti e assenti (nomi e numero
     dichiarato), sindaco presente o no, e l'esito: all'unanimita' oppure Presenti / Astenuti / Non partecipanti /
     Votanti / Favorevoli / Contrari con i nomi tra parentesi. I numeri e le parentesi si abbinano alle voci nell'ordine
     in cui compaiono (nel PDF a volte il numero e' staccato dalla sua voce, ma l'ordine resta).
  4. I nomi si riconoscono confrontandoli con i cognomi dei consiglieri in carica quel giorno, quindi anche senza
     virgole ("Giungi Gorini"). Un cognome sconosciuto si corregge se dista una sola lettera da uno solo dei cognomi in
     carica; ogni correzione automatica va in dubbi.csv.
  5. Favorevoli per nome = presenti (con il sindaco, se c'e') meno astenuti, non partecipanti e contrari.
  6. Tipo di votazione dalla frase "pone in votazione ..." che la precede: voto finale, immediata eseguibilita',
     emendamento, subemendamento, ordine del giorno, procedura.
  7. Data del voto: l'ultima intestazione "29 settembre 2025 (II CONVOCAZIONE)" prima del blocco, altrimenti la data
     della seduta scritta in testa alla delibera.

CONTROLLI (ogni votazione; se uno fallisce la votazione va in dubbi.csv con il motivo)
  a. nomi letti = numero dichiarato, per presenti e assenti;
  b. presenti + assenti = consiglieri in carica (tabella in testa), nessuno sia presente sia assente;
  c. Presenti dell'esito = consiglieri presenti + sindaco se presente;
  d. Presenti = Favorevoli + Contrari + Astenuti + Non partecipanti; Votanti = Favorevoli + Contrari;
  e. ogni nome di astenuti, non partecipanti e contrari e' tra i presenti;
  f. favorevoli ricavati = favorevoli dichiarati.

USCITE (consiglio/pulito/aula/, restano sul PC)
  votazioni.csv, voti.csv (una riga per votazione e consigliere: presente/assente e voto), consiglieri_aula.csv,
  dubbi.csv, controlli.json; cache/ con un JSON per delibera (il programma riparte saltando le delibere gia' lette,
  a meno di --da-capo; la cache si rifa' se cambia il file delle correzioni).
Uso: python -I -X utf8 aula_03_voti.py <cartella consiglio> [--da-capo]
"""
import csv, json, re, sys, unicodedata, pathlib, hashlib, collections

BASE = pathlib.Path(sys.argv[1])
DA_CAPO = '--da-capo' in sys.argv
TESTI = BASE / 'pulito' / 'testi'
OUT = BASE / 'pulito' / 'aula'
CACHE = OUT / 'cache'
OUT.mkdir(parents=True, exist_ok=True)
CACHE.mkdir(exist_ok=True)
# la cache vale solo per questa versione del programma
PROG_HASH = hashlib.sha1(pathlib.Path(__file__).read_bytes()).hexdigest()[:10]

MESI = {'gennaio': 1, 'febbraio': 2, 'marzo': 3, 'aprile': 4, 'maggio': 5, 'giugno': 6, 'luglio': 7, 'agosto': 8,
        'settembre': 9, 'ottobre': 10, 'novembre': 11, 'dicembre': 12}


def norm(s):
    s = s.replace('’', "'").replace('‘', "'").replace('`', "'").replace('´', "'")
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return s


def lev(a, b):
    """Distanza tra due parole: lettere tolte, aggiunte, cambiate o scambiate di posto ("Vaclepina")."""
    if abs(len(a) - len(b)) > 2:
        return 9
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            c = a[i - 1] != b[j - 1]
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + c)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[-1][-1]


# ---------------------------------------------------------------- 1. consiglieri
serie = [r for r in csv.DictReader(open(BASE / 'pulito' / 'serie_cumulata.csv', encoding='utf-8'))
         if r['mandato'] == '2021-2026']
gruppi_mese = collections.defaultdict(dict)   # nome -> {periodo: gruppo}
for r in serie:
    gruppi_mese[r['consigliere']][r['periodo']] = r['gruppo']
NOMI = sorted(n for n in gruppi_mese if n != 'Sala Giuseppe')
# entrati dopo maggio 2026 (ultimo mese di ds1643): dalla delibera di surroga n. 77 del 27/7/2026
# (subentra a Ceccarelli Bruno, eletta nella lista "Partito Democratico Beppe Sala"; nel PDF del 27/7 "Emilia Bossi",
# nelle tabelle successive "BOSSI MORATTI EMILIA")
EXTRA = {'Bossi Moratti Emilia': {'2026-07': 'PARTITO DEMOCRATICO BEPPE SALA'}}
for k, v in EXTRA.items():
    gruppi_mese[k].update(v)
    NOMI.append(k)
NOMI.sort()
DOPPI = {'de', "d'", 'di', 'della', 'del', 'la', 'lo'}


def cognome(n):
    if n == 'Bossi Moratti Emilia':
        return 'Bossi Moratti'
    t = n.split()
    if t[0].lower() in DOPPI:
        return t[0] + ' ' + t[1]
    return t[0]


COGN = {n: norm(cognome(n)) for n in NOMI}
ALIAS = {'Bossi Moratti Emilia': ['Bossi']}   # nel verbale del 27/7/2026 "Bossi"
PRIMO = {n: norm(n[len(cognome(n)):].split()[0]) for n in NOMI}


def gruppo_di(n, data):
    per = data[:7]
    g = gruppi_mese[n]
    if per in g:
        return g[per], 'ds1643'
    prima = [p for p in g if p <= per]
    if prima:
        return g[max(prima)], ('ultimo noto ' + max(prima))
    return g[min(g)], 'primo noto ' + min(g)


# ---------------------------------------------------------------- correzioni a mano
CORR_F = BASE / 'scripts' / 'aula_correzioni.csv'
CORR = collections.defaultdict(list)
corr_hash = ''
if CORR_F.exists():
    raw = CORR_F.read_bytes()
    corr_hash = hashlib.sha1(raw).hexdigest()[:10]
    for r in csv.DictReader(raw.decode('utf-8').splitlines()):
        if r.get('file', '').strip() and not r['file'].startswith('#'):
            CORR[r['file'].strip()].append(r)

# ---------------------------------------------------------------- lettura di un testo
PIEDE = re.compile(r"^(La presente copia informatica.*|corrispondente documento digitalmente.*|Pag\.? ?\d+ di \d+\s*|"
                   r"RIF\.?\s*INT.*|[A-Z]{2}/[a-z]{2}\s*|\s*-\s*\d+\s*-\s*)$")


def pulisci(txt):
    righe = []
    for r in txt.splitlines():
        if PIEDE.match(r.strip()):
            continue
        righe.append(r)
    s = '\n'.join(righe)
    m = re.search(r'^\s*PROPOSTA DI DELIBERAZIONE', s, re.M)
    fine = m.start() if m else len(s)
    return s[:fine], (m is not None)


def in_carica(testo):
    """Consiglieri nella tabella 'CONSIGLIERI IN CARICA' (confronto tollerante cognome + primo nome)."""
    a = testo.find('CONSIGLIERI IN CARICA')
    if a < 0:
        return None
    b = len(testo)
    for k in ('Fatto eseguire', 'accerta che', 'Fatto l', 'appello'):
        j = testo.find(k, a)
        if 0 <= j < b:
            b = j
    # la tabella continua con gli assessori (anche consiglieri diventati assessori, es. Mazzei nel 2026): si taglia li'
    m = re.search(r'Vice\s*Sindac|Vicesindac|Assessor', testo[a:b])
    if m:
        b = a + m.start()
    tab = norm(testo[a:b]).upper()
    parole = re.findall(r"[A-Z']+", tab)
    trovati = set()
    for n in NOMI:
        bersaglio = (COGN[n] + ' ' + PRIMO[n]).upper().split()
        k = len(bersaglio)
        best = 9
        for i in range(len(parole) - k + 1):
            cand = ' '.join(parole[i:i + k])
            d = lev(cand, ' '.join(bersaglio))
            best = min(best, d)
            if best == 0:
                break
        if best <= 2:
            trovati.add(n)
    # due persone con la stessa riga (es. ROCCA ANNAROSA vale per Racca, non per Rocca Francesco):
    # il confronto e' per cognome + nome, quindi non si scambiano.
    return trovati


def data_testata(testo):
    m = re.search(r'Seduta pubblica del\s*(\d{1,2})/(\d{1,2})/(\d{4})', testo)
    if m:
        return '%s-%02d-%02d' % (m.group(3), int(m.group(2)), int(m.group(1)))
    return None


SEP = re.compile(r"[\s,;.:)(\-–]+")


def leggi_nomi(s, ammessi, dubbi, dove):
    """Riconosce i cognomi in una lista. ammessi = consiglieri in carica. Ritorna (lista nomi, sindaco_citato)."""
    s = re.sub(r'([a-z])-\s*\n\s*([a-z])', r'\1\2', norm(s))   # "Sar-\ndone" a capo
    s = re.sub(r'\s+', ' ', s)
    # "*Feltri": l'asterisco segna un consigliere dimissionario non ancora sostituito, che il Comune non conta
    global ASTERISCHI
    ASTERISCHI = []
    for m in re.finditer(r"\*\s*([A-Z][A-Za-z']+)|([A-Z][A-Za-z']+)\s*\*", s):
        cg = (m.group(1) or m.group(2)).lower()
        ASTERISCHI += [n for n in NOMI if COGN[n].lower() == cg]
    s = re.sub(r"\*\s*[A-Z][A-Za-z']+|[A-Z][A-Za-z']+\s*\*", ' ', s)
    sindaco = bool(re.search(r'\bSindaco\b|\bSala\b', s))
    s = re.sub(r'(il\s+)?Sindaco(\s+Giuseppe)?(\s+Sala)?', ' ', s)
    s = re.sub(r'\bSala\b', ' ', s)
    s = re.sub(r'\b(ed|e|i|il|la|seguenti|Consiglier[ie]|consiglier[ie])\b', ' ', s)
    cands = []
    for n in ammessi:
        cands.append((COGN[n], n))
        for al in ALIAS.get(n, []):
            cands.append((al, n))
    cands.sort(key=lambda x: -len(x[0]))
    fuori = [(COGN[n], n) for n in NOMI if n not in ammessi]
    out = []
    i = 0
    L = len(s)
    while i < L:
        m = SEP.match(s, i)
        if m and m.end() > i:
            i = m.end()
            continue
        preso = None
        for c, n in cands:
            if s[i:i + len(c)].lower() == c.lower():
                j = i + len(c)
                if j >= L or not s[j].isalpha():
                    preso = (n, j)
                    break
        if preso:
            out.append(preso[0])
            i = preso[1]
            continue
        m = re.match(r"[A-Za-z']+", s[i:])
        parola = m.group(0) if m else s[i]
        j = i + len(parola)
        # parola sconosciuta: correzione se dista una lettera da un solo cognome in carica
        vic = [n for c, n in cands if len(c) > 3 and ' ' not in c and lev(parola.lower(), c.lower()) == 1]
        vic = sorted(set(vic))
        if len(vic) == 1:
            out.append(vic[0])
            dubbi.append(dict(dove=dove, tipo='refuso corretto', dettaglio='%s -> %s' % (parola, vic[0])))
        else:
            fu = [n for c, n in fuori if c.lower() == parola.lower()]
            if fu:
                out.append(fu[0])
                dubbi.append(dict(dove=dove, tipo='nome non in carica', dettaglio='%s (%s)' % (parola, fu[0])))
            elif len(parola) > 1:
                dubbi.append(dict(dove=dove, tipo='parola non riconosciuta', dettaglio=parola))
        i = j
    return out, sindaco


TIPI = [('ie', r'immediat\w* eseguibilit'), ('sub', r'sub-?emendament'), ('emend', r'emendament'),
        ('odg', r'ordin\w del giorno'), ('proc', r'chiusura della seduta|pregiudizial|sospensiv|inversione|rinvio'),
        ('finale', r'deliberazion|proposta|delibera')]


def tipo_voto(prima, dentro=''):
    """dentro = testo del blocco tra le liste e l'esito: a volte la frase "pone in votazione" sta li'."""
    VX = r'(pone|mette|procede)[^.]{0,80}?votazion[ei]|in votazione'
    p = norm(dentro) if re.search(VX, norm(dentro), re.I) else norm(prima)
    ks = [m for m in re.finditer(VX, p, re.I)]
    if not ks:
        # nessuna frase di voto: e' il voto sulla proposta (prima c'e' solo il riepilogo degli emendamenti)
        return 'finale', False, re.sub(r'\s+', ' ', p[-200:]).strip()
    frase = p[ks[-1].start():ks[-1].start() + 300]
    # "la proposta ... nel testo risultante dagli emendamenti approvati" e' il voto finale, non un emendamento
    frase = re.split(r'nel\s+testo|Partecipa|\(Risultano', frase)[0]
    nominale = bool(re.search(r'appello nominale', frase, re.I))
    for k, rx in TIPI:
        if re.search(rx, frase, re.I):
            return k, nominale, re.sub(r'\s+', ' ', frase[:200]).strip()
    return 'altro', nominale, re.sub(r'\s+', ' ', frase[:200]).strip()


DATA_RX = re.compile(r'(\d{1,2})\s+(%s)\s+(\d{4})\s*\(\s*(I|II)\s*CONVOCAZIONE' % '|'.join(MESI), re.I)
# voci dell'esito: maiuscole e a inizio riga, perche' "pur essendo presenti" e "da considerare astenuti" stanno
# dentro la voce dei non partecipanti (che puo' essere al singolare: "non ha partecipato")
ETICH = [('presenti', r'^\s*Presenti\b'), ('astenuti', r'^\s*Astenut[io]\b'),
         ('np', r'pur\s+essendo|non\s+ha(nno)?\s+partecipato'), ('votanti', r'\bVotanti\b'), ('favorevoli', r'[Ff]avorevol[ei]'),
         ('contrari', r'[Cc]ontrar[io]')]


def leggi_esito(es):
    """es = testo dall'esito alla proclamazione. Ritorna dict voce -> (numero, testo dei nomi o None)."""
    e = norm(es)
    # l'esito finisce alla frase della Presidenza, alla proclamazione o a una riga di asterischi
    m_fine = re.search(r'\n\s*(?:La|Il)\s+(?:Vice\s*)?President|proclam|\*{3,}|CONVOCAZIONE', e, re.I)
    if m_fine:
        e = e[:m_fine.start()]
    # lettura ottica: "n. 0O" (lettera O al posto dello zero)
    e = re.sub(r'(\bn\s*\.{0,2}\s*)([0-9O]{1,2})\b', lambda m: m.group(1) + m.group(2).replace('O', '0'), e)
    # parentesi aperta e mai chiusa (refuso): si chiude alla fine
    e = re.sub(r'\(([^()]*)$', r'(\1)', e)
    e = re.sub(r'\(([^()]*?)(?=\()', r'(\1)', e)
    pos = []
    for k, rx in ETICH:
        m = re.search(rx, e, re.M)
        if m:
            pos.append((m.start(), k))
    pos.sort()
    voci = [k for _, k in pos]
    inizi = [p for p, _ in pos]
    fine_e = len(e)
    mm = list(re.finditer(r'\bn\s*\.{0,2}\s*(\d{1,2})\b|\(([^()]*)\)', e[:fine_e]))
    nums = []      # [valore, testo nomi]
    parentesi = []  # (indice del numero precedente, testo)
    for i, m in enumerate(mm):
        if m.group(1) is not None:
            nums.append([int(m.group(1)), None])
            # nomi senza parentesi dopo il numero (2023: "n. 5 Giovanati, Marcora, ..."): fino alla voce o al numero dopo
            fino = min([p for p in inizi if p > m.end()] + [mm[i + 1].start() if i + 1 < len(mm) else fine_e])
            dopo = re.sub(r"\b(Voti|Consiglier\w*|Astenut\w*|Votanti|Presenti|Favorevol\w*|Contrar\w*|Maggioranza|"
                          r"Schede|Regolamento|Organizzazione|Funzionamento|Consiglio)\b", ' ', e[m.end():fino])
            if int(m.group(1)) > 0 and '(' not in dopo and re.search(r'[A-Z][a-z]{2,}', dopo):
                nums[-1][1] = dopo
        elif nums:
            parentesi.append((len(nums) - 1, m.group(2)))
    if len(nums) != len(voci):
        return None, 'voci %d, numeri %d' % (len(voci), len(nums))
    # ogni parentesi va alla voce con i nomi (astenuti, non partecipanti, contrari, favorevoli) che la precede e
    # ancora senza nomi; se ce n'e' piu' d'una ("n. 06 / n. 01 / (sei nomi) / (un nome)"), a quella il cui numero
    # e' uguale al numero di nomi (contati dalle virgole)
    con_nomi = {'astenuti', 'np', 'contrari', 'favorevoli'}
    for idx, txt in parentesi:
        attesa = [i for i in range(idx + 1) if voci[i] in con_nomi and nums[i][0] > 0 and nums[i][1] is None]
        if not attesa:
            if nums[idx][1] is not None:
                nums[idx][1] += ', ' + txt   # parentesi spezzata in due
            continue
        conta = len([x for x in re.split(r'[,;]', txt) if x.strip()])
        attesa.sort(key=lambda i: (abs(nums[i][0] - conta), voci[i] == 'favorevoli', i))
        nums[attesa[0]][1] = txt
    return {k: (t[0], t[1]) for k, t in zip(voci, nums)}, ''


def leggi_delibera(path, reg):
    txt = path.read_text(encoding='utf-8')
    testo, chiuso = pulisci(txt)
    nome = path.name.replace('.ocr.txt', '').replace('.txt', '')
    dubbi = []
    carica = in_carica(testo)
    if not carica:
        dubbi.append(dict(dove=nome, tipo='tabella consiglieri non letta', dettaglio=''))
        carica = set()
    d0 = data_testata(testo) or reg['data']
    # consiglieri in carica secondo ds1643 nel mese (controllo della tabella)
    per = d0[:7]
    ds = {n for n in NOMI if per in gruppi_mese[n]}
    if carica and per <= '2026-05' and ds != carica:
        dubbi.append(dict(dove=nome, tipo='tabella diversa da ds1643', dettaglio='solo PDF: %s; solo ds1643: %s' % (
            ', '.join(sorted(carica - ds)), ', '.join(sorted(ds - carica)))))
    ammessi = carica or ds
    starts = [m.start() for m in re.finditer(r'Risultano\s+presenti', testo)]
    date_h = [(m.start(), '%s-%02d-%02d' % (m.group(3), MESI[m.group(2).lower()], int(m.group(1))))
              for m in DATA_RX.finditer(norm(testo))]
    vot = []
    for k, a in enumerate(starts):
        b = starts[k + 1] if k + 1 < len(starts) else len(testo)
        blocco = testo[a:b]
        prima = testo[(starts[k - 1] if k else 0):a]
        if k:
            # solo il testo dopo la proclamazione del voto precedente
            mm = list(re.finditer(r'proclam|numero legale', prima))
            if mm:
                prima = prima[mm[-1].end():]
        vid = '%s_%02d' % (nome, k + 1)
        dove = vid
        dh = [d for p, d in date_h if p < a]
        data = dh[-1] if dh else d0
        tipo, nominale, frase = tipo_voto(prima)
        numd = re.match(r'\d+', reg['numero']).group(0)   # una riga del registro ha "14  468"
        v = dict(id=vid, file=nome, delibera='%s/%s' % (numd, reg['anno']), numero=int(numd),
                 anno=int(reg['anno']), data_delibera=reg['data'], data=data, tipo=tipo, nominale=int(nominale),
                 frase=frase, ok=1, ok_voti=1, motivi=[], note=[])
        bn = norm(blocco)
        segreta = bool(re.search(r'scrutinio segreto|spoglio|\bschede\b|cabina', bn + norm(prima), re.I)) and \
            not re.search(r'Voti\s+favorevoli', bn)
        if segreta:
            # elezione a scrutinio segreto (es. Ufficio di Presidenza): si tengono le presenze, non i voti
            v['tipo'] = 'elezione'
        # ------------------------------------------------ presenti e assenti
        mp = re.search(r'Risultano\s+presenti(.{0,120}?)in\s+numero\s+di\s*(\d+)\s*\*?\s*[:;.]?', bn, re.S)
        if not mp:
            v['ok'] = v['ok_voti'] = 0; v['motivi'].append('intestazione presenti non letta')
            vot.append(v); continue
        # assenti: "Risultano assenti", "Sono assenti", e una volta "Risultano i seguenti Consiglieri" (manca la parola)
        ma = re.compile(r'(?:Risultano|Sono|Risulta)\s+(?:assent[ie]|i\s+seguenti)(.{0,200}?)'
                        r'(?:in\s+numero\s+di\s*(\d+)\s*\*?\s*[:;.]?|:)', re.S).search(bn, mp.end())
        sind_p = 'Sindaco' in mp.group(1)
        fine_p = ma.start() if ma else len(bn)
        P, _ = leggi_nomi(bn[mp.end():fine_p], ammessi, dubbi, dove + ' presenti')
        n_pres = int(mp.group(2))
        A, sind_a, n_ass, astA = [], False, None, []
        if ma:
            sind_a = 'Sindaco' in ma.group(1)
            n_ass = int(ma.group(2)) if ma.group(2) else None
            fa = len(bn)
            for kk in ('Sono altres', 'Al riscontro', 'Partecipa', 'Assiste', 'E\' altres', 'E altres'):
                j = bn.find(kk, ma.end())
                if 0 <= j < fa:
                    fa = j
            seg = re.sub(r'\((?:dimission|decedut|surrog|in carica)[^)]*\)', ' ', bn[ma.end():fa])
            j = seg.find(')')
            if j >= 0:
                seg = seg[:j]
            A, _ = leggi_nomi(seg, ammessi, dubbi, dove + ' assenti')
            astA = list(ASTERISCHI)
        else:
            n_ass = 0
        # correzioni a mano (consiglio/scripts/aula_correzioni.csv)
        for c in CORR.get(vid, []):
            lista = P if c['lista'] == 'presenti' else A
            if c['azione'] == 'aggiungi' and c['nome'] not in lista:
                lista.append(c['nome'])
            elif c['azione'] == 'togli' and c['nome'] in lista:
                lista.remove(c['nome'])
            dubbi.append(dict(dove=vid, tipo='correzione a mano', dettaglio='%s %s %s: %s' % (
                c['azione'], c['nome'], c['lista'], c['nota'])))
        sindaco = 1 if sind_p else (0 if sind_a else None)
        # ------------------------------------------------ esito
        mr = re.search(r'Al\s+riscontro|riscontro\s+dei\s+voti|la\s+votazione\s+d', bn)
        coda = bn[mr.start():] if mr else bn
        # tipo di voto: la frase "pone in votazione" puo' stare tra le liste e l'esito
        dentro = bn[(ma.end() if ma else mp.end()):(mr.start() if mr else len(bn))]
        tipo, nominale, frase = tipo_voto(prima, dentro)
        v.update(tipo='elezione' if segreta else tipo, nominale=int(nominale), frase=frase)
        mf = re.search(r'proclam|numero legale|\n- - -|\*{5,}|Omissis|OMISSIS', coda)
        coda = coda[:mf.start() + 40] if mf else coda
        v['numero_legale'] = 0 if re.search(r'non\s+e\'?\s*in\s+numero\s+legale|mancanza\s+del\s+numero\s+legale',
                                            coda) else 1
        es = None
        nominati = {}
        v['unanime'] = 0
        if segreta:
            pass
        elif re.search(r'unanimit', coda[:400]) and not re.search(r'\bPresenti\s+n', coda):
            v['unanime'] = 1
        else:
            me = re.search(r'esito', coda)
            es, err = leggi_esito(coda[me.end():] if me else coda)
            if es is None:
                v['ok_voti'] = 0; v['motivi'].append('esito non letto: ' + err)
            else:
                g = lambda kk: es.get(kk, (0, None))
                v.update(es_presenti=g('presenti')[0], es_astenuti=g('astenuti')[0], es_np=g('np')[0],
                         es_votanti=g('votanti')[0], es_favorevoli=g('favorevoli')[0], es_contrari=g('contrari')[0])
                amm2 = set(ammessi) | set(P) | set(A)
                for kk, lettera in (('astenuti', 'A'), ('np', 'N'), ('contrari', 'C'), ('favorevoli', 'F')):
                    num, par = g(kk)
                    if par:
                        lst, sc = leggi_nomi(par, amm2, dubbi, dove + ' ' + kk)
                        if sc and re.search(r'Sindaco|Sala', norm(par)):
                            lst.append('Sala Giuseppe')
                        if len(lst) != num:
                            v['motivi'].append('%s: nomi %d, numero %d' % (kk, len(lst), num))
                            v['ok_voti'] = 0
                        nominati[lettera] = lst
                    elif num and kk != 'favorevoli':
                        # il Comune scrive il numero ma non i nomi: i voti nome per nome di questa votazione non si
                        # possono ricostruire (le presenze si')
                        v['note'].append('%s: %d senza nomi nel PDF' % (kk, num))
                        v['ok_voti'] = 0
        votanti_nominati = {p for lst in nominati.values() for p in lst}
        # ------------------------------------------------ riconciliazione delle liste
        C = set(ammessi)
        if astA and n_ass is not None and len(A) + len(astA) == n_ass:
            A += astA
            v['note'].append('asterisco contato tra gli assenti: ' + ', '.join(astA))
        elif astA:
            v['note'].append('asterisco escluso (dimissionario): ' + ', '.join(astA))
        astA = []
        y, mth = int(per[:4]), int(per[5:7])
        prec = '%d-%02d' % ((y, mth - 1) if mth > 1 else (y - 1, 12))
        mesi_vicini = {per, data[:7], prec}
        for n in set(P) | set(A):
            if n not in C and any(m in gruppi_mese[n] for m in mesi_vicini):
                # chi entra o esce proprio in quella seduta (Dupasquier 9/2/2026, Feltri giugno 2022) puo' mancare
                # dalla tabella in testa ma comparire nelle liste: ds1643 lo da' in carica quel mese
                C.add(n)
                dubbi.append(dict(dove=vid, tipo='in carica ma non nella tabella', dettaglio=n))
        if astA and n_ass is not None and len(A) + len(astA) == n_ass:
            A += astA
            v['note'].append('asterisco contato tra gli assenti: ' + ', '.join(astA))
        elif astA:
            v['note'].append('asterisco escluso (dimissionario): ' + ', '.join(astA))
        incerti = set()
        if len(set(P)) != len(P):
            v['note'].append('nome ripetuto tra i presenti: ' + ', '.join(sorted(n for n in set(P) if P.count(n) > 1)))
        Ps, As = set(P), set(A)
        for x in sorted(Ps & As):
            if x in votanti_nominati:
                As.discard(x); v['note'].append('%s in entrambe le liste: presente (ha un voto per nome)' % x)
            elif len(P) > n_pres and (n_ass is None or len(A) <= n_ass):
                Ps.discard(x); v['note'].append('%s in entrambe le liste: assente (i presenti sono uno di troppo)' % x)
            elif n_ass is not None and len(A) > n_ass and len(P) <= n_pres:
                As.discard(x); v['note'].append('%s in entrambe le liste: presente (gli assenti sono uno di troppo)' % x)
            else:
                Ps.discard(x); As.discard(x); incerti.add(x)
                v['note'].append('%s in entrambe le liste: stato incerto' % x)
        fuori_a = As - C
        if fuori_a:
            # un ex consigliere rimasto per errore nella lista degli assenti (Feltri a novembre 2022): si toglie
            As -= fuori_a
            v['note'].append('non in carica, tolto dagli assenti: ' + ', '.join(sorted(fuori_a)))
        fuori = Ps - C
        if fuori:
            v['motivi'].append('nomi non in carica: ' + ', '.join(sorted(fuori)))
        mancano = C - Ps - As - incerti
        if mancano:
            defP = n_pres - len(Ps)
            defA = (n_ass - len(As)) if n_ass is not None else None
            if defP <= 0 and (defA is None or defA <= 0):
                # in tabella ma in nessuna lista e i numeri tornano gia': seggio vacante o dimissioni del giorno
                # (Barberis l'8/7/2024): non si conta
                v['note'].append('in tabella ma in nessuna lista, numeri gia\' tornati: ' + ', '.join(sorted(mancano)))
                C -= mancano
            elif defP >= len(mancano) and (defA is None or defA <= 0):
                Ps |= mancano; v['note'].append('mancanti messi tra i presenti (lista assenti completa): ' +
                                                ', '.join(sorted(mancano)))
            elif defA is not None and defA >= len(mancano) and defP <= 0:
                As |= mancano; v['note'].append('mancanti messi tra gli assenti (lista presenti completa): ' +
                                                ', '.join(sorted(mancano)))
            else:
                incerti |= mancano
                v['note'].append('stato incerto: ' + ', '.join(sorted(mancano)))
        # chi ha un voto per nome e' presente
        for x in sorted(votanti_nominati - Ps - {'Sala Giuseppe'}):
            simili = [y for y in Ps if y not in votanti_nominati and lev(COGN[y].lower(), COGN[x].lower()) == 1]
            if x in As and len(Ps) == n_pres and len(simili) == 1:
                # "Racca" scritto al posto di "Rocca" (o viceversa) tra i nomi del voto, mentre la lista dei presenti
                # torna col numero dichiarato: il voto e' del consigliere presente con il cognome quasi uguale
                y = simili[0]
                for lettera, lst in nominati.items():
                    if x in lst:
                        lst[lst.index(x)] = y
                votanti_nominati = {p for lst in nominati.values() for p in lst}
                v['note'].append('%s (assente) nel voto: letto come %s (presente)' % (x, y))
                continue
            if x in incerti or x in As:
                incerti.discard(x); As.discard(x); Ps.add(x)
                v['note'].append('%s ha un voto per nome: presente' % x)
            elif x not in C:
                v['motivi'].append('%s ha un voto ma non e\' in carica' % x)
        if len(Ps) != n_pres:
            v['note'].append('presenti dichiarati %d, ricostruiti %d' % (n_pres, len(Ps)))
        if n_ass is not None and len(As) != n_ass:
            v['note'].append('assenti dichiarati %d, ricostruiti %d' % (n_ass, len(As)))
        if len(incerti) > 2:
            v['motivi'].append('troppi consiglieri con stato incerto (%d)' % len(incerti))
        # ------------------------------------------------ voti per nome
        voti = {}
        if v['unanime']:
            for p in Ps:
                voti[p] = 'F'
            if sindaco:
                voti['Sala Giuseppe'] = 'F'
            n = len(Ps) + (sindaco or 0)
            v.update(es_presenti=n, es_astenuti=0, es_np=0, es_votanti=n, es_favorevoli=n, es_contrari=0)
        elif es is not None and not segreta:
            if sindaco is None and v['es_presenti'] == len(Ps) + 1:
                sindaco = 1
                dubbi.append(dict(dove=vid, tipo='sindaco dedotto dal totale', dettaglio=''))
            presenti_tutti = sorted(Ps) + (['Sala Giuseppe'] if sindaco else [])
            for lettera, lst in nominati.items():
                for p in lst:
                    voti[p] = lettera
            resto = 'C' if ('F' in nominati and 'C' not in nominati) else 'F'
            for p in presenti_tutti:
                if p not in voti:
                    voti[p] = resto
            cnt = collections.Counter(voti.values())
            dF = cnt.get('F', 0) - v['es_favorevoli']
            dC = cnt.get('C', 0) - v['es_contrari']
            dA = cnt.get('A', 0) + cnt.get('N', 0) - v['es_astenuti'] - v['es_np']
            if dC == 0 and dF == 0 and dA == 0:
                pass
            elif abs(dF) + abs(dC) + abs(dA) <= 2 * len(incerti) and incerti:
                v['note'].append('voti ricavati diversi di %d dai dichiarati per i consiglieri incerti' % abs(dF))
            elif dC == 0 and dA == 0 and v['es_votanti'] - v['es_contrari'] == cnt.get('F', 0):
                # favorevoli scritti male nel PDF ma ricavabili dai votanti (DELC 31/2023: 13 invece di 23)
                v['note'].append('favorevoli dichiarati %d, ricavati %d dai votanti' % (v['es_favorevoli'],
                                                                                      cnt.get('F', 0)))
            else:
                v['ok_voti'] = 0
                v['motivi'].append('ricavati F%d C%d A+N%d, dichiarati F%d C%d A+N%d' % (
                    cnt.get('F', 0), cnt.get('C', 0), cnt.get('A', 0) + cnt.get('N', 0), v['es_favorevoli'],
                    v['es_contrari'], v['es_astenuti'] + v['es_np']))
            # refusi nei totali dell'esito (non bloccano se i voti per nome tornano)
            if v['es_presenti'] != len(presenti_tutti):
                v['note'].append('Presenti scritti %d, ricostruiti %d' % (v['es_presenti'], len(presenti_tutti)))
        for p in incerti:
            voti.pop(p, None)
        v.update(sindaco=sindaco or 0, presenti=sorted(Ps), assenti=sorted(As), incerti=sorted(incerti),
                 n_pres_dich=n_pres, n_ass_dich=n_ass, in_carica=len(C))
        if not v['ok_voti'] or segreta:
            voti = {}
        v['voti'] = voti
        if v['motivi'] and any(not m.startswith(('ricavati', 'astenuti:', 'np:', 'contrari:', 'favorevoli:',
                                                 'esito non letto')) for m in v['motivi']):
            v['ok'] = 0
        for nt in v['note']:
            dubbi.append(dict(dove=vid, tipo='nota di lettura', dettaglio=nt))
        vot.append(v)
    if not starts:
        dubbi.append(dict(dove=nome, tipo='nessuna votazione trovata', dettaglio='chiuso=%s' % chiuso))
    return dict(file=nome, data=d0, in_carica=sorted(ammessi), votazioni=vot, dubbi=dubbi)


# ---------------------------------------------------------------- giro su tutte le delibere
reg = {}
for r in csv.DictReader(open(BASE / 'raw' / 'registro_delibere.csv', encoding='utf-8')):
    reg[r['file'].replace('.pdf', '')] = r
risultati = []
for nome in sorted(reg):
    if reg[nome]['esito'] != 'ok':
        continue
    p = TESTI / (nome + '.ocr.txt')
    if not p.exists():
        p = TESTI / (nome + '.txt')
    if not p.exists():
        risultati.append(dict(file=nome, data=reg[nome]['data'], in_carica=[], votazioni=[],
                              dubbi=[dict(dove=nome, tipo='testo mancante', dettaglio='')]))
        continue
    cf = CACHE / (nome + '.json')
    chiave = '%s|%s|%s|%d' % (PROG_HASH, corr_hash, p.name, p.stat().st_size)
    if cf.exists() and not DA_CAPO:
        c = json.loads(cf.read_text(encoding='utf-8'))
        if c.get('_chiave') == chiave:
            risultati.append(c)
            continue
    r = leggi_delibera(p, reg[nome])
    r['_chiave'] = chiave
    cf.write_text(json.dumps(r, ensure_ascii=False), encoding='utf-8', newline='')
    risultati.append(r)

# ---------------------------------------------------------------- tabelle
V = []
voti_rows = []
dubbi_rows = []
for r in risultati:
    for d in r['dubbi']:
        dubbi_rows.append(dict(file=r['file'], **d))
    for v in r['votazioni']:
        V.append(v)
        for m in v['motivi']:
            dubbi_rows.append(dict(file=r['file'], dove=v['id'], tipo='controllo fallito', dettaglio=m))
        if 'presenti' not in v or not v['ok']:
            continue
        for n in sorted(set(v['presenti']) | set(v['assenti']) | set(v['incerti'])):
            stato = 'P' if n in v['presenti'] else ('A' if n in v['assenti'] else '?')
            voto = v.get('voti', {}).get(n, '')
            g, gf = gruppo_di(n, v['data'])
            voti_rows.append(dict(votazione=v['id'], data=v['data'], consigliere=n, gruppo=g, fonte_gruppo=gf,
                                  stato=stato, voto=voto))
        if v.get('sindaco'):
            voti_rows.append(dict(votazione=v['id'], data=v['data'], consigliere='Sala Giuseppe', gruppo='SINDACO',
                                  fonte_gruppo='', stato='P', voto=v.get('voti', {}).get('Sala Giuseppe', '')))

campi_v = ['id', 'file', 'delibera', 'numero', 'anno', 'data_delibera', 'data', 'tipo', 'nominale', 'unanime',
           'numero_legale', 'sindaco', 'in_carica', 'n_pres_dich', 'n_ass_dich', 'es_presenti', 'es_astenuti', 'es_np',
           'es_votanti', 'es_favorevoli', 'es_contrari', 'ok', 'ok_voti', 'n_incerti', 'frase']
for v in V:
    v['n_incerti'] = len(v.get('incerti', []))
with open(OUT / 'votazioni.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, campi_v, extrasaction='ignore')
    w.writeheader()
    for v in V:
        w.writerow(v)
with open(OUT / 'voti.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, ['votazione', 'data', 'consigliere', 'gruppo', 'fonte_gruppo', 'stato', 'voto'])
    w.writeheader()
    w.writerows(voti_rows)
with open(OUT / 'dubbi.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, ['file', 'dove', 'tipo', 'dettaglio'])
    w.writeheader()
    w.writerows(dubbi_rows)

# consiglieri: periodo in carica dalle tabelle dei PDF, gruppi da ds1643
periodo = collections.defaultdict(list)
for r in risultati:
    for n in r['in_carica'] or []:
        periodo[n].append(r['data'])
with open(OUT / 'consiglieri_aula.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, ['consigliere', 'cognome', 'prima_delibera', 'ultima_delibera', 'n_delibere', 'gruppi',
                           'gruppo_elezione', 'fonte'])
    w.writeheader()
    for n in NOMI:
        g = gruppi_mese[n]
        seq = []
        for p in sorted(g):
            if not seq or seq[-1][1] != g[p]:
                seq.append((p, g[p]))
        ds = periodo.get(n, [])
        w.writerow(dict(consigliere=n, cognome=cognome(n), prima_delibera=min(ds) if ds else '',
                        ultima_delibera=max(ds) if ds else '', n_delibere=len(ds),
                        gruppi=' | '.join('%s: %s' % x for x in seq), gruppo_elezione=seq[0][1],
                        fonte='ds1643' if n not in EXTRA else 'delibera di surroga 77/2026 + tabelle PDF'))

tot = len(V)
okv = sum(1 for v in V if v['ok'])
nvoti = sum(1 for x in voti_rows if x['voto'])
ctr = dict(votazioni=tot, votazioni_ok_presenze=okv, votazioni_scartate=tot - okv,
           votazioni_ok_voti=sum(1 for v in V if v['ok'] and v.get('ok_voti') and v['tipo'] != 'elezione'),
           elezioni_segrete=sum(1 for v in V if v['tipo'] == 'elezione'),
           votazioni_con_incerti=sum(1 for v in V if v.get('incerti')),
           delibere=len(risultati), delibere_senza_votazioni=sum(1 for r in risultati if not r['votazioni']),
           righe_presenza=len(voti_rows), voti_espressi=nvoti,
           unanimi=sum(1 for v in V if v.get('unanime')),
           tipi=dict(collections.Counter(v['tipo'] for v in V)),
           dubbi_per_tipo=dict(collections.Counter(d['tipo'] for d in dubbi_rows)),
           correzioni_file=corr_hash)
(OUT / 'controlli.json').write_text(json.dumps(ctr, ensure_ascii=False, indent=1), encoding='utf-8', newline='')
print(json.dumps(ctr, ensure_ascii=False, indent=1))
