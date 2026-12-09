# Le grandi aziende stanno a Milano: note (bozza del 9/12/2026)

Pagina di lavoro: `bozze-grafici/grandi-aziende-v2/index.html` (dati in `bozze-grafici/grandi-aziende-v2/data/`), anteprima in `docs/anteprima/grandi-aziende/`. Titolo di lavoro: Davide lo sceglie alla pubblicazione. Nessuna pubblicazione, nessun commit.

## Fonti (ISTAT, licenza CC BY 4.0)
- **ASIA, unità locali e addetti**: tabella `183_285_DF_DICA_ASIAULP_7` (classe di addetti x settore Ateco a 2 cifre, comuni; LU = unità locali, LUEMPDAA = addetti medi annui), 2012-2024.
  - Milano, provincia (ITC45), Lombardia (ITC4), Italia: già in `istat_scarico_2026-12/raw/183_285_DF_DICA_ASIAULP_7__4terr_015146.csv`.
  - Tutti i comuni, solo 2024, totale settori (0010): scaricato qui (`raw/ASIAULP_7_tutti_2024.csv`, 6,9 MB, 8.556 territori).
  - Altre 6 grandi città (Roma, Torino, Bologna, Firenze, Genova, Napoli), 2012-2024, totale settori: `raw/ASIAULP_7_citta.csv`.
- **Indicatori delle unità locali** (valore aggiunto per addetto, alta tecnologia, ecc.): `DF_DIPS_SIR_IND_TERR_DRT_MUN_1` (la `_2` ha gli stessi valori: controllato), 2016-2020, in `istat_scarico_2026-12/raw/` (4 territori + 15 territori). Etichette dei codici: `CL_SIR_INDICATORS` (`_idee/istat_esplorazione/altri/raw/`).
- Confini dei 188 comuni: `docs/hinterland/data/comuni.geojson` (copiato nella cartella dei dati della bozza).

## Come rifare i dati
1. (solo se mancano i due file in `raw/`) `python -I -X utf8 grandi-aziende/scripts/scarica_comuni.py`: due richieste a ISTAT, 95 s una dall'altra, User-Agent `milanoindati-ricerca/1.0`. Nota: l'indirizzo con tanti codici di comune è rifiutato (limite di 260 caratteri per segmento), per questo il caso "tutti i comuni" usa il carattere jolly e filtra l'anno.
2. `python -I -X utf8 grandi-aziende/scripts/fai_dati.py`: scrive i JSON in `bozze-grafici/grandi-aziende-v2/data/` e i numeri di controllo in `grandi-aziende/NUMERI.txt`. Controlli nel programma: la somma delle classi = totale; la somma dei comuni della provincia = dato provinciale ISTAT (564 sedi e 352.266 addetti con 250+; 1.713.027 addetti in tutto). Una classe assente nella tabella = nessuna sede in quella classe (confermato da questa somma).
3. `python -I -X utf8 bozze-grafici/anteprima.py grandi-aziende`; controlli e schermate: `grandi-aziende/scripts/foto.py` e `prova_tocco.py` (porta 8803).

## Numeri verificati (tutti ricalcolati da `fai_dati.py`)
- 2024: 382 sedi con 250+ addetti a Milano su 3.727 in Italia = 10,2%; Milano ha il 5,43% degli addetti italiani. Nel 2012: 281 su 3.028 (9,3%).
- Quota di addetti in sedi 250+: Milano 25,2% (22,5% nel 2012), provincia 20,6%, Lombardia 14,0%, Italia 10,6%. Sedi fino a 9 addetti: Milano 31,8% degli addetti, Italia 45,2%.
- Peso di Milano su Italia per classe (addetti): 3,8% / 4,4% / 6,6% / 12,9%.
- Città, quota addetti in sedi 250+, 2012 -> 2024: Milano 22,5 -> 25,2; Roma 20,4 -> 21,4; Torino 22,5 -> 19,7; Bologna 16,7 -> 17,1; Firenze 14,7 -> 14,7; Genova 22,7 -> 21,3; Napoli 18,0 -> 15,5.
- Valore aggiunto per addetto 2020 (migliaia di euro): Milano 71,2; Roma 52,8; Bologna 50,3; Torino 47,9; Genova 46,8; Italia 44,5; Firenze 42,1; Napoli 40,1. Milano è prima in tutti gli anni 2016-2020.
- Alta tecnologia e conoscenza 2020: Milano 42,9%, Torino 43,4%, Bologna 41,5%, Italia 29,3%.
- Comuni (188 = Milano + 132 comuni della provincia + 55 di Monza e Brianza): 85 hanno almeno una sede 250+ (59 in provincia di Milano con Milano, 26 in Monza e Brianza). Fuori da Milano: 182 grandi sedi in 58 comuni della provincia.
- Senza le agenzie per il lavoro (Ateco 78): Milano 23,0% (invece di 25,2%), Italia 9,9% (invece di 10,6%).

## Scelte
- Non si ripetono PIL e occupati (pagine Economia e Lavoro). Il confronto con le altre città non è tra "province": le sette città sono comuni.
- Il settore delle agenzie per il lavoro è tenuto ma segnalato (addetti contati nella sede dell'agenzia).
- Salti nel registro (Torino/Genova 2020-2021, Milano 2023-2024) dichiarati nei limiti.
