/* ---------- capitolo nuovo: i fiumi sotto l'asfalto (OpenStreetMap + cronologia con fonti) ---------- */
var FI=null,FI_Y=2026,FI_AP='#4f93cf',FI_V='#8f3f00',FI_N='#F58220',FI_GR='#8a8a8a',FI_NL='#fbd9b8',FI_KY={},FI_KI={};
function fiInit(){
  getJ(DATA+'fiumi_coperti.json').then(function(r){
    FI=r;
    try{
      FI.righe.forEach(function(q){if(!q.km)return;var n=q.a-q.da+1,o=q.ip?FI_KI:FI_KY;for(var y=q.da;y<=q.a;y++)o[y]=(o[y]||0)+q.km/n});
      draw(fiMappa);draw(fiCurva);draw(fiCal);draw(fiStrisce);fiTabelle();fiControlli();fiTesto();
    }catch(e){console.error(e);$('ch-fi-mappa').textContent='Errore nei grafici dei fiumi: '+e.message}
  }).catch(function(e){console.error(e);$('ch-fi-mappa').textContent='Dati dei fiumi non caricati'});
}
function fiSom(o,a,b){var s=0;for(var y=a;y<=b;y++)s+=o[y]||0;return s}
function fiAnni(q){return q.da===q.a?String(q.da):q.da+'-'+q.a}
function fiCol(q){return q.da<1945?FI_V:FI_N}
function fiStato(l,Y){
  if(l.p===-1)return{c:FI_AP,t:'a cielo aperto'};
  if(l.p===-2)return{c:FI_GR,t:'coperto, data non trovata'};
  var r=FI.righe[l.p],c=fiCol(r);
  if(Y<r.da)return{c:FI_AP,t:'ancora a cielo aperto: la copertura comincia nel '+r.da};
  if(r.ip)return{c:c,d:1,t:'coperto dopo il '+r.da+'; l’anno di fine non è scritto (nostra ipotesi: '+r.a+')'};
  if(Y<r.a)return{c:c,d:1,t:'lavori in corso ('+fiAnni(r)+'): l’anno del singolo tratto non è noto'};
  return{c:c,t:'coperto '+fiAnni(r)};
}
function fiTesto(){
  var Y=FI_Y,k=fiSom(FI_KY,1850,Y),ki=fiSom(FI_KI,1850,Y);
  $('fi-y').textContent=Y;
  $('fi-ys').textContent=f1(k+ki)+' km coperti tra i '+f1(FI.tot.datati)+' km datati'+(ki>0?' (compreso il Seveso a nord, ipotesi)':'');
  [].forEach.call(document.querySelectorAll('#fi-salti button'),function(b){b.setAttribute('aria-pressed',String(+b.getAttribute('data-y')===Y))});
}
function fiControlli(){
  var r=$('fi-r');
  r.addEventListener('input',function(){FI_Y=+r.value;fiMappa();fiTesto()});
  $('fi-salti').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;r.value=b.getAttribute('data-y');FI_Y=+r.value;fiMappa();fiTesto()});
}
function fiMappa(){
  var Wp=width('ch-fi-mappa'),sc=Wp/FI.w,Y=FI_Y,A=[],K=[],big={river:1,canal:1},NS='http://www.w3.org/2000/svg';
  FI.linee.forEach(function(l){var s=fiStato(l,Y);(s.c===FI_AP?A:K).push([l,s])});
  function path(x,hit){
    var l=x[0],s=x[1],w=((big[l.w]||l.p>=0)?2.4:1.1)/sc;
    return '<path d="'+l.d+'" stroke="'+s.c+'" stroke-width="'+r1(w)+'"'+(s.d?' stroke-dasharray="'+r1(5/sc)+' '+r1(3/sc)+'"':'')+'/>';
  }
  var s='<g fill="#eef0f3" stroke="#fff" stroke-width="'+r1(1/sc)+'">'+FI.forme.map(function(d){return '<path d="'+d+'" fill-rule="evenodd"/>'}).join('')+'</g>';
  s+='<g fill="none" stroke-linecap="round" stroke-linejoin="round">'+A.concat(K).map(path).join('')+'</g>';
  s+='<g fill="none" stroke="transparent" stroke-width="'+r1(16/sc)+'" stroke-linecap="round">'+A.concat(K).filter(function(x){return x[0].p!==-1||big[x[0].w]}).map(function(x){
    return '<path d="'+x[0].d+'"'+tip('<b>'+esc(x[0].n)+'</b><br>'+x[1].t+'<br>'+f1(x[0].km)+' km in questo tratto')+'/>'}).join('')+'</g>';
  s+='<g id="fi-nomi"></g>';
  $('ch-fi-mappa').innerHTML='<svg width="'+Wp+'" height="'+r1(Wp*FI.h/FI.w)+'" viewBox="0 0 '+FI.w+' '+FI.h+'" aria-hidden="true">'+s+'</svg>';
  // nomi: sul punto di mezzo del tratto più lungo; se due si toccano, si salta il secondo
  var svg=$('ch-fi-mappa').firstChild,NOMI=[['Olona','Olona'],['Seveso','Seveso'],['Naviglio Martesana','Martesana'],['Lambro','Lambro'],['Cavo Redefossi','Redefossi'],['Pudiga','Pudiga'],['Vettabbia','Vettabbia'],['Naviglio Pavese','N. Pavese'],['Naviglio Grande','N. Grande']],placed=[],out='';
  NOMI.forEach(function(nn){
    var L0=FI.linee.filter(function(l){return l.n===nn[0]}).sort(function(a,b){return b.km-a.km})[0];if(!L0)return;
    var pp=document.createElementNS(NS,'path');pp.setAttribute('d',L0.d);svg.appendChild(pp);var q=pp.getPointAtLength(pp.getTotalLength()/2);svg.removeChild(pp);
    var w=tw(nn[1],13,true)/sc,h=15/sc,end=q.x>FI.w*0.68,x0=end?q.x-6/sc-w:q.x+6/sc,y0=q.y-h/2;
    if(x0<2/sc)x0=2/sc;if(x0+w>FI.w-2/sc)x0=FI.w-2/sc-w;
    if(placed.some(function(b){return x0<b[2]+4/sc&&b[0]<x0+w+4/sc&&y0<b[3]&&b[1]<y0+h}))return;
    placed.push([x0,y0,x0+w,y0+h]);
    out+='<text x="'+r1(x0)+'" y="'+r1(q.y+4.5/sc)+'" font-size="'+r1(13/sc)+'" font-weight="700">'+nn[1]+'</text>';
  });
  $('fi-nomi').innerHTML=out;
}
function fiCurva(){
  var W=width('ch-fi-curva'),mob=W<500,H=mob?280:300,m={l:34,r:16,t:30,b:28},pw=W-m.l-m.r,ph=H-m.t-m.b,y0=1850,y1=2000,mx=35,s='';
  var X=function(y){return m.l+(y-y0)/(y1-y0)*pw},Yv=function(v){return m.t+ph-v/mx*ph};
  function cum(o,Y){return fiSom(o,y0,Y)}
  // le due fasi
  [[1929,1939],[1950,1971]].forEach(function(b){s+='<rect x="'+r1(X(b[0]))+'" y="'+m.t+'" width="'+r1(X(b[1]+1)-X(b[0]))+'" height="'+ph+'" fill="#eef2f7"/>'});
  s+=T(X(1940),m.t-10,'1929-39',{a:'end',c:'m'})+T(X(1950),m.t-10,'1950-71',{a:'start',c:'m'});
  [0,10,20,30].forEach(function(v){s+=L(m.l,Yv(v),W-m.r,Yv(v),v?C.grid:C.ink,v?1:1.4)+T(m.l-6,Yv(v)+4,v,{a:'end',c:'m'})});
  s+=T(m.l-30,m.t-10,'km',{c:'m'});
  [1850,1900,1950,2000].forEach(function(a){s+=T(X(a),H-8,a,{a:a===1850?'start':a===2000?'end':'middle',c:'m'})});
  var P1='',P2='',c1=0,c2=0;
  for(var y=y0;y<=y1;y++){c1+=FI_KY[y]||0;c2+=(FI_KY[y]||0)+(FI_KI[y]||0);P1+=(y===y0?'M':'L')+r1(X(y+1))+' '+r1(Yv(c1));P2+=(y===y0?'M':'L')+r1(X(y+1))+' '+r1(Yv(c2))}
  s+='<path d="'+P1+'L'+r1(X(y1+1))+' '+r1(Yv(0))+'L'+r1(X(y0))+' '+r1(Yv(0))+'Z" fill="'+FI_N+'" fill-opacity=".14"/>';
  s+='<path d="'+P2+'" fill="none" stroke="'+FI_N+'" stroke-width="2" stroke-dasharray="5 4" stroke-linejoin="round"/>';
  s+='<path d="'+P1+'" fill="none" stroke="'+FI_N+'" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>';
  var a39=cum(FI_KY,1939)+cum(FI_KI,1939),b71=fiSom(FI_KY,1950,1971),b71i=fiSom(FI_KI,1950,1971);
  s+=T(X(1929)-6,Yv(a39)-8,f0(a39)+' km',{a:'end',c:'b'});
  var yy=Yv(cum(FI_KY,1961))+4;
  s+=T(X(1962),yy+14,'+'+f0(b71)+' km',{c:'b'})+T(X(1962),yy+30,'fino a +'+f0(b71+b71i),{c:'m'});
  var t1=cum(FI_KY,2000),t2=t1+cum(FI_KI,2000);
  s+='<circle cx="'+r1(X(2001))+'" cy="'+r1(Yv(t2))+'" r="4" fill="#fff" stroke="'+FI_N+'" stroke-width="2"/><circle cx="'+r1(X(2001))+'" cy="'+r1(Yv(t1))+'" r="4.5" fill="'+FI_N+'" stroke="#fff" stroke-width="2"/>';
  s+=T(X(2001)-4,Yv(t2)-10,f1(t2)+' km',{a:'end',c:'b'})+T(X(2001)-4,Yv(t1)+20,f1(t1)+' km',{a:'end',c:'b'});
  // tocco: una colonna ogni 5 anni
  for(var a=y0;a<=y1;a+=5){
    var u=a+4,k1=cum(FI_KY,u),k2=k1+cum(FI_KI,u);
    s+='<rect x="'+r1(X(a))+'" y="'+m.t+'" width="'+r1(X(a+5)-X(a))+'" height="'+ph+'" fill="transparent"'+tip('<b>fino al '+u+'</b><br>'+f1(k1)+' km coperti'+(k2-k1>0.05?'<br>'+f1(k2)+' km con il Seveso a nord (ipotesi)':'')+'<br>nel '+a+'-'+u+': '+f1(k1-cum(FI_KY,a-1)+(cum(FI_KI,u)-cum(FI_KI,a-1)))+' km')+'/>';
  }
  $('ch-fi-curva').innerHTML=svgOpen(W,H)+s+'</svg>';
}
function fiCal(){
  var W=width('ch-fi-cal'),R=FI.righe.slice().sort(function(a,b){return a.da-b.da||a.a-b.a}),rh=48,t=22,y0=1850,y1=2005,l=2,r=6,H=t+R.length*rh+4,s='';
  var X=function(y){return l+(y-y0)/(y1-y0)*(W-l-r)};
  var corto=function(c){return c.indexOf('Naviglio di San Marco')===0?'San Marco, Vallone, Martesana interna':c.indexOf('Naviglio Morto')===0?'Naviglio Morto e San Gerolamo':c};
  [1850,1900,1950,2000].forEach(function(y){s+=L(X(y),t-4,X(y),H-2,C.grid,1)+T(X(y),t-9,y,{a:y===1850?'start':y===2000?'end':'middle',c:'m'})});
  R.forEach(function(q,k){
    var y=t+k*rh,a=X(q.da),z=Math.max(X(q.a+1),a+4),hb=q.km?Math.max(6,Math.min(14,q.km*1.6)):8,c=fiCol(q);
    var info=fiAnni(q)+' · '+q.tipo+(q.km?' · '+f1(q.km)+' km':''),iw=tw(info,12.5),dx=z+7,an='start';
    if(dx+iw>W-4){dx=a-7;an='end'}
    if(an==='end'&&dx-iw<2){dx=2;an='start';}
    var tp=tip('<b>'+esc(q.corso)+'</b><br>'+esc(q.tratto)+'<br>'+info+(q.ip?'<br>l’anno di fine è un’ipotesi':'')+'<br>Fonte: '+esc(q.fonte));
    s+=T(l,y+14,esc(corto(q.corso)),{c:'b'});
    s+='<text x="'+r1(dx)+'" y="'+(y+34)+'"'+(an==='end'?' text-anchor="end"':'')+' font-size="12.5">'+info+(q.ip?' (ipotesi)':'')+'</text>';
    var by=y+31-hb/2;
    if(q.ip)s+='<rect x="'+r1(a)+'" y="'+r1(by)+'" width="'+r1(z-a)+'" height="'+hb+'" rx="2" fill="'+FI_NL+'" stroke="'+c+'" stroke-width="1.5" stroke-dasharray="4 3"/>';
    else if(q.km)s+='<rect x="'+r1(a)+'" y="'+r1(by)+'" width="'+r1(z-a)+'" height="'+hb+'" rx="2" fill="'+c+'"/>';
    else s+='<rect x="'+r1(a)+'" y="'+r1(y+27)+'" width="'+r1(z-a)+'" height="8" rx="2" fill="#fff" stroke="'+C.axis+'" stroke-width="1.5"/>';
    s+='<rect x="0" y="'+y+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tp+'/>';
  });
  $('ch-fi-cal').innerHTML=svgOpen(W,H)+s+'</svg>';
}
function fiBarre(){
  var B=FI.barre.map(function(b){var t=0,c=0;b.parti.forEach(function(x){t+=x.km;if(x.p!==-1)c+=x.km});return {n:b.n,parti:b.parti,t:t,c:c}});
  B.sort(function(a,b){return b.c/b.t-a.c/a.t||b.t-a.t});return B;
}
function fiSeg(x){
  if(x.p===-1)return{c:FI_AP,t:'a cielo aperto'};
  if(x.p===-2)return{c:FI_GR,t:'coperto, data non trovata'};
  var r=FI.righe[x.p];return{c:r.ip?FI_NL:fiCol(r),b:r.ip,t:'coperto '+fiAnni(r)+(r.ip?' (anno di fine ipotizzato)':'')};
}
function fiQuando(b){
  var q=b.parti.filter(function(x){return x.km>=0.05}).slice().sort(function(x,y){var k=function(z){return z.p===-1?999:z.p===-2?998:z.p};return k(x)-k(y)});
  var txt=q.filter(function(x){return x.p>=0}).map(function(x){return fiAnni(FI.righe[x.p])+': '+f1(x.km)+' km'+(FI.righe[x.p].ip?' (ipotesi)':'')}).join(' · ');
  var nd=q.filter(function(x){return x.p===-2}).reduce(function(s,x){return s+x.km},0);
  if(nd>=0.05)txt+=(txt?' · ':'')+'senza data: '+f1(nd)+' km';
  return {q:q,txt:txt||'tutto a cielo aperto'};
}
function fiStrisce(){
  var mx=10,h='';
  fiBarre().forEach(function(b){
    var w=fiQuando(b),seg=w.q.map(function(x){var g=fiSeg(x);return '<div style="width:'+(x.km/mx*100)+'%;background:'+g.c+(g.b?';box-shadow:inset 0 0 0 1.5px '+FI_N:'')+'"'+tip('<b>'+esc(b.n)+'</b><br>'+g.t+'<br>'+f1(x.km)+' km')+'></div>'}).join('');
    h+='<div class="fi-f"><div class="fi-t"><b>'+esc(b.n)+'</b><span>'+f0(100*b.c/b.t)+'% coperto · '+f1(b.t)+' km</span></div><div class="fi-s">'+seg+'</div><div class="fi-q">'+w.txt+'</div></div>';
  });
  h+='<div class="fi-sc"><span>0</span><span>5 km</span><span>10 km</span></div>';
  $('ch-fi-fiumi').innerHTML=h;
}
function fiTabelle(){
  var rows=[1928,1940,1955,1972,2026].map(function(y){var k=fiSom(FI_KY,1850,y),ki=fiSom(FI_KI,1850,y);return '<tr><td>'+(y===2026?'oggi':y)+'</td><td>'+f1(k+ki)+'</td><td>'+f1(ki)+'</td></tr>'});
  $('tab-fi-mappa').innerHTML='<tr><th>Anno</th><th>km datati coperti</th><th>di cui Seveso a nord (ipotesi)</th></tr>'+rows.join('');
  var R=FI.righe.slice().sort(function(a,b){return a.da-b.da||a.a-b.a});
  $('tab-fi-cal').innerHTML='<tr><th>Anni</th><th>Corso e tratto</th><th>km</th></tr>'+R.map(function(q){return '<tr><td class="nm">'+fiAnni(q)+'</td><td class="tx"><b>'+esc(q.corso)+'</b>, '+esc(q.tratto)+' ('+q.tipo+(q.ip?'; fine ipotizzata':'')+')</td><td>'+(q.km?f1(q.km):'n.d.')+'</td></tr>'}).join('');
  $('tab-fi-fiumi').innerHTML='<tr><th>Corso d’acqua</th><th>km in città</th><th>coperti</th><th>%</th></tr>'+fiBarre().map(function(b){var w=fiQuando(b);return '<tr><td class="nm">'+esc(b.n)+'</td><td>'+f1(b.t)+'</td><td>'+f1(b.c)+'</td><td>'+f0(100*b.c/b.t)+'</td></tr><tr><td class="tx" colspan="4" style="color:#5f6673;font-size:.82rem">'+w.txt+'</td></tr>'}).join('');
}

