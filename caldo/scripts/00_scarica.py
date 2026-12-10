"""Scarica da Zenodo (DOI 10.5281/zenodo.17972371, CC BY 4.0) il file di Milano delle mappe dell'ombra sui percorsi pedonali:
Gu, Beuster, Liu, Van Leeuwen, Venverloo, Duarte, «Neighborhood-level Shade Maps in Global Nine Cities» (articolo su Nature Communications, 2026).
Se Zenodo risponde 403 (controllo anti-robot) ci si ferma: non si aggira. In quel caso il file Milan.zip (883.864 byte, lo stesso della scheda di Zenodo)
resta quello già scaricato nella ricerca delle fonti (_idee/fonti_nuove_2026-12/raw/mondo/shade_milan.zip), copiato in caldo/raw/Milan.zip.
Uso: python -I -X utf8 00_scarica.py"""
import os, shutil, zipfile, urllib.request, urllib.error
QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(QUI))
RAW = os.path.join(R, 'caldo', 'raw'); os.makedirs(RAW, exist_ok=True)
Z = os.path.join(RAW, 'Milan.zip')
if not os.path.exists(Z):
    try:
        req = urllib.request.Request('https://zenodo.org/records/17972371/files/Milan.zip?download=1', headers={'User-Agent': 'Mozilla/5.0 (Milano in dati)'})
        open(Z, 'wb').write(urllib.request.urlopen(req, timeout=120).read()); print('scaricato Milan.zip')
    except urllib.error.HTTPError as e:
        print('Zenodo ha risposto', e.code, ': mi fermo, non si aggira.')
        prova = os.path.join(R, '_idee', 'fonti_nuove_2026-12', 'raw', 'mondo', 'shade_milan.zip')
        if os.path.exists(prova): shutil.copy(prova, Z); print('uso il file già scaricato nella ricerca:', os.path.getsize(Z), 'byte')
D = os.path.join(RAW, 'Milan')
if os.path.exists(Z) and not os.path.exists(D): zipfile.ZipFile(Z).extractall(D); print('estratto in', D)
