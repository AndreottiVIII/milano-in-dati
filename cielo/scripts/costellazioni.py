# -*- coding: utf-8 -*-
"""costellazioni.py - i dati del capitolo «Le costellazioni da Milano» (pagina «Il cielo di Milano»).

Scrive bozze-grafici/cielo-v3/data/costellazioni.json (e lo copia in docs/cielo/data/ se la pagina ha già
quella cartella e il capitolo è pubblicato: vedi PUBBLICATO). Legge solo file già sul disco.

Ingressi:
 1. d3-celestial di Olaf Frohn (licenza BSD a 3 clausole): constellations.json (sigle) e constellations.lines.json
    (le linee delle figure), in _idee/fonti_2026-12-22b/raw/d3-celestial/ insieme alla LICENSE. Scaricati il
    22/12/2026 da raw.githubusercontent.com (robots.txt assente, risposta 404);
 2. catalogo HYG v4.0 (CC BY-SA 4.0): le stelle, ciascuna con la sua costellazione (colonna «con»).
I nomi italiani sono quelli d'uso corrente (tabella NOMI qui sotto).

Uso: python -X utf8 cielo/scripts/costellazioni.py
"""
import csv, gzip, json, math, os, shutil, sys

sys.stdout.reconfigure(encoding='utf-8')
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(R, '_idee', 'fonti_2026-12-22b')
D3 = os.path.join(F, 'raw', 'd3-celestial')
HYG = os.path.join(F, 'bozze', 'stelle', 'raw', 'hygdata_v40.csv.gz')
OUT = os.path.join(R, 'bozze-grafici', 'cielo-v3', 'data')
PUBBLICATO = os.path.join(R, 'docs', 'cielo', 'data', 'costellazioni.json')

LAT = 45.4642
LIMITE = -(90 - LAT)      # sotto questa declinazione una stella non supera l'orizzonte (stessa regola di prepara.py)

NOMI = dict(x.split(':') for x in (
    'And:Andromeda|Ant:Macchina Pneumatica|Aps:Uccello del Paradiso|Aqr:Acquario|Aql:Aquila|Ara:Altare|Ari:Ariete|'
    'Aur:Auriga|Boo:Boote|Cae:Bulino|Cam:Giraffa|Cnc:Cancro|CVn:Cani da Caccia|CMa:Cane Maggiore|CMi:Cane Minore|'
    'Cap:Capricorno|Car:Carena|Cas:Cassiopea|Cen:Centauro|Cep:Cefeo|Cet:Balena|Cha:Camaleonte|Cir:Compasso|'
    'Col:Colomba|Com:Chioma di Berenice|CrA:Corona Australe|CrB:Corona Boreale|Crv:Corvo|Crt:Cratere|'
    'Cru:Croce del Sud|Cyg:Cigno|Del:Delfino|Dor:Dorado|Dra:Dragone|Equ:Cavallino|Eri:Eridano|For:Fornace|'
    'Gem:Gemelli|Gru:Gru|Her:Ercole|Hor:Orologio|Hya:Idra|Hyi:Idra Maschio|Ind:Indiano|Lac:Lucertola|Leo:Leone|'
    'LMi:Leone Minore|Lep:Lepre|Lib:Bilancia|Lup:Lupo|Lyn:Lince|Lyr:Lira|Men:Mensa|Mic:Microscopio|Mon:Unicorno|'
    'Mus:Mosca|Nor:Regolo|Oct:Ottante|Oph:Ofiuco|Ori:Orione|Pav:Pavone|Peg:Pegaso|Per:Perseo|Phe:Fenice|'
    'Pic:Pittore|Psc:Pesci|PsA:Pesce Australe|Pup:Poppa|Pyx:Bussola|Ret:Reticolo|Sge:Freccia|Sgr:Sagittario|'
    'Sco:Scorpione|Scl:Scultore|Sct:Scudo|Ser:Serpente|Sex:Sestante|Tau:Toro|Tel:Telescopio|Tri:Triangolo|'
    'TrA:Triangolo Australe|Tuc:Tucano|UMa:Orsa Maggiore|UMi:Orsa Minore|Vel:Vele|Vir:Vergine|Vol:Pesce Volante|'
    'Vul:Volpetta').split('|'))

linee = {}
for f in json.load(open(os.path.join(D3, 'constellations.lines.json'), encoding='utf-8'))['features']:
    parti = [[[round(a % 360, 3), round(d, 3)] for a, d in seg] for seg in f['geometry']['coordinates']]
    linee.setdefault(f['id'], []).append(parti)     # il Serpente ha due parti: la testa viene per prima
assert len(linee) == 88 and len(NOMI) == 88 and set(linee) == set(NOMI), 'non sono le 88'

stelle = {k: [] for k in NOMI}
with gzip.open(HYG, 'rt', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        if r['id'] == '0' or not r['con']:
            continue
        try:
            mag, ra, de = float(r['mag']), float(r['ra']) * 15, float(r['dec'])
        except ValueError:
            continue
        con = 'Sco' if r['con'] == 'Eco' else r['con']     # refuso del catalogo (HD 162678, sta nello Scorpione)
        if mag <= 6.5:                                        # l'altro refuso, «Sir», è una stella di grandezza 6,8
            stelle[con].append((mag, ra, de, r['proper']))


def centro(parti):
    """La media dei punti della figura, sulla sfera: è il punto di cui si dicono alba, culmine e tramonto."""
    v = {(a, d) for seg in parti for a, d in seg}
    x = sum(math.cos(math.radians(d)) * math.cos(math.radians(a)) for a, d in v)
    y = sum(math.cos(math.radians(d)) * math.sin(math.radians(a)) for a, d in v)
    z = sum(math.sin(math.radians(d)) for a, d in v)
    return round(math.degrees(math.atan2(y, x)) % 360, 3), round(math.degrees(math.atan2(z, math.hypot(x, y))), 3)


out = []
for k in sorted(NOMI, key=lambda k: NOMI[k]):
    ra, de = centro(linee[k][0])
    S = sorted(stelle[k])
    su = [s for s in S if s[2] > LIMITE]
    conti = [sum(1 for s in su if s[0] <= m + 0.5) for m in (1, 2, 6)] + [len(S) - len(su)]
    disegno = [[round(s[1], 3), round(s[2], 3), round(s[0], 2)] + ([s[3]] if s[3] and s[0] <= 3.0 else [])
               for s in S if s[0] <= 5.0]
    out.append(dict(id=k, n=NOMI[k], ra=ra, de=de, l=[seg for p in linee[k] for seg in p], s=disegno, q=conti))

J = dict(fonti='Linee e sigle: d3-celestial di Olaf Frohn (BSD 3 clausole). Stelle: HYG Database v4.0 (CC BY-SA 4.0): '
               'la stessa licenza vale per questo file.', c=out)
os.makedirs(OUT, exist_ok=True)
p = os.path.join(OUT, 'costellazioni.json')
open(p, 'w', encoding='utf-8').write(json.dumps(J, ensure_ascii=False, separators=(',', ':')))
if os.path.exists(PUBBLICATO):
    shutil.copy(p, PUBBLICATO)
shutil.copy(os.path.join(D3, 'LICENSE'), os.path.join(OUT, 'LICENZA_d3-celestial.txt'))

# riepilogo
mai = [c['n'] for c in out if max(d for seg in c['l'] for a, d in seg) <= -(90 - LAT) - 0.567]
sempre = [c['n'] for c in out if min(d for seg in c['l'] for a, d in seg) >= (90 - LAT) + 0.567]
print('costellazioni', len(out), '| mai sopra l\'orizzonte', len(mai), mai)
print('figura che non tramonta mai', len(sempre), sempre)
print('stelle nel disegno', sum(len(c['s']) for c in out), '| file', os.path.getsize(p) // 1024, 'KB')
for k in ('Ori', 'UMa', 'Cas', 'Sco', 'Cyg'):
    c = next(c for c in out if c['id'] == k)
    print(k, c['ra'], c['de'], 'stelle <=1,5 / <=2,5 / <=6,5 / mai:', c['q'])
