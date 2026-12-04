"""Quando manca il taxi: chiamate senza risposta per fascia oraria, e il bando del 2024 per 450 licenze nuove.

Fonte e metodo (file in taxi/raw/, scaricati il 4 dicembre 2026 da taxi/scripts/scarica.py)
- Comune di Milano, comunicato «Taxi, potenziamento del servizio e 450 nuove licenze» (aggiornato l'1/8/2019, copia web.archive.org):
  indagine con AMAT sulle chiamate ai radiotaxi (2018-2019). Chiamate al giorno, chiamate senza risposta e la quota senza risposta
  in quattro fasce orarie. Secondo file: il comunicato del 1/6/2019 deve dare le stesse quattro quote.
- ART, Parere n. 29/2023 al Comune di Milano: stima del Comune sul 2022 «su dati limitati» (notti del fine settimana e giorni
  feriali), auto attrezzate per persone in carrozzina, valore di mercato stimato di una licenza, contributo per le licenze nuove e
  compenso per ogni licenza esistente.
- AGCM, segnalazione S4778 (31/10/2023): licenze attive a Milano a settembre 2023 e quota di chiamate senza risposta (solo nel
  testo: il grafico mensile e' un'immagine, i numeri mese per mese non ci sono).
- Comune di Milano, comunicati del 14/3/2024 (bando) e del 3/7/2024 (ammessi alla prova): posti e contributo per tipo di licenza.
Controlli: 4.600 / 33.400 da' il 14% del comunicato; i contributi agevolati sono il contributo pieno meno 20, 30 e 40%, come nel
parere ART; 300 + 50 + 50 + 50 = 450; compenso ART x licenze esistenti = totale ART; licenze AGCM = ISTAT entro 2.
Uso: python -I -X utf8 taxi/scripts/domanda.py   (dalla radice del repo, dopo taxi.py)
"""
import html as H, json, os, re
from pypdf import PdfReader

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(R, 'taxi', 'raw')
OUT = os.path.join(R, 'bozze-grafici', 'taxi-v2', 'data', 'domanda.json')


def testo_html(n):
    t = open(os.path.join(RAW, n), encoding='utf-8', errors='replace').read()
    t = re.sub(r'(?s)<(script|style).*?</\1>', ' ', t)
    return ' '.join(H.unescape(re.sub(r'<[^>]+>', ' ', t)).split())


def testo_pdf(n):
    # pypdf a volte mette uno spazio dentro i numeri (86. 829): i numeri si leggono con (\d[\d. ]*\d) e num() toglie tutto
    return ' '.join(' '.join(p.extract_text() or '' for p in PdfReader(os.path.join(RAW, n)).pages).split())


def num(s):
    return int(re.sub(r'[^\d]', '', s))


def cerca(pat, t, cosa):
    m = re.search(pat, t)
    assert m, 'non trovato: ' + cosa
    return m


# ---------- Comune 2019: chiamate senza risposta per fascia ----------
c19 = testo_html('comune_2019-08-01_450_licenze.html')
m = cerca(r'domanda media giornaliera attraverso i radiotaxi di ([\d.]+) chiamate, ([\d.]+) delle quali . pari al (\d+)%', c19, 'chiamate al giorno')
chiamate, inevase, pct_giorno = num(m.group(1)), num(m.group(2)), int(m.group(3))
assert round(inevase / chiamate * 100) == pct_giorno, 'la quota del giorno non torna'
m = cerca(r'nei giorni feriali tra le 8 e le 10\.00 \(con il (\d+)% di chiamate inevase\), tra le 19 e le 21 \((\d+)%\), il sabato e domenica '
          r'tra le 19 e le 21\.00 \((\d+)%\) e tra mezzanotte e le 5 \((\d+)%', c19, 'fasce orarie')
fasce = [{'giorni': 'feriali', 'ore': '8-10', 'pct': int(m.group(1))}, {'giorni': 'feriali', 'ore': '19-21', 'pct': int(m.group(2))},
         {'giorni': 'sabato e domenica', 'ore': '19-21', 'pct': int(m.group(3))}, {'giorni': 'sabato e domenica', 'ore': '0-5', 'pct': int(m.group(4))}]
# secondo file: comunicato del 1/6/2019
c19b = testo_html('comune_2019-06-01_piano_taxi.html')
m = cerca(r'dalle 8 alle 10 del mattino \((\d+) per cento.*?dalle 19 alle 21 \((\d+) per cento.*?dalle 19 alle 21 \((\d+) per cento.*?'
          r'mezzanotte alle 5 del mattino \((\d+) per cento', c19b, 'fasce nel comunicato di giugno')
assert [int(x) for x in m.groups()] == [f['pct'] for f in fasce], 'i due comunicati del 2019 non coincidono'
m = cerca(r'Oggi sono attive (\d+) doppie guide e (\d+) collaborazioni familiari', c19, 'doppie guide')
doppie19, familiari19 = int(m.group(1)), int(m.group(2))

# ---------- ART, parere 29/2023 ----------
art = testo_pdf('art_parere_29_2023.pdf')
m = cerca(r'percentuale di chiamate inevase pari al (\d+)% nelle notti del finesettimana e all.(\d+)% nei giorni feriali', art, 'stima 2022')
art22 = {'notti_weekend': int(m.group(1)), 'feriali': int(m.group(2))}
disabili = int(cerca(r'adibiti al trasporto per disabili sono soltanto (\d+)', art, 'auto per disabili').group(1))
valore = num(cerca(r'valore commerciale della licenza, stimato in ([\d.]+) euro', art, 'valore licenza').group(1))
m = cerca(r'quantificabile in ([\d.]+) euro\. Pertanto, per poter compensare i ([\d.]+) titolari di licenza attuali il Comune dovrebbe ricavare '
          r'dal rilascio delle nuove 450 licenze una cifra complessiva pari a ([\d.]+) euro', art, 'compenso')
compenso, titolari, totale = num(m.group(1)), num(m.group(2)), num(m.group(3))
assert abs(compenso * titolari - totale) < titolari, 'compenso x titolari non torna'
base = num(cerca(r'contributo che ciascun assegnatario dovr. versare per il rilascio delle nuove licenze . pari a (\d[\d. ]*\d) euro', art, 'contributo').group(1))
assert abs(totale / 450 - base) < 1, 'totale / 450 non torna'
pieno_art = num(cerca(r'ricalcolato in\D{0,4}(\d[\d. ]*\d),00', art, 'contributo ricalcolato').group(1))
rid = [int(x) for x in re.findall(r'riduzione (?:percentuale )?del (\d+)% del contributo', art)]
assert sorted(set(rid)) == [20, 30, 40], rid

# ---------- AGCM, S4778 ----------
ag = testo_pdf('agcm_S4778_segnalazione_taxi.pdf')
m = cerca(r'Nel Comune di Milano il totale di licenze rilasciate . pari a ([\d.]+), di cui ([\d.]+) sono attive', ag, 'licenze AGCM')
ag_tot, ag_att = num(m.group(1)), num(m.group(2))
tx = json.load(open(os.path.join(R, 'bozze-grafici', 'taxi-v2', 'data', 'taxi.json'), encoding='utf-8'))
mi = [c for c in tx['citta'] if c['nome'] == 'Milano'][0]
assert abs(mi['serie_lic']['2023'] - ag_att) <= 2, 'AGCM e ISTAT non tornano'
assert 'oltre il 40% nei mesi di maggio e giugno 2023' in ag and 'stabilmente ben oltre il 20%' in ag, 'frasi AGCM cambiate'

# ---------- bando 2024 ----------
b = testo_html('comune_2024-03-14_bando.html')
m = cerca(r'trecento licenze saranno di tipologia ordinaria e prevedono un contributo ciascuno di ([\d.]+) euro.*?(\d+) saranno destinate a veicoli '
          r'appositamente allestiti per il trasporto di persone con disabilit. \(contributo di ([\d.]+) euro\), (\d+) saranno vincolate .*?\(contributo di '
          r'([\d.]+)\) e (\d+) licenze saranno riservate a chi rispetter. entrambi i criteri \(contributo di ([\d.]+) euro\)', b, 'tipi di licenza')
g = m.groups()
tipi = [{'tipo': 'ordinaria', 'posti': 300, 'contributo': num(g[0])},
        {'tipo': 'auto per persone in carrozzina', 'posti': int(g[1]), 'contributo': num(g[2])},
        {'tipo': 'sera, notte e fine settimana per 5 anni', 'posti': int(g[3]), 'contributo': num(g[4])},
        {'tipo': 'entrambi i vincoli', 'posti': int(g[5]), 'contributo': num(g[6])}]
assert sum(t['posti'] for t in tipi) == 450
assert tipi[0]['contributo'] == pieno_art, 'contributo del bando diverso dal parere ART'
for t, r in zip(tipi[1:], (20, 30, 40)):
    assert t['contributo'] == round(pieno_art * (1 - r / 100)), (t, r)
amm = num(cerca(r'Sono ([\d.]+) le candidate e i candidati ammessi alla prova', testo_html('comune_2024-07-03_ammessi.html'), 'ammessi').group(1))

out = {'generato_da': 'taxi/scripts/domanda.py', 'scaricato': '2026-12-04',
       'comune2019': {'chiamate_giorno': chiamate, 'inevase_giorno': inevase, 'pct_giorno': pct_giorno, 'fasce': fasce,
                      'doppie_guide': doppie19, 'collaborazioni_familiari': familiari19},
       'art2022': art22, 'auto_per_disabili_2023': disabili,
       'licenza': {'valore_mercato_stimato': valore, 'contributo_calcolato': base, 'contributo_pieno': pieno_art,
                   'compenso_per_licenza': compenso, 'licenze_esistenti': titolari, 'totale_compensi': totale},
       'agcm2023': {'licenze_rilasciate': ag_tot, 'licenze_attive': ag_att, 'oltre20_12mesi': True, 'oltre40_mag_giu_2023': True},
       'bando2024': {'tipi': tipi, 'ammessi_prova': amm}}
with open(OUT, 'w', encoding='utf-8', newline='') as fh:
    json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))
print(json.dumps(out, ensure_ascii=False, indent=1))
print('scritto', OUT, os.path.getsize(OUT), 'byte')
