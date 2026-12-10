"""Controlla che il numero in home di ogni pagina (docs/temi.json, campo "numero") torni con la pagina.

Per ogni pagina con un numero in home apre la pagina (server locale, tutti i riquadri aperti) e confronta:
  1. il valore («19,3 °C», «1 su 33») con i numeri grandi in alto della pagina (#hl / .hl, quelli cliccabili,
     scritti dal programma della pagina dai suoi dati). Il confronto e' tra cifre intere, non tra pezzi di testo:
     «6» non vale come «6,6» e «88» non vale come «1.088». Se il valore e' uno di quei numeri: verificato «in alto».
  2. se non e' tra i numeri in alto (molte tessere prendono il numero da «cosa sorprende» o dal testo), cerca le
     stesse cifre nel testo della pagina e controlla che vicino ci siano le parole della frase della tessera
     (almeno una parola importante entro 200 caratteri): verificato «nel testo». Senza parole vicine = errore.
  3. tutte le altre cifre scritte a mano nella frase della tessera («dal 1763», «prima: 2022, 18,7 °C») devono comparire
     nella pagina: se no, e' un avviso («cifra della frase non trovata»), non un errore, perche' la tessera puo'
     arrotondare («1,1 milioni» per 1.100.000).
  4. date con il giorno («al 28 ottobre 2026») vecchie da 30 giorni a un anno: avviso («data vecchia»).

Finisce con codice 1 se c'e' almeno un errore (valore non trovato, pagina che non si apre). Gli avvisi non fermano.

Uso (server locale acceso, radice docs/):
    python -I -X utf8 strumenti/controlla_numeri_home.py [porta] [--tutto]
--tutto: stampa anche l'elenco delle pagine verificate e come.
Serve Playwright con Microsoft Edge."""
import datetime, json, os, re, sys
from playwright.sync_api import sync_playwright

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
PORTA = ARGS[0] if ARGS else '8796'
TUTTO = '--tutto' in sys.argv

MESI = {m: i + 1 for i, m in enumerate('gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split())}
# numero all'italiana: 1.234.567 oppure 12,5 oppure 7; non e' mai un pezzo di un numero piu' lungo
NUMERO = re.compile(r'(?<![\d.,])\d+(?:\.\d{3})*(?:,\d+)?(?![\d])|(?<![\d.,])\d+(?:,\d+)?(?![\d])')
PAROLINE = set('di del della dello dei degli delle che con per tra fra sono sopra sotto dopo prima nella nelle nello nell dalla dalle dall '
               'quasi circa ogni anni anno dati dato'.split())
DATA_CON_GIORNO = re.compile(r'\b(\d{1,2})\s*°?\s+(' + '|'.join(MESI) + r')\s+(\d{4})\b', re.I)


def pulisci(s):
    s = (s or '').replace('−', '-').replace('–', '-').replace('‒', '-').replace('’', "'")
    return s.replace('\xa0', ' ').replace(' ', ' ').replace(' ', ' ')


def numeri(s):
    """Le cifre intere di un testo, come stringhe italiane («1.234», «6,6»); il segno non conta."""
    return NUMERO.findall(pulisci(s))


def parole_chiave(s):
    out = []
    for w in re.findall(r'[a-zàèéìòù]{5,}', pulisci(s).lower()):
        if w not in PAROLINE:
            out.append(w[:6])
    return out


def contesto_ok(testo_pagina, valore_numeri, frase):
    """Il valore c'e' nel testo e, vicino, c'e' una parola importante della frase della tessera o un'altra sua cifra?"""
    chiavi = set(parole_chiave(frase))
    altre = {x for x in numeri(frase) if x not in valore_numeri}
    if not chiavi and not altre:
        return True
    for m in NUMERO.finditer(testo_pagina):
        if m.group(0) not in valore_numeri:
            continue
        finestra = testo_pagina[max(0, m.start() - 200): m.end() + 200]
        if any(k in finestra.lower() for k in chiavi) or any(x in numeri(finestra) for x in altre):
            return True
    return False


def date_vecchie(frase, oggi):
    """Date con il giorno scritte come «al 28 ottobre 2026» (dato aggiornato a...) vecchie da 30 giorni a un anno.
    Le date storiche («18 agosto 1979») non contano."""
    out = []
    for g, mese, anno in DATA_CON_GIORNO.findall(pulisci(frase)):
        try:
            d = datetime.date(int(anno), MESI[mese.lower()], int(g))
        except ValueError:
            continue
        if 30 < (oggi - d).days <= 365:
            out.append('%s %s %s (%d giorni fa)' % (g, mese, anno, (oggi - d).days))
    return out


def main():
    t = json.load(open(os.path.join(R, 'docs', 'temi.json'), encoding='utf-8'))
    oggi = datetime.date.today()
    errori, avvisi, bene = [], [], []
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='msedge')
        pg = b.new_page(viewport={'width': 1000, 'height': 900})
        for p in t['pagine']:
            n = p.get('numero')
            if not n:
                continue
            path = p['path']
            val, frase = n['valore'], n.get('testo', '')
            try:
                pg.goto('http://localhost:%s/%s' % (PORTA, path), wait_until='networkidle', timeout=30000)
                pg.evaluate("document.querySelectorAll('details').forEach(function(d){d.open=true})")
                pg.wait_for_timeout(300)
                alto = pg.evaluate("""() => {
                  const box = document.querySelector('#hl, .hl');
                  if (!box) return [];
                  return Array.from(box.children).map(c => {
                    const e = c.querySelector('.n, .num, b, strong');
                    return e ? e.innerText : c.innerText;
                  });
                }""")
                testo = pulisci(pg.inner_text('body'))
            except Exception as e:
                errori.append((path, val, 'pagina non aperta: %s' % str(e)[:80]))
                continue
            nv = numeri(val)
            if not nv:
                errori.append((path, val, 'il valore in home non contiene cifre'))
                continue
            in_alto = any(set(nv) <= set(numeri(a)) for a in alto)
            nel_testo = set(nv) <= set(numeri(testo))
            if in_alto:
                bene.append((path, val, 'numeri in alto'))
            elif nel_testo and contesto_ok(testo, set(nv), frase):
                bene.append((path, val, 'testo della pagina'))
            elif nel_testo:
                errori.append((path, val, 'la cifra c\'e\' nella pagina ma lontano dalle parole della frase («%s»)' % frase[:60]))
                continue
            else:
                errori.append((path, val, 'cifra non trovata nella pagina (frase: «%s»)' % frase[:60]))
                continue
            altre = [x for x in numeri(frase) if x not in nv]
            mancano = [x for x in dict.fromkeys(altre) if x not in set(numeri(testo))]
            if mancano:
                avvisi.append((path, val, 'cifre della frase non trovate nella pagina: %s' % ', '.join(mancano)))
            for d in date_vecchie(frase, oggi):
                avvisi.append((path, val, 'data vecchia nella frase: ' + d))
        b.close()
    if TUTTO:
        for path, v, come in bene:
            print('ok   %s  «%s»  [%s]' % (path, v, come))
    for path, v, msg in avvisi:
        print('AVVISO  %s  «%s»: %s' % (path, v, msg))
    for path, v, msg in errori:
        print('ERRORE  %s  «%s»: %s' % (path, v, msg))
    alto_n = sum(1 for x in bene if x[2] == 'numeri in alto')
    print('%d numeri controllati: %d verificati nei numeri in alto, %d nel testo della pagina, %d errori, %d avvisi'
          % (len(bene) + len(errori), alto_n, len(bene) - alto_n, len(errori), len(avvisi)))
    return 1 if errori else 0


if __name__ == '__main__':
    sys.exit(main())
