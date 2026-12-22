# Il cielo di Milano: note di metodo

Pagina pubblicata il 22/12/2026 in `docs/cielo/` (tema clima). Unisce le bozze A e B delle eclissi e le bozze A e B delle stelle di `_idee/fonti_2026-12-22b/bozze/`.

## Come si rifà
1. `python -X utf8 cielo/scripts/prepara.py` -> `bozze-grafici/cielo-v2/data/cielo.json` (37 KB) e `eclissi_milano.csv` (9 KB); se esiste `docs/cielo/`, copia anche lì. Serve astropy.
2. Testi e grafici: `bozze-grafici/cielo-v2/index.html`. Anteprima: `python -I -X utf8 bozze-grafici/anteprima.py cielo`.
3. Controlli: `python -m http.server 8846 --bind 127.0.0.1 --directory docs`, poi `python -I -X utf8 cielo/scripts/controlla.py`.

Per aggiornarla: dopo il montaggio copiare `index.html` e `data/` da `bozze-grafici/cielo-v2/` in `docs/cielo/`, poi `python -I -X utf8 strumenti/dopo_pubblicazione.py cielo`.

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
