/* ---------- l'ombra delle torri sui giardini ---------- */
var OM={cal:null,map:null,g:'dic',h:10,park:'Isola Pepe Verde',gsel:null,csel:null,start:false};
var MESI=['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre'];
var MS3=['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'];
var GN={mar:'21 marzo',giu:'21 giugno',dic:'21 dicembre'};
var PN={'Isola Pepe Verde':'il giardino Isola Pepe Verde','Biblioteca degli Alberi':'la Biblioteca degli Alberi','Parco di CityLife':'il parco di CityLife'};
var OMC=['#8fbbe3','#4f93cf','#1d64a8','#0b3a6f'];
var LB={'BAM':{y:'giu',a:'middle'},'Isola Pepe Verde':{y:'su',a:'end'},'Fondazione Catella':{y:'su',a:'start'},'Mendel':{y:'su',a:'start'},'piazza della Repubblica':{y:'giu',a:'middle'}};
function p2(n){return (n<10?'0':'')+n}
function omOra(x){var h=Math.floor(x+1e-9),m=Math.round((x-h)*60);return h+':'+p2(m)}
function omData(d){var t=new Date(2026,0,1+d);return t.getDate()+' '+MESI[t.getMonth()]}
function omMezz(nome){ /* media da ottobre a marzo alle 12 (ora dell'orologio): ombra oggi e senza le parti >= 60 m */
  var P=OM.cal.parchi[nome],j=OM.cal.ore.indexOf(12),n=0,a=0,b=0,k=0;
  P.giorni.forEach(function(g,d){if(d<90||d>=273){n++;a+=g[0][j];b+=g[1][j];if(g[0][j]-g[1][j]>=50)k++}});
  return {oggi:a/n,senza:b/n,giorni50:k,n:n};
}
function omCarica(){
  if(OM.start)return;OM.start=true;
  Promise.all([getJ(DATA+'ombre_mappa.json'),getJ(DATA+'ombre_calendario.json')]).then(function(r){OM.map=r[0];OM.cal=r[1];omInit()}).catch(function(e){$('om-mappa').innerHTML='<p class="note">Dati non caricati: '+esc(e.message)+'</p>'});
}
function ombre(){
  document.querySelectorAll('#om-giorno button').forEach(function(b){b.addEventListener('click',function(){
    OM.g=b.getAttribute('data-g');document.querySelectorAll('#om-giorno button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});omAgg()})});
  $('om-ora').addEventListener('input',function(e){OM.h=+e.target.value;omAgg()});
  document.querySelectorAll('#om-park button').forEach(function(b){b.addEventListener('click',function(){
    OM.park=b.getAttribute('data-p');OM.csel=null;document.querySelectorAll('#om-park button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});omCalTutto()})});
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){if(es[0].isIntersecting){io.disconnect();omCarica()}},{rootMargin:'900px'});io.observe($('om-mappa'))}else omCarica();
}
function omInit(){
  var T=OM.map.tempi,q=T['dic_10'].q['Isola Pepe Verde'];
  $('t-om-mappa').textContent='Alle 10 del 21 dicembre il giardino di Isola Pepe Verde è all\u2019ombra al '+q[0]+'%; senza le torri sarebbe al '+q[1]+'%';
  var w=$('om-mappa');
  w.innerHTML='<img id="om-b" src="'+DATA+'ombre/ombra_base.png" alt="Mappa di 2 per 2 chilometri tra Garibaldi, Isola e piazza della Repubblica: in grigio gli edifici" width="400" height="400"><img id="om-o" src="" alt="" width="400" height="400" style="display:none"><svg id="om-s" aria-hidden="false" role="group" aria-label="Giardini: tocca per i numeri"></svg>';
  draw(omSvg);omAgg();
  omCalTutto();draw(omCalDisegna);
  omTabelle();
}
function omSvg(){
  var N=OM.map.n,k=N/Math.max(300,$('om-mappa').clientWidth),s=$('om-s');if(!s)return;
  s.setAttribute('viewBox','0 0 '+N+' '+N);var h='';
  Object.keys(OM.map.giardini).forEach(function(nome){
    var polys=OM.map.giardini[nome],all=[];polys.forEach(function(p){all=all.concat(p)});
    var xs=all.map(function(q){return q[0]}),ys=all.map(function(q){return q[1]});
    var mnx=Math.min.apply(null,xs),mxx=Math.max.apply(null,xs),mny=Math.min.apply(null,ys),mxy=Math.max.apply(null,ys),L=LB[nome]||{y:'giu',a:'middle'};
    var x=L.a==='middle'?(mnx+mxx)/2:(L.a==='end'?mnx-5*k:mnx),y=L.a==='end'?(mny+mxy)/2+4*k:(L.y==='su'?mny-5*k:mxy+14*k);
    h+='<g data-g="'+esc(nome)+'" tabindex="0" role="button" aria-label="'+esc(nome)+'" style="cursor:pointer">';
    polys.forEach(function(p){h+='<polygon points="'+p.map(function(q){return q.join(',')}).join(' ')+'" fill="rgba(255,255,255,.01)" stroke="#00A651" stroke-width="'+(nome===OM.gsel?3.6:2.2)*k+'"/>'});
    h+='<text x="'+x+'" y="'+y+'" text-anchor="'+L.a+'" style="font-size:'+12*k+'px;font-weight:700;fill:#006b34;paint-order:stroke;stroke:#fff;stroke-width:'+3*k+'px;stroke-linejoin:round">'+esc(nome)+'</text></g>';
  });
  s.innerHTML=h;
  s.querySelectorAll('g[data-g]').forEach(function(g){
    var f=function(){OM.gsel=g.getAttribute('data-g');omSvg();omAgg()};
    g.addEventListener('click',f);g.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();f()}});
  });
}
function omAgg(){
  var T=OM.map.tempi,key=OM.g+'_'+p2(OM.h),t=T[key],o=$('om-o'),qq=$('om-q'),sel=$('om-sel');
  $('om-hh').textContent=OM.h+':00';
  if(!t){o.style.display='none';qq.innerHTML='<div style="--c:var(--axis);grid-column:1/-1"><span>Il '+GN[OM.g]+' alle '+OM.h+':00 il sole è già tramontato o troppo basso: non c\u2019è ombra da mostrare.</span></div>';sel.hidden=true;return}
  o.style.display='block';o.src=DATA+'ombre/ombra_'+key+'.png';
  var c=function(n,lab){var q=t.q[n];return q?'<div style="--c:var(--ora)"><b>'+q[0]+'%</b><span>'+lab+' all\u2019ombra. Senza le torri: '+q[1]+'%</span></div>':''};
  qq.innerHTML=c('BAM','Biblioteca degli Alberi')+c('Isola Pepe Verde','Isola Pepe Verde');
  if(OM.gsel&&t.q[OM.gsel]){var q=t.q[OM.gsel];sel.hidden=false;sel.innerHTML='<b>'+esc(OM.gsel)+'</b>: il '+GN[OM.g]+' alle '+OM.h+':00 è all\u2019ombra al '+q[0]+'%; senza le torri sarebbe al '+q[1]+'%.'}
  else if(OM.gsel){sel.hidden=false;sel.innerHTML='<b>'+esc(OM.gsel)+'</b>: nessun dato a quest\u2019ora.'}else sel.hidden=true;
}
function omCalTutto(){
  var P=OM.cal.parchi[OM.park],m=omMezz(OM.park);
  $('t-om-cal').textContent='Da ottobre a marzo, a mezzogiorno, '+PN[OM.park]+' è all\u2019ombra per il '+Math.round(m.oggi)+'%; senza le torri sarebbe il '+Math.round(m.senza)+'%';
  $('om-cal-q').innerHTML=
    '<div style="--c:var(--ora)"><b>'+f0(P.perse)+' ore</b><span>di sole tolte dalle torri in un anno, su '+f0(P.sole_senza)+' possibili</span></div>'+
    '<div style="--c:var(--m4)"><b>'+Math.round(m.oggi)+'%</b><span>del giardino all\u2019ombra alle 12, da ottobre a marzo. Senza le torri: '+Math.round(m.senza)+'%</span></div>'+
    '<div style="--c:var(--m5)"><b>'+m.giorni50+' giorni</b><span>su '+m.n+' (ottobre-marzo) in cui a mezzogiorno le torri tolgono il sole a più di metà del giardino</span></div>'+
    '<div style="--c:var(--axis)"><b>'+(P.ettari<1?String(P.ettari).replace('.',','):f1(P.ettari))+' ha</b><span>la superficie del giardino (un ettaro sono 10.000 m²)</span></div>';
  $('om-cal-sel').innerHTML='Tocca il calendario per leggere un giorno e un\u2019ora.';
  omCalDisegna();
}
function omCalDisegna(){
  var host=$('om-cal');if(!host||!OM.cal)return;
  var G=OM.cal.parchi[OM.park].giorni,ore=OM.cal.ore,n=ore.length,W=Math.max(300,Math.floor(host.clientWidth)),l=36,r=2,t=22,rh=W<500?1.6:1.5,H=Math.round(t+365*rh+20),cw=(W-l-r)/n;
  var cv=host.querySelector('canvas');if(!cv){cv=document.createElement('canvas');cv.setAttribute('role','img');cv.setAttribute('aria-label','Calendario del 2026: per ogni giorno e ogni quarto d\u2019ora, quanta parte del giardino è all\u2019ombra per colpa delle torri. La tabella dei dati sotto riporta i valori mese per mese.');host.appendChild(cv);
    var rd=function(e){var b=cv.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top,j=Math.floor((x-OM.l)/OM.cw),d=Math.floor((y-OM.t)/OM.rh);if(j<0||j>=OM.n||d<0||d>=365)return;OM.csel={d:d,j:j};omCalDisegna();omCalLeggi()};
    cv.addEventListener('click',rd);cv.addEventListener('pointermove',function(e){if(e.pointerType==='mouse')rd(e)})}
  OM.l=l;OM.t=t;OM.rh=rh;OM.cw=cw;OM.n=n;
  var dpr=window.devicePixelRatio||1;cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr);cv.style.height=H+'px';
  var x=cv.getContext('2d');x.setTransform(dpr,0,0,dpr,0,0);x.clearRect(0,0,W,H);x.fillStyle='#fff';x.fillRect(0,0,W,H);
  G.forEach(function(g,d){for(var j=0;j<n;j++){var a=g[0][j],b=g[1][j],col;
    if(a<0)col='#e6e8ec';else{var v=a-b;if(v<3)continue;col=OMC[Math.min(3,Math.floor(v/25))]}
    x.fillStyle=col;x.fillRect(l+j*cw,t+d*rh,cw+.6,rh+.4)}});
  x.font='12px system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif';x.fillStyle='#5f6673';x.textAlign='right';
  var gg=[0,31,59,90,120,151,181,212,243,273,304,334,365];
  for(var m=0;m<12;m++){x.strokeStyle=m?'#e6e8ec':'#9aa1ad';x.lineWidth=.8;x.beginPath();x.moveTo(l-3,t+gg[m]*rh);x.lineTo(W-r,t+gg[m]*rh);x.stroke();
    x.fillText(MS3[m],l-5,t+(gg[m]+gg[m+1])/2*rh+4)}
  x.textAlign='center';
  [6,9,12,15,18,21].forEach(function(h){var j=ore.indexOf(h);if(j<0)return;x.strokeStyle='#9aa1ad';x.lineWidth=.6;x.beginPath();x.moveTo(l+j*cw,t-4);x.lineTo(l+j*cw,t+365*rh);x.stroke();x.fillStyle='#5f6673';x.fillText(h,l+j*cw,t-8)});
  x.textAlign='right';x.fillStyle='#5f6673';x.fillText('ora del giorno \u2192',W-r,t+365*rh+15);
  if(OM.csel){var cx=l+(OM.csel.j+.5)*cw,cy=t+(OM.csel.d+.5)*rh;x.strokeStyle='#0b0d12';x.lineWidth=1.2;x.beginPath();x.moveTo(cx,t);x.lineTo(cx,t+365*rh);x.moveTo(l,cy);x.lineTo(W-r,cy);x.stroke();x.fillStyle='#E30613';x.beginPath();x.arc(cx,cy,3.5,0,6.3);x.fill()}
}
function omCalLeggi(){
  var s=OM.csel,g=OM.cal.parchi[OM.park].giorni[s.d],a=g[0][s.j],b=g[1][s.j],o=OM.cal.ore[s.j],el=$('om-cal-sel');
  if(a<0)el.innerHTML='<b>'+omData(s.d)+', '+omOra(o)+'</b>: è notte.';
  else el.innerHTML='<b>'+omData(s.d)+' alle '+omOra(o)+'</b>: il '+a+'% del giardino è all\u2019ombra; senza le torri sarebbe il '+b+'%. Le torri aggiungono '+(a-b)+' punti.';
}
function omTabelle(){
  var T=OM.map.tempi,h='<div class="tbw"><table class="tb"><thead><tr><th rowspan="2">Giorno e ora</th><th colspan="2">Biblioteca degli Alberi</th><th colspan="2">Isola Pepe Verde</th></tr><tr><th>con le torri</th><th>senza</th><th>con le torri</th><th>senza</th></tr></thead><tbody>';
  ['mar','giu','dic'].forEach(function(g){for(var o=8;o<=18;o++){var t=T[g+'_'+p2(o)];if(!t)continue;var a=t.q['BAM'],b=t.q['Isola Pepe Verde'];h+='<tr><td>'+GN[g]+', '+o+':00</td><td>'+a[0]+'%</td><td>'+a[1]+'%</td><td>'+b[0]+'%</td><td>'+b[1]+'%</td></tr>'}});
  $('om-tab1').innerHTML='<p>Quota del giardino all\u2019ombra, con gli edifici di oggi e senza le parti sopra i 60 metri.</p>'+h+'</tbody></table></div>';
  var P=OM.cal.parchi,nomi=['Isola Pepe Verde','Biblioteca degli Alberi','Parco di CityLife'],j=OM.cal.ore.indexOf(12);
  h='<div class="tbw"><table class="tb"><thead><tr><th rowspan="2">Mese, ore 12</th>'+nomi.map(function(n){return '<th colspan="2">'+(n==='Parco di CityLife'?'CityLife':n==='Biblioteca degli Alberi'?'BAM':n)+'</th>'}).join('')+'</tr><tr>'+nomi.map(function(){return '<th>con le torri</th><th>senza</th>'}).join('')+'</tr></thead><tbody>';
  var gg=[0,31,59,90,120,151,181,212,243,273,304,334,365];
  for(var m=0;m<12;m++){h+='<tr><td>'+MESI[m]+'</td>';nomi.forEach(function(n){var a=0,b=0,c=gg[m+1]-gg[m];for(var d=gg[m];d<gg[m+1];d++){a+=P[n].giorni[d][0][j];b+=P[n].giorni[d][1][j]}h+='<td>'+Math.round(a/c)+'%</td><td>'+Math.round(b/c)+'%</td>'});h+='</tr>'}
  h+='<tr><td><b>Ore di sole perse in un anno</b></td>'+nomi.map(function(n){return '<td colspan="2"><b>'+f0(P[n].perse)+'</b> su '+f0(P[n].sole_senza)+'</td>'}).join('')+'</tr>';
  $('om-tab2').innerHTML='<p>Media del mese delle ore 12 (ora dell\u2019orologio): quota del giardino all\u2019ombra con le torri e senza.</p>'+h+'</tbody></table></div>';
}
