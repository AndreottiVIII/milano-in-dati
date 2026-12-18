/* ---------- 2. cambi 2019-2026: uno sciame, un pallino per quartiere ---------- */
var CAMBI_FOCUS=false;
function cambi(){
  var K=D.cambi,F=D.fresh,rows=K.rows,mil=100*(K.n_2026/K.n_2019-1);
  var Q=rows.map(function(r){return{id:r[0],n:tc(r[1]).replace(/ - /g,' · '),a:r[2],b:r[3],v:r[4]}});
  var su=Q.filter(function(q){return q.v>0}).length,giu=Q.filter(function(q){return q.v<0}).length,fer=Q.length-su-giu;
  var cs=C.m4,cg=C.ora,cf='#9aa1ad';
  $('lg-cambi').innerHTML='<span><i class="dot" style="background:'+cs+'"></i>crescono ('+su+')</span><span><i class="dot" style="background:'+cg+'"></i>calano ('+giu+')</span><span><i class="dot" style="background:'+cf+'"></i>fermi ('+fer+')</span><span><i style="background:'+C.mi+';width:3px;height:14px;border-radius:0"></i>tutta Milano</span>';
  var W=width('ch-cambi'),l=20,r=14,cy=W<500?92:86,H=cy*2+14,R=W<500?5:6;
  function X(v){return l+(v+10)/37*(W-l-r)}
  var s=svgOpen(W,H);
  [-10,0,10,20].forEach(function(v){s+=L(X(v),18,X(v),H-22,v===0?C.axis:C.grid,1)+T(X(v),H-6,(v>0?'+':v<0?'−':'')+Math.abs(v)+'%',{a:'middle',c:'m'})});
  var pts=Q.slice().sort(function(a,b){return a.v-b.v}),fatti=[];
  pts.forEach(function(p){var x=X(p.v),k=0,y=cy;for(;;){y=cy+(k%2?1:-1)*Math.ceil(k/2)*(R*2+0.8);if(!fatti.some(function(q){return Math.hypot(q.x-x,q.y-y)<R*2+0.6}))break;k++}fatti.push({x:x,y:y,p:p})});
  var xm=X(mil);
  s+=L(xm,16,xm,H-22,C.mi,3)+T(xm+5,26,'Milano '+sg(mil,1)+'%',{c:'halo',st:'font-size:13px;font-weight:800'});
  fatti.forEach(function(f){var p=f.p,c=p.v>0?cs:p.v<0?cg:cf;
    s+='<g class="sw" tabindex="0" role="img" aria-label="'+esc(p.n+': '+sg(p.v,1)+'% dal 2019, da '+f0(p.a)+' a '+f0(p.b)+' pratiche')+'"'+tip('<b>'+esc(p.n)+'</b><br>'+sg(p.v,1)+'% dal 2019<br>'+f0(p.a)+' → '+f0(p.b)+' pratiche')+'><circle cx="'+r1(f.x)+'" cy="'+r1(f.y)+'" r="'+R+'" fill="'+c+'" stroke="#fff" stroke-width="1.5"/><circle cx="'+r1(f.x)+'" cy="'+r1(f.y)+'" r="12" fill="transparent"/></g>'});
  /* i capi, scritti: due in alto a destra, due in basso a sinistra, con un filo */
  function nomina(id,dy,an,nm){var f=fatti.filter(function(f){return f.p.id===id})[0],y=f.y+dy;
    s+=L(f.x,f.y+(dy<0?-R:R),f.x,y+(dy<0?4:-12),C.mut,1)+T(f.x+(an==='end'?4:-4),y,(nm||f.p.n.split(' · ')[0])+' '+sg(f.p.v,1)+'%',{a:an,c:'halo',st:'font-size:12px;font-weight:600'})}
  var top=pts[pts.length-1],bot=pts[0],nolo=Q.filter(function(q){return q.id===20})[0],mac=Q.filter(function(q){return q.id===12})[0];
  nomina(top.id,-32,'end');nomina(nolo.id,44,'end','NoLo');nomina(bot.id,44,'start');nomina(mac.id,-44,'start');
  $('ch-cambi').innerHTML=s+'</svg>';
  $('ch-cambi').setAttribute('aria-label','Sciame: un pallino per ognuno dei '+Q.length+' quartieri, posto sulla sua variazione dei locali dal 2019 al 2026');
  if(!CAMBI_FOCUS){CAMBI_FOCUS=true;
    $('ch-cambi').addEventListener('focusin',function(e){var g=e.target.closest&&e.target.closest('[data-t]');if(!g)return;var b=g.getBoundingClientRect();showTip({pageX:b.left+b.width/2+window.scrollX,pageY:b.top+window.scrollY},g)});
    $('ch-cambi').addEventListener('focusout',function(){TIP.style.display='none'})}
  $('t-cambi').textContent='In sette anni il registro cresce del '+f1(mil)+'%: sale in '+su+' quartieri su '+Q.length+', cala in '+giu+'; '+top.n.split(' · ')[0]+' '+sg(top.v,0)+'%';
  $('nn-cambi').innerHTML='<b>Per lo più sono cambi di gestione, non locali che aprono e chiudono.</b> Il '+f0(F.reg_nuovi_stesso_indirizzo_pct)+'% dei codici nuovi sta a un indirizzo che c’era già nel 2019. Contando gli indirizzi, ne sono spariti '+f0(F.reg_indirizzi_spariti)+' e comparsi '+f0(F.reg_indirizzi_nuovi)+'. Il registro non ha date di apertura o chiusura. Dove due cose vanno insieme non vuol dire che una causi l’altra.';
  $('tab-cambi').innerHTML='<thead><tr><th>Quartiere</th><th>Pratiche 2019</th><th>2026</th><th>Variazione</th></tr></thead><tbody>'+Q.map(function(q){return '<tr><td>'+esc(q.n)+'</td><td>'+f0(q.a)+'</td><td>'+f0(q.b)+'</td><td>'+sg(q.v,1)+'%</td></tr>'}).join('')+'<tr><td><b>Tutta Milano</b></td><td>'+f0(K.n_2019)+'</td><td>'+f0(K.n_2026)+'</td><td>'+sg(mil,1)+'%</td></tr></tbody>';
}

