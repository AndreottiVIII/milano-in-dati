# -*- coding: utf-8 -*-
"""Capitolo «I gemelli a Milano dal 1979» della pagina nascite: scrive i file dati nuovi.
Entrata: Comune di Milano, «Popolazione: nascite da parti gemellari a Milano (1979-2024)», dataset ds72,
 https://dati.comune.milano.it/dataset/ds72_popolazione_nascite_parti_gemellari , licenza CC BY (scheda CKAN: cc-by).
 File gia' scaricato il 21/12/2026: _idee/fonti_2026-12-21/raw/comune/ds72_6222edaa.csv (non si scarica di nuovo: il robots.txt di
 dati.comune.milano.it risponde 403 ai programmi). Sono eventi della «popolazione presente»: parti avvenuti a Milano, anche di madri che abitano fuori.
Calcoli: parti plurimi ogni 1.000 parti = (gemellari + trigemini o piu') / parti totali x 1.000, ricalcolato e confrontato col campo del Comune (scarto massimo 0,1);
 «uno ogni N parti» = parti totali / (gemellari + trigemini o piu'); medie per decennio (somma dei parti plurimi / somma dei parti).
Uscita: docs/nascite/data/gemelli_milano.json (per la pagina) e gemelli_milano.csv (da scaricare, punto e virgola come separatore).
Uso: python -I -X utf8 nascite/gemelli_dati.py   (riparte da zero ogni volta, e' veloce)"""
import csv, json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(R, '_idee', 'fonti_2026-12-21', 'raw', 'comune', 'ds72_6222edaa.csv')
OUT = os.path.join(R, 'docs', 'nascite', 'data')
anni = []
with open(SRC, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f, delimiter=';'):
        s, g, t, tot = int(r['Parti semplici']), int(r['Parti gemellari']), int(r['Parti trigemini o di ordine superiore']), int(r['Totale parti'])
        assert s + g + t == tot, r
        pm = 1000 * (g + t) / tot
        assert abs(round(pm, 1) - float(r['Parti plurimi x 1000 parti'].replace(',', '.'))) <= 0.1 + 1e-9, r
        anni.append({'anno': int(r['Anno']), 'parti': tot, 'semplici': s, 'gemellari': g, 'trigemini_o_piu': t,
                     'per_mille': round(pm, 4), 'uno_ogni': round(tot / (g + t)), 'nati_da_parti_plurimi': int(r['Nati da parti plurimi']), 'nati': int(r['Totale nati a Milano'])})
assert [a['anno'] for a in anni] == list(range(1979, 2025))
dec = {}
for a in anni:
    d = a['anno'] // 10 * 10
    x = dec.setdefault(d, [0, 0, 0, 0])
    x[0] += a['gemellari'] + a['trigemini_o_piu']; x[1] += a['parti']; x[2] += a['trigemini_o_piu']; x[3] += 1
decenni = [{'da': d, 'a': d + 9 if d < 2020 else 2024, 'anni': v[3], 'per_mille': round(1000 * v[0] / v[1], 4), 'trigemini_o_piu': v[2]} for d, v in sorted(dec.items()) if d >= 1980]
J = {'fonte': 'Comune di Milano, «Popolazione: nascite da parti gemellari a Milano (1979-2024)», ds72, https://dati.comune.milano.it/dataset/ds72_popolazione_nascite_parti_gemellari, licenza CC BY. Parti avvenuti a Milano (popolazione presente), anche di madri che abitano fuori. Conti di Milano in dati.',
     'colonne': 'per_mille = parti gemellari o plurimi ogni 1.000 parti, ricalcolato; uno_ogni = parti totali diviso parti gemellari o plurimi',
     'anni': anni, 'decenni': decenni}
os.makedirs(OUT, exist_ok=True)
json.dump(J, open(os.path.join(OUT, 'gemelli_milano.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(OUT, 'gemelli_milano.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['anno', 'parti_totali', 'parti_semplici', 'parti_gemellari', 'parti_trigemini_o_piu', 'parti_plurimi_ogni_1000_parti', 'uno_ogni_n_parti', 'nati_da_parti_plurimi', 'nati_totali'])
    for a in anni:
        w.writerow([a['anno'], a['parti'], a['semplici'], a['gemellari'], a['trigemini_o_piu'], str(round(a['per_mille'], 1)).replace('.', ','), a['uno_ogni'], a['nati_da_parti_plurimi'], a['nati']])
A = {a['anno']: a for a in anni}
pic = max(anni, key=lambda a: a['per_mille']); t3 = max(anni, key=lambda a: a['trigemini_o_piu'])
print('1979', A[1979]['per_mille'], A[1979]['uno_ogni'], '| record', pic['anno'], pic['per_mille'], pic['uno_ogni'], '| 2024', A[2024]['per_mille'], A[2024]['uno_ogni'])
print('decenni', [(d['da'], d['per_mille']) for d in decenni])
print('trigemini totale', sum(a['trigemini_o_piu'] for a in anni), 'max', t3['anno'], t3['trigemini_o_piu'], 'anni a zero', [a['anno'] for a in anni if a['trigemini_o_piu'] == 0])
print('rapporto record/1979', round(pic['per_mille'] / A[1979]['per_mille'], 2), 'calo dal record al 2024 %', round(100 * (1 - A[2024]['per_mille'] / pic['per_mille'])))
print('parti 1979 e 2024', A[1979]['parti'], A[2024]['parti'], '| 1996-1999', [(y, A[y]['parti']) for y in range(1995, 2000)])
print('nati plurimi = 2 gemellari + 3 trigemini? anni diversi:', [y for y in A if A[y]['nati_da_parti_plurimi'] != 2 * A[y]['gemellari'] + 3 * A[y]['trigemini_o_piu']])
print('file', os.path.getsize(os.path.join(OUT, 'gemelli_milano.json')), os.path.getsize(os.path.join(OUT, 'gemelli_milano.csv')))
