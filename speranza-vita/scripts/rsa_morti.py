# -*- coding: utf-8 -*-
"""
rsa_morti.py - Posti nelle case di riposo (RSA) e morti dei quartieri di Milano, per la pagina "Quanto si vive".

FONTE:  docs/speranza-vita/data/nil.csv  (morti osservate e attese per l'eta', 2012-2019; reddito medio per CAP)
        docs/anziani/data/quartieri.csv  (posti RSA, numero di strutture, residenti e ottantenni 2025;
                                          elenco Regione Lombardia aggiornato al 14/11/2026)
METODO: i quartieri con almeno 5.000 residenti (2025); per ognuno posti RSA ogni 100 residenti di 80+ anni e
        rapporto tra morti osservate e attese (2012-2019). Somme per gruppo (con / senza RSA).
        Stima "a parita' di reddito": modello di Poisson sulle morti osservate con le attese come base,
        log(osservate/attese) = a + b*log(reddito) + c*(posti RSA ogni 100 ottantenni); errori robusti (HC1).
        Il numero dato e' il fattore per ogni 10 posti in piu' ogni 100 ottantenni (exp(10*c)). E' una stima grossolana.
USCITA: docs/speranza-vita/data/rsa_morti_quartieri.csv  (separatore ; virgola decimale)
        docs/speranza-vita/data/rsa_morti_riepilogo.json
RIPARTENZA: veloce, riscrive tutto.
Lancio: python -I -X utf8 rsa_morti.py
"""
import os, json
import numpy as np, pandas as pd
import statsmodels.api as sm

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(QUI, '..', '..'))
DATA = os.path.join(R, 'docs', 'speranza-vita', 'data')
SOGLIA = 5000

nil = pd.read_csv(os.path.join(DATA, 'nil.csv'), sep=';', decimal=',', encoding='utf-8-sig')
an = pd.read_csv(os.path.join(R, 'docs', 'anziani', 'data', 'quartieri.csv'), sep=';', encoding='utf-8-sig')
d = nil.merge(an, left_on='id_nil', right_on='nil', how='inner')
d = d[d.residenti_2025 >= SOGLIA].copy()
d['rsa100'] = d.posti_rsa / d.over80_2025 * 100
d['oss'] = d['2012-2019_tutti_decessi']
d['att'] = d['2012-2019_tutti_attesi']
d['rapporto'] = d.oss / d.att
d['reddito'] = d['reddito_medio_2024_euro_per_CAP']
d = d.dropna(subset=['oss', 'att', 'reddito', 'rsa100'])
print('quartieri:', len(d), '| con RSA:', int((d.posti_rsa > 0).sum()), '| senza:', int((d.posti_rsa == 0).sum()))

con, senza = d[d.posti_rsa > 0], d[d.posti_rsa == 0]
S = {
    'quartieri': int(len(d)), 'soglia_residenti': SOGLIA,
    'con_rsa': {'n': int(len(con)), 'osservate': int(con.oss.sum()), 'attese': round(float(con.att.sum()), 1)},
    'senza_rsa': {'n': int(len(senza)), 'osservate': int(senza.oss.sum()), 'attese': round(float(senza.att.sum()), 1)},
}
for k in ('con_rsa', 'senza_rsa'):
    S[k]['scarto_pct'] = round((S[k]['osservate'] / S[k]['attese'] - 1) * 100, 1)

X = sm.add_constant(pd.DataFrame({'log_reddito': np.log(d.reddito), 'rsa100': d.rsa100}))
m = sm.GLM(d.oss, X, family=sm.families.Poisson(), offset=np.log(d.att)).fit(cov_type='HC1')
c = m.params['rsa100']; lo, hi = m.conf_int().loc['rsa100']
S['ogni10_posti'] = {'fattore': round(float(np.exp(10 * c)), 4), 'lo': round(float(np.exp(10 * lo)), 4), 'hi': round(float(np.exp(10 * hi)), 4),
                     'pct': round(float((np.exp(10 * c) - 1) * 100), 1)}
# senza reddito (confronto)
m0 = sm.GLM(d.oss, sm.add_constant(d[['rsa100']]), family=sm.families.Poisson(), offset=np.log(d.att)).fit(cov_type='HC1')
S['ogni10_posti_senza_controllo_reddito'] = {'pct': round(float((np.exp(10 * m0.params['rsa100']) - 1) * 100), 1)}
# totale città RSA (tutti i 88 quartieri)
S['posti_totali_milano'] = int(an.posti_rsa.sum())
casi = {}
for nome in ['Lambrate', 'Morivione', 'Bovisasca', 'Bande Nere']:
    r = d[d.quartiere.str.contains(nome)].iloc[0]
    casi[nome] = {'id': int(r.id_nil), 'quartiere': r.quartiere, 'posti': int(r.posti_rsa), 'strutture': int(r.rsa), 'rsa100': round(float(r.rsa100), 2),
                  'rapporto': round(float(r.rapporto), 3)}
S['casi'] = casi
S['origine'] = 'speranza-vita/scripts/rsa_morti.py: nil.csv (morti 2012-2019, reddito per CAP) + anziani/quartieri.csv (posti RSA, Regione Lombardia 14/11/2026)'
print(json.dumps(S, ensure_ascii=False, indent=1))

o = d[['id_nil', 'quartiere', 'residenti_2025', 'over80_2025', 'posti_rsa', 'rsa', 'rsa100', 'oss', 'att', 'rapporto', 'reddito']].copy()
o.columns = ['id_quartiere', 'quartiere', 'residenti_2025', 'residenti_80piu_2025', 'posti_rsa', 'strutture_rsa', 'posti_rsa_ogni_100_over80',
             'morti_osservate_2012_2019', 'morti_attese_2012_2019', 'rapporto_osservate_attese', 'reddito_medio_2024_per_CAP']
o = o.sort_values('posti_rsa_ogni_100_over80', ascending=False)
for col, nd in [('posti_rsa_ogni_100_over80', 2), ('morti_attese_2012_2019', 1), ('rapporto_osservate_attese', 3), ('reddito_medio_2024_per_CAP', 0)]:
    o[col] = o[col].round(nd)
o.to_csv(os.path.join(DATA, 'rsa_morti_quartieri.csv'), sep=';', decimal=',', index=False, encoding='utf-8')
json.dump(S, open(os.path.join(DATA, 'rsa_morti_riepilogo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('scritti i file in', DATA)
