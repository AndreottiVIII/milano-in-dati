# Il cielo di Milano: note di metodo

Pagina pubblicata il 22/12/2026 in `docs/cielo/` (tema clima). Unisce le bozze A e B delle eclissi e le bozze A e B delle stelle di `_idee/fonti_2026-12-22b/bozze/`.

## Come si rifà
1. `python -X utf8 cielo/scripts/prepara.py` -> `bozze-grafici/cielo-v2/data/cielo.json` (37 KB) e `eclissi_milano.csv` (9 KB); se esiste `docs/cielo/`, copia anche lì. Serve astropy.
2. Testi e grafici: `bozze-grafici/cielo-v2/index.html`. Anteprima: `python -I -X utf8 bozze-grafici/anteprima.py cielo`.
3. Controlli: `python -m http.server 8846 --bind 127.0.0.1 --directory docs`, poi `python -I -X utf8 cielo/scripts/controlla.py`.

Per aggiornarla: la pagina si pubblica da `bozze-grafici/cielo-v3/` (contiene anche tutto quello di `cielo-v2`); copiare `index.html` e `data/` in `docs/cielo/`, poi `python -I -X utf8 strumenti/dopo_pubblicazione.py cielo`.

## Fonti
| Dato | Fonte | Licenza |
|---|---|---|
| Eclissi viste dal Duomo | NASA, Javascript Solar Eclipse Explorer e Five Millennium Canon (Espenak e Meeus, NASA/TP-2006-214141) | pubblico dominio, citazione «Eclipse Predictions by Fred Espenak, NASA's GSFC» |
| Stella più debole vista | Globe at Night (NSF NOIRLab), 2006-2025 | CC BY 4.0 |
| Posizione e luminosità delle stelle | HYG Database v4.0 (astronexus) | CC BY-SA 4.0: la stessa licenza vale per i disegni di Orione e per i conti delle stelle |

File grezzi (solo sul PC): `_idee/fonti_2026-12-22b/bozze/eclissi/raw/`, `.../bozze/stelle/raw/`, `.../raw/globeatnight/`. Il passo NASA (`eclissi_finali.tsv`) si rifà con `bozze/eclissi/script/nasa_milano.py` e `confronta_nasa.py`.

## Metodo
- Eclissi dal 1763 (inizio delle temperature di Brera) al 2100, Duomo: 45°27′51″ N, 9°11′24″ E, 120 m. Si usano i valori NASA.
- Controllo con un calcolo nostro (astropy): 136 eclissi in comune, stesso tipo, differenza media di 0,2 punti di Sole coperto. La NASA ne ha 2 in più (9/8/1896, 11/5/2078), che sfiorano il Sole all'alba o al tramonto.
- Curve minuto per minuto: calcolo astropy, spostato di al massimo 2 minuti per allinearlo al massimo NASA.
- Ore: prima del 1900 ora del sole a Milano (UT + 36′46″); poi ora italiana, legale d'estate; per il futuro le regole di oggi.
- «Passate» e «da vedere» si decidono con la data di chi apre la pagina.
- Stelle: cielo sereno o quasi; fasce di distanza dal Duomo; città entro 8 km, margine al 90% ripescando 2.000 volte.
- Conto delle stelle: cielo sopra Milano in un anno (declinazione sopra -44,5°), fino a mezzo punto oltre la grandezza indicata.

## Scelte rispetto alle bozze
- Ogni forma una volta sola: tolte le «quindici più profonde» in barre (bozza B eclissi) e le barre «stelle per grandezza» (bozza B stelle), perché ripetevano le barre delle prossime; i conti delle stelle stanno sotto i riquadri di Orione.
- L'elenco delle cinque più scure (bozza A) è unito ai riquadri minuto per minuto (bozza B); le curve sono linee senza riempimento.
- «Le eclissi della tua vita» è disegnata ad aste sull'età, per non ripetere i dischi.

## Capitolo «Le costellazioni da Milano» (22/12/2026, pubblicato)

Costruito in una copia, `bozze-grafici/cielo-v3/`, con anteprima a parte `docs/anteprima/cielo-costellazioni/`; sta dopo «Le stelle dal centro» e prima dei limiti.

### Come si rifà
1. `python -X utf8 cielo/scripts/costellazioni.py` -> `bozze-grafici/cielo-v3/data/costellazioni.json` (58 KB) e la licenza BSD. `prepara.py` scrive ancora in `cielo-v2/data/`: se si rilancia, ricopiare `cielo.json` ed `eclissi_milano.csv` in `cielo-v3/data/`.
2. `python -I -X utf8 cielo/scripts/anteprima_costellazioni.py`.
3. Server `python -m http.server 8850 --bind 127.0.0.1 --directory docs`, poi `controlla_costellazioni.py` e `confronta_costellazioni.py` (in `cielo/scripts/`).

### Fonti
| Dato | Fonte | Licenza |
|---|---|---|
| Linee delle figure e sigle delle 88 | d3-celestial di Olaf Frohn, `constellations.lines.json` e `constellations.json` (scaricati il 22/12/2026 da raw.githubusercontent.com, che non ha robots.txt) | BSD 3 clausole |
| Stelle e costellazione di appartenenza | HYG v4.0 | CC BY-SA 4.0 |

I nomi italiani sono scritti in `costellazioni.py`. Grezzi in `_idee/fonti_2026-12-22b/raw/d3-celestial/`.

### Metodo
- Punto di riferimento: media dei punti della figura sulla sfera (Serpente: la testa). Se il centro non arriva a 5 gradi ma un pezzo della figura sorge, centro di quel pezzo («la parte più a nord»).
- Nel browser: tempo siderale, precessione dal 2000 (Meeus, cap. 21), Sole a bassa precisione (cap. 25), rifrazione solo per alba e tramonto (-0,5667°). Ora italiana con `Intl` (Europe/Rome), anche se il telefono ha un altro fuso.
- «La notte del giorno g»: il culmine tra le 12 di g e le 12 del giorno dopo, con l'alba prima e il tramonto dopo.
- «Quando guardare»: Sole sotto -12° e punto ad almeno 10° (passo di 5 minuti). «Di sera si vede»: il 15 di ogni mese, tra il buio e le 24.
- Stelle: stessa regola del capitolo stelle (declinazione sopra -44,5°). Due soli conti: «in un cielo di città» fino a 2,5 (grandezza 2, il caso tipico: 3 osservazioni su 4 in centro non vanno oltre) e «da un cielo buio» fino a 6,5. Con la soglia 1,5 l’Orsa Maggiore risultava a 0 (scelta di Davide, 22/12). Nel catalogo ci sono due sigle sbagliate («Eco» letta come Scorpione; «Sir» è una stella oltre 6,5).
- Figure che non sorgono mai: 19 su 88. Figure che non tramontano mai: Cassiopea, Cefeo, Dragone, Giraffa, Orsa Minore.

### Confronto con astropy
16 casi (15 costellazioni, date dal 2001 al 2050, compresi i giorni del cambio d'ora di marzo e ottobre 2027): 44 orari di alba, culmine e tramonto con scarto medio 0,03 minuti, massimo 0,08 (5 secondi); altezze (massima e alle 22) massimo 0,006°; direzione sul cielo massimo 0,007°; fine del crepuscolo (-12°) massimo 1 minuto (la pagina cerca a passi di un minuto). La conversione in ora italiana coincide.
