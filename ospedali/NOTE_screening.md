# Screening del colon e del seno (capitolo nella pagina ospedali)

Programma: `ospedali/screening_dati.py` (riparte da zero, veloce). Dati grezzi in `_idee/fonti_2026-12-21/bozze/salute/raw/` (fuori da docs/, scaricati il 21/12/2026 con l'API pubblica Socrata, 1 richiesta al secondo, robots.txt rispettato). Capitolo: `bozze-grafici/fonti-dicembre/capitoli/scripts/fai2_ospedali.py` (+ `cap2_ospedali.html/js`).

## Fonti e licenze
- Screening mammografico, Regione Lombardia, Osservatorio epidemiologico (DG Welfare), https://www.dati.lombardia.it/d/mh7d-5xj6: **CC0 1.0** (letta dalla scheda). File pubblico: `docs/ospedali/data/screening_mammografia_ats.json`.
- «Dataset_Screening_Colorettale» (b7vr-pcbr), stesso editore: **la scheda non indica licenza, attribuzione né descrizione** (riletta il 21/12/2026 da `api/views/b7vr-pcbr.json` e `api/catalog/v1`). Decisione di Davide: se non è chiara, il colon si **cita soltanto**: i numeri dei grafici stanno nello script della pagina (non c'è un file scaricabile in docs/), e i limiti dei dati lo dicono. Se un giorno la Regione indica la licenza (o risponde alla richiesta di chiarimento), si può aggiungere un file `screening_colon_ats.json` con `ospedali/pulito/`.

## Conti
- 50-69 anni = somma delle classi 50-54, 55-59, 60-64, 65-69; adesione = esami / invitati, ricalcolata da numeratore e denominatore. Per la mammografia coincide con la riga «Totale 50-69» del portale (scarto < 0,01). Colon dal 2021 invita fino a 74 anni: i confronti tra anni usano sempre 50-69; solo il grafico donne/uomini usa la fascia «Totale» (tutte le età invitate).
- «Da invitare nell'anno» = popolazione bersaglio (denominatore di Estensione), non tutte le persone di 50-69 anni (esame ogni due anni). La bozza la chiamava «in età»: sbagliato.
- Posizione di Milano tra le 8 ATS (senza Lombardia): colon 7, 8, 8, 8, 8, 8, 8, 8 (2016-2023); mammografia 4, 6, 4, 4, 7, 7, 7, 7.
- Colon 2023: Milano 34,94%, Pavia 35,45% (mezzo punto); 2017: 37,35% contro 38,44%.
