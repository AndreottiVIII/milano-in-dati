/* ---------- 1. anni: una colonna per anno, medaglie d'oro in blu scuro, gradino con la media di ogni decennio ---------- */
function annoTip(a){
  var x=AN.anni[a-1946],o=x.cat[0]+x.cat[1]+x.cat[2],h='<b>'+a+'</b> · '+pl(x.tot,'benemerenza','benemerenze')+'<br>';
  STACK.slice().reverse().forEach(function(i){if(x.cat[i])h+=CATN[i]+': '+x.cat[i]+'<br>'});
  h+='Medaglie d’oro in tutto: '+o+'<br>Enti '+x.enti+' · alla memoria '+x.mem;
  if(x.parz)h+='<br>Elenco incompleto in quest’anno (colonna chiara)';
  return h;
}
function anni(){
  var S=AN.anni,W=width('ch-anni'),l=28,r=6,top=34,ph=230,base=top+ph,H=base+30,pw=W-l-r,n=S.length,cw=pw/n,mx=150;
  var X=function(a){return l+(a-1946)*cw},Y=function(v){return base-v/mx*ph};
  var s=svgOpen(W,H);
  [0,50,100,150].forEach(function(v){s+=L(l,Y(v),W-r,Y(v),v===0?C.ink:C.grid,v===0?1.5:1)+T(l-5,Y(v)+4,v,{a:'end',c:'m'})});
  s+=T(l,16,'benemerenze all’anno',{c:'m'});
  S.forEach(function(x){var o=x.cat[0]+x.cat[1]+x.cat[2],xx=X(x.a)+.3,bw=Math.max(1,cw-.6);
    s+='<rect x="'+r1(xx)+'" y="'+r1(Y(x.tot))+'" width="'+r1(bw)+'" height="'+r1(base-Y(x.tot))+'" fill="'+(x.parz?'#cfe2f3':'#8fbbe3')+'"/>'
      +'<rect x="'+r1(xx)+'" y="'+r1(Y(o))+'" width="'+r1(bw)+'" height="'+r1(base-Y(o))+'" fill="'+(x.parz?'#8fbbe3':'#0b3a6f')+'"/>'});
  /* il gradino: media di ogni decennio, senza gli anni con l'elenco incompleto */
  var dec=[];
  for(var d=1940;d<2030;d+=10){var v=S.filter(function(x){return x.a>=d&&x.a<d+10&&!x.parz}).map(function(x){return x.tot});
    if(v.length)dec.push({d:d,m:v.reduce(function(p,q){return p+q},0)/v.length,a0:Math.max(1946,d),a1:Math.min(2026,d+9)})}
  dec.forEach(function(q){s+=L(X(q.a0),Y(q.m),X(q.a1)+cw,Y(q.m),C.ink,2.6)});
  var d5=dec.filter(function(q){return q.d===1950})[0];
  s+=T(X(1960),Y(d5.m)-30,'anni ’50: '+f0(d5.m),{c:'halo'})+L(X(1961),Y(d5.m)-26,X(1957),Y(d5.m)-3,C.ink,1);
  var pk=S.filter(function(x){return x.tot===RP.picco})[0];
  s+=T(X(pk.a)+cw+3,Y(pk.tot)+10,pk.a+': '+pk.tot,{c:'halo'});
  var z=last(S);
  s+=T(W-r,Y(z.tot)-34,'2026: '+z.tot,{a:'end',c:'halo'})+L(X(2026)+cw/2,Y(z.tot)-30,X(2026)+cw/2,Y(z.tot)-3,C.ink,1);
  [[1946,'start'],[1970,'middle'],[1990,'middle'],[2010,'middle'],[2026,'end']].forEach(function(p){s+=T(X(p[0])+cw/2,base+17,p[0],{a:p[1],c:'m'})});
  s+=L(0,top,0,base,C.ink,1.5,' class="ygl" visibility="hidden"');
  s+='<rect x="'+l+'" y="'+top+'" width="'+pw+'" height="'+(ph+22)+'" fill="transparent" data-yr="1" data-x0="'+l+'" data-x1="'+(l+pw)+'"/>';
  $('ch-anni').innerHTML=s+'</svg>';
  /* testi: tutti i numeri sono calcolati qui, dai dati */
  var m=function(a,b){var v=S.filter(function(x){return x.a>=a&&x.a<=b&&!x.parz}).map(function(x){return x.tot});return v.reduce(function(p,q){return p+q},0)/v.length};
  var oro=S.reduce(function(p,x){return p+x.cat[0]+x.cat[1]+x.cat[2]},0),tot=S.reduce(function(p,x){return p+x.tot},0);
  var late=dec.filter(function(q){return q.d>1950}),lmx=Math.max.apply(null,late.map(function(q){return q.m})),lmn=late.reduce(function(a,b){return b.m<a.m?b:a});
  $('t-anni').textContent='Negli anni Cinquanta e Sessanta gli Ambrogini erano in media '+f0(m(1950,1969))+' l’anno, con un massimo di '+RP.picco+' nel '+RP.anno_picco+'. Dal 2016 sono circa '+f0(m(2016,2026));
  $('lg-anni').innerHTML='<span><i style="background:#0b3a6f"></i>medaglie d’oro, anche alla memoria</span><span><i style="background:#8fbbe3"></i>attestati e altre benemerenze</span><span><i class="ln" style="--c:'+C.ink+'"></i>media del decennio</span><span><i style="background:#cfe2f3"></i>anni con l’elenco incompleto</span>';
  $('nn-anni').innerHTML='In '+(S.length)+' anni le benemerenze sono state <b>'+f0(tot)+'</b>, di cui <b>'+f0(oro)+'</b> medaglie d’oro. Dopo gli anni Cinquanta nessun decennio arriva in media a '+f0(Math.ceil(lmx/10)*10)+'; il più basso sono gli anni '+(lmn.d===2020?'Venti':lmn.d)+' ('+f0(lmn.m)+'). I numeri cambiano anche per le regole: fino al 1998 c’era la medaglia d’argento, dal 2015 gli attestati sono al massimo 20.';
}

