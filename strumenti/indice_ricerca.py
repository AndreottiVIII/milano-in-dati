"""Indice per la ricerca del menu: scrive docs/indice_ricerca.json.

La ricerca di docs/menu.js trovava le pagine solo per titolo ("tso" non trovava nulla, perche' i TSO
sono un capitolo della pagina Ospedali). Questo programma legge ogni docs/<pagina>/index.html
(senza browser: solo l'HTML gia' scritto) e raccoglie, per ogni pagina:
  - percorso, titolo (da docs/temi.json, altrimenti l'h1), descrizione e tema (da temi.json);
  - parole chiave della pagina: i termini di "Parole usate" (<details id="parole">, i <dt>),
    le sigle (TSO, IVG, NCC, IMU...) e i nomi propri che compaiono nel testo;
  - per ogni capitolo (h2 fuori da "Limiti", "Metodo", "Fonti", "File", "Parole usate"):
    l'ancora (id dell'h2), il titolo e le parole chiave del capitolo.
    I titoli dei grafici (h3) nell'HTML sono vuoti, perche' li scrive il JavaScript: si prendono dal
    blocco <!--statico--> scritto da strumenti/statico.py (elenco <ol> con i link #id-dell'h3), e
    ogni h3 va al capitolo in cui sta. Del resto del testo del capitolo (didascalie, note, etichette
    dei grafici) si tengono solo le parole "importanti": sigle, nomi propri e termini di "Parole usate".
Le parole si salvano gia' normalizzate come le cerca menu.js: minuscole, senza accenti, senza
parole vuote ("di", "il"...), una volta sola. Il file deve restare piccolo (avviso sopra i 300 KB,
errore sopra i 2 MB, il limite di Google): menu.js lo scarica solo quando si apre la ricerca.

Uso: python -I -X utf8 strumenti/indice_ricerca.py          (scrive il file e stampa il peso)
     python -I -X utf8 strumenti/indice_ricerca.py --prova  (stampa il peso e i capitoli di ospedali, non scrive)
Lo lancia strumenti/dopo_pubblicazione.py, dopo statico.py (che scrive i titoli dei grafici).
"""
import json, re, sys, unicodedata, pathlib
from bs4 import BeautifulSoup

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sito
from sito import DOCS

USCITA = DOCS / 'indice_ricerca.json'
AVVISO, MASSIMO = 300_000, 2_000_000
# pagine che elencano tutte le altre: entrano col titolo, non coi capitoli (troverebbero tutto)
SOLO_TITOLO = {'elenco', 'fonti', 'il-sito'}

# capitoli di servizio: stesse regole della barra dei capitoli di menu.js
FUORI = re.compile(r"^(i )?limiti\b|^fonti e limiti|come (è|e') fatto|metodo|^file|scaricabil|download|^fonti|"
                   r"pagine collegate|pagine vicine|parole usate", re.I)
FUORI_ID = re.compile(r'come-(e|è)-fatto|metodo|^file|scaricabil|download|^fonti|pagine-collegate|pagine-vicine|^limiti|^parole', re.I)

VUOTE = set(sito.PAROLINE) | set('''
 agl all coi col dall dell nell sull quell un' ci si ne vi lo li
 come cosa cose quanto quanta quanti quante quale quali dove quando perche perché mentre poi gia già ancora
 sono era erano sara essere stato stata stati state ha hanno aveva avere fa fanno c e' è
 anche solo piu meno molto molti molte poco pochi tanto tanti tutto tutti tutte ogni altro altri altre altra
 questo questa questi queste quello quella quelli quelle stesso stessa stessi
 oggi ieri sempre mai prima dopo circa oltre sotto sopra dentro senza contro verso
 uno due tre quattro cinque sei sette otto nove dieci cento mille
 anno anni volta volte numero numeri dato dati grafico grafici mappa pagina parte
 qui cioe cioè ecco però pero invece cosi così sia
'''.split())
# il sito parla tutto di Milano; licenze e istruzioni dei grafici ("tocca", "scrivi") non si cercano
VUOTE |= set('''
 milano comune by cc iodl odbl sa nc cc0 licenza open data file limiti fonte fonti nil
 scrivi tocca muovi mostra scegli cerca puoi passa clic clicca premi barra barre colonne colonna linea linee
 pallini pallino punti punto cerchi quadratini legenda asse tabella tabelle valore valori totale media
'''.split())


def norm(s):
    s = unicodedata.normalize('NFD', (s or '').lower())
    return ''.join(c for c in s if not unicodedata.combining(c))


def parole(s):
    return [w for w in re.split(r'[^a-z0-9]+', norm(s)) if w]


def utili(s, tieni_vuote=False):
    """Parole di un titolo: tutte tranne le vuote e i numeri; le sigle di 2 lettere restano."""
    out = []
    for w in parole(s):
        if w.isdigit():
            continue
        if not tieni_vuote and (w in VUOTE or len(w) < 2):
            continue
        out.append(w)
    return out


RX_SIGLA = re.compile(r'(?<![A-Za-zÀ-ÿ])([A-Z][A-Z0-9]{1,6})(?![A-Za-zÀ-ÿ])')
RX_NOME = re.compile(r'(?<![\w’\'])([A-ZÀ-Ý][a-zà-ÿ]{2,}(?:\s+(?:[A-ZÀ-Ý][a-zà-ÿ]+|d[ie]|del|della|dei|degli|delle))*\s+[A-ZÀ-Ý][a-zà-ÿ]{2,}|[A-ZÀ-Ý][a-zà-ÿ]{3,})')
NON_SIGLE = {'II', 'III', 'IV', 'VI', 'VII', 'VIII', 'IX', 'XI', 'XII', 'XIX', 'XX', 'XXI', 'OK', 'TV'}
# parole con la maiuscola solo perche' aprono una frase o un elenco: non sono nomi propri
INIZIO_FRASE = set(norm(x) for x in '''
 Il Lo La Le Gli Una Uno Nel Nella Nei Negli Nelle Dal Dalla Dai Dagli Dalle Del Della Dei Degli Delle Per Con Tra Fra
 Su Sul Sulla Sui Questo Questa Questi Queste Quello Quella Ogni Tutti Tutte Tutto Anche Solo Più Meno Poi Così Qui
 Quanti Quante Quanto Quanta Come Dove Quando Perché Chi Cosa Prima Dopo Oggi Sono Era Erano Fino Dove Ma Non Se
 Nota Fonte Fonti Dati Grafico Mappa Linee Barre Punti Anno Anni Totale Media Altri Altre Resto Mese Mesi Giorno
 Ecco Sotto Sopra Dentro Fuori Senza Circa Oltre Secondo Mentre Invece Però Cioè Già Ancora Sempre Mai Spesso
 Scrivi Tocca Muovi Mostra Scegli Cerca Passa Clicca Premi Vedi Guarda Leggi Apri Chiudi Mappa Colonne Pallini
 Elenco Classifica Confronto Andamento Quota Percentuale Indice Numero Valore Valori
'''.split())


def sigle(testo):
    return {m for m in RX_SIGLA.findall(testo) if m not in NON_SIGLE and not m.isdigit() and re.search(r'[A-Z]{2}', m)}


def nomi_propri(testo):
    out = set()
    for m in RX_NOME.findall(testo):
        ws = m.split()
        while ws and norm(ws[0]) in INIZIO_FRASE:
            ws = ws[1:]
        if not ws:
            continue
        if len(ws) == 1 and norm(ws[0]) in VUOTE:
            continue
        out.add(' '.join(ws))
    return out


def testo_di(el):
    return re.sub(r'\s+', ' ', el.get_text(' ')).strip()


def etichette(el):
    """Testo che serve alla ricerca ma non e' testo in pagina: aria-label e title dei grafici."""
    out = []
    for x in [el] + el.find_all(True):
        for a in ('aria-label', 'title', 'alt'):
            v = x.get(a)
            if v:
                out.append(v)
    return ' '.join(out)


def leggi_temi():
    try:
        T = json.loads((DOCS / 'temi.json').read_text(encoding='utf-8'))
        return {p['path']: p for p in T.get('pagine', [])}
    except Exception as e:  # senza temi.json l'indice si fa lo stesso, con i titoli dall'h1
        print('temi.json non letto:', e)
        return {}


def titoli_statici(soup):
    """id -> titolo del grafico, dal blocco statico (link <a href="#id"> dell'elenco dei grafici)."""
    out, numeri = {}, {}
    st = soup.select_one('div.statico')
    if not st:
        return out, numeri
    for ol in st.find_all('ol'):
        for a in ol.select('a[href^="#"]'):
            out.setdefault(a['href'][1:], testo_di(a))
    for ul in st.find_all('ul'):
        for a in ul.select('a[href^="#"]'):
            numeri.setdefault(a['href'][1:], testo_di(a))
    return out, numeri


def da_saltare(el):
    return el.find_parent(['script', 'style', 'nav', 'footer', 'template']) is not None or \
        el.find_parent(id=re.compile(r'^mid-')) is not None or \
        el.find_parent(class_='statico') is not None


def capitoli(soup, titoli, numeri):
    """Elenco dei capitoli in ordine: [{id, titolo, testo_titoli, testo_corpo}]."""
    main = soup.find('main') or soup.body or soup
    caps, cur = [], None
    for el in main.find_all(True):
        if da_saltare(el):
            continue
        if el.name == 'h2':
            t = testo_di(el)
            fuori = (not t or el.find_parent('details') is not None or FUORI.search(t)
                     or FUORI_ID.search(el.get('id') or ''))
            if fuori:
                cur = None
                continue
            cur = {'id': el.get('id') or '', 'titolo': re.sub(r'^\d+\.\s*', '', el.get('data-capitolo') or t),
                   'titoli': [], 'corpo': [], 'ancore': []}
            # piu' h2 di fila con lo stesso data-capitolo: un capitolo solo (come la barra di menu.js)
            if el.get('data-capitolo') and caps and caps[-1]['titolo'] == cur['titolo']:
                cur = caps[-1]
            else:
                caps.append(cur)
            continue
        if el.name == 'details':
            sm = el.find('summary')
            if FUORI.search(testo_di(sm) if sm else '') or FUORI_ID.search(el.get('id') or ''):
                cur = None  # "Limiti dei dati", "Parole usate", "File"...: da qui in giu' niente capitoli
        if cur is None:
            continue
        d = el.find_parent('details')
        if d is not None and (FUORI_ID.search(d.get('id') or '') or FUORI.search(testo_di(d.find('summary')) if d.find('summary') else '')):
            continue
        i = el.get('id')
        if i:
            cur['ancore'].append(i)
            if i in titoli:
                cur['titoli'].append(titoli[i])
            if i in numeri:
                cur['corpo'].append(numeri[i])
        if el.name in ('h3', 'h4'):
            t = testo_di(el)
            if t:
                cur['titoli'].append(t)
        # testo "proprio" di questo elemento (senza i figli, che arrivano da soli nel giro)
        proprio = ' '.join(s for s in el.find_all(string=True, recursive=False) if s.strip())
        if proprio and el.name not in ('h3', 'h4'):
            cur['corpo'].append(proprio)
        for a in ('aria-label', 'title', 'alt'):
            if el.get(a):
                cur['corpo'].append(el[a])
    return caps


def parole_chiave(testo_titoli, testo_corpo, termini, escluse):
    """Parole chiave normalizzate, senza doppioni e senza quelle gia' in 'escluse'."""
    out = []
    visto = set(escluse)

    def metti(ws):
        for w in ws:
            if w not in visto:
                visto.add(w)
                out.append(w)
    metti(utili(testo_titoli))
    metti(utili(' '.join(sorted(sigle(testo_titoli + ' ' + testo_corpo)))))
    metti(utili(' '.join(sorted(nomi_propri(testo_corpo)))))
    nc = ' ' + ' '.join(parole(testo_corpo + ' ' + testo_titoli)) + ' '
    for t in termini:
        if ' ' + ' '.join(parole(t)) + ' ' in nc:
            metti(utili(t))
    return out


# ---- Parole del testo (aggiunte il 4/12/2026, revisione: "cocaina", "falda", "mutuo", "smog" non trovavano niente).
# Oltre a titoli, sigle e nomi propri, ogni capitolo prende le parole "da cercare" del suo testo: quelle che tornano
# spesso nel capitolo o che compaiono in poche pagine del sito (cosi' "cocaina" porta alle fogne, "mese" no).
# Molto testo delle pagine sta nel JavaScript (note, sottotitoli, numeri in alto): le frasi scritte nel codice
# (stringhe con almeno quattro parole e una parolina italiana) danno le parole della pagina, non dei capitoli.
COMUNI = set('''
 essere avere fare dire potere dovere volere andare stare venire dare sapere vedere trovare passare restare rimanere
 diventare arrivare usare contare mettere prendere tenere lasciare portare chiedere sembrare leggere scegliere
 siamo siete fosse furono sara saranno sarebbe sarebbero abbiamo avevano avuto fatto fatta fatti fatte puo possono
 potrebbe deve devono dice dicono vuol vuole serve servono resta restano conta contano vale valgono
 molta poca poche tanta troppo troppi quasi spesso soltanto proprio pure ovvero oppure inoltre quindi dunque percio
 tuttavia primo primi prime secondo seconda ultimo ultima ultimi ultime nuovo nuova nuovi nuove grande grandi
 piccolo piccola piccoli piccole alto alta alti alte basso bassa bassi basse lungo lunga lunghi stesse altrove
 ciascuno ciascuna nessuno nessuna qualche alcuni alcune certo certi certa diversi diverse vari varie intero intera
 mese mesi giorno giorni settimana settimane ora ore domani anno anni decennio periodo inizio fine metà
 dato grafici mappe pagine parti tipo tipi caso casi modo modi livello livelli elenco riga righe
 milanesi citta comuni italia italiana italiano italiani europa
 euro percento mila milioni milione miliardi miliardo media mediana mediano totale quota quote rispetto confronto
 aumento calo crescita differenza misura misure indicatore indicatori stima stime circa durante fino
 colore colori rosso rossa verde blu grigio grigia nero nera chiaro scuro scala sinistra destra alto basso
 nota note vedi sopra sotto qui sito link apri scarica csv json
 ogni cui loro suo sua suoi sue nostro nostra quel quei ecc
 allora appena soprattutto passata passato passati passate mezzo mezza seconde secondi terzo quarta quinto prova scelta
 basta vale sale guarda entra trovato pensare decisa cambiato cambiata cambia restava messa messe solite solito precisi
 capitolo capitoli dimostra sappiamo abbiamo mancano manca lettera immagine disegno tabella confrontato confrontando
 contano peggio meglio sufficiente nessuno nessuna stesso quarto
'''.split())
# forme di verbo (gerundi, prime persone plurali, imperfetti, passati remoti): non sono cose da cercare
RX_VERBO = re.compile(r'(ando|endo|iamo|avano|evano|ivano|ebbe|ebbero|arono|irono|isce|iscono|assero|essero)$')
RX_PAROLA = re.compile(r'^[a-z][a-z]*$')
RX_STRINGA = re.compile(r"'((?:[^'\\\n]|\\.){20,})'|\"((?:[^\"\\\n]|\\.){20,})\"|`([^`]{20,})`")
PAROLINE_IT = {'di', 'il', 'la', 'che', 'per', 'del', 'della', 'dei', 'delle', 'non', 'nel', 'nella', 'sono', 'con', 'una', 'gli', 'le'}
PER_CAPITOLO, PER_PAGINA = 12, 30  # parole del testo al massimo, per capitolo e per pagina
SINONIMI = sito.STRUMENTI / 'sinonimi_ricerca.json'


def candidate(testo):
    """Parole del testo che si possono cercare: lettere sole, da 4 in su, non vuote, non avverbi in -mente."""
    out = []
    for w in parole(testo):
        if len(w) < 4 or not RX_PAROLA.match(w) or w in VUOTE or w in COMUNI or w.endswith('mente') or RX_VERBO.search(w):
            continue
        out.append(w)
    return out


def frasi_script(soup):
    """Le frasi scritte dentro gli <script> della pagina (testo per chi legge, non codice)."""
    out = []
    for sc in soup.find_all('script'):
        if sc.get('type') in ('application/ld+json',):
            continue
        for m in RX_STRINGA.finditer(sc.string or ''):
            t = next(g for g in m.groups() if g is not None)
            t = re.sub(r'<[^>]+>|\$\{[^}]*\}|\\[nt]', ' ', t)
            ws = t.split()
            if len(ws) >= 4 and PAROLINE_IT & {w.lower() for w in ws} and not re.search(r'[{};=]|function|return|var ', t):
                out.append(t)
    return ' '.join(out)


def scegli(conteggio, df, n_pagine, gia, quante, in_titoli=(), minimo=1):
    """Le parole migliori di un testo: frequenti qui e rare nel sito. Una parola in piu' di un terzo delle pagine
    non distingue niente e resta fuori; una in 4 pagine o meno entra anche se compare una volta sola."""
    righe = []
    for w, tf in conteggio.items():
        if w in gia:
            continue
        d = df.get(w, 1)
        if d > n_pagine / 3:
            continue
        if tf < minimo or (tf < 2 and d > 4 and w not in in_titoli):
            continue
        righe.append((-(tf * (1 + __import__('math').log(n_pagine / d))), w))
    righe.sort()
    return [w for _, w in righe[:quante]]


def leggi_pagina(p, temi):
    """Prima passata: tutto quello che serve di una pagina, senza ancora scegliere le parole del testo."""
    s = sito.leggi(sito.file_pagina(p))
    soup = BeautifulSoup(s, 'lxml')
    info = temi.get(p + '/', {})
    h1 = soup.find('h1')
    titolo = info.get('label') or (testo_di(h1) if h1 else p)
    desc = info.get('descrizione') or ''
    titoli, numeri = titoli_statici(soup)
    # "Parole usate": i termini (<dt>), anche come "TSO" o "Ricovero ordinario"
    termini = []
    par = soup.find('details', id='parole')
    if par:
        for dt in par.find_all('dt'):
            t = testo_di(dt)
            if t and len(t) <= 80:
                termini.append(t)
    caps = [] if p in SOLO_TITOLO else capitoli(soup, titoli, numeri)
    lead = soup.select_one('.lead')
    testo_alto = (testo_di(lead) if lead else '') + ' ' + ' '.join(titoli.values()) + ' ' + ' '.join(numeri.values())
    script = '' if p in SOLO_TITOLO else frasi_script(soup)
    # tutto il testo, per le prove dei sinonimi (la pagina parla davvero di quella cosa?)
    tutto = norm(soup.get_text(' ') + ' ' + script)
    return {'p': p, 'info': info, 'titolo': titolo, 'desc': desc, 'titoli': titoli, 'termini': termini, 'caps': caps,
            'testo_alto': testo_alto, 'script': script, 'tutto': ' '.join(parole(tutto))}


def costruisci(r, df, n_pagine, sinonimi):
    """Seconda passata: la voce dell'indice di una pagina."""
    from collections import Counter
    titolo, desc, termini, titoli = r['titolo'], r['desc'], r['termini'], r['titoli']
    tit_pagina = set(utili(titolo + ' ' + desc))
    out = {'p': r['p'] + '/', 't': titolo}
    if desc:
        out['d'] = desc
    if r['info'].get('tema'):
        out['m'] = r['info']['tema']
    vc, tutte_cap = [], set()
    for c in r['caps']:
        ancora = c['id'] or next((a for a in c['ancore'] if a in titoli), '') or (c['ancore'][0] if c['ancore'] else '')
        escl = set(utili(c['titolo'], tieni_vuote=False)) | tit_pagina
        kw = parole_chiave(' '.join(c['titoli']), ' '.join(c['corpo']), termini, escl)
        conto = Counter(candidate(' '.join(c['corpo']) + ' ' + ' '.join(c['titoli'])))
        kw += scegli(conto, df, n_pagine, set(kw) | escl, PER_CAPITOLO, in_titoli=set(candidate(' '.join(c['titoli']))))
        kw += sinonimi.get((r['p'], ancora), [])
        tutte_cap |= set(kw) | set(utili(c['titolo']))
        voce = [ancora, c['titolo']]
        if kw:
            voce.append(' '.join(dict.fromkeys(kw)))
        vc.append(voce)
    # parole della pagina: termini di "Parole usate", sigle e nomi propri della frase d'apertura e del blocco statico,
    # poi le parole delle frasi scritte nel JavaScript; niente di quello che sta gia' in un capitolo
    kwp, visto = [], tit_pagina | tutte_cap
    # nel codice le maiuscole d'inizio frase sono troppe ("Abbiamo", "Contano"): dal codice solo le sigle
    testo_alto = r['testo_alto']
    for w in (utili(' '.join(termini)) + utili(' '.join(sorted(sigle(testo_alto + ' ' + r['script']))))
              + utili(' '.join(sorted(nomi_propri(testo_alto))))):
        if w not in visto and len(w) > 1:
            visto.add(w)
            kwp.append(w)
    kwp += scegli(Counter(candidate(r['script'])), df, n_pagine, visto, PER_PAGINA, minimo=2)
    for w in sinonimi.get((r['p'], ''), []):
        if w not in kwp and w not in visto:
            kwp.append(w)
    if kwp:
        out['k'] = ' '.join(kwp)
    if vc:
        out['c'] = vc
    return out


def leggi_sinonimi(lette):
    """strumenti/sinonimi_ricerca.json: parole che le pagine non usano ma che la gente cerca ("smog" per Aria).
    Ogni voce entra SOLO se la pagina contiene la sua "prova" (una parola o frase che dimostra che ne parla):
    altrimenti si scarta, con un avviso. Restituisce {(pagina, ancora del capitolo o ''): [parole]}."""
    if not SINONIMI.exists():
        return {}
    dati = json.loads(SINONIMI.read_text(encoding='utf-8'))
    per = {x['p']: x for x in lette}
    out, scartate = {}, []
    for v in dati.get('voci', []):
        p = v['pagina'].strip('/')
        ancora = v.get('capitolo', '')
        r = per.get(p)
        prova = ' '.join(parole(v['prova']))
        if not r:
            scartate.append('%s: la pagina %s non esiste' % (v['parole'], p))
            continue
        if ancora and not any(c['id'] == ancora or ancora in c['ancore'] for c in r['caps']):
            scartate.append('%s: in %s non c\'e\' il capitolo #%s' % (v['parole'], p, ancora))
            continue
        if ' %s ' % prova not in ' %s ' % r['tutto'] and not re.search(r'\b' + re.escape(prova), r['tutto']):
            scartate.append('%s: in %s non trovo "%s"' % (v['parole'], p, v['prova']))
            continue
        out.setdefault((p, ancora), []).extend(w for w in parole(v['parole']) if w not in VUOTE)
    for x in scartate:
        print('sinonimo scartato:', x)
    return out


def main():
    prova = '--prova' in sys.argv
    uscita = pathlib.Path(sys.argv[sys.argv.index('--uscita') + 1]) if '--uscita' in sys.argv else USCITA
    temi = leggi_temi()
    ordine = {path: i for i, path in enumerate(temi)}
    lette = []
    for p in sito.pagine(con_home=False):
        try:
            lette.append(leggi_pagina(p, temi))
        except Exception as e:  # una pagina rotta non ferma l'indice
            print('pagina saltata:', p, e)
    # in quante pagine compare ogni parola (testo dei capitoli e frasi del codice)
    df = {}
    for r in lette:
        ws = set(candidate(' '.join(' '.join(c['corpo'] + c['titoli']) for c in r['caps']) + ' ' + r['script']))
        for w in ws:
            df[w] = df.get(w, 0) + 1
    sinonimi = leggi_sinonimi(lette)
    voci = [costruisci(r, df, len(lette), sinonimi) for r in lette]
    voci.sort(key=lambda v: (ordine.get(v['p'], 10_000), v['p']))
    dati = {'v': 1, 'pagine': voci}
    testo = json.dumps(dati, ensure_ascii=False, separators=(',', ':'))
    peso = len(testo.encode('utf-8'))
    ncap = sum(len(v.get('c', [])) for v in voci)
    print('indice_ricerca: %d pagine, %d capitoli, %.0f KB' % (len(voci), ncap, peso / 1024))
    if prova:
        for v in voci:
            if v['p'] in ('ospedali/', 'fogne/'):
                print(json.dumps(v, ensure_ascii=False, indent=1))
        return 0
    if peso > MASSIMO:
        print('ERRORE: l\'indice supera i 2 MB, non lo scrivo.')
        return 1
    if peso > AVVISO:
        print('ERRORE: l\'indice supera i 300 KB: abbassare PER_CAPITOLO o PER_PAGINA. Non lo scrivo.')
        return 1
    if sito.scrivi(uscita, testo + '\n'):
        print('scritto', uscita)
    else:
        print('invariato')
    return 0


if __name__ == '__main__':
    sys.exit(main())
