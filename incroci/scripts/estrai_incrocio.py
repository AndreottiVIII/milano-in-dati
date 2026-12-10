"""Estrae gli incidenti di un singolo incrocio (stesso aggancio di analisi.py) in un Excel da dare a chi lo chiede.
Nato il 26/11/2026 per la richiesta di uno studente del Politecnico su piazza Spotorno / viale Stelvio.
Uso: python -I -X utf8 estrai_incrocio.py <ABS cartella incroci> <id incrocio> <anno da> <anno a> <file xlsx>
Fonte: Regione Lombardia / PoliS-Lombardia, "Incidenti Stradali - Microdati" (dati Istat), CC BY 4.0, letti da
bici-auto-mezzi/out/f4_incidenti_geo.pkl (stesse righe, stesso ordine di pulito/incidenti_geo.csv.gz).
Codici decodificati con la scheda metadati 2024 (bici-auto-mezzi/raw/incidenti/metadati/scheda_metadati_2024.pdf).
Le età dei conducenti non vengono esportate."""
import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from chiave import chiave_via   # chiave stabile delle vie, vedi chiave.py
import sys, pathlib
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from pyproj import Transformer

S, ID, A0, A1, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
F4 = pathlib.Path(S).parent / 'bici-auto-mezzi' / 'out' / 'f4_incidenti_geo.pkl'
MESI = 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split()
INTER = {1: 'Incrocio', 2: 'Rotatoria', 3: 'Intersezione segnalata', 4: 'Intersezione con semaforo o vigile', 5: 'Intersezione non segnalata',
         6: 'Passaggio a livello', 7: 'Rettilineo', 8: 'Curva', 9: 'Dosso, strettoia', 10: 'Pendenza', 11: 'Galleria illuminata', 12: 'Galleria non illuminata'}
NATURA = {1: 'Scontro frontale', 2: 'Scontro frontale-laterale', 3: 'Scontro laterale', 4: 'Tamponamento', 5: 'Investimento di pedone',
          6: 'Urto con veicolo in momentanea fermata o arresto', 7: 'Urto con veicolo in sosta', 8: 'Urto con ostacolo accidentale', 9: 'Urto con treno',
          10: 'Fuoriuscita', 11: 'Frenata improvvisa', 12: 'Caduta da veicolo'}
VEIC = {1: 'Autovettura privata', 2: 'Autovettura con rimorchio', 3: 'Autovettura pubblica', 4: 'Autovettura di soccorso o di polizia',
        5: 'Autobus o filobus urbano', 6: 'Autobus extraurbano', 7: 'Tram', 8: 'Autocarro', 9: 'Autotreno con rimorchio', 10: 'Autosnodato o autoarticolato',
        11: 'Veicolo speciale', 12: 'Trattore stradale o motrice', 13: 'Trattore agricolo', 14: 'Bicicletta', 15: 'Ciclomotore', 16: 'Motociclo a solo',
        17: 'Motociclo con passeggero', 18: 'Motocarro o motofurgone', 19: 'Veicolo a trazione animale o a braccia', 20: 'Veicolo datosi alla fuga',
        21: 'Quadriciclo', 22: 'Monopattino elettrico', 23: 'Bicicletta elettrica'}
TSTR = {1: 'Una carreggiata a senso unico', 2: 'Una carreggiata a doppio senso', 3: 'Due carreggiate', 4: 'Più di due carreggiate'}

def num(v):
    try: return int(float(v))
    except (TypeError, ValueError): return None

# --- aggancio, identico a analisi.py
df = pd.read_csv(S + '/pulito/incidenti_geo.csv.gz', keep_default_na=False)
df['via1_k'] = df.via1_k.map(chiave_via); df['via2_k'] = df.via2_k.map(chiave_via)
T = Transformer.from_crs(4326, 32632, always_xy=True)
lon = pd.to_numeric(df.lon, errors='coerce').fillna(0).values; lat = pd.to_numeric(df.lat, errors='coerce').fillna(0).values
x, y = T.transform(lon, lat)
nod = pd.read_csv(S + '/pulito/nodi_incrocio_osm.csv.gz'); inc = pd.read_csv(S + '/pulito/incroci_osm.csv')
nx_, ny_ = T.transform(nod.lon.values, nod.lat.values)
d, j = cKDTree(np.c_[nx_, ny_]).query(np.c_[x, y]); cid = nod.incrocio.values[j]
valido = (df.via1_k != df.via2_k) & (df.via2_k != '') & (df.via1_k != '') & (df.via2_k != 'None') & (df.via1_k != 'None')
snap_inc = df.livello.isin(['incrocio', 'incrocio_approx']) & valido & (d <= 60)
snap_civ = df.livello.isin(['civico', 'civico_approx']) & df.interse.between(1, 6) & (d <= 40)
sel = (snap_inc | snap_civ) & (cid == ID)
print('incidenti agganciati all\'incrocio', ID, 'in tutti gli anni:', int(sel.sum()))

f4 = pd.read_pickle(F4)
assert len(f4) == len(df) and (f4.anno.astype(int).values == df.anno.astype(int).values).all(), 'f4 e pulito non allineati'
c = inc[inc.id == ID].iloc[0]
R = df[sel].copy(); R['dist'] = d[sel]
R = R.join(f4[['va', 'vb', 'vc', 'nome_strada', 'morti24', 'morti30']])
R = R[R.anno.astype(int).between(A0, A1)].sort_values(['anno', 'mese'])
righe = []
for _, r in R.iterrows():
    v = [VEIC.get(num(r[k]), '') for k in ('va', 'vb', 'vc')]
    righe.append({'Anno': int(r.anno), 'Mese (numero)': int(r.mese), 'Mese': MESI[int(r.mese) - 1],
                  'Luogo scritto nel verbale': str(r.nome_strada).replace(' -  -  - -  -  -  -', '').strip(),
                  'Tipo di intersezione': INTER.get(num(r.interse), ''), 'Natura dell\'incidente': NATURA.get(num(r.natura), ''),
                  'Veicolo A': v[0], 'Veicolo B': v[1], 'Veicolo C': v[2], 'Tipo di strada': TSTR.get(num(r.tipo_strada), ''),
                  'Feriti': int(r.feriti), 'Morti entro 24 ore': num(r.morti24) or 0, 'Morti dal 2° al 30° giorno': num(r.morti30) or 0,
                  'Pedoni feriti': int(r.ped_feriti), 'Pedoni morti': int(r.ped_morti),
                  'Latitudine (punto dell\'incrocio)': round(float(r.lat), 6), 'Longitudine (punto dell\'incrocio)': round(float(r.lon), 6)})
E = pd.DataFrame(righe)
anni = list(range(A0, A1 + 1))
g = E.groupby('Anno')
P = pd.DataFrame({'Anno': anni}).merge(pd.DataFrame({'Incidenti': g.size(), 'Feriti': g.Feriti.sum(),
                  'Morti (entro 30 giorni)': g['Morti entro 24 ore'].sum() + g['Morti dal 2° al 30° giorno'].sum(),
                  'Pedoni feriti': g['Pedoni feriti'].sum()}).reset_index(), on='Anno', how='left').fillna(0).astype(int)
P = P.astype(object); P.loc[len(P)] = ['Totale'] + [int(P[k].sum()) for k in P.columns[1:]]
N1 = E["Natura dell'incidente"].value_counts().rename_axis('Natura').reset_index(name='Incidenti')
vv = pd.concat([E['Veicolo A'], E['Veicolo B'], E['Veicolo C']]); vv = vv[vv != '']
N2 = vv.value_counts().rename_axis('Veicolo').reset_index(name='Incidenti in cui compare (conteggio per veicolo)')

note = [
 ('Incrocio', f'{c.nomi_osm} (gruppo di {int(c.nodi)} nodi stradali, diametro {int(c.diam_m)} m); punto di riferimento {c.lat:.6f}, {c.lon:.6f}'),
 ('Anni', f'{A0}-{A1}. Il {A1 + 1} e il 2026 non sono ancora pubblicati come dati per singolo incidente (al 26/11/2026).'),
 ('Fonte', 'Regione Lombardia / PoliS-Lombardia, "Incidenti Stradali - Microdati - Anno AAAA" su dati.lombardia.it (dati Istat, rilevazione degli incidenti con lesioni a persone). Licenza CC BY 4.0.'),
 ('Pagine della fonte', 'https://www.dati.lombardia.it (cercare "Incidenti Stradali - Microdati"); 2024: https://www.dati.lombardia.it/d/san9-3hvn'),
 ('Che incidenti ci sono', 'Solo quelli con almeno un ferito o un morto, rilevati da Polizia Locale, Polizia Stradale o Carabinieri. Gli incidenti con soli danni alle cose non ci sono.'),
 ('Come è stato scelto l\'incrocio', 'Il file non ha coordinate: ha solo il luogo scritto a mano nel verbale. Milano in dati lo ha collegato alle strade di OpenStreetMap e ha attribuito all\'incrocio gli incidenti il cui verbale nomina due vie che si incrociano lì (entro 60 m), più quelli con numero civico dichiarati "intersezione" entro 40 m. Le vie del gruppo sono quelle elencate sopra (comprese via Menabrea e via Thaon di Revel, che sboccano nella stessa piazza).'),
 ('Coordinate', 'Sono il punto dell\'incrocio ricostruito, non il punto esatto dell\'incidente: per la fonte il luogo è solo il testo del verbale.'),
 ('Giorno e ora', 'Non ci sono: i dati aperti per singolo incidente riportano solo anno e mese. Giorno, ora e luogo esatto restano negli archivi della Polizia Locale di Milano (o nei file Istat per la ricerca, su richiesta).'),
 ('Veicoli', 'Fino a tre veicoli per incidente (A, B, C), con il tipo indicato nel verbale. Nella scheda "Per veicolo" un incidente conta una volta per ogni veicolo.'),
 ('Morti', 'Morti entro 24 ore e morti dal 2° al 30° giorno sono due numeri separati: il totale a 30 giorni è la loro somma.'),
 ('Elaborazione', 'Milano in dati (milanoindati.it), pagina "Gli incroci più pericolosi": https://milanoindati.it/incroci/'),
]
with pd.ExcelWriter(OUT, engine='openpyxl') as w:
    E.to_excel(w, sheet_name='Incidenti', index=False); P.to_excel(w, sheet_name='Per anno', index=False)
    N1.to_excel(w, sheet_name='Per natura', index=False); N2.to_excel(w, sheet_name='Per veicolo', index=False)
    pd.DataFrame(note, columns=['Voce', 'Nota']).to_excel(w, sheet_name='Note e limiti', index=False)
    for ws in w.book.worksheets:
        for col in ws.columns:
            L = max(len(str(cell.value or '')) for cell in col); ws.column_dimensions[col[0].column_letter].width = min(max(10, L + 2), 90)
        ws.freeze_panes = 'A2'
    from openpyxl.styles import Alignment, Font
    for ws in w.book.worksheets:
        for cell in ws[1]: cell.font = Font(bold=True)
    for row in w.book['Note e limiti'].iter_rows(min_row=2):
        for cell in row: cell.alignment = Alignment(wrap_text=True, vertical='top')
print(P.to_string(index=False)); print(N1.to_string(index=False)); print(N2.head(12).to_string(index=False))
print('distanza max dal nodo (m):', round(float(R.dist.max()), 1), '| righe', len(E), '->', OUT)
