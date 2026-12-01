# Milano dopo il 2019 (filone "dopo-il-2019")

Pagina: `docs/dopo-il-2019/` (bozza in `bozze-grafici/dopo-il-2019-v2/index.html`, anteprima `docs/anteprima/dopo-il-2019/`). Tema suggerito: "persone" (la città nel suo insieme; alternativa "casa"). Numero di punta suggerito: +27% notti dei turisti. Creato l'1/12/2026.

## Domanda
Cosa è cambiato a Milano dal 2019 a oggi, tutto messo in fila con 2019 = 100. Solo **accostamenti**: cose successe negli stessi anni, nessun legame di causa (nasce dalla scoperta 8 di `_idee/CORRELAZIONI_2026-11-30.md`, dove le serie nel tempo non reggono come legame).

## Fonte
Solo file già pubblicati in `docs/<pagina>/data/` (nessun dato nuovo, nessuna ricerca online). Per ogni misura la pagina di provenienza e la fonte come la cita quella pagina sono scritte nei dati (`indicatori.json`, campi `pagina`, `fonte`, `ente`) e in fondo alla pagina. Il lavoro da casa viene da `docs/occupazione/data/lavoro_da_casa.csv` (ISTAT, solo 2023 e 2024: non ha il 2019, quindi non entra in classifica né nelle linee).

## Metodo (`scripts/01_costruisci.py`)
1. Per 32 misure (4 temi: muoversi 10, casa e turisti 7, persone 10, lavoro e soldi 5) legge la serie annuale dal file della pagina (come in `_esplorazione/correlazioni/scripts/05_tabella_anno.py`), tiene gli anni dal 2015.
2. Indice = valore / valore 2019 x 100. Variazione = ultimo anno / 2019 - 1, arrotondata a 1 decimale (per coerenza con le pagine: es. treni -18,5% resta "-18%" come in `stazioni`).
3. Ultimo anno = l'ultimo disponibile, tranne 2024 per notti dei turisti, notti fuori dagli alberghi e negli alberghi (dal 2025 il conteggio comprende gli affitti brevi privati: la pagina `turisti` fa lo stesso) e perché i dati finiscono al 2024 per Area C, incidenti, occupati, reddito, nati, infanzia, universitari.
4. "Dato con un limite" (barre a righe): metrò 2025 non verificato, compravendite 2025 provvisorie, morti 2025 provvisori, universitari (salto di conteggio nel 2021/22), cocaina e cannabis (una sola settimana di misure l'anno; il 2019 è basso).
5. "Prima e dopo": le 4 misure salite di più e le 4 scese di più, senza i dati con un limite (regola, non scelta a mano).
6. Controlli che bloccano lo script se non tornano: metrò -8,4%, rete +15,0%, Area C -16,0%, auto +2,3%, turisti +27,4%, aeroporti +20,8%, condivisione +15,8%, treni -18,5%, biglietti -21,9%, lavoro da casa Milano 2024 = 39,0%.
7. Scrive in `docs/dopo-il-2019/data/`: `indicatori.json` (tutte le serie con fonte e note), `riepilogo.json` (numeri in alto, controlli, lavoro da casa), `indici_2019_100.csv`, `classifica_ultimo_anno.csv`, `lavoro_da_casa_grandi_citta.csv` (separatore `;`, punto decimale; il più grande è 27 KB). In `pulito/serie_lunga.csv` la tabella lunga.
Lancio: `python -I -X utf8 dopo-il-2019/scripts/01_costruisci.py` (rifà tutto da zero).

## Risultati (variazione ultimo anno su 2019)
18 misure salite, 12 scese, 2 quasi ferme (residenti -0,4%, reddito +0,1%). In cima: notti fuori dagli alberghi +143% (2024), cocaina +79% (limite), centenari +63%, affitti +34% (euro 2025), notti dei turisti +27% (2024), prezzo case +26%, aeroporti +21%. In fondo: incassi da biglietti -22%, saliti nei treni -18%, Area C -16% (2024), scuola dell'infanzia -13%, nati -11%, arrivi in anagrafe -11%, infortuni denunciati -9%, metrò -8% (rete +15%).

## Da sapere / limiti
- Le misure sono quelle che il sito ha già come serie annuale col 2019: un'altra scelta darebbe un altro quadro.
- Territori misti: infortuni e imprese sono della provincia (senza Monza e Brianza), aeroporti = Linate + Malpensa + Orio, ALER = tutto il territorio ALER Milano.
- Il 2020 è mostrato su una fascia grigia e non commentato (pagina `anno-covid`).
- Universitari: gran parte del +7% è il cambio di conteggio di alcuni atenei nel 2021/22.
- Notti fuori dagli alberghi +143% è la barra tagliata a +80% nel grafico (il numero scritto è quello vero).
