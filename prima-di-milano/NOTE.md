# Milano prima di Milano: note di metodo

Pagina nuova (indirizzo `prima-di-milano`), costruita il 23/12/2026 dalle prove sulla biblioteca digitale ISTAT di carta (`_idee/istat-carta_2026-12-23/`). Non ancora pubblicata: sorgente in `bozze-grafici/prima-di-milano-v2/index.html`, anteprima in `docs/anteprima/prima-di-milano/`.

## Come si rifà
1. `python -I -X utf8 prima-di-milano/scripts/prepara.py` -> `bozze-grafici/prima-di-milano-v2/data/prima.json` (circa 14 KB). Rifà i controlli delle somme (assert) e si può rilanciare quante volte si vuole.
2. `python -I -X utf8 bozze-grafici/anteprima.py prima-di-milano` -> anteprima.
3. Controlli: server su `docs/` (`python -m http.server 8781 --bind 127.0.0.1 --directory docs`), poi `python -I -X utf8 prima-di-milano/scripts/controlla.py` (375 e 1280 px: errori, sbordi, SVG vuoti, testi sotto 12 px, testi che si toccano, tocco) e `python -I -X utf8 prima-di-milano/scripts/scatta.py` (foto a pagina intera 1440 e 375 in `_idee/istat-carta_2026-12-23/costruiti/`, in pezzi da 6000 px al massimo).
4. Altri programmi: `scripts/pag.py` rende una pagina di un PDF in PNG; `scripts/cerca_testo.py` cerca parole nel testo automatico di un PDF (solo per trovare le pagine).

## Da dove vengono i dati
Nessun numero è stato trascritto di nuovo: `prepara.py` legge i csv delle cinque prove (letti allora sulle immagini delle pagine, con le somme controllate) e rifà i controlli.

| Capitolo | csv | Volume e pagina |
|---|---|---|
| Mutuo soccorso | `case-voto/dati/mutuo_soccorso_1862_milano.csv` | Statistica delle società di mutuo soccorso 1862, PDF 64-69 (pp. 50-61); testo PDF 16 |
| Ruota | `vita/dati/esposti_*.csv` | Movimento dello stato civile 1864, PDF 79-80 (pp. LXXXII-LXXXIII) |
| Colera, inchiesta 1885 | `vita/dati/inchiesta1885_milano_numeri.csv` | Risultati dell'inchiesta igienica e sanitaria, parte I, PDF 44-46 (pp. 28-30) |
| Fuori dalle mura | `persone/dati/s1_borghi_1871_1931.csv` | censimenti 1871, 1881, 1901, 1931 |
| Cause di morte, spagnola | `vita/dati/cause_milano_gruppi.csv`, `vita/dati/cause/*.csv` | Statistica delle cause di morte, 12 anni dal 1881 al 1926 |
| Fabbriche 1891 | `lavoro/dati/fabbriche_milano_1893_*.csv` | Annali di statistica s. IV vol. 65, 1893, PDF 454 (p. 410) |
| Dove erano nati | `persone/dati/s9_*.csv` | censimenti 1901, 1911, 1931 |
| Mestieri | `persone/dati/s14_*.csv` | censimenti 1951 (Grandi comuni vol. I Tav. 5) e 1901 (vol. III) |
| Milano nel 1904 | `novecento/dati/veicoli_cani_1904_1907.csv`, `popolazione_1904.csv` | Annuario delle città 1906, PDF 268-270 |
| Carne, osterie, scioperi | `novecento/dati/carne_a_testa_1904_1911.csv`, `scioperi_1906_1909.csv` | Annuari delle città 1906-1914 |
| Case strette | `case-voto/dati/stanze_persone_1911_centro.csv`, `zone_1951_tav8.csv`, `serie_case_milano.csv` | Giusti 1913 tab. 39; censimento 1951 Grandi comuni Tav. 8 |
| Bagno | `case-voto/dati/serie_case_milano.csv` | Indagine abitazioni 1931 Tav. V; censimenti 1951-2001 |

Licenza di tutti i volumi: ISTAT, CC BY 4.0. Abitanti per i tassi delle cause di morte: Comune di Milano (ds1494), CC BY.

## Scelte di metodo
- Mutuo soccorso: 38 società con sede «Milano» nell'elenco = le 38 del volume; soci 9.924 = cifra del testo (PDF 16). Il gradino conta le 37 con un anno (i macellai non lo danno). L'elenco ha 29 società nate nel 1859-62, il volume ne dice 30: scritto in pagina.
- Fuori dalle mura: paesi annessi = i 13 comuni del 1871 annessi nel 1918-1923 (Turro compreso): 30.717 nel 1871, 48.186 nel 1901; nel 1931 = totale stampato del comune (992.036) meno la frazione «Milano» (830.188) = 161.848 (le righe stampate sommano 3 in più).
- Spagnola: 7 cause più «tutte le altre», che sommano il totale stampato (11.788 e 18.409). Influenza + broncopolmonite + polmonite crupale + tubercolosi (due righe) = 5.726 dei 6.621 morti in più.
- Fabbriche: le 21 righe del riepilogo; sette righe piccole unite in «Altre» (101 opifici, 2.923 lavoranti).
- Case 1911: matrice ridotta a stanze 1-4 e 5 e più, persone 1-8 e 9 e più. Il grafico mostra le persone (case per numero di persone; per «21 e più» si contano 21, sono 4 case: la somma fa 545.522 invece di 545.535). La quota del 32,4% è quella del rapporto della prova, ricontrollata sulla matrice.
- Zone 1951: persone per stanza = occupanti / stanze totali della Tav. 8; zone 1-6 = dentro i Bastioni.
- 1904: Milano contro la somma delle altre otto grandi città; la riga nera è la quota di abitanti al 1° luglio 1904. Venezia non ha carrozze (gondole): contata 0.
- Colori controllati con il validatore della skill dataviz: blu e verde delle linee, uomini e donne (blu e rosa) passano; il grigio è solo contesto.

## I quattro dubbi chiusi il 23/12/2026
1. **Sabbatini primo rettore della Bocconi**: confermato dal sito dell'Università Bocconi (pagina «I protagonisti»: primo presidente-rettore, 1902). In pagina con il link.
2. **Mocarelli sui Corpi Santi**: esiste. L. Mocarelli, «The long-term evolution of the suburbs of Milan», Popolazione e Storia 16(1), 2015, pp. 135-156 (scheda su boa.unimib.it/handle/10281/88901): parla dei Corpi Santi dal Settecento e della loro annessione. Citato sotto il grafico.
3. **Ruota, 15.041 due volte**: riletto a 500 dpi (Mov. stato civile 1864, PDF 79, immagine in `prima-di-milano/pagine/esposti_p79_morti.png`): la cifra è stampata davvero uguale nel 1811-1820 e nel 1831-1840. La tavola non ha un totale dei morti e il testo (PDF 80) non dà altri numeri per controllarla. Resta come stampata, nei limiti, insieme al 1.597 del 1791-1800; la colonna dei morti non va nel grafico.
4. **Cause di morte contro la serie del Comune**: contano cose diverse. Il volume del 1881 (PDF 7-8) conta le morti «avvenute» nel comune, di residenti e di «avventizi», «esclusi i nati-morti»; nei capoluoghi lombardi 1.985 morti su 10.000 erano di popolazione avventizia; il volume stesso avverte che la divisione è «grossolanamente» approssimativa. La serie del Comune (ds71) conta i decessi dei residenti registrati in anagrafe, per data di registrazione (metadati del dataset). Il 1918 più alto nei volumi (+1.319) fa pensare ai malati venuti da fuori: è una deduzione. Scritto nei limiti; le due serie non stanno mai nello stesso grafico.

## Secondo giro (23/12/2026): quattro aggiunte, in anteprima
Capitoli «La città della meccanica» (`#meccanica`) e «Chi lavorava in fabbrica» (`#operai1911`), capitolo «Le cascine dentro il comune» (`#cascine`), grafico 1854 contro 1887 nella ruota, frase sui proprietari del 1921 in «Case strette».

Come si rifà:
1. `python -I -X utf8 prima-di-milano/scripts/prepara.py` -> `prima.json` del sorgente. Non tocca più `docs/`: la copia nella pagina pubblicata si chiede con `--pubblica`.
2. `python -I -X utf8 prima-di-milano/scripts/giro2.py` -> parte dalla pagina pubblicata e scrive il sorgente, con i pezzi di `scripts/giro2/`. Vale fino alla pubblicazione; dopo si modifica il sorgente a mano.
3. `python -I -X utf8 prima-di-milano/scripts/anteprima.py` (al posto di `anteprima.py prima-di-milano`): l'anteprima legge i suoi dati, non quelli pubblicati.
4. Controlli: `controlla.py` e `scatta.py` con l'indirizzo come argomento; con `FOTO_PREFISSO=giro2_` le foto non coprono quelle vecchie.

Dati: `giro2-industria/dati/` (serie 1891-1951, classi e categorie 1911), `giro2-avanzi/dati/` (località 1951-2021, ruota 1887). I proprietari del 1921 sono scritti in `prepara.py` e riletti sull'immagine di p. 647.

Scelte: il muro segue i 90 nomi del 1951 (7 borghi, 71 cascine, 6 mulini, 6 altri luoghi); i numeri grandi sono quanti dei 90 nomi ci sono a ogni censimento, i «nuclei abitati» ISTAT stanno solo nella tabella. Nella meccanica il secondo colore è il verde M2: blu e lilla non passavano il controllo per chi non distingue bene i colori.
