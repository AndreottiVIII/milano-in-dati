"""Aggiunge il capitolo "Le fabbriche che restano" alla pagina Rigenerazione, come ANTEPRIMA.
Parte dalla pagina pubblicata (docs/rigenerazione/index.html) e scrive bozze-grafici/rigenerazione-v2/index.html.
I dati vengono da fabbriche.py (docs/rigenerazione/data/fabbriche*.{geojson,json,csv}).

Uso:  python -I -X utf8 fabbriche_pagina.py <P = .../milano-in-dati>
Poi:  python -I -X utf8 bozze-grafici/anteprima.py rigenerazione
"""
import sys, os
P = sys.argv[1]
src = open(os.path.join(P, "docs", "rigenerazione", "index.html"), encoding="utf8").read()

def sost(testo, vecchio, nuovo, volte=1):
    assert testo.count(vecchio) == volte, (vecchio[:60], testo.count(vecchio))
    return testo.replace(vecchio, nuovo)

# ---------------------------------------------------------------- HTML del capitolo
CAPITOLO = r'''
<!-- ============ 5 ============ -->
<h2 id="fabbriche">Le fabbriche che restano</h2>
<p class="note" id="fb-intro"></p>

<div class="fig">
  <h3 id="t-fab-mappa"></h3>
  <p class="sub">Ogni forma è un sito, con la sua sagoma vera, sopra i quartieri. Tocca un sito per leggere la scheda.</p>
  <div class="lg" id="lg-fab"></div>
  <div class="ris" id="ris-fab" aria-live="polite"></div>
  <div class="ch" id="ch-fab-map" role="img" aria-label="Mappa di Milano con i siti industriali storici colorati per tipo e per stato"></div>
  <p class="note" id="nn-fab-map"></p>
  <p class="src">Fonte: Comune di Milano, Direzione Rigenerazione urbana, geoportale, livello «Archeologia industriale» (CC BY 4.0): sagome e dato «esiste ancora» dal file del Comune (dichiarato aggiornato al 2021); epoca, indirizzo e uso dalle schede del 2001. Ambiti: PGT Milano 2030, Tavola R02 (CC BY 4.0). Quartieri (NIL): Comune di Milano (CC BY). Le forme sono semplificate; i siti più piccoli sono ingranditi con un pallino.</p>
</div>

<div class="fig">
  <h3 id="t-fab-epoca"></h3>
  <p class="sub" id="sub-fab-ep"></p>
  <div class="lg" id="lg-fab-ep"></div>
  <div class="ch" id="ch-fab-ep" role="img" aria-label="Pallini impilati: i siti industriali storici per anno di costruzione"></div>
  <div id="tb-fab-ep"></div>
  <p class="src">Fonte: Comune di Milano, geoportale, «Archeologia industriale» (CC BY 4.0), schede del 2001. Il totale di 203 siti comprende anche quelli senza anno preciso: la scheda ne indica solo la fascia, e per questo non hanno il pallino.</p>
</div>

<div class="fig">
  <h3 id="t-fab-persa"></h3>
  <p class="sub">I 15 siti demoliti, ognuno con un rettangolo grande quanto la sua area in ettari.</p>
  <div class="ch" id="ch-fab-persa" role="img" aria-label="Rettangoli proporzionali: la superficie dei siti industriali demoliti"></div>
  <p class="note" id="nn-fab-persa"></p>
  <p class="src">Fonte: Comune di Milano, geoportale, «Archeologia industriale» (CC BY 4.0); ambiti: PGT Milano 2030, Tavola R02 (CC BY 4.0), stato del 2020. La parte «dentro un ambito» è la quota dell'area del sito che cade nel perimetro.</p>
</div>

'''

# ---------------------------------------------------------------- JS del capitolo
JS_DATI = r'''
/* ---------- capitolo: le fabbriche che restano ---------- */
var FB,FR,selF=null,FBY={};
var FC={fab:C.m4,ser:C.ora,dem:C.ink};
function fKey(p){return !p.e?'dem':p.t==='fabbrica'?'fab':'ser'}
function fCol(p){return FC[fKey(p)]}
function fTipo(p){return p.t==='fabbrica'?'Fabbrica o officina':'Servizio o rete'}
function fBreve(s){return s.replace(/^Società (Anonima )?/,'').replace(/ Spa$/,'')}
function fStatoAmb(p){return (p.as||'').toLowerCase().replace(/^ambito /,'')}
function fAmbTxt(p){return p.am>=5?'dentro l’ambito «'+esc(p.an)+'» per il '+f0(p.am)+'% ('+esc(fStatoAmb(p))+' nel 2020)':''}
function fTip(p){
  var q=BY[p.qi]?BY[p.qi].sn:'';
  return '<b>'+esc(p.n)+'</b><br>'+fTipo(p)+' · '+(p.e?'esiste ancora':'demolito')+'<br>'+(p.a?'Del '+p.a:'Epoca: '+esc(p.ep))+' · uso nel 2001: '+esc(p.u)+'<br>Quartiere '+esc(q)+' · '+ha1(p.ha)+' ettari';
}
function fabIntro(){
  $('fb-intro').innerHTML='Prima dei grattacieli e degli ex scali, Milano era una città di fabbriche. Il Comune ha censito <b>'+FR.n_siti+' siti industriali storici</b>: <b>'+FR.n_fabbriche+' fabbriche e officine</b> e <b>'+FR.n_servizi+' servizi e reti</b> (acqua, energia, tram, ferrovia, mercati). Le schede sono del 2001: dicono come ogni sito era usato allora, non oggi.';
}
function fabRis(){
  var r=$('ris-fab');
  if(selF==null){r.className='ris';r.innerHTML='Tocca un sito sulla mappa per leggere la scheda. Cabine elettriche e impianti dell’acquedotto sono punti di pochi metri: sulla mappa sono ingranditi.';return}
  var p=FBY[selF],q=BY[p.qi]?BY[p.qi].sn:'',a=fAmbTxt(p);
  r.className='ris m';
  r.innerHTML='<b class="big">'+esc(p.n)+'</b>'+fTipo(p)+' · <b>'+(p.e?'esiste ancora':'demolito')+'</b> · '+(p.a?'del '+p.a:'epoca: '+esc(p.ep))+
    '<br>Attività originaria: '+esc(p.o)+'<br>Uso nel 2001: '+esc(p.u)+(p.pr?' · proprietà '+esc(p.pr):'')+
    '<br>'+(p.ind?esc(p.ind)+' · ':'')+'quartiere '+esc(q)+' · '+ha1(p.ha)+' ettari'+(a?'<br>Oggi '+a:'');
}
document.addEventListener('click',function(e){var p=e.target.closest&&e.target.closest('#ch-fab-map [data-n]');if(!p)return;selF=+p.getAttribute('data-n');fabMappa()});

/* ---------- mappa dei siti ---------- */
function fabMappa(){
  var F=FB.features,cnt={fab:0,ser:0,dem:0};F.forEach(function(f){cnt[fKey(f.properties)]++});
  $('t-fab-mappa').textContent='Dei '+FR.n_siti+' siti industriali storici di Milano, '+FR.n_in_piedi+' esistono ancora e '+FR.n_demoliti+' sono stati demoliti';
  $('lg-fab').innerHTML=lgd([{c:FC.fab,t:'fabbrica o officina, in piedi',n:cnt.fab},{c:FC.ser,t:'servizio o rete, in piedi',n:cnt.ser},{c:FC.dem,t:'demolito',n:cnt.dem},{c:'#5f6673',k:'ln',t:'perimetro di un ambito (da 1 ettaro)'}]);
  mapDraw({box:'ch-fab-map',feats:F,pfeats:NG.features,id:function(f){return f.properties.id},sel:selF,
    under:function(P){return NG.features.map(function(f){return '<path d="'+P.path(f)+'" fill="#f1f2f4" stroke="#fff" stroke-width="1"/>'}).join('')+
      AM.features.filter(function(f){return f.properties.ha>=1}).map(function(f){return '<path d="'+P.path(f)+'" fill="none" stroke="#5f6673" stroke-width="1" stroke-dasharray="3 2"/>'}).join('')},
    fill:function(f){return fCol(f.properties)},stroke:function(f){return fCol(f.properties)},sw:1.3,
    tip:function(f){return fTip(f.properties)},
    over:function(P){var s='';F.forEach(function(f){var b=P.bb(f);if(Math.max(b.w,b.h)>=7)return;var p=f.properties,isS=p.id===selF;
      s+='<circle cx="'+r1(b.x)+'" cy="'+r1(b.y)+'" r="3.4" fill="'+fCol(p)+'" stroke="'+(isS?C.ink:'#fff')+'" stroke-width="'+(isS?2.5:.9)+'" pointer-events="none"/>'+
         '<circle cx="'+r1(b.x)+'" cy="'+r1(b.y)+'" r="8" fill="#000" fill-opacity="0" data-n="'+p.id+'"'+tip(fTip(p))+' style="cursor:pointer"/>'});return s}});
  fabRis();
  var A=FR.ambiti;
  $('nn-fab-map').innerHTML='<b>E gli ambiti?</b> Per più di metà della loro area, '+A.siti_oltre_meta_in_ambiti+' siti ('+f0(A.ha_siti_oltre_meta_in_ambiti)+' ettari, il '+f0(A.quota_ha_siti_oltre_meta_pct)+'% della superficie di tutti i siti) stanno dentro un ambito di trasformazione: '+A.fabbriche_oltre_meta_in_ambiti+' fabbriche e '+A.servizi_oltre_meta_in_ambiti+' servizi e reti. '+A.demoliti_oltre_meta_in_ambiti+' sono già demoliti (tra cui Montedison e Alfa Romeo); delle fabbriche ancora in piedi ne restano in un ambito solo '+A.fabbriche_in_piedi_oltre_meta_in_ambiti+'.';
}

/* ---------- siti per anno di costruzione ---------- */
function fabEpoca(){
  var P=FB.features.map(function(f){return f.properties}),D=P.filter(function(p){return p.a});
  var W=width('ch-fab-ep'),pL=8,pR=10,nb=31,bw=(W-pL-pR)/nb,r=Math.min(4.9,bw/2-.6),st=2*r+1.3,bins={};
  D.forEach(function(p){var b=Math.floor(p.a/5)*5;(bins[b]=bins[b]||[]).push(p)});
  var mx=0,pk=0;Object.keys(bins).forEach(function(b){if(bins[b].length>mx){mx=bins[b].length;pk=+b}});
  var dopo=D.filter(function(p){return p.a>=1880&&p.a<1940}).length;
  $('sub-fab-ep').textContent='Ogni pallino è un sito, messo sull’anno scritto nella scheda, a gruppi di cinque anni. Percentuale calcolata sui '+D.length+' siti che hanno l’anno.';
  $('t-fab-epoca').textContent='L’'+f0(100*dopo/D.length)+'% dei siti è nato tra il 1880 e il 1939; il picco è il '+pk+'-'+(pk+4)+', con '+mx+' siti';
  $('lg-fab-ep').innerHTML=lgd([{c:FC.fab,k:'dot',t:'fabbrica o officina, in piedi'},{c:FC.ser,k:'dot',t:'servizio o rete, in piedi'},{c:FC.dem,k:'dot',t:'demolito'}]);
  var H=Math.ceil(mx*st)+44,y0=H-30,X=function(y){return pL+(y-1800)/5*bw},s=svgOpen(W,H);
  [1850,1900,1915].forEach(function(y){s+=L(X(y),6,X(y),y0,C.axis,1,' stroke-dasharray="3 3"')});
  s+=L(pL,y0,W-pR,y0,C.axis,1.5);
  s+=T(X(1800),y0+16,'1800',{a:'start',c:'m'})+T(X(1850),y0+16,'1850',{a:'middle',c:'m'})+T(X(1900),y0+16,'1900',{a:'end',c:'m'})+T(X(1915),y0+16,'1915',{a:'start',c:'m'})+T(X(1955),y0+16,'1955',{a:'end',c:'m'});
  var ord={fab:0,ser:1,dem:2};
  Object.keys(bins).forEach(function(b){
    bins[b].slice().sort(function(p,q){return ord[fKey(p)]-ord[fKey(q)]||p.a-q.a}).forEach(function(p,k){
      s+='<circle cx="'+r1(X(+b)+bw/2)+'" cy="'+r1(y0-r-.7-k*st)+'" r="'+r1(r)+'" fill="'+fCol(p)+'"'+tip(fTip(p))+'/>'})});
  s+=T(X(pk)-8,y0-mx*st+r+4,pk+'-'+(pk+4)+': '+mx+' siti',{a:'end',c:'halo',st:'font-size:12px'});
  $('ch-fab-ep').innerHTML=s+'</svg>';
  var tb='<table class="kt"><caption>Tutti i '+FR.n_siti+' siti, per fascia di epoca scritta nella scheda</caption><thead><tr><th>Epoca</th><th>Siti</th><th>Esistono ancora</th><th>Demoliti</th><th>% demoliti</th></tr></thead><tbody>';
  FR.epoche.forEach(function(x){tb+='<tr><td>'+esc(x.ep==='non indicata'?'epoca non indicata':x.ep)+'</td><td>'+x.n+'</td><td>'+x.in_piedi+'</td><td>'+x.demoliti+'</td><td>'+f0(100*x.demoliti/x.n)+'%</td></tr>'});
  tb+='<tr class="tot"><td>Tutti</td><td>'+FR.n_siti+'</td><td>'+FR.n_in_piedi+'</td><td>'+FR.n_demoliti+'</td><td>'+f0(100*FR.n_demoliti/FR.n_siti)+'%</td></tr></tbody></table>';
  $('tb-fab-ep').innerHTML=tb;
}

/* ---------- la superficie persa: rettangoli proporzionali ---------- */
function fabPersa(){
  var t3=FR.top3,al=FR.altri,W=width('ch-fab-persa'),H=Math.round(Math.min(W*0.95,380));
  var tot=t3.reduce(function(a,x){return a+x.ha},0)+al.ha,sub=t3[1].ha+t3[2].ha+al.ha;
  $('t-fab-persa').textContent='Tre aree, '+t3.map(function(x){return fBreve(x.n)}).join(', ').replace(/, ([^,]*)$/,' e $1')+', sono oltre l’'+Math.floor(FR.top3_quota_pct)+'% della superficie persa: '+f0(FR.top3_ha)+' ettari su '+f0(FR.ha_persi);
  var R=[{x:0,y:0,w:W*t3[0].ha/tot,h:H,c:'#0b0d12',tc:'w',s:t3[0]}],xr=R[0].w,wr=W-xr,y=0;
  [t3[1],t3[2],{n:'Altre '+al.n+' aree',ha:al.ha,altri:1}].forEach(function(x,i){var h=H*x.ha/sub;R.push({x:xr,y:y,w:wr,h:h,c:['#2f3440','#4b5160','#c9ced6'][i],tc:i<2?'w':'k',s:x});y+=h});
  var s=svgOpen(W,H);
  R.forEach(function(q){var x=q.s,t;
    if(x.altri)t='<b>'+esc(x.n)+'</b> · '+f1(x.ha)+' ettari<br>'+al.elenco.map(function(e){return esc(e.n)+' · '+ha1(e.ha)+' ha'}).join('<br>');
    else t='<b>'+esc(x.n)+'</b> · '+f1(x.ha)+' ettari<br>Oggi '+(x.am>=5?'dentro l’ambito «'+esc(x.an)+'» per il '+f0(x.am)+'%':'fuori dagli ambiti');
    s+='<rect x="'+r1(q.x+1)+'" y="'+r1(q.y+1)+'" width="'+r1(q.w-2)+'" height="'+r1(q.h-2)+'" fill="'+q.c+'"'+tip(t)+'/>';
    var tx=q.x+10,ty=q.y+22,big=q.h>90,nm=x.altri?x.n:fBreve(x.n);
    s+=T(tx,ty,esc(nm),{c:q.tc,st:'font-size:'+(big?16:14)+'px;pointer-events:none'});ty+=18;
    s+=T(tx,ty,f0(x.ha)+' ettari · '+f0(100*x.ha/tot)+'%',{c:q.tc,st:'font-size:13px;pointer-events:none;font-weight:400'});ty+=17;
    var tt=x.altri?'Tocca per l’elenco':(x.am>=5?'Oggi '+f0(x.am)+'% in un ambito: '+x.an:'Oggi fuori dagli ambiti');
    wrapT(tt,q.w-20,false).slice(0,q.h>90?4:2).forEach(function(l){s+=T(tx,ty,esc(l),{c:q.tc,st:'font-size:12px;pointer-events:none;font-weight:400'});ty+=15})});
  $('ch-fab-persa').innerHTML=s+'</svg>';
  var A=FR.ambiti;
  $('nn-fab-persa').innerHTML='I '+FR.n_demoliti+' siti demoliti erano il '+f0(100*FR.ha_persi/FR.ha_siti)+'% della superficie di tutti i siti ('+f0(FR.ha_persi)+' ettari su '+f0(FR.ha_siti)+'). Dei '+f0(FR.ha_persi)+' ettari persi, '+f0(A.ha_persi_dentro_ambiti)+' stanno oggi dentro un ambito di trasformazione: le tre aree grandi sono tra i progetti di questa pagina.';
}
'''

# ---------------------------------------------------------------- applicazione
h = src

# dati caricati
h = sost(h, "getC(DATA+'progetti.csv',';')]).then(function(r){\n  D=r[0];AM=r[1];NG=r[2];PR=r[3];",
            "getC(DATA+'progetti.csv',';'),getJ(DATA+'fabbriche.geojson'),getJ(DATA+'fabbriche_riepilogo.json')]).then(function(r){\n  D=r[0];AM=r[1];NG=r[2];PR=r[3];FB=r[4];FR=r[5];")
h = sost(h, "  draw(suolo);draw(prima);draw(prezzi);draw(casa);\n",
            "  draw(suolo);draw(prima);draw(prezzi);draw(casa);\n  FB.features.forEach(function(f){FBY[f.properties.id]=f.properties});\n  fabIntro();draw(fabMappa);draw(fabEpoca);draw(fabPersa);\n")
h = sost(h, "\nfunction limiti(){\n", JS_DATI + "\nfunction limiti(){\n")

# capitolo HTML (dopo l'ultimo grafico, prima della parte in fondo)
h = sost(h, "\n<!-- ============ in fondo ============ -->", CAPITOLO + "\n<!-- ============ in fondo ============ -->")

# parole usate
h = sost(h, "<dt>NIL</dt>",
  "<dt>Sito industriale storico</dt><dd>Uno dei 203 complessi schedati dal Comune come archeologia industriale: fabbriche, officine, ma anche impianti dell'acquedotto, cabine elettriche, depositi dei tram, stazioni, mercati e macelli.</dd>\n"
  "<dt>Servizi e reti</dt><dd>I siti nati per far funzionare la città e non per produrre: acqua, energia elettrica e gas, tram e ferrovia, mercati comunali, macelli, dogana.</dd>\n"
  "<dt>NIL</dt>")

# limiti dei dati
h = sost(h, "   '<b>Altri strati del PGT non usati.</b>",
  "   '<b>Fabbriche: le schede sono del 2001.</b> Il Comune dichiara i dati aggiornati al 2021, ma l’epoca, l’indirizzo e l’uso di ogni sito stanno nelle schede, fatte nel 2001 con foto aeree del 1997. L’«uso nel 2001» non è l’uso di oggi: oggi un sito può essere stato venduto, trasformato o demolito. Il dato «esiste ancora» viene dal file del Comune e non l’abbiamo controllato sito per sito.',\n"
  "   '<b>Fabbriche: non è un catasto.</b> L’elenco nasce da una ricerca del Consiglio comunale sui siti industriali già dismessi o in corso di dismissione: non comprende tutte le fabbriche che sono esistite a Milano. Dei '+FR.n_siti+' siti, solo '+FR.n_fabbriche+' sono fabbriche e officine: gli altri '+FR.n_servizi+' sono servizi e reti (acquedotto, elettricità, tram, ferrovia, mercati), compreso il Castello Sforzesco, classificato dal Comune come edificio pubblico.',\n"
  "   '<b>Fabbriche: classi nostre e schede lette da un programma.</b> La divisione tra «fabbrica o officina» e «servizio o rete» e i gruppi di uso nel 2001 sono scelti da noi, dal testo delle schede, e sono grossolani. Il testo viene da documenti scansionati: possono esserci errori. Di '+FR.n_siti+' siti, '+FR.senza_epoca+' non hanno l’epoca, '+(FR.n_siti-FR.n_con_anno)+' non hanno l’anno preciso e '+FR.senza_uso+' non indicano l’uso. L’epoca è quasi sempre una fascia di anni.',\n"
  "   '<b>Fabbriche e ambiti.</b> Il confronto usa i perimetri del 2020: un sito «dentro un ambito» non vuol dire che sia stato trasformato, solo che il suo perimetro è in un piano.',\n"
  "   '<b>Altri strati del PGT non usati.</b>")

# come è fatto
h = sost(h, "   '<b>Pagina costruita da un programma</b>",
  "   '<b>Fabbriche.</b> Livello «Archeologia industriale» del Geoportale del Comune (CC BY 4.0, scaricato il 1/12/2026): '+FR.n_siti+' sagome con nome, tipologia, quartiere e «esiste ancora». Epoca, indirizzo, uso nel 2001 e attività originaria sono nelle schede PDF del 2001, una per sito, lette da un programma. Tipo (fabbrica o officina / servizio o rete) dalla prima voce dell’attività originaria scritta nella scheda; uso nel 2001 in nove gruppi nostri. Anno e fascia come scritti nella scheda (una sola fascia «1850-1915» e una «1900-1955» sono state risolte con l’anno).',\n"
  "   '<b>Fabbriche e ambiti.</b> Per ogni sito, l’area che cade nell’unione dei perimetri degli ambiti (calcolata in UTM 32N) divisa per l’area del sito; l’ambito principale è quello con più area in comune. Controllo: la superficie dei siti è '+f1(FR.ha_siti)+' ettari, i demoliti '+f1(FR.ha_persi)+'.',\n"
  "   '<b>Pagina costruita da un programma</b>")

# file
h = sost(h, "<a href=\"data/riepilogo.json\">riepilogo.json</a>.",
  "<a href=\"data/riepilogo.json\">riepilogo.json</a>. Fabbriche: <a href=\"data/fabbriche.csv\">fabbriche.csv</a> (un sito per riga: tipo, epoca, uso nel 2001, esiste ancora, quota in ambiti), <a href=\"data/fabbriche.geojson\">fabbriche.geojson</a> (sagome semplificate) e <a href=\"data/fabbriche_riepilogo.json\">fabbriche_riepilogo.json</a>.")

# piè di pagina
h = sost(h, "Non usata: la &laquo;Mappa dei progetti",
  "Siti industriali storici: Comune di Milano &ndash; Direzione Rigenerazione urbana, geoportale, livello &laquo;Archeologia industriale&raquo;, Creative Commons Attribuzione CC BY 4.0 dichiarata nella descrizione del servizio (dati dichiarati aggiornati al 2021, schede del 2001); scaricato il 1/12/2026. Non usata: la &laquo;Mappa dei progetti")

# data di modifica
h = sost(h, '"dateModified":"2026-11-08"', '"dateModified":"2026-12-01"')

# versione senza JavaScript (elenco dei grafici)
h = sost(h, '<li><a href="#t-case">Più case nuove nei quartieri con più ambiti (16,3 contro 13,1 ogni 1.000 residenti), molte meno case popolari ALER</a></li></ol>',
  '<li><a href="#t-case">Più case nuove nei quartieri con più ambiti (16,3 contro 13,1 ogni 1.000 residenti), molte meno case popolari ALER</a></li>'
  '<li><a href="#t-fab-mappa">Dei 203 siti industriali storici di Milano, 188 esistono ancora e 15 sono stati demoliti</a></li>'
  '<li><a href="#t-fab-epoca">L\'81% dei siti è nato tra il 1880 e il 1939</a></li>'
  '<li><a href="#t-fab-persa">Tre aree, Montedison, Pirelli e Alfa Romeo, sono oltre l\'81% della superficie persa</a></li></ol>')

out = os.path.join(P, "bozze-grafici", "rigenerazione-v2")
os.makedirs(out, exist_ok=True)
open(os.path.join(out, "index.html"), "w", encoding="utf8").write(h)
print("scritto", os.path.join(out, "index.html"), round(len(h.encode("utf8")) / 1024), "KB")
