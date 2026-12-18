# Ombre delle torri sui giardini (capitolo della pagina Altezze)
Fonti: Comune di Milano, Database Topografico 2020/2012 (CC BY 4.0); giardini OpenStreetMap (ODbL). Calcoli originali in `_idee/idee_2026-12-19/ombre-madonnina/script` (s10, s15).
Programmi qui, in ordine: `script/s01_verifica_agnesi.py`, `s02_coerenza_altezze.py` (cerca altezze incoerenti nel DBT 2020), `s03_ricalcola_ombre.py` (ombre rifatte con il volume corretto), `s04_indaga_agnesi.py`, `s05_esporta_sito.py` (file per docs/altezze/data), `s06_prova.py` (Playwright).
Capitolo: `bozze-grafici/fonti-dicembre/capitoli/scripts/fai_altezze.py` + `cap_altezze.html/.js` -> anteprima `docs/anteprima/fc-altezze/`.
## Verifica del volume di 118 m (p.le Lodi, unita' 237731)
UN_VOL_AV = 117,85 m, ma UN_VOL_QE (cima) 132,54 - piede 114,7 = 17,85 m; stessa impronta nel 2012: 17,9 m. Errore di battitura (un "1" in piu'). Unico caso grave su 237.743 unita' (le altre incoerenze >3 m sono di 3-4 m, punte).
Ricalcolo delle ombre con 17,85 m: cambiano solo 2 giardini minori (1-3 ore -> 0). Il Giardino Agnesi resta a 228 h perse: l'ombra viene da un edificio di 82,7 m a 10 m, nel DBT 2012 e 2020 (la nota di partenza attribuiva l'ombra al volume sbagliato: non e' cosi').
BAM, Isola Pepe Verde e CityLife sono a oltre 3 km dall'errore: invariati (576, 547, 151 ore).
