# Quanto vale una laurea a Milano (bozza, 9/12/2026)

Fonte: ISTAT, registro RACLI (retribuzioni lorde orarie dei dipendenti privati non agricoli), 2014-2023, CC BY 4.0. Scaricato dal 2 al 9 dicembre 2026 (esploradati.istat.it).

## La voce giusta (chiarita)
Codelist ISTAT CL_TIPO_DATO7: HOUWAG_ENTEMP_AV_MI = MEDIA; _MED_MI = MEDIANA; _FIRD_MI = primo decile; _NIND_MI = nono decile (tutte: retribuzione lorda oraria per ora retribuita, in euro).
Milano 2023: laurea media 28,01 / mediana 19,84; licenza media 14,07 / 11,60. Vantaggio della laurea: +99% con la media, +71% con la mediana. Usata la MEDIANA (la media e' tirata su da pochi stipendi altissimi); la media compare come triangolo nel grafico delle strisce e nei Limiti.
Titoli (CL_TITOLO_STUDIO): 11 laurea e post-laurea, 7 diploma, 13 nessun titolo/elementare/media, 99 totale.

## Programmi (python -I -X utf8)
- scripts/scarica_province.py: UNA richiesta a ISTAT, mediana per titolo di tutte le province 2014-2023 -> raw/RACLI_11_tutte_province_mediana.csv
- scripts/prepara.py: genera bozze-grafici/laurea-v2/data/*.json e province.geojson (confini ISTAT 2026 da hinterland/toponimi/raw/istat_confini, semplificati; Sardegna riunita come nel 2023)
- scripts/foto.py: controlli e schermate (Playwright, Edge)
Anteprima: python -I -X utf8 bozze-grafici/anteprima.py laurea -> docs/anteprima/laurea/

## Dati usati (raw/)
RACLI_11 (4terr e 15terr dallo scarico), RACLI_3 (Italia: sesso x titolo x settore), RACLI_8 e _9 (Milano/Lombardia/Italia per sesso ed eta': solo nei file, eta' non usata nella pagina), indice prezzi da docs/costo-vita/data/indici_annui_2005_100.csv.

## Dubbi
- "Provincia di lavoro o di residenza": la scheda ISTAT non lo dice (registro costruito sulle unita' locali delle imprese: probabilmente il posto di lavoro). Scritto cosi' nei Limiti.
- Sardegna: 2026 contro 2023, riunita a mano (Sassari+Gallura, Nuoro+Ogliastra, Sud Sardegna=Medio Campidano+Sulcis).
