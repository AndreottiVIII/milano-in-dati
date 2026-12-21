/* ---------- nove mesi dopo il lockdown ---------- */
var NB=['#cfe2f3','#8fbbe3','#4f93cf','#1d64a8','#0b3a6f'];
var NV={ready:false,S:[],sel:23,Y0:2019,Y1:2022,g:null};
function nvGG(y,m){return new Date(y,m,0).getDate()}
function nvIdx(y,m){return (y-NV.Y0)*12+m-1}
function nvNome(i){var r=NV.S[i];return MESI[r.m-1]+' '+r.y}
function nvPrep(){
  if(NV.ready)return;NV.ready=true;
  var c=NM.territori.comune,y,k;
  for(y=NV.Y0;y<=NV.Y1;y++)c.nati[y].forEach(function(n,j){NV.S.push({y:y,m:j+1,n:n})});
  var S=NV.S;
  NV.ora=S[nvIdx(2020,12)].n+S[nvIdx(2021,1)].n;NV.prima=S[nvIdx(2019,12)].n+S[nvIdx(2020,1)].n;NV.dopo=S[nvIdx(2021,12)].n+S[nvIdx(2022,1)].n;
  NV.meno=NV.prima-NV.ora;
  NV.ora3=NV.ora+S[nvIdx(2021,2)].n;NV.prima3=NV.prima+S[nvIdx(2020,2)].n;
  NV.min=S.reduce(function(a,r,i){return r.n<S[a].n?i:a},0);
  NV.dicMin=[2019,2020,2021,2022].reduce(function(a,yy){return S[nvIdx(yy,12)].n<S[nvIdx(a,12)].n?yy:a},2019);
  NV.calo=1-Math.pow(c.totale_anno[NV.Y1]/c.totale_anno[NV.Y0],1/(NV.Y1-NV.Y0));
  NV.attesi=Math.round(NV.prima*NV.calo/10)*10;
  var sel=$('nm-sel');
  sel.innerHTML=S.map(function(r,i){return '<option value="'+i+'"'+(i===NV.sel?' selected':'')+'>'+MESI[r.m-1]+' '+r.y+'</option>'}).join('');
  sel.addEventListener('change',function(){NV.sel=+sel.value;nvUpd()});
  var box=$('ch-nm');
  function pick(e){
    var sv=box.querySelector('svg');if(!sv||!NV.g)return;
    var b=sv.getBoundingClientRect(),k=NV.g.W/b.width,g=NV.g;
    var i=Math.floor(((e.clientX-b.left)*k-g.L)/g.bw),yy=(e.clientY-b.top)*k;
    if(i<0||i>=S.length||yy<g.yTop-6)return;
    if(i!==NV.sel){NV.sel=i;nvUpd()}
  }
  box.addEventListener('pointerdown',pick);
  box.addEventListener('pointermove',function(e){if(e.pointerType==='mouse'||e.buttons)pick(e)});
}
function nvDraw(){
  nvPrep();
  var box=$('ch-nm'),W=width('ch-nm'),S=NV.S,n=S.length,L0=38,RM=2,yTop=104,ph=W<500?190:230,yB=yTop+ph,H=yB+28,cw=W-L0-RM,bw=cw/n;
  NV.g={W:W,L:L0,bw:bw,yTop:yTop,yB:yB,H:H};
  function X(i){return L0+i*bw}function Y(v){return yTop+ph*(1-v/1000)}
  var s=svgOpen(W,H).replace('<svg ','<svg style="touch-action:pan-y;cursor:pointer" ');
  [0,250,500,750,1000].forEach(function(v){s+=L(L0,Y(v),W-RM,Y(v),v?C.grid:C.axis,1)+T(L0-6,Y(v)+4,f0(v),{a:'end',c:'m'})});
  S.forEach(function(r,i){
    var hi=(r.y===2020&&r.m===12)||(r.y===2021&&r.m===1);
    s+='<rect x="'+r1(X(i)+.7)+'" y="'+r1(Y(r.n))+'" width="'+r1(Math.max(2,bw-1.4))+'" height="'+r1(Y(0)-Y(r.n))+'" fill="'+(hi?NB[4]:NB[1])+'"/>';
    if(r.m===1)s+=L(X(i),Y(0),X(i),Y(0)+7,C.axis,1)+T(X(i)+bw*6,H-6,r.y,{a:'middle',c:'m'});
  });
  [nvIdx(2020,12),nvIdx(2021,1)].forEach(function(i){s+=nvOut(i,X,Y)});
  /* la parentesi dei nove mesi: da marzo a dicembre 2020 */
  var i0=nvIdx(2020,3),i1=nvIdx(2020,12),by=34,lt='lockdown, marzo 2020';
  s+='<path d="M'+r1(X(i0)+bw/2)+' '+(by+9)+'V'+by+'H'+r1(X(i1)+bw/2)+'V'+(by+9)+'" fill="none" stroke="'+C.ink+'" stroke-width="1.5"/>';
  s+=T((X(i0)+X(i1)+bw)/2,by-8,'nove mesi',{a:'middle',c:'b'})+T(Math.max(tw(lt,12)+2,X(i0)-4),by+6,lt,{a:'end',c:'m'});
  /* le due frasi sui mesi più bassi */
  function call(i,l1,l2){var x=X(i)+bw/2;s+=T(x,64,l1,{a:'end',c:'b'})+T(x,80,l2,{a:'end',c:'m'})+L(x,86,x,Y(S[i].n)-3,C.ink,1)}
  var iD=nvIdx(2020,12);
  function mn(i){return W<500?nvNome(i).replace(/^(\S{3})\S*/,'$1'):nvNome(i)}
  call(iD,mn(iD)+': '+f0(S[iD].n),NV.dicMin===2020?'il dicembre più vuoto':'nove mesi dopo il lockdown');
  if(NV.min!==iD)call(NV.min,mn(NV.min)+': '+f0(S[NV.min].n),'il mese più vuoto');
  s+='<g id="nv-dyn"></g>';
  box.innerHTML=s+'</svg>';
  $('lg-nm').innerHTML='<span>'+sw(NB[1])+'un mese</span><span>'+sw(NB[4])+'nove mesi dopo il lockdown</span><span><i style="background:none;border:1.5px dashed '+C.ink+'"></i>lo stesso mese un anno prima</span>';
  $('t-nm').textContent='Nove mesi dopo il lockdown a Milano sono nati '+f0(NV.meno)+' bambini in meno';
  var cm=nvIdx(2020,12),mm=S[NV.min],c9=mm.m-9,cy=mm.y;if(c9<=0){c9+=12;cy--}
  $('nt-nm').innerHTML='Dicembre 2020 e gennaio 2021: <b>'+f0(NV.ora)+'</b> nati. Gli stessi due mesi un anno prima: <b>'+f0(NV.prima)+'</b>; un anno dopo: <b>'+f0(NV.dopo)+'</b>. '+
    (NV.dicMin===2020?'Dicembre 2020 ('+f0(S[cm].n)+' nati) è il dicembre più vuoto dei quattro anni':'')+
    (NV.min!==cm?', ma il mese più vuoto di tutti è <b>'+nvNome(NV.min)+'</b> ('+f0(mm.n)+' nati): nove mesi dopo '+MESI[c9-1]+' '+cy+', quando non c’era nessun lockdown':'')+'.';
  $('pp-nm').innerHTML='<p>I nati calano comunque di circa '+f1(NV.calo*100)+' su 100 ogni anno (dal '+NV.Y0+' al '+NV.Y1+'): di quei '+f0(NV.meno)+' nati in meno, circa '+f0(NV.attesi)+' sarebbero mancati lo stesso. Non si può dire quanti siano dovuti al lockdown.</p>'+
    '<p>Dicembre e gennaio sono i due mesi più chiari. Con febbraio 2021 il confronto diventa '+f0(NV.ora3)+' nati contro '+f0(NV.prima3)+' un anno prima: '+f0(NV.prima3-NV.ora3)+' in meno.</p>'+
    '<p>Il grafico si ferma al '+NV.Y1+' per isolare il periodo. Dopo, i nati continuano a scendere: vedi «Il 2026 finora».</p>';
  nvUpd();
}
/* contorno tratteggiato: lo stesso mese un anno prima */
function nvOut(i,X,Y){
  if(i<12)return '';
  var r=NV.S[i],pv=NV.S[i-12].n,x=X(i)+.7,w=Math.max(2,NV.g.bw-1.4),da=' fill="none" stroke="'+C.ink+'" stroke-width="1" stroke-dasharray="2 2"';
  return pv>r.n?'<path d="M'+r1(x)+' '+r1(Y(r.n))+'V'+r1(Y(pv))+'H'+r1(x+w)+'V'+r1(Y(r.n))+'"'+da+'/>':'<path d="M'+r1(x)+' '+r1(Y(pv))+'H'+r1(x+w)+'"'+da+' stroke="#fff"/>';
}
/* il mese scelto: segno sotto la colonna, contorno e pallini del giorno */
function nvUpd(){
  var g=NV.g,S=NV.S,r=S[NV.sel],dyn=document.getElementById('nv-dyn');
  function X(i){return g.L+i*g.bw}function Y(v){return g.yTop+(g.yB-g.yTop)*(1-v/1000)}
  if(dyn){
    var hi=(r.y===2020&&r.m===12)||(r.y===2021&&r.m===1);
    dyn.innerHTML=(hi?'':nvOut(NV.sel,X,Y))+'<rect x="'+r1(X(NV.sel)+.7)+'" y="'+r1(g.yB+3)+'" width="'+r1(Math.max(2,g.bw-1.4))+'" height="4" fill="'+C.ink+'"/>'+
      (hi?'':'<rect x="'+r1(X(NV.sel)+.7)+'" y="'+r1(Y(r.n))+'" width="'+r1(Math.max(2,g.bw-1.4))+'" height="'+r1(Y(0)-Y(r.n))+'" fill="'+NB[3]+'"/>');
  }
  $('nm-sel').value=NV.sel;
  nvDots();
}
function nvDots(){
  var r=NV.S[NV.sel],box=$('ch-nm2'),W=width('ch-nm2'),al=r.n/nvGG(r.y,r.m),pr=NV.sel>=12?NV.S[NV.sel-12]:null;
  var pieni=Math.round(al),pp=pr?Math.round(pr.n/nvGG(pr.y,pr.m)):pieni,dif=pieni-pp,scuri=pieni-(dif>0?dif:0),vuoti=dif<0?-dif:0,chiari=dif>0?dif:0,nd=pieni+vuoti;
  var per=Math.max(8,Math.floor(W/22)),pitch=W/per,rr=pitch*.36,rows=Math.ceil(nd/per),H=rows*pitch+4,s=svgOpen(W,H);
  for(var k=0;k<nd;k++){
    var cx=(k%per)*pitch+pitch/2,cy=Math.floor(k/per)*pitch+pitch/2+2;
    if(k<scuri)s+='<circle cx="'+r1(cx)+'" cy="'+r1(cy)+'" r="'+r1(rr)+'" fill="'+NB[4]+'"/>';
    else if(k<pieni)s+='<circle cx="'+r1(cx)+'" cy="'+r1(cy)+'" r="'+r1(rr-.6)+'" fill="'+NB[1]+'" stroke="'+NB[4]+'" stroke-width="1.2"/>';
    else s+='<circle cx="'+r1(cx)+'" cy="'+r1(cy)+'" r="'+r1(rr-.6)+'" fill="#fff" stroke="'+C.ink+'" stroke-width="1.3" stroke-dasharray="2.5 2"/>';
  }
  box.innerHTML=s+'</svg>';
  $('nm-gg').textContent='In un giorno di '+nvNome(NV.sel)+': '+pieni+' nati'+(pr?(dif<0?', '+(-dif)+' in meno di un anno prima':dif>0?', '+dif+' in più di un anno prima':', come un anno prima'):'');
}

