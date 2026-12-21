"""Scarica i METAR di Linate (LIML) e Malpensa (LIMC) dal 20/12 al 3/1 dall'archivio pubblico
dell'Iowa Environmental Mesonet (mesonet.agron.iastate.edu, robots.txt consente /cgi-bin/request/).
Serve perche' NOAA ISD non e' aggiornato dopo agosto 2025. Una sola richiesta per inverno; salta se il file c'e' gia'.
Uso: python -I -X utf8 natale/scripts/scarica_metar.py [anno_di_dicembre]   (predefinito 2025)"""
import os, sys, urllib.request
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
a = int(sys.argv[1]) if len(sys.argv) > 1 else 2025
out = os.path.join(R, 'natale', 'raw', 'iem', 'metar_dic%d.csv' % a)
if os.path.exists(out):
    print('gia presente', out); sys.exit()
os.makedirs(os.path.dirname(out), exist_ok=True)
url = ('https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=LIML&station=LIMC&data=metar&data=wxcodes&data=snowdepth'
       '&year1=%d&month1=12&day1=20&year2=%d&month2=1&day2=3&tz=Etc/UTC&format=onlycomma&latlon=no&missing=empty&trace=empty'
       '&report_type=3&report_type=4') % (a, a + 1)
req = urllib.request.Request(url, headers={'User-Agent': 'milano-in-dati research'})
open(out, 'wb').write(urllib.request.urlopen(req, timeout=120).read())
print('scaricato', out)
