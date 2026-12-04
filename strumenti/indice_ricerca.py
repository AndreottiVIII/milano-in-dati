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


def pagina(p, temi):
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

    tit_pagina = set(utili(titolo + ' ' + desc))
    out = {'p': p + '/', 't': titolo}
    if desc:
        out['d'] = desc
    if info.get('tema'):
        out['m'] = info['tema']

    caps = [] if p in SOLO_TITOLO else capitoli(soup, titoli, numeri)
    vc = []
    tutte_cap = set()
    for c in caps:
        ancora = c['id'] or next((a for a in c['ancore'] if a in titoli), '') or (c['ancore'][0] if c['ancore'] else '')
        escl = set(utili(c['titolo'], tieni_vuote=False)) | tit_pagina
        kw = parole_chiave(' '.join(c['titoli']), ' '.join(c['corpo']), termini, escl)
        tutte_cap |= set(kw) | set(utili(c['titolo']))
        voce = [ancora, c['titolo']]
        if kw:
            voce.append(' '.join(kw))
        vc.append(voce)

    # parole della pagina: termini di "Parole usate", sigle e nomi propri della frase d'apertura
    # e del blocco statico, che non stanno gia' in un capitolo
    lead = soup.select_one('.lead')
    testo_alto = (testo_di(lead) if lead else '') + ' ' + ' '.join(titoli.values()) + ' ' + ' '.join(numeri.values())
    kwp = []
    visto = tit_pagina | tutte_cap
    for w in utili(' '.join(termini)) + utili(' '.join(sorted(sigle(testo_alto)))) + utili(' '.join(sorted(nomi_propri(testo_alto)))):
        if w not in visto:
            visto.add(w)
            kwp.append(w)
    if kwp:
        out['k'] = ' '.join(kwp)
    if vc:
        out['c'] = vc
    return out


def main():
    prova = '--prova' in sys.argv
    temi = leggi_temi()
    ordine = {path: i for i, path in enumerate(temi)}
    voci = []
    for p in sito.pagine(con_home=False):
        try:
            voci.append(pagina(p, temi))
        except Exception as e:  # una pagina rotta non ferma l'indice
            print('pagina saltata:', p, e)
    voci.sort(key=lambda v: (ordine.get(v['p'], 10_000), v['p']))
    dati = {'v': 1, 'pagine': voci}
    testo = json.dumps(dati, ensure_ascii=False, separators=(',', ':'))
    peso = len(testo.encode('utf-8'))
    ncap = sum(len(v.get('c', [])) for v in voci)
    print('indice_ricerca: %d pagine, %d capitoli, %.0f KB' % (len(voci), ncap, peso / 1024))
    if prova:
        for v in voci:
            if v['p'] in ('ospedali/', 'comunita/'):
                print(json.dumps(v, ensure_ascii=False, indent=1))
        return 0
    if peso > MASSIMO:
        print('ERRORE: l\'indice supera i 2 MB, non lo scrivo.')
        return 1
    if peso > AVVISO:
        print('Attenzione: l\'indice supera i 300 KB (resta sotto i 2 MB).')
    if sito.scrivi(USCITA, testo + '\n'):
        print('scritto', USCITA.relative_to(sito.R))
    else:
        print('invariato')
    return 0


if __name__ == '__main__':
    sys.exit(main())
