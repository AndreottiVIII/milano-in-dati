"""Novità del sito: scrive docs/novita.json con le ultime pagine e gli ultimi capitoli pubblicati.

Fonte: la storia git del sito (sola lettura). Per ogni salvataggio (commit) che tocca docs/<pagina>/index.html:
  - una pagina e' "nuova" il giorno in cui il suo index.html compare per la prima volta;
  - un capitolo e' "nuovo" il giorno in cui compare un titolo h2 che quella pagina non aveva mai avuto
    (si confrontano i titoli, non le ancore: un'ancora rinominata non e' una novita').
  I capitoli di servizio (Limiti, Metodo, Fonti, File, Parole usate) non contano, come nella barra del menu.
  I capitoli arrivati nei 3 giorni dopo la nascita della pagina fanno parte della pagina nuova.
  Anche le modifiche non ancora salvate in git (la cartella di lavoro) contano, con la data di oggi: il programma
  si lancia subito prima di pubblicare (strumenti/dopo_pubblicazione.py), quindi sono quelle che stanno per uscire.
Titoli ed etichette sono quelli di oggi (docs/temi.json e docs/indice_ricerca.json): un capitolo che non c'e' piu'
non compare. Le pagine fuori da temi.json (anteprime, pagine mai uscite) non compaiono.

Riprende da dove si era fermato: lo stato (ultimo commit letto e titoli visti per pagina) sta in
strumenti/novita_stato.json; si rilegge da capo solo con --da-capo.

Uso: python -I -X utf8 strumenti/novita.py [--da-capo] [--uscita F]
"""
import datetime, json, pathlib, re, subprocess, sys, unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sito
from sito import DOCS, R

STATO = sito.STRUMENTI / 'novita_stato.json'
USCITA = DOCS / 'novita.json'
GIORNI, MASSIMO = 45, 40  # novita' degli ultimi 45 giorni, al massimo 40 righe
FUORI = re.compile(r"^(i )?limiti\b|^fonti e limiti|come (è|e') fatto|metodo|^file|scaricabil|download|^fonti|"
                   r"pagine collegate|pagine vicine|sullo stesso tema|parole usate", re.I)
RX_PAG = re.compile(r'^docs/([a-z0-9][a-z0-9-]*)/index\.html$')
RX_H2 = re.compile(r'<h2\b([^>]*)>(.*?)</h2>', re.S | re.I)


def git(*a):
    return subprocess.run(['git', '-C', str(R)] + list(a), capture_output=True, text=True, encoding='utf-8', errors='replace').stdout


def norm(s):
    s = unicodedata.normalize('NFD', (s or '').lower())
    return ' '.join(''.join(c for c in s if not unicodedata.combining(c) and (c.isalnum() or c == ' ')).split())


def titoli_h2(h):
    """Titoli normalizzati dei capitoli di una versione della pagina."""
    out = set()
    for attr, corpo in RX_H2.findall(h):
        m = re.search(r'data-capitolo="([^"]*)"', attr)
        t = m.group(1) if m else re.sub(r'<[^>]+>', ' ', corpo)
        t = re.sub(r'^\s*\d+\.\s*', '', re.sub(r'&[a-z]+;|&#\d+;', ' ', t)).strip()
        if t and not FUORI.search(t):
            out.add(norm(t))
    return out


class Lettore:
    """git cat-file --batch: legge molte versioni di file senza lanciare git ogni volta."""
    def __init__(self):
        self.p = subprocess.Popen(['git', '-C', str(R), 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def leggi(self, rif):
        self.p.stdin.write((rif + '\n').encode()); self.p.stdin.flush()
        testa = self.p.stdout.readline().decode().split()
        if len(testa) < 3 or testa[1] == 'missing':
            return ''
        n = int(testa[2]); dati = self.p.stdout.read(n); self.p.stdout.read(1)
        return dati.decode('utf-8', errors='replace')

    def chiudi(self):
        self.p.stdin.close(); self.p.wait()


def commit_dopo(ultimo):
    """[(sha, data, [(stato, pagina)])] dal piu' vecchio, dopo il commit 'ultimo'."""
    rng = ['%s..HEAD' % ultimo] if ultimo else []
    out = git('log', '--reverse', '--first-parent', '--format=@@%H\t%ad', '--date=short', '--name-status', *rng, '--', 'docs/*/index.html')
    lista, cur = [], None
    for riga in out.splitlines():
        if riga.startswith('@@'):
            sha, data = riga[2:].split('\t')
            cur = (sha, data, []); lista.append(cur)
        elif riga.strip() and cur:
            parti = riga.split('\t')
            m = RX_PAG.match(parti[-1])
            if m:
                cur[2].append((parti[0][0], m.group(1)))
    return lista


def main():
    da_capo = '--da-capo' in sys.argv
    uscita = pathlib.Path(sys.argv[sys.argv.index('--uscita') + 1]) if '--uscita' in sys.argv else USCITA
    stato = {'ultimo': '', 'pagine': {}, 'eventi': []}
    if STATO.exists() and not da_capo:
        stato = json.loads(STATO.read_text(encoding='utf-8'))
    pagine, eventi = stato['pagine'], stato['eventi']  # pagine: {p: {"nata": data, "visti": [titoli]}}

    def guarda(p, data, h, sha):
        tit = titoli_h2(h)
        if p not in pagine:
            pagine[p] = {'nata': data, 'visti': sorted(tit)}
            eventi.append({'d': data, 'tipo': 'pagina', 'p': p, 'sha': sha})
            return
        visti = set(pagine[p]['visti'])
        for t in sorted(tit - visti):
            eventi.append({'d': data, 'tipo': 'capitolo', 'p': p, 'titolo': t, 'sha': sha})
        pagine[p]['visti'] = sorted(visti | tit)

    lettore = Lettore()
    lista = commit_dopo(stato['ultimo'])
    for sha, data, file in lista:
        for st, p in file:
            if st == 'D':
                continue
            guarda(p, data, lettore.leggi('%s:docs/%s/index.html' % (sha, p)), sha[:10])
        stato['ultimo'] = sha
    lettore.chiudi()
    print('commit letti: %d (ultimo %s)' % (len(lista), stato['ultimo'][:10]))
    STATO.write_text(json.dumps(stato, ensure_ascii=False), encoding='utf-8')

    # cartella di lavoro: cambi non ancora salvati, con la data di oggi (senza toccare lo stato salvato)
    oggi = datetime.date.today().isoformat()
    tmp_pagine = json.loads(json.dumps(pagine))
    tmp_eventi = list(eventi)
    pagine, eventi = tmp_pagine, tmp_eventi
    cambiate = set()
    for riga in git('status', '--porcelain', '--', 'docs').splitlines():
        m = RX_PAG.match(riga[3:].strip().strip('"'))
        if m:
            cambiate.add(m.group(1))
    for d in DOCS.iterdir():  # cartelle nuove non ancora in git
        if d.is_dir() and (d / 'index.html').exists() and d.name not in pagine and d.name != 'anteprima':
            cambiate.add(d.name)
    for p in sorted(cambiate):
        f = DOCS / p / 'index.html'
        if f.exists():
            guarda(p, oggi, f.read_text(encoding='utf-8', errors='replace'), 'lavoro')

    # titoli di oggi
    T = json.loads((DOCS / 'temi.json').read_text(encoding='utf-8'))
    info = {x['path'].strip('/'): x for x in T['pagine']}
    idx = json.loads((DOCS / 'indice_ricerca.json').read_text(encoding='utf-8'))
    caps = {v['p'].strip('/'): {norm(c[1]): (c[0], c[1]) for c in v.get('c', [])} for v in idx['pagine']}
    limite = (datetime.date.today() - datetime.timedelta(days=GIORNI)).isoformat()
    righe, per_giorno = [], {}
    for e in eventi:
        p = e['p']
        if p not in info or info[p].get('tema') == 'guide' and p in ('elenco', 'il-sito') or e['d'] < limite:
            continue
        if e['tipo'] == 'pagina':
            righe.append({'d': e['d'], 'tipo': 'pagina', 'p': p + '/', 't': info[p]['label'], 'tema': info[p]['tema'],
                          'desc': info[p].get('descrizione', '')})
            continue
        nata = pagine.get(p, {}).get('nata', '')
        if nata and (datetime.date.fromisoformat(e['d']) - datetime.date.fromisoformat(nata)).days <= 3:
            continue
        c = caps.get(p, {}).get(e['titolo'])
        if not c:
            continue
        k = (e['d'], p)
        if k not in per_giorno:
            per_giorno[k] = {'d': e['d'], 'tipo': 'capitoli', 'p': p + '/', 't': info[p]['label'], 'tema': info[p]['tema'], 'c': []}
            righe.append(per_giorno[k])
        if [c[0], c[1]] not in per_giorno[k]['c']:
            per_giorno[k]['c'].append([c[0], c[1]])
    righe.reverse()  # dal piu' recente: a parita' di giorno, l'ultimo commit prima
    righe.sort(key=lambda r: r['d'], reverse=True)
    righe.sort(key=lambda r: (r['d'], r['tipo'] == 'pagina'), reverse=True)  # nello stesso giorno, prima le pagine nuove
    righe = righe[:MASSIMO]
    testo = json.dumps({'aggiornato': oggi, 'voci': righe}, ensure_ascii=False, separators=(',', ':'))
    print('novita: %d righe (%d pagine nuove), %.1f KB' % (len(righe), sum(r['tipo'] == 'pagina' for r in righe), len(testo.encode()) / 1024))
    print('scritto' if sito.scrivi(uscita, testo + '\n') else 'invariato', uscita)
    return 0


if __name__ == '__main__':
    sys.exit(main())
