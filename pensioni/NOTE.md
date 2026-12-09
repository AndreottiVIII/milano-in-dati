# Pensioni: quanto prendono i pensionati (bozza 9/12/2026)

Fonte: ISTAT-INPS, Casellario dei pensionati, tabella `46_812_DF_DCAR_PENSIONATI2_2` ("Pensionati - importo mensile - prov."), CC BY 4.0, 2015-2022, scaricata il 9/12/2026. Archivio amministrativo, non un campione.
Prezzi: indice NIC generale Italia (media annua) da `docs/costo-vita/data/indici_annui_2005_100.csv`.
Confini: Natural Earth 10m admin-1 (pubblico dominio) da `albero-genealogico/fonti/naturalearth/`; Sardegna unita nelle 5 province attuali (approssimata).

## Rifare tutto
1. `python -I -X utf8 scripts/scarica.py .` (3 richieste, una ogni 90 s, in `raw/`; registro in `raw/download_log.csv`).
2. `python -I -X utf8 scripts/nomi_aree.py ../_idee/istat_esplorazione/vita/raw/dsd_pensionati2_2.xml raw/nomi_aree.json`
3. `python -I -X utf8 scripts/mappa_province.py <shapefile NE> raw/nomi_aree.json ../bozze-grafici/pensioni-v2/data/province.json`
4. `python -I -X utf8 scripts/costruisci.py . ../bozze-grafici/pensioni-v2/data ../docs/costo-vita/data/indici_annui_2005_100.csv`
5. `python -I -X utf8 ../bozze-grafici/anteprima.py pensioni` -> `docs/anteprima/pensioni/`
Controlli: `scripts/controlla.py`, `scripts/prova_scelte.py` (Playwright, Edge).

## Metodo
- Le 12 fasce sommano al totale (assert in costruisci.py). Fasce: <1000 = 4 fasce; 1000-1500; 1500-2000; 2000-3000; 3000+.
- Euro del 2022 = importo x NIC2022/NIC anno (Italia). Soglia fissa: 3000 euro del 2022 riportati all'anno X; quota = fascia 3000+ piu' la parte della fascia 2500-2999 sopra soglia (distribuzione uniforme, stima).
- "Soldi" = pensionati x importo medio annuo (solo per confronto uomini/donne).
- Sesso e tipo di pensione solo per 12 aree (Milano, Roma, Torino, Napoli, Bologna, Firenze, Genova, Venezia, Bari, Palermo, Lombardia, Italia); tipi solo Milano, Roma, Italia, 2022.
- Prima richiesta tipi (classe TOTAL, sesso 1+2) dava 404; rifatta senza filtri su classe e sesso.
- Sud Sardegna ha dati dal 2017; Olbia-Tempio, Ogliastra, Medio Campidano, Carbonia-Iglesias solo 2015-2017 (non usate).
