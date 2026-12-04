"""Scarica una volta sola i file pubblici usati dalla pagina "Taxi e NCC" in taxi/raw/ (cartella esclusa dal repo).

Riparte da dove si e' fermato: un file gia' presente non si riscarica. Una richiesta ogni 4 secondi.
Niente richieste a ISTAT (i dati ISTAT vengono dallo scarico in istat_scarico_2026-12/raw/).
Il sito del Comune di Milano risponde 403 ai programmi: le sue pagine si leggono dalle copie di web.archive.org.
Robots.txt controllati il 4 dicembre 2026: tutti i percorsi usati sono permessi.

Fonti (data di scarico: 4 dicembre 2026)
- Department for Transport (Regno Unito), Taxi and private hire vehicle statistics, tabella TAXI0104 (1 aprile 2023, 2024, 2026),
  Open Government Licence: https://www.gov.uk/government/statistical-data-sets/taxis-private-hire-vehicles-and-their-drivers-taxi
- ONS, Population estimates for England and Wales mid-2025 (serie mid-2011 / mid-2025, tabella MYE4), Open Government Licence.
- SDES (Ministero della transizione ecologica, Francia), Les taxis et VTC - rapport 2026 de l'Observatoire national des T3P
  (rapporto PDF e tabelle XLSX), Licence Ouverte.
- AMB (Area metropolitana di Barcellona), Informe de la mobilitat 2024 (luglio 2025) e La Metropoli en 100 indicadors 2025 (recam.amb.cat).
- Land Berlin, LABO, pagina "Beobachtungszeitraum im Taxenverkehr"; Amt fuer Statistik Berlin-Brandenburg, Statistischer Bericht
  A I 7 - m 12/24 (popolazione di Berlino al 31/12/2024).
- Autorita' di regolazione dei trasporti (ART), Parere n. 29/2023 al Comune di Milano.
- AGCM, segnalazione S4778 sulla regolamentazione delle licenze taxi (31 ottobre 2023).
- Comune di Milano, comunicati del 1/6/2019, 1/8/2019, 14/3/2024 e 3/7/2024 (copie web.archive.org).
- Regione Lombardia, pagina "Servizio e tariffe taxi nel bacino aeroportuale" e delibera n. 6828/2026 sulle tariffe taxi 2026.
Uso: python -I -X utf8 taxi/scripts/scarica.py   (dalla radice del repo)
"""
import os, time, urllib.request

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'taxi', 'raw')
UA = 'Mozilla/5.0 (compatible; dati-pubblici)'
WB = 'https://web.archive.org/web/%sid_/%s'
CM = 'https://www.comune.milano.it/-/'
FILE = [
    ('dft_taxi0104.ods', 'https://assets.publishing.service.gov.uk/media/6a7c273a347b198efd290f1a/taxi0104.ods'),
    ('dft_taxi0101.ods', 'https://assets.publishing.service.gov.uk/media/6a76014d7349adb729babe34/taxi0101.ods'),
    ('ons_mye25tablesew.xlsx', 'https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/populationandmigration/populationestimates/'
     'datasets/estimatesofthepopulationforenglandandwales/mid20252023localauthorityboundaries/mye25tablesew.xlsx'),
    ('sdes_taxi_vtc_rapport_2026_donnees.xlsx', 'https://www.statistiques.developpement-durable.gouv.fr/media/9465/download?inline'),
    ('sdes_taxi_vtc_rapport_2026.pdf', 'https://www.statistiques.developpement-durable.gouv.fr/media/9466/download?inline'),
    ('amb_informe_mobilitat_2024.pdf', 'https://recam.amb.cat/bitstreams/87b8cd37-2917-425b-a576-cef77b3fd385/download'),
    ('amb_metropoli_100_indicadors_2025.pdf', 'https://recam.amb.cat/bitstreams/9ebbfbe7-4433-4a53-88e4-4776309c664c/download'),
    ('berlin_labo_beobachtungszeitraum.html', 'https://www.berlin.de/labo/mobilitaet/fahrerlaubnisse-personen-und-gueterbefoerderung/'
     'personenbefoerderung/artikel.1643631.php'),
    ('berlin_statistik_A01-07-00_2024m12.pdf', 'https://www.statistischebibliothek.de/mir/servlets/MCRFileNodeServlet/'
     'BBHeft_derivate_00034835/SB_A01-07-00_2024m12_BE.pdf'),
    ('art_parere_29_2023.pdf', 'https://www.autorita-trasporti.it/wp-content/uploads/2023/11/Parere-n.-29_2023_signed.pdf'),
    ('agcm_S4778_segnalazione_taxi.pdf', 'https://www.agcm.it/dotcmsdoc/allegati-news/S4778%20segnalazione%20taxi.pdf'),
    ('comune_2019-06-01_piano_taxi.html', WB % ('20240704110240', CM + 'taxi.-licenze-sharing-seconde-guide-e-monitoraggio-il-piano-del-'
                                                'comune-per-equilibrare-domanda-e-offerta')),
    ('comune_2019-08-01_450_licenze.html', WB % ('20230127115245', CM + 'mobilit%C3%A0.-taxi-potenziamento-del-servizio-e-450-nuove-licenze')),
    ('comune_2024-03-14_bando.html', WB % ('20240315114034', CM + 'mobilita.-on-line-il-bando-per-450-nuove-licenze-taxi.-domande-entro-il-30-aprile')),
    ('comune_2024-07-03_ammessi.html', WB % ('20240704104714', CM + 'mobilita.-sono-703-gli-ammessi-alla-prova-del-bando-taxi')),
    ('regione_tariffe_aeroporti.html', 'https://www.regione.lombardia.it/infrastrutture-trasporti-e-mobilita/taxi-collegamenti-aeroportuali-e-noleggio/'
     'servizio-e-tariffe-taxi-nel-bacino-aeroportuale'),
    ('regione_dgr_6828_2026_tariffe_taxi.pdf', 'https://www.regione.lombardia.it/content/dam/rl/canali-tematici-servizi/'
     '09-infrastrutture-trasporti-e-mobilit%C3%A0/09-taxi-collegamenti-aeroportuali-e-noleggio/red-servizio-taxi-tra/allegati/'
     'DGR_6828_2026_tariffe%20taxi%202026_BURL.pdf'),
]

os.makedirs(RAW, exist_ok=True)
fatti = 0
for nome, url in FILE:
    p = os.path.join(RAW, nome)
    if os.path.exists(p) and os.path.getsize(p) > 0:
        print('gia presente', nome)
        continue
    if fatti:
        time.sleep(4)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        b = r.read()
    with open(p + '.tmp', 'wb') as fh:
        fh.write(b)
    os.replace(p + '.tmp', p)
    fatti += 1
    print('scaricato', nome, len(b), 'byte')
print('fatto: %d nuovi file in %s' % (fatti, RAW))
