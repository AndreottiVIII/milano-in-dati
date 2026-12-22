# Milano agricola (riso e vino) - note di metodo (22/12/2026)

Pagina pubblicata il 22/12/2026 in `docs/milano-agricola/`; si monta da `bozze-grafici/milano-agricola-v2/` (src/ + fai_pagina.py).
Per aggiornarla: dopo il montaggio copiare `index.html` e `data/` in `docs/milano-agricola/`, poi `python -I -X utf8 strumenti/dopo_pubblicazione.py milano-agricola`.
Bozze di partenza e rapporto: `_idee/fonti_2026-12-22/bozze/agricola/` (Davide: «Mischia A, B, C»).

## Come si rifà (dalla radice del progetto)
1. `python -I -X utf8 milano-agricola/scripts/scarica.py` - file grezzi in `milano-agricola/raw/` (salta quelli che ci sono).
2. `python -I -X utf8 milano-agricola/scripts/prepara.py` - scrive `bozze-grafici/milano-agricola-v2/data/` (agricola.json 150 KB, due CSV).
3. `python -I -X utf8 bozze-grafici/milano-agricola-v2/fai_pagina.py` - monta index.html e il testo senza JavaScript.
4. `python -I -X utf8 bozze-grafici/anteprima.py milano-agricola` - anteprima.

## Fonti
- Regione Lombardia, SIARL/SISCO, CC0: 8t7w-8tqw (colture dichiarate, estrazione 18/12/2025) e 68w7-gci9 (mappa delle particelle, provincia di Milano).
- ISTAT DCSP_COLTIVAZIONI, CC BY 4.0: `istat_scarico_2026-12/raw/101_1015_DF_DCSP_COLTIVAZIONI_2__4terr_015146.csv` (già sul PC).
- Confini dei comuni ISTAT (`docs/hinterland/data/comuni.geojson`), quartieri NIL (`docs/suolo/data/nil.geojson`).
- Testi: Regione Lombardia «Buona Lombardia» (DOC San Colombano), Decanter (Vigna di Leonardo).

## Regole di calcolo
- Riso: tutte le voci «RISONE». Vite: VITE, UVA DA VINO, UVA DA MENSA, VIGNETO; fuori «vigna cinese», «uva spina», «uva ursina».
- Metri quadri = `sup_utilizzata`. Nel comune si contano le prime colture (`progressivo_rotazione` = 1).
- Mappa dei campi: particelle del comune (F205) unite alla tabella 2025 con `ID_PARTICE` = `id`; colore = coltura con più superficie;
  fuori i poligoni MANUFATTI, ACQUE e «USO NON AGRICOLO». Controllo: riso 731,5 ha su particelle disegnate contro 731,7 dichiarati;
  i poligoni colorati riso coprono 740 ha. Contorni semplificati a 5 m, coordinate intere (1 unità = circa 6 m).
- La vigna: foglio 286, particelle 227-233 (un solo pezzo di terra), 650 m². Di chi è e a che titolo è coltivata non si scrive.
- Quota di riso di un comune: ettari di riso / area del confine ISTAT.
- ISTAT: provincia ITC45 dal 2010; vino in ettolitri dal 2020; il 2026 provvisorio non entra.

## Cose da non dire
- «Il riso cresce del 16%»: vale solo partendo dal 2013, anno basso. L'ISTAT dal 2010 vede un calo (14.866 -> 12.828 ha).
