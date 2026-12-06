"""Prova la ricerca del menu senza browser: rifà in Python lo stesso calcolo di cercaIndice() in docs/menu.js
(stesse parole vuote, stessa "radice" singolare/plurale, stessi punteggi: quelli del menu v3) su docs/indice_ricerca.json.

Serve a vedere, dopo aver rifatto l'indice con strumenti/indice_ricerca.py, quali parole comuni trovano qualcosa.
Le parole di prova sono le 69 della revisione del 4/12/2026 (_revisione/16_ricerca_menu.py).

Uso: python -I -X utf8 strumenti/prova_ricerca.py                 (tutte le parole di prova)
     python -I -X utf8 strumenti/prova_ricerca.py cocaina "san siro" (solo queste, con i primi risultati)
     python -I -X utf8 strumenti/prova_ricerca.py --indice percorso/altro_indice.json ...
"""
import json, pathlib, re, sys, unicodedata

R = pathlib.Path(__file__).resolve().parent.parent
PAROLE = ['droga', 'cocaina', 'falda', 'stipendio', 'paga', 'pensionati', 'smog', 'pm10', 'affitto', 'mutuo', 'tram', 'asili', 'nido',
          'badanti', 'rsa', 'airbnb', 'covid', 'tumori', 'aborto', 'erasmus', 'ricerca', 'maturita', 'licei', 'disabilita', 'riso',
          'fotovoltaico', 'teleriscaldamento', 'tso', 'aids', 'seveso', 'monopattini', 'pediatri', 'borseggi', 'furti', 'sindaco',
          'san siro', 'navigli', 'duomo', 'bocconi', 'politecnico', 'nati', 'divorzi', 'centenari', 'inflazione', 'pil', 'grattacieli',
          'stranieri', 'egitto', 'malpensa', 'linate', 'm4', 'lavoro da casa', 'operai', 'mercati', 'supermercati', 'piscine', 'zanzare',
          'alluvione', 'nebbia', 'solitudine', 'suicidi', 'incidenti', 'ciclabili', 'multe', 'tari', 'imu', 'pnrr', 'olimpiadi', 'calcio']
VUOTE_Q = set('a ad al allo alla ai agli alle e ed o di del dello della dei degli delle da dal dallo dalla dai dagli dalle in nel '
              'nello nella nei negli nelle su sul sullo sulla sui per tra fra con il lo la i gli le un uno una l d che chi'.split())


def norm(x):
    x = unicodedata.normalize('NFD', str(x or '').lower())
    return ''.join(c for c in x if not unicodedata.combining(c))


def parole(x):
    return [w for w in re.split(r'[^a-z0-9]+', norm(x)) if w]


def radice(w):
    return re.sub(r'[aeiou]+$', '', re.sub(r'([cg])h([ei])$', r'\1\2', w)) if len(w) > 3 else w


def lista(ws):
    return {'w': ws, 'r': [radice(w) for w in ws]}


def prepara(T):
    out = []
    for i, p in enumerate(T['pagine']):
        pg = {'cap': False, 'path': p['p'], 't': p['t'], 'w': lista(parole(p['t'])), 'd': lista(parole(p.get('d', ''))),
              'k': lista(parole(p.get('k', ''))), 'o': i * 1000}
        out.append(pg)
        for j, c in enumerate(p.get('c', [])):
            out.append({'cap': True, 'pg': pg, 'a': c[0], 't': c[1], 'w': lista(parole(c[1])),
                        'k': lista(parole(c[2] if len(c) > 2 else '')), 'o': i * 1000 + j + 1})
    return out


def punteggio(w, r, L):
    p = 0
    for x, xr in zip(L['w'], L['r']):
        if p >= 3:
            break
        if x == w:
            p = 3
        elif p < 2.9 and len(r) > 2 and xr == r:
            p = 2.9
        elif p < 2 and x.startswith(w):
            p = 2
        elif p < 1 and len(w) >= 5 and x.find(w) > 0:
            p = 1
    return p


def cerca(IDX, testo, quanti=12):
    ws = [w for w in parole(testo) if w not in VUOTE_Q and (len(w) > 1 or re.search(r'\d', w))]
    if not ws:
        return []
    rs = [radice(w) for w in ws]
    trovati = []
    for it in IDX:
        pg = it['pg'] if it['cap'] else it
        liv = pt = nel = 0
        ok = True
        for w, r in zip(ws, rs):
            if not it['cap']:
                s = punteggio(w, r, it['w'])
                if s:
                    pt += 3 * s; continue
                s = punteggio(w, r, it['d'])
                if s:
                    pt += s; liv = max(liv, 1 if s == 3 else 3); continue
                s = punteggio(w, r, it['k'])
                if s:
                    pt += s; liv = 4; continue
                ok = False; break
            else:
                s = punteggio(w, r, it['w'])
                if s:
                    pt += 3 * s; nel += 1; liv = max(liv, 2); continue
                s = punteggio(w, r, it['k'])
                if s:
                    pt += s; nel += 1; liv = 3; continue
                s = punteggio(w, r, pg['w']) or punteggio(w, r, pg['k'])
                if s:
                    pt += s; continue
                ok = False; break
        if not ok or (it['cap'] and not nel):
            continue
        trovati.append((max(liv, 2) if it['cap'] else liv, -pt, it['o'], it))
    trovati.sort(key=lambda x: x[:3])
    per, out = {}, []
    for x in trovati:
        it = x[3]
        if it['cap']:
            per[it['pg']['path']] = per.get(it['pg']['path'], 0) + 1
            if per[it['pg']['path']] > 3:
                continue
        out.append(it)
    return out[:quanti]


def descrivi(it):
    return (it['pg']['t'] + ' → ' + it['t']) if it['cap'] else it['t']


def main():
    args = sys.argv[1:]
    f = R / 'docs' / 'indice_ricerca.json'
    if args[:1] == ['--indice']:
        f = pathlib.Path(args[1]); args = args[2:]
    IDX = prepara(json.loads(f.read_text(encoding='utf-8')))
    if args:
        for w in args:
            ris = cerca(IDX, w)
            print('%s: %d' % (w, len(ris)))
            for it in ris[:6]:
                print('    ', descrivi(it))
        return 0
    vuote = []
    for w in PAROLE:
        ris = cerca(IDX, w)
        if not ris:
            vuote.append(w)
        print('%-18s %2d  %s' % (w, len(ris), ' | '.join(descrivi(it) for it in ris[:2])))
    print('\nSenza risultati: %d su %d: %s' % (len(vuote), len(PAROLE), ', '.join(vuote)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
