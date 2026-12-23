/* ---------- la ruota dopo la chiusura: due barre divise ---------- */
function dopoRuota(D){
  var C=D.ruota.confronto,svg=$('g-dopo'),H=118,RH=58,MAX=2300,L=0,X1=W-44;
  var R=[['1854, lasciati nella ruota',C.ruota_1854[0],C.ruota_1854[1]],['1887, ammessi al brefotrofio',C.ammessi_1887[0],C.ammessi_1887[1]]];
  var g=tela(svg,W,H),x=function(v){return L+v/MAX*(X1-L)};
  R.forEach(function(r,k){
    var yy=k*RH,c=el('g',{},g),si=r[1],tot=r[2],q=f1(pc(si,tot))+'%';
    el('rect',{x:0,y:yy,width:W,height:RH,fill:'transparent'},c);
    tx(c,0,yy+15,r[0],{'font-weight':700,fill:INK,'font-size':13});
    el('rect',{x:x(0),y:yy+22,width:x(si)-x(0)-1,height:26,fill:BL4},c);
    el('rect',{x:x(si)+1,y:yy+22,width:x(tot)-x(si)-1,height:26,fill:BL2},c);
    tx(c,x(0)+5,yy+40,q,{fill:'#fff','font-weight':800,'font-size':13});
    tx(c,x(tot)+5,yy+40,n0(tot),{fill:INK,'font-weight':800,'font-size':13});
    agganciaTip(c,r[0],[{c:BL4,v:n0(si),l:'figli di genitori sposati'},{c:BL2,v:n0(tot-si),l:'non sposati o ignoti'},{v:n0(tot),l:'in tutto'}]);
  });
  var a=pc(R[0][1],R[0][2]),b=pc(R[1][1],R[1][2]);
  if(!(a>60&&a<66.7&&b>25&&b<30))$('t-dopo').textContent='Figli di genitori sposati: '+Math.round(a)+' su 100 nella ruota nel 1854, '+Math.round(b)+' su 100 fra gli ammessi del 1887';
  $('n-dopo').innerHTML='<b>Le due righe non contano la stessa cosa.</b> Nel 1854 ci sono solo i bambini lasciati nella ruota di Milano, e che i genitori fossero sposati si capiva da indizi; nel 1887 ci sono tutti gli ammessi quell’anno, comunque fossero arrivati. Nel 1887 morirono <b>'+n0(C.morti_1887)+'</b> degli '+n0(C.presenti_1887+R[1][2])+' bambini che il brefotrofio ebbe in carico.';
  tabella($('tab-dopo'),['Anno','Genitori sposati','Altri','In tutto'],R.map(function(r){return [r[0],n0(r[1]),n0(r[2]-r[1]),n0(r[2])]}));
}

/* ---------- la città della meccanica: colonne affiancate ---------- */
function meccanica(D){
  var M=D.meccanica,S=M.serie,svg=$('g-meccanica'),H=316,L=20,T=28,B=262,MAX=50,gw=(W-L)/S.length,bw=22;
  var METALLI='#0072BC',TESSILE=VERDE,ETI={1937:'1937-40'};
  var g=tela(svg,W,H),y=function(v){return B-v/MAX*(B-T)};
  [0,10,20,30,40,50].forEach(function(v){el('line',{x1:L,x2:W,y1:y(v),y2:y(v),stroke:v?GR:ASSE},g);tx(g,L-4,y(v)+4,v,{'text-anchor':'end',fill:MUT})});
  var xm=L+2*gw;
  el('line',{x1:xm,x2:xm,y1:T-20,y2:B,stroke:ASSE},g);
  tx(g,xm+5,T-12,'1923: la città si allarga',{fill:INK2});
  S.forEach(function(s,k){
    var a=s[0],tot=s[1],qm=pc(s[2],tot),qt=pc(s[3],tot),cx=L+k*gw+gw/2,c=el('g',{},g),op=a===1891?0.5:1;
    el('rect',{x:L+k*gw,y:T,width:gw,height:H-T,fill:'transparent'},c);
    el('rect',{x:cx-bw-1,y:y(qm),width:bw,height:B-y(qm),fill:METALLI,opacity:op},c);
    el('rect',{x:cx+1,y:y(qt),width:bw,height:B-y(qt),fill:TESSILE,opacity:op},c);
    halo(tx(c,cx-bw/2-1,y(qm)-5,f1(qm),{'text-anchor':'middle','font-weight':800,fill:INK}));
    tx(c,cx,B+17,ETI[a]||a,{'text-anchor':'middle','font-weight':800,fill:INK});
    tx(c,cx,B+33,n0(tot),{'text-anchor':'middle',fill:MUT});
    if(a===1891)tx(c,cx,B+49,'solo opifici',{'text-anchor':'middle',fill:MUT});
    agganciaTip(c,String(ETI[a]||a),[{c:METALLI,v:f1(qm)+'%',l:'metalli e meccanica, '+n0(s[2])+' addetti'},{c:TESSILE,v:f1(qt)+'%',l:'tessile e abbigliamento, '+n0(s[3])+' addetti'},{v:n0(tot),l:'addetti di fabbrica'}]);
  });
  var t=S[3],q=pc(t[2],t[1]);
  if(!(q>=45&&q<50))$('t-meccanica').textContent='Alla fine degli anni Trenta lavoravano nei metalli e nella meccanica '+Math.round(q)+' addetti di fabbrica su 100';
  var mo=M.motori;
  $('n-meccanica').innerHTML='Nel 1891 i '+n0(S[0][2])+' di metalli e meccanica sono i '+n0(M.meccanica_1891)+' della meccanica, qui sopra, più '+n0(M.metallurgia_1891)+' della metallurgia. Gli addetti di fabbrica passarono da <b>'+n0(S[1][1])+'</b> nel 1911 a <b>'+n0(S[4][1])+'</b> nel 1951, in una città che intanto si era allargata. I motori elettrici erano '+n0(mo[0][1])+' nel 1911, '+n0(mo[1][1])+' nel 1927 e <b>'+n0(mo[2][1])+'</b> alla fine degli anni Trenta. Nel 1927 Milano aveva '+f1(M.densita_1927.Milano)+' addetti dell’industria ogni 1.000 abitanti: fra le città con più di 100.000 abitanti solo Torino ne aveva di più, '+f1(M.densita_1927.Torino)+'.';
  tabella($('tab-meccanica'),['Censimento','Addetti di fabbrica','Metalli e meccanica','su 100','Tessile e abbigliamento','su 100'],S.map(function(s){return [ETI[s[0]]||s[0],n0(s[1]),n0(s[2]),f1(pc(s[2],s[1])),n0(s[3]),f1(pc(s[3],s[1]))]}));
}

/* ---------- chi lavorava in fabbrica: punti su due misure ---------- */
function operai(D){
  var O=D.operai1911,svg=$('g-operai'),H=448,L=24,Rr=10,T=38,B=408;
  var g=tela(svg,W,H),x=function(v){return L+v/100*(W-L-Rr)},y=function(v){return B-v/18*(B-T)};
  [0,20,40,60,80,100].forEach(function(v){el('line',{x1:x(v),x2:x(v),y1:T,y2:B,stroke:GR},g);tx(g,x(v),B+17,v,{'text-anchor':v===100?'end':'middle',fill:MUT})});
  [0,3,6,9,12,15,18].forEach(function(v){el('line',{x1:L,x2:W-Rr,y1:y(v),y2:y(v),stroke:v?GR:ASSE},g);tx(g,L-5,y(v)+4,v,{'text-anchor':'end',fill:MUT})});
  var mf=pc(O.operaie,O.operai),mr=pc(O.ragazzi_m+O.ragazzi_f,O.operai);
  el('line',{x1:x(mf),x2:x(mf),y1:T,y2:B,stroke:INK},g);el('line',{x1:L,x2:W-Rr,y1:y(mr),y2:y(mr),stroke:INK},g);
  halo(tx(g,x(mf)+5,T+11,'media: '+f1(mf)+' operaie',{fill:INK,'font-weight':700}));
  halo(tx(g,W-Rr,y(mr)+16,'media: '+f1(mr)+' ragazzi',{'text-anchor':'end',fill:INK,'font-weight':700}));
  tx(g,0,T-18,'ragazzi sotto i 15 anni ogni 100 operai',{fill:MUT});
  tx(g,L+(W-L-Rr)/2,H-4,'operaie ogni 100 operai',{'text-anchor':'middle',fill:MUT});
  /* nome breve, spostamento dell'etichetta dal punto (dx, dy) e allineamento */
  var NOMI={'Carta':['Carta',8,4,'start'],'Cotone':['Cotone',-9,4,'end'],'Vestiario e arredamento domestico':['Sarte e cucito',12,19,'end'],
    'Tessuti speciali':['Nastri, pizzi, maglie',-9,4,'end'],'Cereali':['Mulini e pane',0,-10,'middle'],'Costruzioni edilizie':['Muratori',8,4,'start'],
    'Industrie poligrafiche':['Tipografie',0,19,'middle'],'Altre costruzioni meccaniche e metalli preziosi':['Piccola meccanica, orefici',-4,19,'start'],
    'Legno':['Legno',9,4,'start'],'Costruzioni meccaniche in genere e grosse costruzioni metalliche':['Grande meccanica',9,4,'start'],
    'Industrie chimiche':['Chimica',9,4,'start'],'Forza motrice, luce, acqua e calore':['Centrali, gas, acqua',9,2,'start']};
  var P=O.classi.map(function(r){var f=pc(r[2],r[1]),b=pc(r[3]+r[4],r[1]);return {r:r,f:f,b:b,x:x(f),y:y(b),n:NOMI[r[0]]}});
  P.forEach(function(p){el('circle',{cx:p.x,cy:p.y,r:5.5,fill:BL4,stroke:'#fff','stroke-width':1.5},g)});
  P.forEach(function(p){if(p.n)halo(tx(g,p.x+p.n[1],p.y+p.n[2],p.n[0],{'text-anchor':p.n[3],fill:INK}))});
  agganciaVicino(svg,P.length,function(vx,vy){var best=-1,bd=1e9;P.forEach(function(p,i){var q=(p.x-vx)*(p.x-vx)+(p.y-vy)*(p.y-vy);if(q<bd){bd=q;best=i}});return best},function(i){
    var p=P[i];return {t:p.r[0],x:p.x,y:p.y,segno:['circle',{cx:p.x,cy:p.y,r:9}],r:[{v:n0(p.r[1]),l:'operai'},{v:f1(p.f),l:'operaie ogni 100'},{v:f1(p.b),l:'sotto i 15 anni ogni 100'}]}});
  var tot=O.ragazzi_m+O.ragazzi_f;
  $('t-operai').textContent='Nel 1911 a Milano '+n0(tot)+' operai avevano meno di 15 anni: quasi '+Math.ceil(mr)+' su 100';
  var cl=function(n){return O.classi.filter(function(r){return r[0]===n})[0]},ed=cl('Costruzioni edilizie'),ve=cl('Vestiario e arredamento domestico'),ca=cl('Carta');
  $('n-operai').innerHTML='Gli operai erano <b>'+n0(O.operai)+'</b>, di cui '+n0(O.operaie)+' donne e ragazze. Sotto i 15 anni erano '+n0(O.ragazzi_m)+' maschi e '+n0(O.ragazzi_f)+' femmine: <b>'+n0(ed[3])+'</b> ragazzi nei cantieri edili, <b>'+n0(ve[4])+'</b> ragazze nel cucito e nell’arredo. Nella carta aveva meno di 15 anni il '+Math.round(pc(ca[3]+ca[4],ca[1]))+'% degli operai. Le imprese con più di 1.000 persone erano '+O.imprese_oltre_1000+'; più di metà ('+n0(O.imprese_fino_5)+' su '+n0(O.imprese)+') ne aveva al massimo 5.';
  tabella($('tab-operai'),['Industria, con il nome del volume','Operai','Operaie su 100','Sotto i 15 anni','su 100'],P.slice().sort(function(a,b){return b.r[1]-a.r[1]}).map(function(p){return [p.r[0],n0(p.r[1]),f1(p.f),n0(p.r[3]+p.r[4]),f1(p.b)]}));
}

/* ---------- i proprietari del 1921: una frase ---------- */
function proprietari(D){
  var p=D.case.proprietari_1921;
  $('n-proprietari').innerHTML='E di chi erano case e terreni? Al censimento del 1921 si dissero proprietari <b>'+n0(p.tutti)+'</b> milanesi: <b>'+p.per_mille+' ogni mille abitanti</b>, e il '+Math.round(pc(p.donne,p.tutti))+'% erano donne.';
}

/* ---------- le cascine: il muro dei nomi ---------- */
function cascine(D){
  var C=D.cascine,A=C.anni,box=$('muro'),sel=A.length-1;
  var N=C.nomi.map(function(r){return {n:r[0],t:r[1],v:r[2],ins:r[3]}});
  N.sort(function(a,b){return (b.t==='borgo')-(a.t==='borgo')||b.v[0]-a.v[0]});
  function insieme(m,a){return m.ins.indexOf(a)>=0}
  var BOT=A.map(function(a,i){
    var b=document.createElement('button');b.type='button';
    b.innerHTML='<span>'+a+'</span><b>'+C.trovati[i]+'</b><span>nomi</span>';
    b.addEventListener('click',function(){sel=i;disegna()});
    $('anni-cascine').appendChild(b);return b;
  });
  var SEGNI=N.map(function(m){
    var b=document.createElement('button');b.type='button';box.appendChild(b);
    var righe=A.map(function(a,i){
      var v=m.v[i];
      return {c:v==null?GRIGIO:BL4,v:v==null?'non elencata':n0(v),l:(v==null?'nel ':'abitanti nel ')+a+(v!=null&&insieme(m,a)?', con '+(m.n==='Gaggiolo'?'Selvanesco':'Gaggiolo'):'')};
    });
    agganciaTip(b,m.n,righe);b.style.outline='';
    b.addEventListener('click',function(){var r=b.getBoundingClientRect();b.classList.add('su');mostraTip(r.left+window.scrollX+r.width/2,r.top+window.scrollY,m.n,righe)});
    return b;
  });
  var sempre=function(t){return N.filter(function(m){return m.t===t&&m.v.every(function(v){return v!=null})}).map(function(m){return m.n})};
  var elenco=function(a){return a.length<2?a.join(''):a.slice(0,-1).join(', ')+' e '+a[a.length-1]};
  function disegna(){
    var a=A[sel],tot=0,quanti=0;
    BOT.forEach(function(b,i){b.setAttribute('aria-pressed',i===sel?'true':'false')});
    N.forEach(function(m,i){
      var b=SEGNI[i],v=m.v[sel],si=v!=null,doppio=si&&insieme(m,a)&&m.n==='Gaggiolo';
      if(si){quanti++;if(!doppio)tot+=v}
      b.className=(si?'si':'')+(m.t==='borgo'?' borgo':'');
      b.textContent=m.n;
      if(si){var s=document.createElement('small');s.textContent=doppio?'con Selvanesco':n0(v)+(insieme(m,a)?' con Gaggiolo':'');b.appendChild(s)}
    });
    var ca=sempre('cascina').map(function(n){return 'la '+n}),bo=sempre('borgo');
    var primo=sel===0
      ?'Nel <b>1951</b> le località erano <b>'+quanti+'</b>: '+C.tipi.borgo+' borghi, '+C.tipi.cascina+' cascine, '+C.tipi.mulino+' mulini e '+C.tipi.altro+' altri luoghi, con <b>'+n0(tot)+'</b> abitanti. '
      :'Nel <b>'+a+'</b> il censimento elenca ancora <b>'+quanti+'</b> dei '+N.length+' nomi del 1951, con <b>'+n0(tot)+'</b> abitanti. ';
    $('n-cascine').innerHTML=primo+'Fra le cascine, ci sono in tutti gli otto censimenti solo <b>'+elenco(ca)+'</b>; fra i borghi, '+elenco(bo)+'.';
  }
  disegna();
  $('t-cascine').textContent='Nel 1951 il censimento elencava '+N.length+' località abitate fuori dalla città, in gran parte cascine: nel '+A[A.length-1]+' ritrova '+C.trovati[A.length-1]+' di quei nomi';
  tabella($('tab-cascine'),['Censimento','Nomi del 1951 ancora elencati','Nuclei abitati in tutto il comune','Abitanti dei nuclei','Abitanti in case sparse','Tutti gli abitanti fuori dalla città'],
    C.riepilogo.map(function(r,i){return [r[0],C.trovati[i],r[1],n0(r[2]),n0(r[3]),n0(r[4])]}));
  tabella($('tab-nomi'),['Nome nel 1951'].concat(A),N.map(function(m){return [m.n].concat(m.v.map(function(v){return v==null?'–':n0(v)}))}));
  $('tab-nomi').querySelector('summary').textContent='Tutti i 90 nomi, censimento per censimento';
}
