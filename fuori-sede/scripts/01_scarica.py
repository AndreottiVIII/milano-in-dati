"""Scarica in fuori-sede/dati_grezzi/ i file MUR che servono alla pagina «Fuori sede» e che non sono già sul PC.
Uso: python -I -X utf8 fuori-sede/scripts/01_scarica.py

Fonte: MUR, Ufficio di statistica, portale dati-ustat.mur.gov.it (CKAN), licenza IODL 2.0.
Regole del sito: robots.txt chiede Crawl-Delay 10 e vieta /api/. Qui si usano solo i link /download/ delle risorse,
uno alla volta con 11 secondi di pausa, e un file già presente non si riscarica mai.
Il file 14a (iscritti per residenza) e il 14c (iscritti per provincia della scuola superiore) sono già in
universita/dati_grezzi/ (scaricati da universita/scripts/01_scarica.py): lo script 02 li legge da lì.
Il file 12 (immatricolati, 18.902.956 byte) è stato scaricato una volta il 4/12/2026 dalla verifica di fattibilità
e copiato qui: lo script lo riscarica solo se manca."""
import os, time, urllib.request
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(R, 'dati_grezzi')
os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'milano-in-dati/1.0'}
B = 'https://dati-ustat.mur.gov.it/dataset/'
FILE = {
    # dataset «Immatricolati»
    'mur_12_immatricolati_residenza_sede_gruppo.csv': '14aeb712-4665-4311-9e90-3e13639e8f50/resource/fa028588-c0a3-4dc3-a73f-915162ed99b4/download/12_immatricolatixresidenzasedecorsogruppo.csv',
    'mur_00_immatricolati_info.xlsx': '14aeb712-4665-4311-9e90-3e13639e8f50/resource/8a9dc700-a84d-4536-b211-3f7e79e5ab0a/download/00_immatricolati_info.xlsx',
    # dataset «2025 Diritto allo studio universitario (DSU) regionale»
    'mur_dsu_2025_alloggi_comune.csv': 'b89d46ba-1b59-4a45-9165-5b09df42a884/resource/bb4c7a89-ba45-4c1d-9a1d-f21613057760/download/2025_dsu_alloggi_comune.csv',
    'mur_dsu_2025_note.pdf': 'b89d46ba-1b59-4a45-9165-5b09df42a884/resource/6c5e2963-a98d-4f20-8dff-9714916fa9de/download/2025_dsu_note.pdf',
}
primo = True
for nome, u in FILE.items():
    p = os.path.join(OUT, nome)
    if os.path.exists(p):
        print('già presente:', nome)
        continue
    if not primo:
        time.sleep(11)
    primo = False
    d = urllib.request.urlopen(urllib.request.Request(B + u, headers=UA), timeout=300).read()
    open(p, 'wb').write(d)
    print('scaricato:', nome, len(d))
