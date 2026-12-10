# Milano nelle classifiche del mondo: nota di metodo (10/12/2026)

Pagina nuova in bozza, slug `classifiche`. Bozza in `bozze-grafici/classifiche-v2/` (dati in `data/`), anteprima in `docs/anteprima/classifiche/`.
Nulla pubblicato, `docs/temi.json` non toccato.

## Regola
Nessuna classifica ha una licenza aperta, salvo l'OMPI (CC BY 4.0). Si citano solo **posizione di Milano, anno, numero di città in gara**, con il link alla fonte per ogni valore. Nessuna tabella o grafico degli editori. Ogni posizione è stata letta da me sulla pagina o sul PDF dell'editore; dove il testo estratto era ambiguo ho guardato un ritaglio della pagina come immagine (`scripts/ritaglia.py`).

## Cosa è dentro (verificato)
| Classifica | Edizioni | Fonte | Come letta |
|---|---|---|---|
| GFCI, centri finanziari (Z/Yen) | 32 edizioni, mar 2007 - set 2026 | PDF su longfinance.net (indirizzi in `raw/gfci/indice.json`) | `gfci_scarica.py`, `gfci_leggi.py` (PyMuPDF, parole sulla stessa riga); centri in gara confrontati con il testo dei rapporti; 4 righe controllate a occhio |
| Kearney Global Cities Index | 2020-2026 | PDF 2026 (appendice B, p. 28), PDF 2025 (p. 7), PDF 2023 | riga di Milano controllata a occhio sul ritaglio |
| IESE Cities in Motion | 2016, 2019, 2020, 2022, 2024, 2025 | PDF ST-396/509/542/633/649/665 | tutte controllate a occhio sui ritagli |
| QS Best Student Cities | edizioni 2024-2027 (uscite 2023-2026) | topuniversities.com | `qs.py`: l'endpoint pubblico che la pagina stessa usa, aperto dal browser automatico |
| Il Sole 24 Ore, Qualità della vita | 2018-2025 | pagina "storico" di Milano (attributi `data-posizione`) e pagina 2025 ("8° su 107 province") | `rendi.py` + `fai_dati.py` |
| Legambiente, Ecosistema urbano | 2025, 2026 | PDF 2025 p. 9; tabelle 2026 su lab24.ilsole24ore.com | ritaglio 2025 controllato a occhio |
| Euromonitor, Top 100 City Destinations | 2024, 2025 | comunicato del 5/12/2025 ("top five cities retain their positions for a second year") | testo del comunicato |
| OMPI, 100 poli dell'innovazione | 2025 | PDF OMPI 2025 (CC BY 4.0) | tabella dei 100 poli |
| GaWC | 2000-2026, 11 edizioni (livelli, non posizioni) | gawc.lboro.ac.uk | `gawc.py` |

## Correzioni rispetto al RAPPORTO di fonti-mondo (sezione B)
- **IESE: tutte e cinque le posizioni del rapporto erano sbagliate** (il testo estratto dai PDF sposta i nomi di una o più righe). Giuste: 2016 **44ª** (non 60ª), 2019 **41ª** (non 48ª), 2020 **42ª** (non 51ª), 2022 **57ª** (non 58ª), 2024 **64ª** (non 65ª); in più 2025 61ª.
- **GFCI:** confermate le posizioni del rapporto; il "48ª (2011)" è in realtà 41ª (marzo 2011, a pari merito) e 50ª (settembre 2011). Mancano le edizioni 5, 24 e 26-31 (nessun PDF all'indirizzo solito).
- **Kearney, GaWC, Sole 24 Ore:** confermati.
- **Euromonitor 2023 (13ª), Mercer, Mastercard, ICCA, StartupBlink, Oxford Economics, ItaliaOggi, ICity Rank:** non riletti sulla fonte, quindi non pubblicati.
- **IMD Smart City Index:** il PDF sta su imd.widen.net, il cui robots.txt vieta i programmi: non scaricato, non pubblicato.
- **Mori e UBS:** il divieto di riproduzione viene dal rapporto, non l'ho riletto; Mori solo link, UBS esclusa.

## Sezione C (associazioni)
Non entrano in questa pagina: sono numeri su Milano (pasti, noleggi, persone aiutate), non classifiche di città. Starebbero meglio come capitoli in `senza-dimora`, `sharing`, `rifiuti`, `acqua-del-sindaco`. L'unica "classifica" (Cittadinanzattiva: acqua più economica tra i capoluoghi) non è stata riletta.

## Numeri in gara non scritti
Kearney 2020, 2021, 2022, 2024: il numero di città non è scritto nei rapporti letti (in pagina lo diciamo e la linea grigia manca). Sole 24 Ore 2018-2024: usiamo 107, il numero scritto per il 2025.

## Programmi (in `scripts/`, tutti riprendono da dove si erano fermati)
`scarica.py` (pagine e PDF, rispetta robots.txt, 1 richiesta/s), `rendi.py` (pagine disegnate da JavaScript), `gfci_scarica.py`, `gfci_leggi.py`, `gfci_righe.py`, `gawc.py`, `qs.py`, `ritaglia.py`, `cerca.py`, `fai_dati.py` (scrive i json della bozza), `controlla.py` (server sulla porta 8826, Playwright 375/1280, PNG in `png/`).
Rifare tutto: `python -I -X utf8 scripts/fai_dati.py`, poi `python -I -X utf8 bozze-grafici/anteprima.py classifiche`, poi `python -I -X utf8 scripts/controlla.py`.
`raw/` non si pubblica (contiene i PDF degli editori).
