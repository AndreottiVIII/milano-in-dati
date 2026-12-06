"""Da lanciare dopo aver cambiato testi o dati di una o piu' pagine, prima di pubblicare.

Lancia in ordine:
  -. pagine.py --solo-scrivi (menu.js ed elenco dalle pagine di docs/temi.json, l'unica lista delle pagine)
  0. conta_sito.py      (i conti di "Il sito": pagine, grafici, numeri; prima di tutto, perche' gli altri li leggono)
  1. anteprime_link.py  (immagine e meta di condivisione)
  2. statico.py         (testo visibile anche senza JavaScript)
  3. riserva_spazio.py  (spazio riservato a numeri e grafici, contro i salti della pagina)
  4. seo.py             (description, canonical, JSON-LD, sitemap, manifest, 404)
  5. indice_ricerca.py  (docs/indice_ricerca.json: capitoli, grafici e parole per la ricerca del menu;
                         rifà sempre tutto il sito, dopo statico.py perche' legge i titoli dei grafici dal blocco statico)
  6. novita.py          (docs/novita.json: pagine e capitoli nuovi per la home, dalla storia git)
  7. pagine.py --controlla (si ferma con errore se una pagina manca in temi.json, menu, elenco o ricerca)
seo.py viene dopo statico.py perche' la data "lastmod" della mappa del sito dipende dal testo della pagina,
blocco statico compreso. Il server locale (http://localhost:8796) deve essere acceso.

Uso: python -I -X utf8 strumenti/dopo_pubblicazione.py [pagina ...]   (senza nomi: tutte)
"""
import pathlib, subprocess, sys

QUI = pathlib.Path(__file__).resolve().parent


def main():
    nomi = [a for a in sys.argv[1:] if not a.startswith('--')]
    passi = [('pagine.py', ['--solo-scrivi']), ('conta_sito.py', None), ('anteprime_link.py', nomi), ('statico.py', nomi),
             ('riserva_spazio.py', nomi), ('seo.py', nomi), ('indice_ricerca.py', None), ('novita.py', None),
             ('pagine.py', ['--controlla'])]
    for prog, arg in passi:
        print('==', prog, ' '.join(arg or []) if prog == 'pagine.py' else '', flush=True)
        # conta_sito.py, indice_ricerca.py e novita.py lavorano sempre su tutto il sito e non vogliono nomi di pagine
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(QUI / prog)] + (arg or []))
        if r.returncode:
            print('%s e\' finito con errore (%d): mi fermo.' % (prog, r.returncode))
            return r.returncode
    return 0


if __name__ == '__main__':
    sys.exit(main())
