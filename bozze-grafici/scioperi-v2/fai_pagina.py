"""Monta bozze-grafici/scioperi-v2/index.html da src/ (pagina.html, stile.css, tip.js, grafici.js, giorni.json)
e scrive il riassunto per chi non ha JavaScript.
Prima rifare i dati: python -I -X utf8 scioperi/scripts/fai_dati.py
Uso: python -I -X utf8 bozze-grafici/scioperi-v2/fai_pagina.py
Poi l'anteprima: python -I -X utf8 bozze-grafici/anteprima.py scioperi"""
import csv, datetime, io, json, os

Q = os.path.dirname(os.path.abspath(__file__))
S = lambda *n: open(os.path.join(Q, *n), encoding='utf-8').read()
G = json.loads(S('src', 'giorni.json'))
C = json.loads(S('data', 'conteggi.json'))
R = list(csv.DictReader(io.open(os.path.join(Q, '..', '..', 'scioperi', 'raw', 'scioperi.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))

MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre']
GIORNI = ['lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica']
dd = datetime.date.fromisoformat


def data(s):
    d = dd(s)
    return '%s %s %d' % ('1°' if d.day == 1 else d.day, MESI[d.month - 1], d.year)


def mig(v):
    return format(v, ',').replace(',', '.')


n, ven = C['giorni'], C['venerdi']
al = dd(C['al'])
prima = [a['giorni'] for a in C['per_anno'] if a['anno'] <= 2020]
dopo = [a['giorni'] for a in C['per_anno'] if a['anno'] >= 2021]
media_prima, media_dopo = sum(prima) / len(prima), sum(dopo) / len(dopo)
serie = 0
for g, _ in reversed(G['giorni']):
    if dd(g).weekday() != 4:
        rotto = g
        break
    serie += 1
assert serie >= 10, 'il titolo «ultimi dieci: tutti di venerdì» non vale più'
assert media_dopo > 2 * media_prima, 'il titolo «più del doppio» non vale più'
assert ven > n - ven, 'la frase «più di tutti gli altri messi insieme» non vale più'
assert C['per_mese_gen_dic'][7] == 0
tn = C['per_giorno_della_settimana_lun_dom']['trenord_giorni']
assert tn[6] == max(tn), 'la nota «Trenord: la domenica» non vale più'
anno = C['per_anno'][-1]
assert anno['solo_atm'] == max(a['solo_atm'] for a in C['per_anno'])

ultimi = ''.join(
    '<tr><td class="g%s">%s</td><td>%s</td><td class="t">%s</td></tr>' % (
        '' if dd(g).weekday() == 4 else ' no', GIORNI[dd(g).weekday()], data(g), 'ATM' if a else 'nazionale')
    for g, a in reversed(G['giorni'][-10:]))
frase = 'La serie di venerdì di fila è di %d giorni: l’ultimo sciopero in un altro giorno è stato %s %s.' % (serie, GIORNI[dd(rotto).weekday()], data(rotto))

righe = [
    ('t-giorni', '<strong>%d su %d</strong> giorni di sciopero dei mezzi sono stati di venerdì.' % (ven, n)),
    ('t-anni', '<strong>%.0f</strong> giorni di sciopero l’anno dal 2021; dal 2014 al 2020 erano %.0f.' % (media_dopo, media_prima)),
    ('t-ultimi', '<strong>%d</strong> giorni di sciopero di fila, gli ultimi, tutti di venerdì.' % serie),
]
tab = ''.join('<tr><td>%d</td><td>%d</td><td>%d</td></tr>' % (a['anno'], a['giorni'], a['di_venerdi']) for a in C['per_anno'])
statico = ('<div class="statico"><ul>' + ''.join('<li><a href="#%s">%s</a></li>' % r for r in righe) + '</ul>'
           '<table><tr><th>Anno</th><th>Giorni di sciopero dei mezzi</th><th>di venerdì</th></tr>' + tab + '</table>'
           '<p>La casella della data e i grafici richiedono JavaScript.</p></div>')

js = S('src', 'grafici.js').replace('__GIORNI__', json.dumps(G, separators=(',', ':'))).replace(
    '__CONTEGGI__', json.dumps(C, ensure_ascii=False, separators=(',', ':')))
h = S('src', 'pagina.html')
for k, v in (('CSS', S('src', 'stile.css')), ('TIPJS', S('src', 'tip.js')), ('GRAFICI', js), ('STATICO', statico),
             ('N', str(n)), ('VEN', str(ven)), ('PCT', '%.0f' % (100 * ven / n)), ('MEDIA_DOPO', '%.0f' % media_dopo),
             ('MEDIA_PRIMA', '%.0f' % media_prima), ('SERIE', str(serie)), ('AGOSTO', str(C['per_mese_gen_dic'][7])),
             ('AL_ISO', C['al']), ('AL', data(C['al'])), ('AL_BREVE', '%d %s' % (al.day, MESI[al.month - 1])), ('ANNO', str(al.year)),
             ('ULTIMO_ISO', G['giorni'][-1][0]), ('SALTATI', str(C['annunciati_e_saltati'])), ('ATM_ANNO', str(anno['solo_atm'])),
             ('FRASE_SERIE', frase), ('TN_DOM', str(tn[6])), ('TN', str(sum(tn))), ('ULTIMI', ultimi), ('PROCL', mig(len(R))), ('EFF', mig(sum(x['stato'] == 'Effettuato' for x in R)))):
    h = h.replace('{{%s}}' % k, v)
assert '{{' not in h
open(os.path.join(Q, 'index.html'), 'w', encoding='utf-8', newline='\n').write(h)
print('index.html', len(h.encode('utf-8')), 'byte', '| serie', serie, 'medie', media_prima, media_dopo)
