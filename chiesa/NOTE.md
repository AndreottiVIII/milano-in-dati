# Milano e la Chiesa (/chiesa/) - note di metodo

Pagina pubblicata il 22/12/2026 in `docs/chiesa/`. Indirizzo, titolo e tema («persone») scelti da Davide.
Per aggiornarla: dopo il montaggio copiare `index.html` e `data/` da `bozze-grafici/chiesa-v2/` in `docs/chiesa/`, poi `python -I -X utf8 strumenti/dopo_pubblicazione.py chiesa`.

## Come si rifà

```
python -I -X utf8 chiesa/scripts/prepara.py        dati + bozze-grafici/chiesa-v2/index.html (dal modello)
python -I -X utf8 bozze-grafici/anteprima.py chiesa
python -m http.server 8842 --bind 127.0.0.1 --directory docs
python -I -X utf8 chiesa/scripts/controlla.py      controlli a 375 e 1280 px e foto
```

Si modifica `chiesa/scripts/modello.html`, mai `index.html` (viene riscritto).
I dati di partenza stanno in `_idee/fonti_2026-12-22/chiesa/` (tabelle in `dati/`, file scaricati in `raw/`,
programmi `script/conta_*.py`, rapporto): restano sul PC, non vanno nel repository.
Matrimoni: `matrimoni/pulito/`. Quartieri: `docs/scuole/data/nil.geojson`.

## Fonti e licenze

| Dato | Fonte | Licenza | Nella pagina |
|---|---|---|---|
| Ora di religione 2018/19-2024/25 | Ministero dell'Istruzione e del Merito, dati raccolti da UAAR (2018-21 con onData) | CC BY 4.0 | file scaricabile |
| Pratica religiosa 2001-2025 | ISTAT, Aspetti della vita quotidiana | CC BY 4.0 | file scaricabile |
| Matrimoni 1948-2024 | Comune di Milano; ISTAT per l'Italia | CC BY; CC BY 4.0 | file scaricabile |
| Otto per mille, redditi 2004-2022 | MEF - Dipartimento delle Finanze | CC BY 3.0 IT (vedi sotto) | file scaricabile |
| Luoghi di culto, ottobre 2026 | OpenStreetMap | ODbL | file scaricabile a parte |
| Confini dei quartieri | Comune di Milano | CC BY | semplificati |
| Preti per età, zone, offerte | Arcidiocesi di Milano, Bilancio di missione 2024 e 2026 | nessuna | SOLO CITATI |
| Preti e suore nel tempo | Annuario pontificio via catholic-hierarchy.org | nessuna | SOLO CITATI |

**Licenza dell'otto per mille.** La pagina «Dichiarazioni fiscali» del Dipartimento delle Finanze
(https://www1.finanze.gov.it/finanze/pagina_dichiarazioni/public/dichiarazioni.php, letta il 22/12/2026), di cui
«Otto per mille» è una sezione, scrive: «I dati sono aperti con licenza d'uso Creative Commons 3.0» (collegamento a
CC BY 3.0 IT) e chiede di citare «MEF - Dipartimento delle Finanze». La pagina dell'otto per mille da sola non
ripete la frase.

I numeri «solo citati» non stanno in nessun file di `data/`: il programma li scrive dentro la pagina.
Per gli anni dell'Annuario se ne disegnano otto, circa uno per decennio.

## Metodo

- Ora di religione: alunni totali meno frequentanti, sommati per città o quartiere. Quartieri: infanzia, primarie e
  medie statali con almeno 200 alunni (55 su 88). Italia: tutte le statali, anche quelle non ancora in anagrafe
  (17,8%; l'UAAR scrive 17,7%: nella pagina è arrotondato al 18%).
- Messa: ISTAT dà solo regione e tipo di comune. Nella pagina è sempre scritto «Lombardia».
  L'anno del sorpasso è il primo da cui i «mai» restano sempre sopra (2017).
- Matrimoni: religiosi / (religiosi + civili). Sorpasso del civile: Milano 2002, Italia 2018.
- Otto per mille: quota sulle firme espresse.
- Zone: abitanti 2025 / parrocchie 2025; offerte per abitante 2024 come scritte dalla diocesi.
  L'età media (64,1) è scritta nel testo del Bilancio 2026.
- Altre fedi: esclusi i 12 luoghi «cristiani, confessione non indicata».

## Grafici (una forma ciascuno)

Mappa a zone (quartieri), barre in classifica (città), colonne a specchio (messa), manubri (regioni), linea
(matrimoni), pendenze (otto per mille), nuvola di punti (zone della diocesi), trattini da 100 preti, colonna a fasce
(età), mappa a punti (luoghi di culto).

## Limiti

Sono scritti in pagina, in «Limiti dei dati». In più: per aggiornare OpenStreetMap va deciso come scaricarlo
(Geofabrik vieta i programmi generici); l'elenco ufficiale dei luoghi di culto del Comune non è stato usato (403).

## Ancora da fare

Fonti nella pagina Fonti, rimandi da «matrimoni» e «scuole».
