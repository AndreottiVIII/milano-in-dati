"""Bozza di anziani con i grafici sull'età di badanti e colf (tavole INPS per classe di età).
Parte dalla pagina PUBBLICATA docs/anziani/index.html e scrive bozze-grafici/anziani-v2/index.html.
Prima va lanciato anz_07_eta.py (scrive docs/anziani/data/domestici_eta.json/csv).
Uso: python -I -X utf8 anziani/scripts/anz_08_capitolo_eta.py"""
import os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s = open(os.path.join(R, 'docs', 'anziani', 'index.html'), encoding='utf-8').read()
js = open(os.path.join(R, 'anziani', 'scripts', 'anz_eta.js'), encoding='utf-8').read()

def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a))
    s = s.replace(a, b)

FONTE = ('Fonte: INPS, Osservatorio sui lavoratori domestici, dati annuali 2016-2025 per classe di età, provincia di Milano '
         '(<a href="https://servizi2.inps.it/servizi/osservatoristatistici/12">banca dati</a>), scaricati il 1/12/2026 '
         '(nessuna licenza dichiarata: dato aperto per legge, art. 52 del Codice dell’amministrazione digitale).')

# --- introduzione del capitolo
rep('Qui si contano solo i rapporti di lavoro in regola, registrati all’INPS.</p>',
    'Qui si contano solo i rapporti di lavoro in regola, registrati all’INPS, in provincia di Milano (la Città metropolitana, non solo il comune). '
    'Si guarda quanti sono, quanti anni hanno e come si confrontano con i posti in RSA.</p>')

# --- nuovi grafici dopo il primo; poi "chi" prima di "prov"
nuovi = '''<div class="fig">
  <h3 id="t-badanti-eta"></h3>
  <p class="sub" id="s-badanti-eta"></p>
  <div class="lg"><span><i style="background:#8a919b"></i>2016</span><span><i style="background:#00A19A"></i>2025</span></div>
  <div class="ch" id="ch-badanti-eta" role="img" aria-label="Piramide: lavoratori domestici in regola in provincia di Milano per classe di età, 2016 a sinistra e 2025 a destra"></div>
  <p class="src">''' + FONTE + ''' L’età è quella del lavoratore nell’anno.</p>
</div>

<div class="fig">
  <h3 id="t-badanti-fasce"></h3>
  <p class="sub">Lavoratori domestici in regola in provincia di Milano per fascia di età, dal 2016 al 2025. Le due righe evidenziate sono i più giovani e i più anziani. Tocca un punto per i numeri.</p>
  <div class="ch" id="ch-badanti-fasce" role="img" aria-label="Linee: lavoratori domestici in regola per fascia di età in provincia di Milano, dal 2016 al 2025"></div>
  <ul class="notes">
    <li><b class="nb">1</b><span id="n-badanti-fasce"></span></li>
  </ul>
  <p class="src">''' + FONTE + ''' Emersione: decreto-legge 19 maggio 2020, n. 34, art. 103 (convertito dalla legge 77/2020); INPS, <a href="https://servizi2.inps.it/CircolariZIP/Circolare%20numero%2068%20del%2031-05-2020.pdf">circolare n. 68 del 31 maggio 2020</a>.</p>
</div>

<div class="fig">
  <h3 id="t-badanti-gruppi"></h3>
  <p class="sub">Quanti lavoratori ogni 100 hanno 60 anni o più, nel 2016 e nel 2025, per tutti e per ogni gruppo. I gruppi si sovrappongono: ogni persona è italiana o straniera, e badante o colf. Tocca un pallino per i numeri.</p>
  <div class="lg"><span><i class="dot" style="background:#8a919b"></i>2016</span><span><i class="dot" style="background:var(--m5)"></i>2025</span></div>
  <div class="ch" id="ch-badanti-gruppi" role="img" aria-label="Pallini collegati: quota di lavoratori domestici con 60 anni o più nel 2016 e nel 2025, per italiani, stranieri, badanti e colf"></div>
  <p class="src">''' + FONTE + ''' «Italiani» e «stranieri» sono i due gruppi dell’INPS.</p>
</div>

'''
i0 = s.index('<div class="fig">\n  <h3 id="t-badanti-prov">')
i1 = s.index('<div class="fig">\n  <h3 id="t-badanti-chi">')
i2 = s.index('<h2 id="gestori">')
prov, chi = s[i0:i1], s[i1:i2]
s = s[:i0] + nuovi + chi + prov + s[i2:]

# --- limiti, metodo, file, piè di pagina
rep("   '<b>Correlazione non è causa.</b>",
    "   '<b>Età dei lavoratori.</b> L’INPS dà le età per classi. Una parte dell’invecchiamento è semplice: chi lavorava nel 2016 ha dieci anni di più, e il dato non dice se i più giovani siano meno interessati a questo lavoro o se i più anziani lo facciano più a lungo. Non si sa nemmeno quanti dei lavoratori assistano anziani, né quante ore lavorino.',\n"
    "   '<b>Italiani e stranieri.</b> Sono i due gruppi che fa l’INPS e insieme danno il totale. Il criterio preciso (cittadinanza o paese di provenienza) non è spiegato nelle tavole.',\n"
    "   '<b>Correlazione non è causa.</b>")
rep("   '<b>Gestore.</b>",
    "   '<b>Età di badanti e colf.</b> Tavole INPS per classe di età (provincia di Milano, 2016-2025), per tutti i lavoratori, italiani, stranieri, badanti e colf. Controlli: la somma delle classi dà il totale, badanti più colf e italiani più stranieri danno il totale, e i totali coincidono con quelli delle altre tavole INPS della pagina. «Fino a 34 anni» somma le classi fino a 19, 20-24, 25-29 e 30-34; «60 e più» somma 60-64 e 65 e oltre.',\n"
    "   '<b>Gestore.</b>")
rep('<li><a href="data/riepilogo.json">',
    '<li><a href="data/domestici_eta.csv">Badanti e colf in regola per classe di età, provincia di Milano, 2016-2025</a></li>\n<li><a href="data/riepilogo.json">')
rep("(art. 52 del Codice dell’amministrazione digitale).</p>\n<p>Pagine collegate:",
    "(art. 52 del Codice dell’amministrazione digitale). Le tavole per classe di età sono state scaricate il 1° dicembre 2026.</p>\n<p>Pagine collegate:")

rep('Stranieri e italiani: cittadinanza.</p>', 'Stranieri e italiani: i due gruppi dell’INPS.</p>')
# --- JS
rep("'riepilogo.json','domestici.json']", "'riepilogo.json','domestici.json','domestici_eta.json']")
rep("DO=a[7];", "DO=a[7];DE=a[8];")
rep("var GJ,Q,R,CO,PV,GE,RI,DO,RD=[];", "var GJ,Q,R,CO,PV,GE,RI,DO,DE,RD=[];")
rep("draw(badSerie);draw(badProv);draw(badChi);", "draw(badSerie);draw(badEta);draw(badFasce);draw(badGruppi);draw(badChi);draw(badProv);")
rep("function badProv(){", js + "function badProv(){")
rep("function gestori(){", "function gestori(){", 1)
d = os.path.join(R, 'bozze-grafici', 'anziani-v2')
os.makedirs(d, exist_ok=True)
open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(s)
print('scritto', os.path.join(d, 'index.html'), len(s.encode('utf-8')), 'byte')
