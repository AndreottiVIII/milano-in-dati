# Milano con e senza la M4: note di metodo

Pagina `/m4/`, tema Muoversi. Sorgente di testo e grafici: `bozze-grafici/m4-v2/index.html`.

## Che cosa confronta
Gli stessi orari (ATM versione 425 e Trenord, martedì 3/11/2026, partenze 8:00-8:10) calcolati due volte: con tutti i mezzi e senza i treni della M4. Fermate, passaggi a piedi e tutte le altre linee restano uguali. Non è un prima e dopo: prima della M4 i bus erano altri.

## Come si rifà
Da qui, con `python -X utf8 m4/scripts/<programma>`:
1. `01_tempi.py con <k>` e `01_tempi.py senza <k>`, con k da 0 a 5 (le parti si lanciano insieme, circa 2 minuti) -> `m4/out/tempi/`. Le parti già fatte si saltano.
2. `02_fermate.py`: i tempi esatti dalle 21 fermate -> `m4/out/fermate.npz`.
3. `03_residenti.py`: i residenti ISTAT 2021 sulle celle -> `m4/out/residenti.csv`.
4. `04_controllo.py`: «con la M4» deve ridare i tempi pubblicati nella pagina Bici, auto o mezzi. Al 28/12/2026: 1.049.400 coppie su 1.049.400 uguali. Se non torna si ferma.
5. `05_prepara.py` -> `bozze-grafici/m4-v2/data/` (e `docs/m4/data/` se la pagina è pubblicata).
6. `06_controlla.py [indirizzo] [cartella foto]`: server su `docs/` alla porta 8795, poi controlli a 375 e 1280 px su tutti gli 88 quartieri, con i numeri dei testi rifatti dai tempi e dagli orari.

Servono i file del motore di `bici-auto-mezzi/` (solo letto) e quelli di `censimenti/` e `citta-15-minuti/`. Se cambiano gli orari del motore vanno rifatte tutte e due le pagine.

## Scelte
- Porta a porta = il più veloce tra mezzi e piedi. Celle di 250 m; 1.349.930 residenti.
- Linate usa la fermata della M4 come punto di arrivo. È fuori dal Comune: nessun residente lì attorno.
- «Cambia» vuol dire almeno 1 minuto di differenza prima di arrotondare.
- Redditi: imponibile 2024 per contribuente, 38 CAP in cinque gruppi di abitanti simili. Legame tra guadagno e reddito: Spearman 0,60; a pari distanza dal Duomo 0,23.
- Mappa: media locale (filtro gaussiano di 200 m) del guadagno di ogni cella; gli abitanti nella legenda sono contati sulle celle senza filtro.

## Limiti da ricordare
- A est il guadagno è probabilmente gonfiato: dal 5/7/2023 ATM ha cambiato tredici linee e tagliato la 73 per Linate (Il Giorno, 2/7/2023). Negli orari usati verso il centro resta il 973, da Linate a piazza Cinque Giornate: alle 8 una corsa ogni 20-23 minuti.
- Per un vero prima e dopo serve un orario ATM precedente alla M4.

## Fonti
Orari ATM/AMAT (Comune di Milano, CC BY), Trenord (Regione Lombardia, CC BY 4.0), sezioni di censimento 2021 (ISTAT, CC BY 4.0), NIL e civici (Comune di Milano, CC BY), redditi per CAP (MEF, dal Comune, CC BY), rete pedonale OpenStreetMap (ODbL).
