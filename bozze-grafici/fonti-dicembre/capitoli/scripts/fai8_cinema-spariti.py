"""Cinema scomparsi, bozza del 29/12/2026: correzioni, biglietti a testa e prezzo del biglietto.
Parte da docs/cinema-spariti/index.html (sola lettura) e scrive l'anteprima fc-cinema-spariti.
Prima vanno lanciati cinema-spariti/scripts/12_prezzi_biglietti.py e 13_sale_aperte.py.
Alla pubblicazione: copiare i quattro JSON di docs/anteprima/fc-cinema-spariti/data/ in docs/cinema-spariti/data/ e mettere DATI_N='data/'.
Uso: python -X utf8 fai8_cinema-spariti.py"""
import os, re
from _patch import leggi, sost, dopo, prima_di, scrivi, QUI, R
P = 'cinema-spariti'
DEF = '--definitiva' in __import__('sys').argv  # scrive docs/cinema-spariti/index.html, senza anteprima
DN = 'data/' if DEF else '../anteprima/fc-cinema-spariti/data/'
h = leggi(P)
q = lambda n: open(os.path.join(QUI, n), encoding='utf-8').read()

# --- correzioni: fonte doppia, apostrofo, frase sulle chiusure
FC = '<p class="src">Fonte: elenco spazioCinema 2017, Wikidata (CC0), Wikipedia (CC BY-SA). Per le sale con più periodi (chiuse e riaperte) la chiusura è quella dell’ultimo periodo. «2020» conta solo l’Odeon.</p>\n</div>\n'
i = h.rindex('  ' + FC); assert h.count(FC) == 2
h = h[:i] + h[i + len('  ' + FC):]
# in Segoe UI Black l'apostrofo curvo di questo titolo si legge come un accento: qui si usa quello dritto
h = sost(h, '<h2 id="quanti">Quanti cinema c’erano</h2>', '<h2 id="quanti">Quanti cinema c&#39;erano</h2>')
h = sost(h, 'Le chiusure sono il dato più solido: l’elenco comprende tutte le sale chiuse fino al 2017. Le aperture contano solo le sale poi chiuse (più 7 cinema aperti oggi di cui si sa l’anno)',
 'Le chiusure sono più complete delle aperture, perché l’elenco di partenza raccoglie proprio le sale chiuse, fino al 2017. Non le ha però tutte: mancano per esempio molte sale parrocchiali. Le aperture contano le sale poi chiuse e solo 7 dei cinema aperti oggi')

# --- riquadri in alto
h = sost(h, "getJ('data/cinema.json'),getJ('data/serie.json')", "getJ(DATI_N+'cinema.json'),getJ('data/serie.json')")
h = sost(h, "getJ('data/ohm_cinema_anni.json')", "getJ(DATI_N+'ohm_cinema_anni.json')", 2)
h = sost(h, "getJ('data/nil_quartieri.geojson')])", "getJ('data/nil_quartieri.geojson'),getJ(DATI_N+'ohm_cinema_anni.json'),getJ(DATI_N+'biglietti.json')])")
h = sost(h, 'ALLC=r[0].cinema;SE=r[1];NIL=r[2].features;', 'ALLC=r[0].cinema;SE=r[1];NIL=r[2].features;VTR=vtRighe(r[3]);BT=r[4].anni;')
h = sost(h, "var CL=[],OA=[],SE,", "var DATI_N='%s';\nvar CL=[],OA=[],SE," % DN)
h = sost(h, 'function vita(c){return c.a&&c.c?c.c-c.a:0}\n', '')
h = sost(h, 'var lg=CL.slice().sort(function(a,b){return vita(b)-vita(a)})[0],cg=cosaGruppi();', 'var lg=vtLongeva(),cg=cosaGruppi(),bm=btMax(),bu=last(BT);')
h = sost(h, ".filter(Boolean))+'.'},\n   {c:C.m3", ".filter(Boolean))+'; '+OA.length+' risultano aperte oggi.'},\n   {c:C.m3")
h = sost(h, "{c:C.m2,h:'t-cerca',n:vita(lg),u:'',p:'anni di attività per la sala più longeva: '+esc(lg.n)+' ('+lg.a+'-'+lg.c+').'}",
 "{c:C.m2,h:'t-vt',n:lg.tot,u:'',p:'anni di attività, il cinema '+esc(lg.s.n.replace(/^Cinema /,''))+' ('+lg.a+'-'+lg.z+'): il più a lungo tra le sale chiuse.'}")
h = sost(h, "{c:C.or,h:'t-oa',n:OA.length,u:'',p:'cinema aperti oggi (OpenStreetMap, 29 ottobre 2026).'}",
 "{c:C.or,h:'t-bt',n:f1(bm.t),u:'',p:'biglietti del cinema per abitante nel '+bm.a+'; nel '+bu.a+' erano '+f1(bu.t)+'.'}")

# --- grafico delle vite: conto unico, usato anche dal riquadro
h = sost(h, """    VT=r;
    VTR=r.sale.filter(function(s){return s.per&&s.per.length}).map(""", """    VT=r;VTR=vtRighe(r);
    try{vtTesti();draw(vtGrafico);vtCtl()}catch(e){console.error(e);$('t-vt').textContent='Errore nel grafico: '+e.message}
  }).catch(function(e){console.error(e);$('t-vt').textContent='Dati non caricati'});
}
function vtLongeva(){return VTR.filter(function(x){return !x.aperta}).sort(function(a,b){return b.tot-a.tot})[0]}
function vtRighe(r){
    return r.sale.filter(function(s){return s.per&&s.per.length&&!s.dubbio}).map(""")
h = sost(h, """    }).sort(function(p,q){return p.a-q.a||p.z-q.z});
    try{vtTesti();draw(vtGrafico);vtCtl()}catch(e){console.error(e);$('t-vt').textContent='Errore nel grafico: '+e.message}
  }).catch(function(e){console.error(e);$('t-vt').textContent='Dati non caricati'});
}
""", """    }).sort(function(p,q){return p.a-q.a||p.z-q.z});
}
""")
h = sost(h, "var lg=ch.slice().sort(function(a,b){return b.tot-a.tot})[0],br=", "var lg=vtLongeva(),br=")
h = sost(h, 'Le 13 sale aperte oggi senza anno di apertura non sono sul grafico.', 'Le 13 sale aperte oggi senza anno di apertura non sono sul grafico, e nemmeno l’Ariberto, che oggi risulta un teatro.')

# --- mappa: un solo numero di sale aperte oggi
h = sost(h, "function oaStato(s,y){\n", "function oaStato(s,y){\n  if(s.dubbio&&y>=OA_LAST)return '';\n")
h = sost(h, "' sale; nel '+OA_LAST+' ne restano '+oggi;", "' sale; nel '+OA_LAST+' ne risultano '+oggi;")
h = sost(h, "compaiono solo sul '+OA_LAST+', con un cerchio vuoto.';", "compaiono solo sul '+OA_LAST+', con un cerchio vuoto. L’Ariberto, che solo OpenHistoricalMap dà ancora aperto, nel '+OA_LAST+' non è contato: oggi risulta un teatro.';")
h = sost(h, "return s.per.map(function(p){return p[0]+'–'+(p[1]==null?'oggi':p[1])}).join('; ');", "return s.per.map(function(p){return p[0]+'–'+(p[1]==null?(s.dubbio?'?':'oggi'):p[1])}).join('; ');")

# --- elenco delle sale aperte
h = sost(h, "if(c.st==='aperto')return c.per.length?'dal '+(c.ac?'ca. ':'')+c.per[0][0]:'anno di apertura non noto';", "if(c.st==='aperto')return c.per.length?'dal '+(c.ac?'ca. ':'')+c.per[0][0]:c.ao?'dal '+c.ao:'anno di apertura non noto';")
h = sost(h, "P:'Wikipedia'};", "P:'Wikipedia',H:'OpenHistoricalMap',V:'verifica del 29 dicembre 2026 (stampa e programmazione)'};")
h = sost(h, "(c.per.length?' <span class=\"note\">(dal '+(c.ac?'ca. ':'')+c.per[0][0]+')</span>':'')+'</li>'", "(c.per.length||c.ao?' <span class=\"note\">('+anni(c)+')</span>':'')+(c.dc?' <span class=\"note\">– programmazione non trovata</span>':'')+'</li>'")
h = sost(h, '<summary>I 28 cinema aperti oggi</summary>', '<summary>I 30 cinema aperti oggi</summary>')
h = sost(h, 'Elenco di OpenStreetMap, 29 ottobre 2026. Dell’anno di apertura si sa solo per 7 di 28.', 'Elenco di OpenStreetMap del 29 ottobre 2026, controllato il 29 dicembre 2026 sulla programmazione dei cinema: aggiunti Notorious Merlata Bloom, Wanted Clan e Cineteca Milano MIC, tolto il Casoretto, chiuso da circa trent’anni. L’anno di apertura si sa per 17 di 30. Per sei sale non abbiamo trovato film in programma a fine dicembre: possono essere stagionali, riservate o ferme.')

# --- capitoli nuovi, prima delle vite
h = prima_di(h, '<!-- ============ le vite dei cinema ============ -->', q('cap8_cinema-spariti.html'))
h = prima_di(h, '/* ---------- capitolo nuovo: le vite dei cinema, una riga per sala ---------- */', q('cap8_cinema-spariti.js') + '\n')
h = sost(h, 'cerca();tabella();oggi();oaInit();vtInit();startResize();', 'cerca();tabella();oggi();bpInit();oaInit();vtInit();startResize();')

# --- limiti
h = sost(h, 'l&rsquo;anno di apertura è noto solo per 7 di 28. Gli altri non entrano nella storia del grafico e sulla mappa anno per anno compaiono solo nel 2026.</li>',
 'l’anno di apertura è noto per 17 di 30: 7 dalle fonti dell’elenco, 8 da OpenHistoricalMap, 2 dalla verifica del 29 dicembre 2026. I 10 aggiunti dopo sono nella mappa e nel grafico delle vite, non nelle barre per decennio né nella curva qui sopra. Gli altri 13 sulla mappa compaiono solo nel 2026.</li>\n'
 '<li><b>Sale aperte oggi</b>: il conto di 30 parte da OpenStreetMap, dove manca chi nessuno ha segnato. Restano fuori molte sale parrocchiali che danno film qualche giorno alla settimana. Per sei delle 30 (Arena Umanitaria, Auditorium Don Bosco, Cineteatro San Carlo, Cine teatro Delfino, Cineteca Milano Meet, Medicinema Niguarda) non abbiamo trovato film in programma a fine dicembre 2026.</li>\n'
 '<li><b>Biglietti a testa</b>: si dividono i biglietti venduti in città per i residenti, ma al cinema a Milano va anche chi abita fuori. Le due serie, 1936-1941 e 1995-2010, vengono da rilevazioni diverse, e il 1940 e il 1941 sono anni di guerra: il salto è enorme, i decimali contano poco.</li>\n'
 '<li><b>Anni mancanti</b>: dal 1942 al 1994 non abbiamo trovato il dato della sola Milano in fonti aperte. Nel file del Comune il 2005 è vuoto e il 1998 ripete il numero del 1999: per il 1998 usiamo quello dell’ISTAT (7.525.249 biglietti).</li>\n'
 '<li><b>Prezzo del biglietto</b>: è un prezzo medio rilevato dall’ISTAT, senza le prime visioni dal 1953. Fino al 1952 riguarda la platea dei locali di seconda e terza categoria: per questo le due serie sono separate. Le lire sono quelle dell’epoca, non convertite in euro di oggi.</li>')
h = sost(h, 'Delle 199 sale di questa pagina, 120', 'Delle 201 sale di questa pagina, 120')

# --- metodo, file, piè di pagina
h = sost(h, 'nessun elenco di sale cinematografiche: non usato per i conteggi.</td></tr>', 'nessun elenco di sale cinematografiche: non usato per contare le sale.</td></tr>\n'
 '<tr><td><b>A</b></td><td>ISTAT, Annuario statistico italiano, volumi dal 1938 al 1943 e dal 1949-50 al 1979 (CC BY)</td><td>biglietti venduti a Milano dal 1936 al 1941 e prezzi dal 1948 al 1978. Ogni numero è stato letto sull’immagine della pagina; volume e pagina di ogni anno sono nei file.</td></tr>\n'
 '<tr><td><b>A</b></td><td>Comune di Milano, dati aperti (CC BY): <a href="https://dati.comune.milano.it/dataset/ds157-cultura-ingressi-spettacoli-manifestazione-1995-2010">ingressi a spettacoli e manifestazioni 1995-2010</a> e popolazione calcolata dal 1880; ISTAT, Statistiche culturali 1998 (CC BY)</td><td>biglietti del cinema dal 1995 al 2010 e abitanti di ogni anno; dall’ISTAT solo il 1998.</td></tr>\n'
 '<tr><td><b>B</b></td><td>Verifica del 29/12/2026: programmazione su <a href="https://www.mymovies.it/cinema/milano/">MYmovies</a>, <a href="https://www.comingsoon.it/cinema/milano/">ComingSoon</a> e <a href="https://www.cinetecamilano.it/">Cineteca Milano</a>; <a href="https://www.ilgiorno.it/speciali/servizi/lex-cinema-e-il-progetto-4c6edcb3">Il Giorno, 26/5/2026</a>, per il Casoretto</td><td>quali sale risultano aperte oggi: tre aggiunte, una tolta.</td></tr>')
h = sost(h, 'href="data/cinema.json"', 'href="%scinema.json"' % DN)
h = sost(h, '<a href="data/ohm_cinema_anni.json">Le 205 sale della mappa anno per anno</a>, con periodi di attività, posizione e nomi su OpenHistoricalMap</li>',
 '<a href="%sohm_cinema_anni.json">Le 207 sale della mappa anno per anno</a>, con periodi di attività, posizione e nomi su OpenHistoricalMap</li>\n<li><a href="%sbiglietti.json">Biglietti venduti e per abitante</a>, 1936-1941 e 1995-2010, con la fonte di ogni anno</li>\n<li><a href="%sprezzi.json">Prezzi di cinema, taglio di capelli, tram e taxi</a>, 1948-1978, in lire, con volume e pagina</li>' % (DN, DN, DN))
h = sost(h, 'OpenHistoricalMap e i suoi contributori (CC0), scaricata il 10/12/2026.</p>', 'OpenHistoricalMap e i suoi contributori (CC0), scaricata il 10/12/2026. Biglietti e prezzi: ISTAT, Annuario statistico italiano e Statistiche culturali (CC BY); Comune di Milano (CC BY).</p>')
h = sost(h, 'grafici d’apertura rifatti il 10 dicembre 2026.', 'grafici d’apertura rifatti il 10 dicembre 2026; biglietti, prezzi e sale aperte oggi aggiunti e controllati il 29 dicembre 2026.')
h = sost(h, 'Tutti i numeri: elenco spazioCinema 2017 (170 sale chiuse, più l’Odeon, chiuso nel 2023), Wikidata (CC0), Wikipedia (CC BY-SA), OpenStreetMap (ODbL, 29 ottobre 2026).', 'Sale: elenco spazioCinema 2017 (170 sale chiuse, più l’Odeon, chiuso nel 2023), Wikidata (CC0), Wikipedia (CC BY-SA), OpenHistoricalMap (CC0), OpenStreetMap (ODbL, 29 ottobre 2026, sale aperte controllate il 29 dicembre). Biglietti: ISTAT e Comune di Milano (CC BY).')
h = sost(h, '"https://creativecommons.org/licenses/by-sa/4.0/"]', '"https://creativecommons.org/licenses/by-sa/4.0/","https://creativecommons.org/licenses/by/4.0/"]')
h = sost(h, '"dateModified":"2026-12-10"', '"dateModified":"2026-12-29"')

# --- riassunto per chi non ha JavaScript
h = sost(h, '<strong>171</strong> sale chiuse, dal 1896 al 2023.', '<strong>171</strong> sale chiuse, dal 1896 al 2023; 30 risultano aperte oggi.')
h = sost(h, '<a href="#t-cerca"><strong>121</strong> anni di attività per la sala più longeva: Teatro Milanese (1896-2017).</a>', '<a href="#t-vt"><strong>101</strong> anni di attività, il cinema Trieste (1912-2013): il più a lungo tra le sale chiuse.</a>')
h = sost(h, '<a href="#t-oa"><strong>28</strong> cinema aperti oggi (OpenStreetMap, 29 ottobre 2026).</a>', '<a href="#t-bt"><strong>24,9</strong> biglietti del cinema per abitante nel 1938; nel 2010 erano 3,9.</a>')
h = sost(h, 'erano aperte almeno 134 sale; nel 2026 ne restano 29</a>', 'erano aperte almeno 134 sale; nel 2026 sono 30</a>')
h = sost(h, 'Scegli tra 199 cinema', 'Scegli tra 201 cinema')
h = prima_di(h, '<li><a href="#t-vt">Metà dei cinema', '<li><a href="#t-bt">Nel 1938 a Milano si vendevano quasi 25 biglietti del cinema per abitante, nel 2010 meno di 4</a></li><li><a href="#t-pz">Nel 1953 un taglio di capelli costava quasi un biglietto e mezzo del cinema, nel 1978 più di due</a></li>')
# spazio riservato (telefono, poi schermo largo): stesse altezze dei grafici disegnati
a, b = h.index('@media (max-width:599px){#hl'), h.index('@media (min-width:600px){#hl')
tel, lar = h[a:b], h[b:h.index('</style><!--/riserva-->')]
AT = {'ch-bt': (436, 436), 'nt-bt': (101, 63), 'ch-pz': (388, 420), 'pz-card': (265, 242)}
for k, (t, l) in AT.items():
    tel = tel.replace('#ch-vt:not', '#%s:not(:has(*)){min-height:%dpx}#ch-vt:not' % (k, t)); lar = lar.replace('#ch-vt:not', '#%s:not(:has(*)){min-height:%dpx}#ch-vt:not' % (k, l))
for v, n in (('#hl:not(:has(*)){min-height:578', 579), ('#ch-vt:not(:has(*)){min-height:992', 997), ('#oa-nt:not(:has(*)){min-height:171', 209), ('#oggi-l:not(:has(*)){min-height:860', 1066)):
    tel = sost(tel, v, v[:v.rindex(':') + 1] + str(n))
for v, n in (('#ch-vt:not(:has(*)){min-height:992', 997), ('#oa-nt:not(:has(*)){min-height:76', 95), ('#oggi-l:not(:has(*)){min-height:775', 832)):
    lar = sost(lar, v, v[:v.rindex(':') + 1] + str(n))
h = h[:a] + tel + lar + h[h.index('</style><!--/riserva-->'):]
for v in ('121', 'Teatro Milanese', '28 cinema', 'di 28', 'ne restano'):
    print(v, h.count(v))
if DEF: open(os.path.join(R, 'docs', P, 'index.html'), 'w', encoding='utf-8', newline='\n').write(h)
else: scrivi(P, h)
