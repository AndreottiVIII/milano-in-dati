"""Esplorazione: etichette dei codici usati nei file AVQ (tipo di comune, tipi di dato, misure).
Legge solo file gia' scaricati (dati non fidati, solo lettura). Uso: python -I -X utf8 esplora.py"""
import csv, os, re, collections, xml.etree.ElementTree as ET
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V = os.path.join(R, '_idee', 'istat_esplorazione', 'vita', 'raw')
ns = {'s': 'http://www.sdmx.org/resources/sdmxml/schemas/v2_1/structure', 'c': 'http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common'}
lab = collections.defaultdict(dict)
for ev, el in ET.iterparse(os.path.join(V, 'dsd_avq141.xml')):
    if el.tag.endswith('}Codelist'):
        cl = el.get('id')
        if cl in ('CL_ITTER107', 'CL_TIPO_DATO_AVQ', 'CL_MISURA_AVQ'):
            for code in el.findall('s:Code', ns):
                nm = [n for n in code.findall('c:Name', ns) if n.get('{http://www.w3.org/XML/1998/namespace}lang') == 'it']
                lab[cl][code.get('id')] = nm[0].text if nm else ''
        el.clear()
for fn in ['avq141_soddisfazione_tipo_comune.csv', 'avq107_incontri_amici.csv', 'avq227_spettacoli.csv', 'avq136_pratica_religiosa.csv', 'avq235_quotidiani_libri.csv']:
    rows = list(csv.DictReader(open(os.path.join(V, fn), encoding='utf-8')))
    print('==', fn, len(rows))
    for k in ['REF_AREA', 'DATA_TYPE', 'MEASURE', 'SEX', 'AGE']:
        vals = sorted(set(r[k] for r in rows))
        if k == 'REF_AREA':
            vals = [v for v in vals if not v.startswith('IT') or v in ('IT', 'ITC4')]
        print(' ', k, [(v, lab['CL_ITTER107'].get(v) if k == 'REF_AREA' else lab['CL_TIPO_DATO_AVQ'].get(v) if k == 'DATA_TYPE' else lab['CL_MISURA_AVQ'].get(v) if k == 'MEASURE' else '') for v in vals])
    print('  anni', sorted(set(r['TIME_PERIOD'] for r in rows)))
