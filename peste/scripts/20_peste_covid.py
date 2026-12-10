"""Dati del capitolo «Peste e Covid sulla stessa scala» (pagina peste).
Scrive file NUOVI in docs/peste/data/:
  peste_covid.json   i numeri del capitolo (rapporti al normale, medie di 7 giorni, picchi, giorni sopra il doppio)
  peste_covid.csv    stessa cosa, giorno per giorno, per scaricare
Legge solo file già pubblicati dal sito (sola lettura):
  docs/peste/data/giorni.csv, docs/peste/data/riepilogo.json   (registri dei morti di Milano 1630, Galli e altri, Apache-2.0)
  docs/morti/data/covid2020.json                               (ISTAT, decessi comunali giornalieri, CC BY 4.0; attesi = media 2015-2019 dello stesso giorno, lisciata)
Non scarica nulla, si può rilanciare quando si vuole.

Metodo:
- per ogni giorno: morti diviso morti di un giorno normale (peste: media di gennaio e febbraio 1630 = 580 morti in 59 giorni; Covid: morti attesi di quel giorno);
- media di 7 giorni centrata; i giorni del 1630 senza nessuna riga nel registro (15, forse pagine perse) NON sono contati come zero: stanno fuori da puntini e medie;
- giorno 0 = primo giorno in cui la media supera 1,5 e ci resta per i 7 giorni dopo (uguale per le due epidemie);
- la serie della peste finisce al 3 agosto 1630: dal 4 al 31 agosto il registro manca.
Uso: python -I -X utf8 20_peste_covid.py"""
import csv, json, os
from datetime import date, timedelta
QUI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(QUI))
D = os.path.join(R, 'docs')
OUT = os.path.join(D, 'peste', 'data')
MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre']
def giorno_it(iso):
    a, m, g = iso.split('-'); return '%d %s %s' % (int(g), MESI[int(m) - 1], a)

rp = json.load(open(os.path.join(D, 'peste', 'data', 'riepilogo.json'), encoding='utf-8'))
righe = list(csv.DictReader(open(os.path.join(D, 'peste', 'data', 'giorni.csv'), encoding='utf-8-sig'), delimiter=';'))
buco = rp['registro']['buco_da']
vuoti = set(rp['registro']['altri_giorni_senza_righe'])          # giorni senza righe: dato mancante, non zero
# normale della peste: gennaio e febbraio 1630 (il 13 gennaio non ha righe: fuori dalla media)
jf = [r for r in righe if r['data'] < '1630-03-01' and r['data'] not in vuoti]
normale = sum(int(r['totale']) for r in jf) / len(jf)
# riepilogo.json dice 9,8 perché conta il 13 gennaio come giorno con zero morti (580 / 59); senza quel giorno mancante la media è 10,0
tutti_jf = [r for r in righe if r['data'] < '1630-03-01']
assert round(sum(int(r['totale']) for r in tutti_jf) / len(tutti_jf), 1) == rp['gennaio_febbraio_1630']['morti_al_giorno']
serie_p = [r for r in righe if r['data'] < buco]

c = json.load(open(os.path.join(D, 'morti', 'data', 'covid2020.json'), encoding='utf-8'))
d0 = date.fromisoformat(c['inizio'])
mor, att = c['Milano']['morti'], c['Milano']['attesi']
date_c = [(d0 + timedelta(days=i)).isoformat() for i in range(len(mor))]


def costruisci(date_s, morti, normali, mancanti):
    """date_s, morti, normali: liste parallele; mancanti: insieme di date senza dato."""
    n = len(morti)
    rap = [None if date_s[i] in mancanti else morti[i] / normali[i] for i in range(n)]
    med = [None] * n
    for i in range(3, n - 3):
        v = [x for x in rap[i - 3:i + 4] if x is not None]
        if len(v) >= 5:
            med[i] = sum(v) / len(v)
    i0 = next(i for i in range(n) if med[i] is not None and med[i] > 1.5 and all(med[j] is not None and med[j] > 1.5 for j in range(i, i + 7)))
    ip = max((i for i in range(n) if rap[i] is not None), key=lambda i: rap[i])
    im = max((i for i in range(n) if med[i] is not None), key=lambda i: med[i])
    sopra = [i for i in range(i0, n) if med[i] is not None and med[i] > 2]
    assert sopra[-1] - sopra[0] + 1 == len(sopra), 'giorni sopra il doppio non di fila'
    ultimo = max(i for i in range(n) if med[i] is not None)
    return dict(i0=i0, ip=ip, im=im, rap=rap, med=med, sopra=len(sopra), ultimo_med=ultimo,
                ancora_sopra_alla_fine=(med[ultimo] > 2))

P = costruisci([r['data'] for r in serie_p], [int(r['totale']) for r in serie_p], [normale] * len(serie_p), vuoti)
C = costruisci(date_c, mor, att, set())

def blocco(S, date_s, morti, normali, extra):
    i0 = S['i0']
    lo = i0 - 14                                                 # un po' di giorni prima dell'inizio, per il file da scaricare
    ip, im = S['ip'], S['im']
    return dict(
        inizio=date_s[i0], inizio_it=giorno_it(date_s[i0]),
        giorni=[[i - i0, morti[i], round(normali[i], 1), round(S['rap'][i], 2)] for i in range(lo, len(morti)) if S['rap'][i] is not None],
        media=[[i - i0, round(S['med'][i], 2)] for i in range(lo, len(morti)) if S['med'][i] is not None],
        picco=dict(g=ip - i0, data=date_s[ip], giorno=giorno_it(date_s[ip]), morti=morti[ip], normale=round(normali[ip], 1), volte=round(S['rap'][ip], 2)),
        picco_media=dict(g=im - i0, data=date_s[im], volte=round(S['med'][im], 2)),
        giorni_sopra_doppio=S['sopra'], ultimo_giorno_media=S['ultimo_med'] - i0, ancora_sopra_alla_fine=S['ancora_sopra_alla_fine'], **extra)

BP = blocco(P, [r['data'] for r in serie_p], [int(r['totale']) for r in serie_p], [normale] * len(serie_p), dict(normale=round(normale, 2), registro_fino_al=serie_p[-1]['data']))
BC = blocco(C, date_c, mor, att, dict(fine_serie=date_c[-1]))
# giorni 20-22 giugno 1630 (per i limiti): 176, 92, 2
g3 = {r['data']: int(r['totale']) for r in righe if '1630-06-19' <= r['data'] <= '1630-06-23'}

# controlli sui numeri scritti in pagina
assert BP['picco']['data'] == rp['picco']['data'] and BP['picco']['morti'] == rp['picco']['totale']
assert BC['picco']['data'] == '2020-04-03' and BC['picco']['morti'] == 137
out = dict(
    meta=dict(unita='rapporto tra i morti di un giorno e i morti di un giorno normale', scarico_dati='sola lettura dei file della pagina peste e della pagina morti',
              giorno_zero='primo giorno in cui la media di 7 giorni supera 1,5 e ci resta per i 7 giorni dopo',
              normale_peste='media di gennaio e febbraio 1630 (58 giorni con registro, 580 morti, 10,0 al giorno; il 13 gennaio non ha righe ed è fuori dalla media)',
              normale_covid='morti attesi di quel giorno a Milano: media 2015-2019 dello stesso giorno, lisciata su 15 giorni (pagina Morti giorno per giorno)',
              giorni_1630_senza_righe=sorted(vuoti), giorni_20_22_giugno=g3),
    peste=BP, covid=BC)
json.dump(out, open(os.path.join(OUT, 'peste_covid.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'peste_covid.csv'), 'w', encoding='utf-8', newline='\n') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['epidemia', 'giorno_da_inizio', 'data', 'morti', 'morti_in_un_giorno_normale', 'rapporto_al_normale', 'media_7_giorni'])
    for nome, B, date_s in (('peste 1630', BP, [r['data'] for r in serie_p]), ('Covid 2020', BC, date_c)):
        i0 = date_s.index(B['inizio']); med = dict((m[0], m[1]) for m in B['media'])
        for g, m, n, r in B['giorni']:
            w.writerow([nome, g, date_s[i0 + g], m, n, r, med.get(g, '')])
for k in ('peste', 'covid'):
    B = out[k]
    print(k, 'inizio', B['inizio'], 'picco', B['picco'], 'picco media', B['picco_media'], 'giorni>2x', B['giorni_sopra_doppio'], 'ultimo giorno media', B['ultimo_giorno_media'], 'ancora sopra alla fine', B['ancora_sopra_alla_fine'])
print('normale peste', normale, '20-22 giugno', g3)
print('byte json', os.path.getsize(os.path.join(OUT, 'peste_covid.json')))
