# -*- coding: utf-8 -*-
"""Capitolo «I fiumi sotto l'asfalto» (pagina Acqua e fogne): prepara i dati per il sito.
Parte dai dati già calcolati in _idee/idee_2026-12-19/fiumi-bus (programmi f02-f04: km dei corsi d'acqua da OpenStreetMap dentro i confini
dei 88 quartieri; date scritte a mano in f03_cronologia.py, una fonte per riga) e scrive, piccoli e aggregati:
  docs/fogne/data/fiumi_coperti.json  (forme del comune, tratti con periodo, righe della cronologia, barre per corso d'acqua)
  docs/fogne/data/fiumi_cronologia.csv (le 15 righe con fonte e link; separatore punto e virgola)
I dati grezzi (raw/, OSM, OpenHistoricalMap, testi di Wikipedia) restano fuori da docs/.
Il Seveso a nord di viale Zara (1953-1975) ha il segno ip=true: l'anno di fine è una nostra ipotesi.
Uso: python -I -X utf8 fiumi_dati_sito.py   (rifà tutto da capo, è veloce)"""
import json, os, csv
QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
SRC = os.path.join(R, '_idee', 'idee_2026-12-19', 'fiumi-bus')
OUT = os.path.join(R, 'docs', 'fogne', 'data')
t = open(os.path.join(SRC, 'bozze', 'fiumi_dati.js'), encoding='utf-8').read()
d = json.loads(t[len('window.FIUMI='):-1])
for r in d['righe']:
    r['ip'] = (r['corso'] == 'Seveso' and r['da'] == 1953)
    r['url'] = ''
cron = list(csv.DictReader(open(os.path.join(SRC, 'dati', 'cronologia.csv'), encoding='utf-8')))
assert len(cron) == len(d['righe'])
for r, c in zip(d['righe'], cron):
    assert r['corso'] == c['corso'] and str(r['da']) == c['da']
    r['url'] = c['url']
assert sum(1 for r in d['righe'] if r['ip']) == 1
json.dump(d, open(os.path.join(OUT, 'fiumi_coperti.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'fiumi_cronologia.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['da', 'a', 'corso', 'tratto', 'tipo', 'km', 'da_dove_vengono_i_km', 'fonte', 'link', 'nota', 'anno_di_fine_ipotesi'])
    for c, r in zip(cron, d['righe']):
        w.writerow([c['da'], c['a'], c['corso'], c['tratto'], c['tipo'], c['km'], c['km_da'], c['fonte'], c['url'], c['nota'], 'si' if r['ip'] else ''])
for n in ('fiumi_coperti.json', 'fiumi_cronologia.csv'):
    print(n, os.path.getsize(os.path.join(OUT, n)), 'byte')
