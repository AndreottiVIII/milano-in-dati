# -*- coding: utf-8 -*-
"""confronta_costellazioni.py - il calcolo in JavaScript del capitolo sulle costellazioni contro astropy.

Uso: con il server acceso su docs/ (porta 8850),
python -I -X utf8 cielo/scripts/confronta_costellazioni.py [indirizzo]
La pagina espone window.COSTELLAZIONI; qui si chiedono alba, culmine, tramonto, altezza massima, altezza e
direzione alle 22 e la fine del crepuscolo (Sole a -12 gradi), e si rifanno con astropy per il Duomo:
stesso punto (coordinate ICRS), orizzonte a -0,5667 gradi (rifrazione) per alba e tramonto, senza atmosfera
per le altezze."""
import datetime as dt, sys, warnings
from zoneinfo import ZoneInfo

warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')

import numpy as np
import astropy.units as u
from astropy.coordinates import AltAz, EarthLocation, HADec, SkyCoord, get_sun
from astropy.time import Time
from astropy.utils import iers
from playwright.sync_api import sync_playwright

iers.conf.auto_download = False
iers.conf.iers_degraded_accuracy = 'ignore'

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8850/anteprima/cielo-costellazioni/"
MI = EarthLocation(lat=45.4642 * u.deg, lon=9.19 * u.deg, height=120 * u.m)
ROMA = ZoneInfo('Europe/Rome')
H0 = -0.5667

CASI = [('Ori', '2026-12-22'), ('UMa', '2026-12-22'), ('Cas', '2027-01-15'), ('Gem', '2027-02-14'),
        ('CMa', '2027-02-01'), ('Aql', '2027-03-28'), ('Leo', '2027-04-01'), ('Cen', '2027-05-01'),
        ('Lyr', '2027-06-21'), ('Sco', '2027-07-15'), ('Cyg', '2027-08-10'), ('PsA', '2027-10-15'),
        ('And', '2027-10-31'), ('Tau', '2030-12-25'), ('Sgr', '2050-07-01'), ('Ori', '2001-01-10')]


def ora_roma(g, h):
    y, m, d = map(int, g.split('-'))
    base = dt.datetime(y, m, d) + dt.timedelta(hours=h)
    return base.replace(tzinfo=ROMA).timestamp() * 1000


def tempi(ms):
    return Time(np.asarray(ms) / 1000.0, format='unix', scale='utc')


def altaz(stella, ms):
    t = tempi(ms)
    a = stella.transform_to(AltAz(obstime=t, location=MI, pressure=0 * u.hPa))
    return a.alt.deg, a.az.deg


def incrocio(valori, ms, soglia, sale):
    d = valori - soglia
    for i in range(len(d) - 1):
        if (d[i] < 0 <= d[i + 1]) if sale else (d[i] >= 0 > d[i + 1]):
            return ms[i] + (ms[i + 1] - ms[i]) * (-d[i]) / (d[i + 1] - d[i])
    return None


def intorno(t):
    return np.arange(t - 20 * 60000, t + 20 * 60000 + 1, 30000)


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto(URL, wait_until="networkidle")
    pg.wait_for_function("window.COSTELLAZIONI")
    scarti = dict(tempo=[], altezza=[], direzione=[], buio=[], ora=[])
    print("caso                 sorge         più alta      tramonta      alt.max        alle 22: alt / direzione   buio (Sole -12)")
    for sigla, g in CASI:
        J = pg.evaluate("""([s, g]) => { const C = window.COSTELLAZIONI, n = C.notte(s, g), r = C.rif(s), t = C.ist(g, 22);
            let buio = C.ist(g, 15); while (C.sole(buio) > -12) buio += 60000;
            return {ra: r.ra, de: r.de, sorge: n.sorge || null, tr: n.tr, tram: n.tramonta || null, max: n.altMax,
                    t22: t, p22: C.punto(s, t), buio: buio} }""", [sigla, g])
        stella = SkyCoord(J['ra'] * u.deg, J['de'] * u.deg, frame='icrs')
        riga = []
        for k, sale in (('sorge', True), ('tr', None), ('tram', False)):
            if J[k] is None:
                riga.append('     -     ')
                continue
            ms = intorno(J[k])
            if k == 'tr':
                ha = stella.transform_to(HADec(obstime=tempi(ms), location=MI, pressure=0 * u.hPa)).ha.wrap_at(180 * u.deg).deg
                vero = incrocio(np.asarray(ha), ms, 0.0, True)
            else:
                vero = incrocio(altaz(stella, ms)[0], ms, H0, sale)
            d = (J[k] - vero) / 60000
            scarti['tempo'].append(abs(d))
            riga.append('%s %+.1f′' % (dt.datetime.fromtimestamp(vero / 1000, ROMA).strftime('%H:%M'), d))
        amax = float(altaz(stella, [J['tr']])[0][0])
        scarti['altezza'].append(abs(J['max'] - amax))
        a22, z22 = altaz(stella, [J['t22']])
        a22, z22 = float(a22[0]), float(z22[0])
        dz = (J['p22'][1] - z22 + 180) % 360 - 180
        scarti['altezza'].append(abs(J['p22'][0] - a22))
        # vicino allo zenit la direzione cambia in fretta: si confronta lo scarto sul cielo, non sulla bussola
        scarti['direzione'].append(abs(dz) * np.cos(np.radians(a22)))
        scarti['ora'].append(abs(J['t22'] - ora_roma(g, 22)) / 60000)
        ms = np.arange(J['buio'] - 20 * 60000, J['buio'] + 20 * 60000 + 1, 60000)
        t = tempi(ms)
        sole = get_sun(t).transform_to(AltAz(obstime=t, location=MI, pressure=0 * u.hPa)).alt.deg
        vb = incrocio(sole, ms, -12.0, False)
        db = (J['buio'] - vb) / 60000
        scarti['buio'].append(abs(db))
        print("%s %s  %s   %s   %s   %4.1f° (%+.2f)   %5.1f° (%+.2f) / %5.1f° (%+.2f)   %s %+.1f′" % (
            sigla, g, riga[0], riga[1], riga[2], amax, J['max'] - amax, a22, J['p22'][0] - a22, z22, dz,
            dt.datetime.fromtimestamp(vb / 1000, ROMA).strftime('%H:%M'), db))
    b.close()
n = len(CASI)
print("\ncasi %d, orari di alba/culmine/tramonto %d" % (n, len(scarti['tempo'])))
for k, unita in (('tempo', 'minuti'), ('altezza', 'gradi'), ('direzione', 'gradi sul cielo'), ('buio', 'minuti (passo di 1 minuto)'), ('ora', 'minuti (ora italiana)')):
    print("scarto %-10s medio %.3f, massimo %.3f %s" % (k, float(np.mean(scarti[k])), float(np.max(scarti[k])), unita))
