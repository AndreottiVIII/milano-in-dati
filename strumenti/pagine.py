"""Una sola lista delle pagine: docs/temi.json. Da qui nascono il menu (SEZIONI e TEMI in docs/menu.js),
l'elenco di tutte le pagine (docs/elenco/index.html) e il controllo che nessuna pagina manchi.

Perche': prima per aggiungere una pagina si toccavano a mano menu.js, temi.json ed elenco, e l'elenco era
rimasto indietro di 17 pagine (revisione del 4/12/2026). Ora si scrive la pagina in temi.json e basta:
  - menu.js: il blocco fra /*pagine*/ e /*/pagine*/ (TEMI e SEZIONI) lo riscrive questo programma.
    SEZIONI resta con le righe { path: '...', label: '...', ... }: strumenti/conta_sito.py le legge cosi'.
    Ordine: per tema (l'ordine dei temi di temi.json), e dentro ogni tema in ordine alfabetico
    senza badare all'articolo ("Il derby" sta alla D, "La Scala" alla S).
  - elenco/index.html: il blocco fra <!--elenco--> e <!--/elenco--> (lettere A-Z, una riga per pagina).
  - controllo: ogni cartella di docs/ con un index.html (tranne anteprima/ e le sottopagine come scala/prime)
    deve stare in temi.json, in SEZIONI, nell'elenco e in docs/indice_ricerca.json; e niente voci in piu'.

Uso:
  python -I -X utf8 strumenti/pagine.py                 riscrive menu.js ed elenco, poi controlla
  python -I -X utf8 strumenti/pagine.py --controlla     controlla soltanto (esce con 1 se manca qualcosa)
  python -I -X utf8 strumenti/pagine.py --solo-scrivi   riscrive menu.js ed elenco, senza controllo
                                                        (strumenti/dopo_pubblicazione.py: prima scrive, alla fine controlla)
  Opzioni per lavorare su copie (le prove della v3):
    --temi F       legge le pagine da F invece di docs/temi.json
    --menu F       riscrive il blocco in F invece di docs/menu.js
    --elenco F     riscrive l'elenco in F invece di docs/elenco/index.html
    --indice F     controlla l'indice F invece di docs/indice_ricerca.json
    --sposta F     prima di tutto cambia il tema delle pagine elencate in F ({"pagina/": "tema"}) dentro il file
                   delle pagine (--temi), e lo riscrive: e' il modo per applicare le correzioni dei temi.
"""
import html, json, pathlib, re, sys, unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sito
from sito import DOCS

ARTICOLI = re.compile(r"^(il|lo|la|i|gli|le|l['’]|un|uno|una|un['’])\s*", re.I)
INIZIO = '/*pagine*/'
FINE = '/*/pagine*/'


def chiave(label):
    """Chiave per l'ordine alfabetico: senza articolo iniziale, senza accenti, minuscole."""
    s = ARTICOLI.sub('', label.strip())
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if not unicodedata.combining(c))


def js(s):
    return "'" + str(s).replace('\\', '\\\\').replace("'", "\\'").replace('\n', ' ') + "'"


def ordina(T):
    ordine = {t['id']: i for i, t in enumerate(T['temi'])}
    return sorted(T['pagine'], key=lambda p: (ordine.get(p.get('tema'), 999), chiave(p['label'])))


def blocco_menu(T):
    righe = ['  // GENERATO da strumenti/pagine.py a partire da docs/temi.json: non modificare a mano (si riscrive da solo).',
             '  // path = cartella della pagina, relativa a docs/ (con la barra finale); tema = id in TEMI; d = descrizione',
             '  var TEMI = [']
    for t in T['temi']:
        x = '{ id: %s, nome: %s, colore: %s, testo: %s%s }' % (js(t['id']), js(t['nome']), js(t['colore']), js(t.get('testo', '#fff')),
                                                             ', fuori: true' if t.get('fuori_home') else '')
        righe.append('    ' + x + ',')
    righe[-1] = righe[-1].rstrip(',')
    righe.append('  ];')
    righe.append('  var SEZIONI = [')
    for p in ordina(T):
        righe.append('    { path: %s, label: %s, tema: %s, d: %s },' % (js(p['path']), js(p['label']), js(p.get('tema', '')),
                                                                       js(p.get('descrizione', ''))))
    righe[-1] = righe[-1].rstrip(',')
    righe.append('  ];')
    return INIZIO + '\n' + '\n'.join(righe) + '\n  ' + FINE


def scrivi_menu(path, T):
    s = sito.leggi(path)
    b = blocco_menu(T)
    if INIZIO in s and FINE in s:
        i, j = s.index(INIZIO), s.index(FINE) + len(FINE)
        s = s[:i] + b + s[j:]
    else:  # prima volta: sostituisce "var SEZIONI = [ ... ];"
        m = re.search(r'(?:[ \t]*//[^\n]*\n)*[ \t]*var SEZIONI = \[.*?\n[ \t]*\];', s, re.S)
        if not m:
            raise SystemExit('In %s non trovo né il blocco /*pagine*/ né "var SEZIONI = [...]"' % path)
        s = s[:m.start()] + '  ' + b + s[m.end():]
    return sito.scrivi(path, s)


def blocco_elenco(T, radice='../'):
    nomi = {t['id']: t['nome'] for t in T['temi']}
    pagine = sorted((p for p in T['pagine'] if p['path'] != 'elenco/'), key=lambda p: chiave(p['label']))
    lettere = {}
    for p in pagine:
        l = chiave(p['label'])[:1].upper()
        lettere.setdefault('0-9' if l.isdigit() else l, []).append(p)
    out = ['<!--elenco-->',
           '<p class="el-conta">Le altre %d pagine del sito, in ordine alfabetico (senza contare l’articolo: <i>Il derby</i> sta alla D).</p>' % len(pagine),
           '<p class="el-lettere">' + ' '.join('<a href="#l-%s">%s</a>' % (l.lower(), l) for l in lettere) + '</p>']
    for l, ps in lettere.items():
        out.append('<h2 id="l-%s">%s</h2>' % (l.lower(), l))
        out.append('<ul>')
        for p in ps:
            tema = nomi.get(p.get('tema'), '')
            out.append('  <li><a href="%s%s">%s</a>%s%s</li>' % (
                radice, html.escape(p['path']), html.escape(p['label']),
                (': ' + html.escape(p['descrizione'])) if p.get('descrizione') else '',
                (' <span class="el-tema">· %s</span>' % html.escape(tema)) if tema else ''))
        out.append('</ul>')
    out.append('<!--/elenco-->')
    return '\n'.join(out)


def scrivi_elenco(path, T):
    s = sito.leggi(path)
    b = blocco_elenco(T)
    if '<!--elenco-->' in s:
        s = re.sub(r'<!--elenco-->.*?<!--/elenco-->', lambda m: b, s, count=1, flags=re.S)
    else:  # prima volta: al posto dell'<ol> scritto a mano
        m = re.search(r'<ol>.*?</ol>', s, re.S)
        if not m:
            raise SystemExit('In %s non trovo né <!--elenco--> né l\'<ol> da sostituire' % path)
        s = s[:m.start()] + b + s[m.end():]
    if '.el-tema' not in s:  # poche regole di stile per le lettere e il tema, una volta sola (e la barra del menu attaccata in cima)
        s = s.replace('</style>', '  body { margin-top:0; }\n'
                                  '  .el-lettere a { display:inline-block; min-width:32px; min-height:32px; padding:4px 6px; text-align:center; font-weight:700; }\n'
                                  '  .el-tema { color:#555; font-size:.9em; white-space:nowrap; }\n'
                                  '  h2 { margin:1.6rem 0 .2rem; font-size:1.2rem; border-bottom:1px solid #000; }\n'
                                  '  ul { padding-left:1.1rem; }\n</style>', 1)
    return sito.scrivi(path, s)


def pagine_docs():
    """Le pagine vere: cartelle di docs/ con index.html, senza anteprima/ e senza sottopagine (scala/prime)."""
    return [p for p in sito.pagine(con_home=False) if '/' not in p]


def controlla(T, menu_path, elenco_path, indice_path):
    docs = set(pagine_docs())
    temi = [p['path'].strip('/') for p in T['pagine']]
    menu = sito.leggi(menu_path)
    sez = [m.strip('/') for m in re.findall(r"path:\s*'([^']+)'\s*,\s*label:", menu)]
    el = sito.leggi(elenco_path)
    m = re.search(r'<!--elenco-->(.*?)<!--/elenco-->', el, re.S)
    corpo = m.group(1) if m else el
    elenco = {x.strip('/') for x in re.findall(r'href="\.\./([a-z0-9][a-z0-9-]*/)"', corpo)}
    try:
        idx = json.loads(pathlib.Path(indice_path).read_text(encoding='utf-8'))
        indice = {v['p'].strip('/') for v in idx.get('pagine', [])}
    except Exception as e:
        print('ERRORE: indice di ricerca non letto (%s): %s' % (indice_path, e))
        indice = set()
    problemi = []
    nomi_temi = {t['id'] for t in T['temi']}

    def manca(dove, insieme, escluse=()):
        x = sorted(docs - set(insieme) - set(escluse))
        if x:
            problemi.append('mancano in %s (%d): %s' % (dove, len(x), ', '.join(x)))
        y = sorted(set(insieme) - docs - {'scala/prime'})
        if y:
            problemi.append('in %s ci sono pagine che non esistono in docs/ (%d): %s' % (dove, len(y), ', '.join(y)))

    manca('temi.json', temi)
    manca('menu.js (SEZIONI)', sez)
    manca('elenco', elenco, escluse={'elenco'})
    manca('indice_ricerca.json', indice)
    doppie = sorted({p for p in temi if temi.count(p) > 1})
    if doppie:
        problemi.append('pagine due volte in temi.json: ' + ', '.join(doppie))
    senza = sorted(p['path'] for p in T['pagine'] if p.get('tema') not in nomi_temi)
    if senza:
        problemi.append('pagine con un tema che non esiste: ' + ', '.join(senza))
    vuote = sorted(p['path'] for p in T['pagine'] if not p.get('label') or not p.get('descrizione'))
    if vuote:
        problemi.append('pagine senza etichetta o descrizione: ' + ', '.join(vuote))
    if problemi:
        print('Controllo delle pagine: %d PROBLEMI' % len(problemi))
        for x in problemi:
            print('  -', x)
        return 1
    print('Controllo delle pagine: tutte le %d pagine sono in temi.json, menu, elenco e ricerca.' % len(docs))
    return 0


def opzione(nome, predefinito):
    a = sys.argv
    return pathlib.Path(a[a.index(nome) + 1]) if nome in a else predefinito


def main():
    temi_path = opzione('--temi', DOCS / 'temi.json')
    menu_path = opzione('--menu', DOCS / 'menu.js')
    elenco_path = opzione('--elenco', DOCS / 'elenco' / 'index.html')
    indice_path = opzione('--indice', DOCS / 'indice_ricerca.json')
    T = json.loads(temi_path.read_text(encoding='utf-8'))
    if '--sposta' in sys.argv:
        mosse = json.loads(opzione('--sposta', None).read_text(encoding='utf-8'))
        mosse = {k: v for k, v in mosse.items() if not k.startswith('_')}
        validi = {t['id'] for t in T['temi']}
        n = 0
        for p in T['pagine']:
            nuovo = mosse.get(p['path'])
            if nuovo and nuovo in validi and p['tema'] != nuovo:
                print('  %s: %s -> %s' % (p['path'], p['tema'], nuovo))
                p['tema'] = nuovo
                n += 1
        if n:  # stesso formato di temi.json (una riga sola, accenti veri)
            sito.scrivi(temi_path, json.dumps(T, ensure_ascii=False, separators=(',', ':')) + '\n')
        print('temi spostati:', n)
    if '--controlla' not in sys.argv:
        print('menu', 'riscritto' if scrivi_menu(menu_path, T) else 'invariato', '(%s)' % menu_path.name)
        print('elenco', 'riscritto' if scrivi_elenco(elenco_path, T) else 'invariato', '(%s)' % elenco_path)
    if '--solo-scrivi' in sys.argv:
        return 0
    return controlla(T, menu_path, elenco_path, indice_path)


if __name__ == '__main__':
    sys.exit(main())
