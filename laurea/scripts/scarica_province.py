"""Scarica da ISTAT (API SDMX) la paga oraria lorda MEDIANA per titolo di studio di TUTTE le province, 2014-2023.
Fonte: ISTAT, dataflow 533_957_DF_DCSC_RACLI_11, licenza CC BY 4.0.
Una sola richiesta (ISTAT blocca l'IP oltre ~5 al minuto). Salva in laurea/raw/. Non rifa' il scarico se il file c'e' gia'.
Uso: python -I -X utf8 laurea/scripts/scarica_province.py"""
import os, sys, urllib.request
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(R, 'raw', 'RACLI_11_tutte_province_mediana.csv')
if os.path.exists(out) and os.path.getsize(out) > 0:
    print('gia presente'); sys.exit(0)
# chiave: FREQ.REF_AREA.DATA_TYPE.SEX.AGE.EDU.COUNTRY_BIRTH.CITIZENSHIP.TYPE_OF_CONTRACT.FULL_PART_TIME.CONTARCTUAL_OCCUPATION.EMPLOYEE_TENURE.PAID_DAYS.ECON_ACTIVITY.EMPLOYESS_CLASS
chiave = 'A..HOUWAG_ENTEMP_MED_MI..............'
url = 'https://esploradati.istat.it/SDMXWS/rest/data/IT1,533_957_DF_DCSC_RACLI_11,1.0/' + chiave + '?startPeriod=2014&endPeriod=2023'
req = urllib.request.Request(url, headers={'User-Agent': 'milanoindati-ricerca/1.0', 'Accept': 'application/vnd.sdmx.data+csv;version=1.0.0'})
with urllib.request.urlopen(req, timeout=120) as r:
    body = r.read()
head = body[:400].lower()
if b'<html' in head or b'filtro' in head:
    print('risposta HTML: stop'); sys.exit(2)
open(out, 'wb').write(body)
print('ok', len(body), 'byte')
