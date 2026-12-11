/* ---------- 1. presenze al voto: uno sciame di pallini, uno per consigliere (giro opus-5, prototipo j01) ---------- */
var CERCA_,SEL_;
function presenze(){
  var box=$('ch-pres'),W=width('ch-pres'),r=W<500?5.2:6.5,dd=2*r+1,pad=10;
  function X(v){return pad+v/100*(W-2*pad)}
  var S=CO.filter(function(c){return c.nv>0});
  var mm=RP.pres_media_magg,mo=RP.pres_media_opp;
  var G=[['M','Eletti con Sala',SC.M,mm],['O','Opposizione',SC.O,mo]];
  /* sciame: ogni pallino sta alla sua quota, e si sposta in verticale solo per non toccare gli altri */
  function sciame(arr){
    var pos=[];
    arr.slice().sort(function(a,b){return b.pp-a.pp||a.cg.localeCompare(b.cg)}).forEach(function(c){
      var x=X(c.pp),k=0,y=0;
      while(true){
        y=(k%2?1:-1)*Math.ceil(k/2)*dd*0.9;
        if(pos.every(function(q){return Math.hypot(q.x-x,q.y-y)>=dd}))break;
        k++;
      }
      pos.push({x:x,y:y,c:c});
    });
    return pos;
  }
  var P=G.map(function(g){return sciame(S.filter(function(c){return c.sc===g[0]}))});
  var ext=P.map(function(p){var ys=p.map(function(q){return q.y});return[Math.min.apply(null,ys),Math.max.apply(null,ys)]});
  var y0=34,rows=[],bot=[];
  G.forEach(function(g,i){
    var cy=y0+22+r-ext[i][0];
    rows.push(cy);bot.push(cy+ext[i][1]+r);
    y0=bot[i]+34;
  });
  var H=y0-6+28;
  var s=svgOpen(W,H),PT=[];
  [0,25,50,75,100].forEach(function(v){
    s+=L(X(v),20,X(v),H-22,v===50?C.axis:C.grid,1,v===50?' stroke-dasharray="3 3"':'');
    s+=T(X(v),H-6,v+(v===100?'%':''),{a:v===0?'start':v===100?'end':'middle',c:'m'});
  });
  s+=T(X(50)+4,16,'metà delle votazioni',{c:'m'});
  G.forEach(function(g,i){
    var cy=rows[i],e=ext[i],n=P[i].length;
    s+='<circle cx="6" cy="'+r1(cy+e[0]-r-10)+'" r="5" fill="'+g[2]+'"/>'+T(16,cy+e[0]-r-5,g[1]+' <tspan class="m" style="font-weight:400">('+n+')</tspan>',{c:'b'});
    var xm=X(g[3]);
    P[i].forEach(function(q){
      var c=q.c,pa=c.nv<200,px=q.x,py=cy+q.y;
      var h='<b>'+esc(c.n)+'</b><br>'+esc(grStr(c))+' · '+SCN[c.sc]+'<br>In aula a '+f0(c.p)+' votazioni su '+f0(c.nv)+': '+f1(c.pp)+'%'+(c.od!=null?'<br>Presenze alle sedute (open data, fino a maggio 2026): '+f1(c.od)+'%':'')+(pa?'<br>In carica per una parte del mandato':'');
      PT.push({x:px,y:py,c:c,h:h});
      s+='<circle cx="'+r1(px)+'" cy="'+r1(py)+'" r="'+r1(r-0.3)+'" fill="'+(pa?'#fff':g[2])+'" stroke="'+g[2]+'" stroke-width="'+(pa?1.8:0.6)+'" fill-opacity="'+(pa?1:0.92)+'" pointer-events="none"/>';
    });
    s+=L(xm,cy+e[0]-r-5,xm,cy+e[1]+r+5,C.ink,2.4,' pointer-events="none"');
    s+=T(xm,cy+e[1]+r+19,'mediana '+f0(g[3]),{a:'middle',c:'halo'});
  });
  s+='<circle id="sel-pres" r="'+r1(r+3)+'" fill="none" stroke="'+C.ink+'" stroke-width="2.4" pointer-events="none" style="display:none"/>';
  s+='<rect class="hit" x="0" y="0" width="'+W+'" height="'+H+'" fill="#fff" fill-opacity="0"/>';
  box.innerHTML=s+'</svg>';
  /* al tocco: il pallino più vicino (anche se il dito è largo), con nome e numeri */
  var hit=box.querySelector('.hit'),ring=$('sel-pres'),cur=null;
  function vicino(e){
    var b=box.querySelector('svg').getBoundingClientRect(),k=W/b.width,x=(e.clientX-b.left)*k,y=(e.clientY-b.top)*k,best=null,bd=1e9;
    PT.forEach(function(q){var d=Math.hypot(q.x-x,q.y-y);if(d<bd){bd=d;best=q}});
    return bd<=r+16?best:null;
  }
  function metti(q){
    if(q){hit.setAttribute('data-t',q.h);ring.setAttribute('cx',r1(q.x));ring.setAttribute('cy',r1(q.y));ring.style.display=''}
    else{hit.removeAttribute('data-t');ring.style.display='none'}
  }
  hit.addEventListener('pointermove',function(e){if(e.pointerType==='mouse')metti(vicino(e))});
  hit.addEventListener('pointerleave',function(e){if(e.pointerType==='mouse'&&!cur)ring.style.display='none'});
  hit.addEventListener('click',function(e){
    var q=vicino(e);metti(q);cur=q;SEL_=q?q.c:null;
    var p=$('sc-pres');
    if(q){
      p.innerHTML='<b>'+esc(q.c.n)+'</b> · '+esc(grStr(q.c))+': in aula a '+pl(Math.round(q.c.pp),'votazione','votazioni')+' su 100. <button type="button" class="piu" id="vai-pres">Apri la sua scheda ↓</button>';
      p.hidden=false;
      $('vai-pres').addEventListener('click',function(){
        if(CERCA_&&SEL_){CERCA_(SEL_);$('cerca').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}
      });
    }else p.hidden=true;
  });
  $('lg-pres').innerHTML='<span><i class="dot mg"></i>Eletti con Sala</span><span><i class="dot op"></i>Opposizione</span><span><i class="dot" style="background:#fff;border:2px solid var(--ink2)"></i>in carica per una parte del mandato</span><span><i class="tk" style="background:var(--ink)"></i>mediana</span>';
  var sotto50=S.filter(function(c){return c.nv>=200&&c.pp<50}),sopra=S.filter(function(c){return c.nv>=200&&c.sc==='M'});
  var om=sotto50.filter(function(c){return c.sc==='O'}).length;
  var minM=Math.floor(Math.min.apply(null,sopra.map(function(c){return c.pp})));
  $('t-pres').textContent='Al voto delle delibere il consigliere tipo eletto con Sala è in aula '+f0(mm)+' volte su 100, quello di opposizione '+f0(mo);
  $('nn-pres').innerHTML='Tra i '+RP.cons_pieni+' consiglieri in carica per quasi tutto il mandato, <b>'+sotto50.length+' sono stati in aula a meno di metà delle votazioni: '+om+' sono di opposizione</b>. Tra gli eletti con Sala nessuno sta sotto '+f0(minM)+'.';
  $('pp-pres').innerHTML='Le votazioni contate sono quelle sulle delibere. In media, a ogni votazione erano in aula '+f0(RP.presenti_medi)+' dei 49 posti (48 consiglieri e il sindaco, che qui non è nel grafico). La quota di ogni consigliere va di pari passo con le votazioni a cui ognuno ha partecipato secondo gli open data del Comune, che contano tutti i voti e non solo quelli sulle delibere (indice di legame '+String(RP.r_od).replace('.',',')+' su un massimo di 1). Nel grafico l’altezza dei pallini non vuol dire niente: si spostano in su e in giù solo per non coprirsi.';
}
