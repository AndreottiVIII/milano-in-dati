#!/bin/bash
# Scarica UNA edizione per anno del "Parco Veicoli Circolanti" di Regione Lombardia (un veicolo per riga).
# Fonte: Regione Lombardia, open data (CC BY 4.0 le edizioni compresse, CC0 il dataset 2018).
#   edizioni 2012-2017: http://supportsiss.lispa.it/opendata/  (nessun robots.txt: 404)
#   ottobre 2018: https://www.dati.lombardia.it/d/mb9s-97xn  (export CSV, consentito da robots.txt)
# Ogni file si scarica una volta sola; curl -C - riprende un file interrotto. I file restano in auto/raw/regione/ (fuori da git).
cd "$(dirname "$0")/../raw/regione" || exit 1
B=http://supportsiss.lispa.it/opendata
for f in parco_veicoli_ottobre_2012.7z parco_veicoli_gennaio_2014.7z parco_veicoli_ottobre_2014.zip \
         parco_veicoli_Ottobre_2015.zip parco_veicoli_Ottobre_2016.zip parco_veicoli_Aprile_2017.zip parco_veicoli_Luglio_2017.zip; do
  if [ -f "$f.ok" ]; then echo "gia' fatto $f"; continue; fi
  curl -s -S -L -C - --retry 5 --retry-delay 10 -o "$f" "$B/$f" && touch "$f.ok" && echo "ok $f $(stat -c %s "$f")"
  sleep 2
done
# ottobre 2018 (dataset mb9s-97xn) NON si scarica: e' la stessa estrazione di luglio 2017. Verificato il 4/12/2026:
# 6.477.923 autovetture in Lombardia, 1.075 elettriche, 809.491 auto a Milano, 37.955 a San Donato, identiche al file di luglio 2017.
echo FINITO
