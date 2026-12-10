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
  8. controlla_numeri_home.py e controllo.py (confronto dei numeri della home con i dati; errori, sbordamenti,
                         pittogrammi, torte): se uno trova problemi, il programma finisce con errore.
home e "Il sito" vengono rifatte SEMPRE nel passo 1 (immagine e meta di condivisione), anche se si pubblica una sola
pagina: dipendono dai conti di tutto il sito (pagine, grafici, numeri), che cambiano a ogni pubblicazione.
seo.py viene dopo statico.py perche' la data "lastmod" della mappa del sito dipende dal testo della pagina,
blocco statico compreso. Il server locale (http://localhost:8796) deve essere acceso.

Uso: python -I -X utf8 strumenti/dopo_pubblicazione.py [--senza-controlli] [pagina ...]   (senza nomi: tutte)
--senza-controlli: salta il passo 8 (utile solo per prove veloci: prima di pubblicare i controlli vanno fatti).
"""
import pathlib, re, subprocess, sys

QUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import sito

# pagine che dipendono dai conti di tutto il sito: la loro anteprima di condivisione si rifa' sempre
SEMPRE_ANTEPRIMA = ['', 'il-sito']


def main():
    nomi = [a for a in sys.argv[1:] if not a.startswith('--')]
    senza_controlli = '--senza-controlli' in sys.argv
    # con nomi di pagine, anteprime_link.py rifa' solo quelle: home e "Il sito" restavano ferme ai conti vecchi
    nomi_anteprime = nomi + [h for h in SEMPRE_ANTEPRIMA if h not in [n.strip('/') for n in nomi]] if nomi else nomi
    passi = [('pagine.py', ['--solo-scrivi']), ('conta_sito.py', None), ('anteprime_link.py', nomi_anteprime), ('statico.py', nomi),
             ('riserva_spazio.py', nomi), ('seo.py', nomi), ('indice_ricerca.py', None), ('novita.py', None),
             ('pagine.py', ['--controlla'])]
    if not senza_controlli:
        porta = re.search(r':(\d+)', sito.LOCALE).group(1)
        passi += [('controlla_numeri_home.py', [porta]), ('controllo.py', nomi)]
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
