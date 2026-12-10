"""Milano nelle classifiche del mondo: costruisce i file della pagina da cio' che e' stato letto sulle fonti originali.

Ingresso (in classifiche/raw/, scaricati con scarica.py, gfci_scarica.py, rendi.py, qs.py):
  gfci/letture.json + gfci/indice.json   (gfci_leggi.py: rango di Milano e centri in classifica, edizione per edizione)
  gawc_milano.json                       (gawc.py: livello di Milano in ogni edizione)
  qs_letture.json                        (qs.py)
  sole_storico_dom.html                  (pagina 'storico' del Sole 24 Ore, attributi data-posizione)
  le altre posizioni sono lette a mano sui PDF e sulle pagine degli editori (tabella MANO qui sotto, con pagina e link),
  e controllate a occhio su un ritaglio della pagina (ritaglia.py) quando il testo estratto dal PDF era ambiguo.
Uscita: bozze-grafici/classifiche-v2/data/posizioni.json, gawc.json, posizioni.csv
Regola: si scrive solo posizione, anno e numero di citta' in gara, con il link alla fonte per ogni valore. Nessuna tabella copiata."""
import os, re, json, csv
from bs4 import BeautifulSoup
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(B, 'raw')
OUT = os.path.join(os.path.dirname(B), 'bozze-grafici', 'classifiche-v2', 'data')
os.makedirs(OUT, exist_ok=True)
MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre']

def V(anno, pos, gara, url, dove, etich=None, x=None, nota=None, ex=False):
    return {'anno': anno, 'x': x if x is not None else anno, 'edizione': etich or str(anno), 'posizione': pos, 'ex_aequo': ex,
            'in_gara': gara, 'fonte': url, 'dove': dove, **({'nota': nota} if nota else {})}

CL = []

# ---------- 1. GFCI (Z/Yen) ----------
L = json.load(open(os.path.join(RAW, 'gfci', 'letture.json'), encoding='utf-8'))
I = json.load(open(os.path.join(RAW, 'gfci', 'indice.json'), encoding='utf-8'))
# Centri in classifica: dove la colonna della tabella non basta, il numero scritto nel testo del rapporto.
CENTRI = {1: 46, 9: 75, 19: 86}
PUBBL50 = {2, 3}   # nelle edizioni 2 e 3 Z/Yen pubblica solo i primi 50
L['3'] = {'edizione': 3, 'anno': 2008, 'mese': 3, 'rango': 38, 'ex_aequo': False, 'centri': 50, 'pagina_pdf': None, 'tabella': 'Table 2'}
L['6'] = {'edizione': 6, 'anno': 2009, 'mese': 9, 'rango': 47, 'ex_aequo': False, 'centri': 75, 'pagina_pdf': 22, 'tabella': ''}
vals = []
for k in sorted(L, key=int):
    r = L[k]; n = r['edizione']
    gara = CENTRI.get(n, r['centri'])
    nota = 'Z/Yen pubblica solo i primi 50 centri' if n in PUBBL50 else None
    dove = 'GFCI %d, tabella dei ranghi%s' % (n, (', pagina %d del PDF' % r['pagina_pdf']) if r.get('pagina_pdf') else '')
    vals.append(V(r['anno'], r['rango'], gara, I[str(n)]['pdf'], dove, etich='GFCI %d, %s %d' % (n, MESI[r['mese'] - 1], r['anno']),
                  x=round(r['anno'] + (r['mese'] - 1) / 12, 2), nota=nota, ex=r['ex_aequo']))
CL.append({'id': 'gfci', 'nome': 'Centri finanziari', 'nome_lungo': 'Global Financial Centres Index (GFCI)',
           'chi': 'Z/Yen, società di consulenza di Londra, con il China Development Institute di Shenzhen',
           'cosa': 'quanto conta una piazza per la finanza: 144 indicatori più circa 40.000 giudizi dati in un questionario online da chi lavora nel settore',
           'unita': 'centri', 'cadenza': 'due edizioni l’anno, a marzo e a settembre', 'pagina': 'https://www.longfinance.net/programmes/financial-centre-futures/global-financial-centres-index/',
           'valori': vals})

# ---------- 2. Kearney Global Cities Index ----------
K26 = 'https://www.kearney.com/documents/291362523/317758303/Kearney-Global-Cities-Report-2026.pdf'
K25 = 'https://www.kearney.com/documents/291362523/310489408/Accelerating-through-volatility--2025-Global-Cities-Report-PDF.pdf'
K23 = 'https://kearney.com/documents/291362523/299003325/The+distributed+geography+of+opportunity-the+2023+Global+Cities+Report.pdf'
dk = 'Rapporto 2026, appendice B «Full GCI 2026 ranking», pagina 28 del PDF (colonne 2021-2026)'
CL.append({'id': 'kearney', 'nome': 'Città globali', 'nome_lungo': 'Kearney, Global Cities Index',
           'chi': 'Kearney, società di consulenza americana',
           'cosa': 'quanto una città è legata al resto del mondo: 31 indicatori su affari, persone, informazione, cultura e politica',
           'unita': 'città', 'cadenza': 'ogni anno', 'pagina': 'https://www.kearney.com/service/global-business-policy-council/gcr',
           'valori': [V(2020, 48, None, K25, 'Rapporto 2025, tabella delle prime 30 con i ranghi 2020-2025, pagina 7 del PDF', nota='il numero di città del 2020 non è scritto nei rapporti letti'),
                      V(2021, 44, None, K26, dk, nota='il numero di città del 2021 non è scritto nei rapporti letti'),
                      V(2022, 46, None, K26, dk, nota='il numero di città del 2022 non è scritto nei rapporti letti'),
                      V(2023, 35, 156, K26, dk + '; nel rapporto 2023: «35th», 156 città'),
                      V(2024, 28, None, K26, dk, nota='il numero di città del 2024 non è scritto nei rapporti letti'),
                      V(2025, 30, 158, K25, 'Rapporto 2025, pagina 7 del PDF; 158 città'),
                      V(2026, 39, 158, K26, dk + '; appendice A: 158 città')]})

# ---------- 3. IESE Cities in Motion ----------
def ie(n): return 'https://www.iese.edu/media/research/pdfs/ST-%s-E.pdf' % n if n in ('0633',) else ('https://iese.edu/media/research/pdfs/ST-%s-E' % n if n in ('0649', '0665') else 'https://www.iese.edu/research/pdfs/ST-%s-E.pdf' % n)
CL.append({'id': 'iese', 'nome': 'Città «intelligenti»', 'nome_lungo': 'IESE Cities in Motion Index',
           'chi': 'IESE, scuola di economia dell’Università di Navarra (Barcellona)',
           'cosa': 'un voto unico su nove temi (economia, persone, coesione sociale, ambiente, governo, urbanistica, apertura al mondo, tecnologia, trasporti), con oltre 100 indicatori',
           'unita': 'città', 'cadenza': 'quasi ogni anno; l’IESE avverte che le edizioni non si confrontano bene tra loro', 'pagina': 'https://www.iese.edu/',
           'valori': [V(2016, 44, 181, 'https://www.iese.edu/research/pdfs/ST-0396-E.pdf', 'Edizione 2016 (ST-396-E), classifica generale, pagina 23 del PDF'),
                      V(2019, 41, 174, 'https://www.iese.edu/research/pdfs/ST-0509-E.pdf', 'Edizione 2019 (ST-509-E), pagina 26 del PDF'),
                      V(2020, 42, 174, 'https://iese.edu/media/research/pdfs/ST-0542-E.pdf', 'Edizione 2020 (ST-542-E), pagina 28 del PDF'),
                      V(2022, 57, 183, 'https://www.iese.edu/media/research/pdfs/ST-0633-E.pdf', 'Edizione 2022 (ST-633-E), pagina 27 del PDF'),
                      V(2024, 64, 183, 'https://iese.edu/media/research/pdfs/ST-0649-E', 'Edizione 2024 (ST-649-E), pagina 25 del PDF'),
                      V(2025, 61, 183, 'https://iese.edu/media/research/pdfs/ST-0665-E', 'Edizione 2025 (ST-665-E), pagina 25 del PDF')]})

# ---------- 4. QS Best Student Cities ----------
Q = json.load(open(os.path.join(RAW, 'qs_letture.json'), encoding='utf-8'))
qv = []
for ed in sorted(Q):
    q = Q[ed]; m = q['milano'][0]
    qv.append(V(int(ed) - 1, int(m[1].strip('=')), q['citta'], q['url'], 'Classifica QS Best Student Cities %s sul sito di QS' % ed,
                etich='edizione %s, uscita nel %d' % (ed, int(ed) - 1), ex=m[1].startswith('=')))
CL.append({'id': 'qs', 'nome': 'Città per studenti', 'nome_lungo': 'QS Best Student Cities',
           'chi': 'QS Quacquarelli Symonds, società britannica che vende servizi alle università',
           'cosa': 'quanto una città è adatta agli universitari: qualità degli atenei, costo della vita, datori di lavoro, mix di studenti e opinioni degli studenti',
           'unita': 'città', 'cadenza': 'ogni anno, a luglio; l’edizione porta il nome dell’anno dopo', 'pagina': 'https://www.topuniversities.com/city-rankings',
           'valori': qv})

# ---------- 5. Il Sole 24 Ore, Qualita' della vita ----------
s = BeautifulSoup(open(os.path.join(RAW, 'sole_storico_dom.html'), encoding='utf-8').read(), 'html.parser')
bars = s.find(id='canne_0').select('.barra-anno')
SU = 'https://lab24.ilsole24ore.com/qualita-della-vita/storico/milano'
sv = []
for bdiv in bars:
    y = 1990 + int(bdiv['data-indice'])
    if y < 2018: continue
    sv.append(V(y, int(bdiv['data-posizione']), 107, SU if y < 2025 else 'https://lab24.ilsole24ore.com/qualita-della-vita/milano',
                'Pagina «storico» di Milano, classifica generale, anno %d' % y if y < 2025 else 'Pagina di Milano 2025: «8° su 107 province»',
                nota=None if y == 2025 else 'il numero di province (107) è quello scritto per il 2025'))
CL.append({'id': 'sole', 'nome': 'Qualità della vita (Italia)', 'nome_lungo': 'Il Sole 24 Ore, Qualità della vita',
           'chi': 'Il Sole 24 Ore, quotidiano economico',
           'cosa': 'la provincia di Milano, non il Comune, su sei temi: ricchezza e consumi, affari e lavoro, giustizia e sicurezza, demografia e società, ambiente e servizi, cultura e tempo libero',
           'unita': 'province', 'cadenza': 'ogni anno, a dicembre', 'pagina': 'https://lab24.ilsole24ore.com/qualita-della-vita/',
           'valori': sv})

# ---------- 6. Legambiente, Ecosistema urbano ----------
CL.append({'id': 'legambiente', 'nome': 'Ambiente (Italia)', 'nome_lungo': 'Legambiente e Ambiente Italia, Ecosistema urbano',
           'chi': 'Legambiente, associazione ambientalista, con l’istituto Ambiente Italia e Il Sole 24 Ore',
           'cosa': 'il Comune capoluogo su una ventina di indicatori di aria, acqua, rifiuti, trasporti e verde',
           'unita': 'capoluoghi', 'cadenza': 'ogni anno, in autunno', 'pagina': 'https://lab24.ilsole24ore.com/ecosistema-urbano/',
           'valori': [V(2025, 57, 106, 'https://www.legambiente.it/wp-content/uploads/2025/10/Ecosistema-Urbano_2025.pdf', 'Rapporto 2025, classifica finale, pagina 9 del PDF'),
                      V(2026, 50, 106, 'https://lab24.ilsole24ore.com/ecosistema-urbano/tabelle', 'Tabelle 2026 sul sito del Sole 24 Ore: 50° posto, +7 sul 2025')]})

# ---------- 7. Euromonitor ----------
EU = 'https://www.euromonitor.com/newsroom/press-releases/december-2025/euromonitor-international-unveils-worlds-top-100-city-destinations-for-2025'
CL.append({'id': 'euromonitor', 'nome': 'Mete turistiche', 'nome_lungo': 'Euromonitor, Top 100 City Destinations Index',
           'chi': 'Euromonitor International, società privata di ricerche di mercato, con Lighthouse; il rapporto completo è a pagamento',
           'cosa': 'quanto una città attira i turisti, tra le 100 più visitate: l’indice mette insieme arrivi dall’estero, strutture per il turismo, sostenibilità e altri temi; il dettaglio è nel rapporto a pagamento',
           'unita': 'città', 'cadenza': 'ogni anno, a dicembre', 'pagina': EU,
           'valori': [V(2024, 5, 100, EU, 'Comunicato del 5 dicembre 2025: «le prime cinque città mantengono la posizione per il secondo anno»'),
                      V(2025, 5, 100, EU, 'Comunicato del 5 dicembre 2025: «Milan rounds out the top five»')]})

# ---------- 8. OMPI (WIPO), poli dell'innovazione ----------
WI = 'https://www.wipo.int/documents/d/global-innovation-index/docs-en-2025-gii-2025-clusters-top100-ranking.pdf'
CL.append({'id': 'wipo', 'nome': 'Innovazione', 'nome_lungo': 'OMPI (WIPO), Global Innovation Index: i 100 poli dell’innovazione',
           'chi': 'OMPI, l’agenzia dell’ONU per brevetti e marchi',
           'cosa': 'quanti brevetti internazionali, articoli scientifici e investimenti in nuove imprese nascono nell’area di Milano',
           'unita': 'poli', 'cadenza': 'ogni anno; nel 2025 il metodo è cambiato', 'pagina': 'https://www.wipo.int/web-publications/global-innovation-index-2025/en/cluster-ranking.html',
           'licenza': 'CC BY 4.0',
           'valori': [V(2025, 56, 100, WI, 'PDF «2025 GII Ranking of World’s Top 100 Innovation Clusters», tabella dei 100 poli', nota='l’OMPI pubblica solo i primi 100 poli')]})

# ---------- GaWC: livelli, non posizioni ----------
G = json.load(open(os.path.join(RAW, 'gawc_milano.json'), encoding='utf-8'))
ORD = ['Alpha++', 'Alpha+', 'Alpha', 'Alpha-', 'Beta+', 'Beta', 'Beta-', 'Gamma+', 'Gamma', 'Gamma-', 'High Sufficiency', 'Sufficiency']
gw = []
for y in sorted(G, key=int):
    g = G[y]; pl = g['per_livello']
    sopra = sum(pl.get(l, 0) for l in ORD[:ORD.index(g['livello'])])
    gw.append({'anno': int(y), 'livello': g['livello'], 'citta_nel_livello': pl.get(g['livello'], 0), 'citta_sopra': sopra,
               'citta_classificate': sum(pl.values()), 'per_livello': {l: pl.get(l, 0) for l in ORD},
               'fonte': 'https://gawc.lboro.ac.uk/gawc-worlds/the-world-according-to-gawc/world-cities-%s/' % y})
gawc = {'nome_lungo': 'GaWC, The World According to GaWC', 'chi': 'GaWC, gruppo di ricerca dell’Università di Loughborough (Regno Unito)',
        'cosa': 'quanto una città è collegata alla rete mondiale delle grandi società di servizi alle imprese: banche, studi legali, consulenza, pubblicità',
        'pagina': 'https://gawc.lboro.ac.uk/gawc-worlds/the-world-according-to-gawc/', 'livelli': ORD, 'valori': gw}

# ---------- classifiche escluse ----------
ESCL = [
    {'nome': 'Mori Memorial Foundation, Global Power City Index', 'link': 'https://mori-m-foundation.or.jp/english/ius2/gpci2/index.shtml', 'perche': 'secondo una prima ricerca vieta di riprodurre i risultati senza permesso: per prudenza solo il link, senza numeri'},
    {'nome': 'UBS, Global Real Estate Bubble Index', 'link': None, 'perche': 'secondo una prima ricerca vieta copia, condivisione e anche il link senza permesso scritto: esclusa'},
    {'nome': 'IMD, Smart City Index', 'link': 'https://www.imd.org/smart-city-observatory/home/', 'perche': 'il PDF sta su un sito che chiede ai programmi di non scaricarlo: posizione non verificata'},
    {'nome': 'EIU, Global Liveability Index', 'link': None, 'perche': 'la classifica completa è dietro un modulo di registrazione'},
    {'nome': 'Mercer, Mastercard, ICCA, StartupBlink, Oxford Economics, ItaliaOggi, FPA ICity Rank', 'link': None, 'perche': 'posizioni non ancora lette sulla fonte originale: per regola non si pubblicano'},
]

# ---------- uscita ----------
for c in CL:
    v = c['valori']; c['n_edizioni'] = len(v)
    c['prima'] = {k: v[0][k] for k in ('anno', 'edizione', 'posizione', 'in_gara')}
    c['ultima'] = {k: v[-1][k] for k in ('anno', 'edizione', 'posizione', 'in_gara')}
    c['migliore'] = min(v, key=lambda r: (r['posizione'], -r['x']))['edizione']
    c['peggiore'] = max(v, key=lambda r: (r['posizione'], r['x']))['edizione']
dati = {'aggiornato': '2026-12-10', 'regola': 'Si citano solo posizione di Milano, anno e numero di città in gara, con il link alla fonte. Nessuna classifica è ripubblicata.',
        'classifiche': CL, 'escluse': ESCL}
json.dump(dati, open(os.path.join(OUT, 'posizioni.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(gawc, open(os.path.join(OUT, 'gawc.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
with open(os.path.join(OUT, 'posizioni.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['classifica', 'edizione', 'anno', 'posizione_milano', 'ex_aequo', 'in_gara', 'unita', 'dove', 'nota', 'link_fonte'])
    for c in CL:
        for r in c['valori']:
            w.writerow([c['nome_lungo'], r['edizione'], r['anno'], r['posizione'], 'sì' if r['ex_aequo'] else '', r['in_gara'] or '', c['unita'], r['dove'], r.get('nota', ''), r['fonte']])
    for g in gw:
        w.writerow([gawc['nome_lungo'], g['anno'], g['anno'], g['livello'], '', g['citta_classificate'], 'città (livelli)', 'elenco per livelli', 'GaWC dà livelli, non posizioni', g['fonte']])
for c in CL:
    print('%-28s %2d ed.  prima %s: %s su %s  ultima %s: %s su %s' % (c['nome'], c['n_edizioni'], c['prima']['edizione'], c['prima']['posizione'], c['prima']['in_gara'],
          c['ultima']['edizione'], c['ultima']['posizione'], c['ultima']['in_gara']))
print('GaWC', [(g['anno'], g['livello'], g['citta_sopra']) for g in gw])
