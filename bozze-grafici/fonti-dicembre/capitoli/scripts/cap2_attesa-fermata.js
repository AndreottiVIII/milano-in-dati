/* ---------- capitolo: I tram e i bus tagliati, 2016-2026 ---------- */
var BT=null,BTF=null,btQ=null,btPunto=null,btFiltro='tutte',btLinea=null,btModo=null;
var BTCL=[{max:-30,c:'#8f3f00',t:'oltre −30%'},{max:-15,c:'#d96a0b',t:'da −30 a −15%'},{max:0,c:'#f7a35c',t:'da −15 a 0%'},{max:15,c:'#8fbbe3',t:'da 0 a +15%'},{max:1e9,c:'#1d64a8',t:'oltre +15%'}];
var BTCAL='#d96a0b',BTCRE='#1d64a8',BTHAL='paint-order:stroke;stroke:#fff;stroke-width:3px;stroke-linejoin:round';
var BTM=[['tram','Tram'],['filobus','Filobus'],['bus','Bus urbani'],['bus_sub','Bus suburbani'],['metro','Metrò']];
function btSg(p){var r=Math.round(p);return (r>0?'+':r<0?'−':'')+Math.abs(r)+'%'}
function btCol(p){if(p==null)return BTCL[4].c;for(var k=0;k<BTCL.length;k++)if(p<=BTCL[k].max)return BTCL[k].c}
function btCap(s){return s.charAt(0).toUpperCase()+s.slice(1)}
function btNomeL(l){return (l[1]==='tram'?'Tram ':l[1]==='filobus'?'Filobus ':'Bus ')+l[0]}
function btCarica(){
  Promise.all([fetch('data/bus_2016_2026.json'),fetch('data/risveglio_forme.json')]).then(function(rr){
    rr.forEach(function(r){if(!r.ok)throw new Error(r.status)});return Promise.all(rr.map(function(r){return r.json()}))
  }).then(function(x){BT=x[0];BTF=x[1];btAvvia()})
   .catch(function(e){$('bt-mappa-a').innerHTML='<p><b>Dati non caricati.</b> '+esc(e.message)+'</p>'});
}
function btAvvia(){
  BT.Q={};BT.q.forEach(function(q){q.p=q.a?100*(q.b-q.a)/q.a:null;BT.Q[q.i]=q});
  $('bt-leg-a').innerHTML=BTCL.map(function(c){return '<span><i style="background:'+c.c+'"></i>'+c.t+'</span>'}).join('');
  $('bt-sel').innerHTML='<option value="">scegli…</option>'+BT.q.slice().sort(function(a,b){return a.n.localeCompare(b.n,'it')}).map(function(q){return '<option value="'+q.i+'">'+esc(q.n)+'</option>'}).join('');
  $('bt-sel').addEventListener('change',function(){if(this.value)btScegliQ(+this.value)});
  btMappaA();btRighe();btMappaB();btCerca();btVuote();btTabella();
  $('bt-q').addEventListener('input',btCerca);
  $('bt-filtri').addEventListener('click',function(e){var t=e.target.closest&&e.target.closest('button');if(!t)return;
    this.querySelectorAll('button').forEach(function(b){b.setAttribute('aria-pressed',String(b===t))});btFiltro=t.dataset.m;btLinea=null;btLinee()});
  btModi();btLinee();btScegliQ(1);
  var rt,lw=window.innerWidth;window.addEventListener('resize',function(){if(window.innerWidth===lw)return;lw=window.innerWidth;clearTimeout(rt);rt=setTimeout(function(){btModi();btLinee()},120)});
}
/* A. mappa dei quartieri */
function btMappaA(){
  var s='<svg viewBox="0 0 '+BTF.w+' '+BTF.h+'" role="img" aria-label="Mappa dei 88 quartieri colorati secondo la variazione dei passaggi di tram, filobus e bus tra 2016 e 2026">';
  BTF.f.forEach(function(f){var q=BT.Q[f.i];
    s+='<path d="'+f.d+'" fill="'+btCol(q.p)+'" fill-rule="evenodd" stroke="#fff" stroke-width="1" vector-effect="non-scaling-stroke" data-q="'+f.i+'" tabindex="0" style="cursor:pointer"><title>'+esc(q.n)+': '+(q.p==null?'nessuna fermata nel 2016':btSg(q.p))+'</title></path>'});
  s+='<g id="bt-selq"></g>';
  BT.m4xy.forEach(function(p){if(p[0]>BTF.w-4)return;s+='<circle cx="'+p[0]+'" cy="'+p[1]+'" r="2.8" fill="#111" stroke="#fff" stroke-width="1" pointer-events="none"/>'});
  $('bt-mappa-a').innerHTML=s+'</svg>';
  var m=$('bt-mappa-a');
  m.addEventListener('click',function(e){var p=e.target.closest&&e.target.closest('path[data-q]');if(p)btScegliQ(+p.getAttribute('data-q'))});
  m.addEventListener('keydown',function(e){var p=e.target.closest&&e.target.closest('path[data-q]');if(p&&(e.key==='Enter'||e.key===' ')){e.preventDefault();btScegliQ(+p.getAttribute('data-q'))}});
}
function btScegliQ(i){
  var q=BT.Q[i];btQ=i;$('bt-sel').value=String(i);
  var f=BTF.f.filter(function(x){return x.i===i})[0];
  $('bt-selq').innerHTML=f?'<path d="'+f.d+'" fill="none" stroke="#111" stroke-width="2.5" vector-effect="non-scaling-stroke" pointer-events="none"/>':'';
  var el=$('bt-info-a');el.style.borderLeftColor=btCol(q.p);
  el.innerHTML='<b>'+esc(q.n)+'</b> · '+(q.p==null?'nel 2016 nessuna fermata di superficie, nel 2026 <b>'+it(q.b)+'</b> passaggi al giorno.':
    it(q.a)+' passaggi al giorno nel 2016, '+it(q.b)+' nel 2026: <b>'+btSg(q.p)+'</b>.')+'<br>Fermate di tram, filobus e bus servite: '+q.fa+' nel 2016, '+q.fb+' nel 2026.';
}
function btRighe(){
  var L=BT.q.filter(function(q){return q.a>=2000}).sort(function(a,b){return a.p-b.p});
  var cr=L.filter(function(q){return q.p>0}),sel=L.slice(0,10).concat(cr);
  var mx=Math.max.apply(null,sel.map(function(q){return Math.abs(q.p)}));
  $('bt-righe').innerHTML=sel.map(function(q,k){var w=Math.abs(q.p)/mx*50,left=q.p<0?50-w:50;
    return (k===10?'<div class="bt-riga bt-sep"><span>…e i '+cr.length+' che crescono</span></div>':'')+
    '<div class="bt-riga" data-q="'+q.i+'"><span>'+esc(q.n)+'</span><div class="bt-asse"><div class="z"></div><div class="b" style="left:'+left+'%;width:'+w+'%;background:'+btCol(q.p)+'"></div></div><span class="n">'+btSg(q.p)+'</span></div>'}).join('');
  $('bt-righe').onclick=function(e){var r=e.target.closest&&e.target.closest('.bt-riga[data-q]');if(r){btScegliQ(+r.getAttribute('data-q'));$('g-bt-a').scrollIntoView({behavior:'smooth',block:'start'})}};
}
/* B. fermata per fermata: mappa ad aste */
function btMappaB(){
  var tp=34,W=BTF.w,h=BTF.h;
  var s='<svg id="bt-svg-b" viewBox="0 '+(-tp)+' '+W+' '+(h+tp)+'" role="img" aria-label="Mappa ad aste delle fermate di Milano: altezza proporzionale ai passaggi persi o guadagnati tra 2016 e 2026"><g fill="#eef0f2" stroke="#fff" stroke-width="1">';
  BTF.f.forEach(function(f){s+='<path d="'+f.d+'" fill-rule="evenodd" vector-effect="non-scaling-stroke"/>'});s+='</g>';
  var C={};BT.p.forEach(function(p){var d=p[3]-p[2],k=Math.round(p[0])+'_'+Math.round(p[1]);if(!C[k]||Math.abs(d)>Math.abs(C[k][2]))C[k]=[p[0],p[1],d]});
  var A=Object.keys(C).map(function(k){return C[k]}).sort(function(a,b){return a[1]-b[1]});
  var mx=0,top=null;A.forEach(function(a){if(Math.abs(a[2])>mx){mx=Math.abs(a[2]);top=a}});
  var H=48/mx,w=1.3,pl='',pb='';
  A.forEach(function(a){var l=Math.abs(a[2])*H;if(l<.4)return;var d='M'+(a[0]-w).toFixed(1)+','+a[1].toFixed(1)+'L'+a[0].toFixed(1)+','+(a[1]-l).toFixed(1)+'L'+(a[0]+w).toFixed(1)+','+a[1].toFixed(1)+'Z';if(a[2]<0)pl+=d;else pb+=d});
  s+='<path d="'+pl+'" fill="'+BTCAL+'" fill-opacity=".6" stroke="#8f3f00" stroke-width=".35"/>';
  s+='<path d="'+pb+'" fill="'+BTCRE+'" fill-opacity=".65" stroke="#0b3a6f" stroke-width=".35"/>';
  BT.m4xy.forEach(function(p){if(p[0]>BTF.w-4)return;s+='<circle cx="'+p[0]+'" cy="'+p[1]+'" r="1.9" fill="#111"/>'});
  s+='<g id="bt-segno"></g></svg>';
  $('bt-mappa-b').innerHTML=s;
  BT.scalaB=H;BT.maxB=mx;
  var asta=document.querySelector('.bt-asta');if(asta)asta.style.height=Math.max(6,Math.round(1000*H*$('bt-svg-b').getBoundingClientRect().width/W))+'px';
  var tp2=BT.p.filter(function(p){return Math.abs((p[3]-p[2])+mx)<1})[0];
  $('bt-scala').innerHTML='L’asta più lunga: <b>'+it(mx)+'</b> passaggi al giorno in meno attorno alla fermata '+(tp2?btCap(esc(tp2[4])):'')+', in centro. Le aste lunghe stanno dove passavano più linee: lì un taglio pesa di più.';
  $('bt-mappa-b').onclick=function(e){
    var svg=$('bt-svg-b'),pt=svg.createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;var c=pt.matrixTransform(svg.getScreenCTM().inverse());
    var best=null,bd=1e9;BT.p.forEach(function(p){var d=Math.hypot(p[0]-c.x,p[1]-c.y);if(d<bd){bd=d;best=p}});
    if(best&&bd<14){btPunto=best;btSegno();btMostra([best],true)}
  };
}
function btSegno(){
  var p=btPunto;$('bt-segno').innerHTML=p?'<circle cx="'+p[0]+'" cy="'+p[1]+'" r="5" fill="none" stroke="#111" stroke-width="2" vector-effect="non-scaling-stroke"/>':'';
}
function btUnici(){
  if(BT.U)return BT.U;var U={},V={};
  BT.p.forEach(function(p){var k=p[4];if(!U[k]||p[2]>U[k][2])U[k]=p});
  BT.U=Object.keys(U).map(function(k){return U[k]}).filter(function(p){var k=p[2]+'_'+p[3];if(V[k])return false;V[k]=1;return true});
  return BT.U;
}
function btMostra(L,tocco){
  var mxp=0;btUnici().forEach(function(p){mxp=Math.max(mxp,p[2],p[3])});
  $('bt-ris').innerHTML=(L.length?'':'<li>Nessuna fermata con questo nome. Prova con una parte del nome della via.</li>')+L.slice(0,6).map(function(p){
    var v=p[2]?100*(p[3]-p[2])/p[2]:null,c=p[3]<p[2]?BTCAL:BTCRE,q=BT.Q[p[5]];
    return '<li><b>'+esc(btCap(p[4]))+'</b> · '+(v==null?'nuova':btSg(v))+(q?' <span class="bt-qn">'+esc(q.n)+'</span>':'')+
    '<div class="bt-m"><span>2016</span><div class="bt-bar" style="width:'+(p[2]/mxp*100)+'%;background:#8a8a8a"></div><span>2026</span><div class="bt-bar" style="width:'+Math.max(p[3]/mxp*100,.3)+'%;background:'+c+'"></div></div>'+
    '<div class="sub">'+it(p[2])+' → '+it(p[3])+' passaggi al giorno entro 150 m · linee nel 2016: '+esc(p[6]||'–')+'</div></li>'}).join('');
  if(tocco)$('bt-q').value='';
}
function btCerca(){
  var s=$('bt-q').value.trim().toLowerCase(),U=btUnici();
  btPunto=null;if($('bt-segno'))btSegno();
  if(s.length<2){btMostra(U.slice().sort(function(a,b){return (a[3]-a[2])-(b[3]-b[2])}));return}
  btMostra(U.filter(function(p){return p[4].toLowerCase().indexOf(s)>=0}).sort(function(a,b){return b[2]-a[2]}));
}
function btVuote(){
  var U={};BT.p.forEach(function(p){if(p[3]!==0)return;var k=p[4];if(!U[k]){U[k]=p.slice();U[k][6]=p[6]||''}else{U[k][2]=Math.max(U[k][2],p[2]);U[k][6]=(U[k][6]+' '+(p[6]||'')).trim()}});
  var V=Object.keys(U).map(function(k){var p=U[k];p[6]=p[6].split(' ').filter(function(x,i,a){return x&&a.indexOf(x)===i}).join(' ');return p}).sort(function(a,b){return b[2]-a[2]});
  $('bt-vuote').innerHTML=V.map(function(p){var q=BT.Q[p[5]];return '<li>'+esc(btCap(p[4]))+' <span class="bt-qn">'+(q?esc(q.n)+', ':'')+'linee '+esc(p[6]||'–')+'</span></li>'}).join('');
}
/* C1. corse per tipo di mezzo: 2016 = zero, 2019 e 2026 */
function btModi(){
  var a=BT.corse['2016'],b=BT.corse['2019'],c=BT.corse['2026'],W=larg(),lw=W<480?104:150,rw=52,rh=38,top=30;
  var mx=0;BTM.forEach(function(m){mx=Math.max(mx,Math.abs(c[m[0]]/a[m[0]]-1),Math.abs(b[m[0]]/a[m[0]]-1))});mx=Math.ceil(mx*20)/20;
  var X=function(v){return lw+(v+mx)/(2*mx)*(W-lw-rw)},H=top+BTM.length*rh+4;
  var s='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Variazione delle corse dal 2016, per tipo di mezzo, nel 2019 e nel 2026">';
  [-mx,-mx/2,0,mx/2,mx].forEach(function(t){s+='<line x1="'+X(t)+'" x2="'+X(t)+'" y1="'+(top-8)+'" y2="'+(H-4)+'" stroke="'+(t===0?'#111':'#e3e3e3')+'" stroke-width="'+(t===0?1.5:1)+'"/><text x="'+X(t)+'" y="'+(top-14)+'" text-anchor="middle" font-size="12" fill="#333">'+(t===0?'2016':btSg(t*100))+'</text>'});
  BTM.forEach(function(m,k){
    var y=top+k*rh+rh/2,v19=b[m[0]]/a[m[0]]-1,v26=c[m[0]]/a[m[0]]-1,col=v26<0?BTCAL:BTCRE,sel=btModo===m[0];
    if(sel)s+='<rect x="0" y="'+(y-rh/2+2)+'" width="'+W+'" height="'+(rh-4)+'" fill="#f1f3f5"/>';
    s+='<text x="0" y="'+(y+5)+'" font-size="15" font-weight="'+(sel?700:400)+'" fill="#111">'+m[1]+'</text>';
    s+='<line x1="'+X(0)+'" x2="'+X(v26)+'" y1="'+y+'" y2="'+y+'" stroke="'+col+'" stroke-width="3"/>';
    s+='<circle cx="'+X(v19)+'" cy="'+y+'" r="6" fill="#fff" stroke="#6b6b6b" stroke-width="2"/>';
    s+='<circle cx="'+X(v26)+'" cy="'+y+'" r="7" fill="'+col+'" stroke="#fff" stroke-width="2"/>';
    s+='<text x="'+(W-2)+'" y="'+(y+5)+'" text-anchor="end" font-size="15" font-weight="700" fill="#111">'+btSg(v26*100)+'</text>';
    s+='<rect x="0" y="'+(y-rh/2)+'" width="'+W+'" height="'+rh+'" fill="transparent" data-m="'+m[0]+'" style="cursor:pointer"/>';
  });
  $('bt-modi').innerHTML=s+'</svg>';
  $('bt-modi').onclick=function(e){var r=e.target.closest&&e.target.closest('rect[data-m]');if(r){btModo=r.getAttribute('data-m');btModi()}};
  var m=btModo||'bus',nm=BTM.filter(function(x){return x[0]===m})[0][1],el=$('bt-info-m');
  el.style.borderLeftColor=c[m]<a[m]?BTCAL:BTCRE;
  el.innerHTML='<b>'+nm+'</b> · corse tra le 6 e le 21 in un giorno feriale: <b>'+it(a[m])+'</b> nel 2016, <b>'+it(b[m])+'</b> nel 2019 ('+btSg(100*(b[m]/a[m]-1))+'), <b>'+it(c[m])+'</b> nel 2026 ('+btSg(100*(c[m]/a[m]-1))+' sul 2016).';
}
/* C2. linea per linea: manubri 2016 -> 2026 */
function btLinee(){
  var L=BT.L.filter(function(l){return l[1]!=='bus_sub'&&l[2]>=60&&(btFiltro==='tutte'||l[1]===btFiltro)}).map(function(l){return l.concat([(l[3]-l[2])/l[2]])}).sort(function(x,y){return x[5]-y[5]});
  if(btFiltro==='tutte')L=L.slice(0,20);
  var W=larg(),lw=W<480?92:120,rw=46,rh=26,top=26,mx=0;L.forEach(function(l){mx=Math.max(mx,l[2],l[3])});mx=Math.ceil(mx/100)*100;
  var X=function(v){return lw+v/mx*(W-lw-rw)},H=top+L.length*rh+6,passo=mx>400?200:100;
  var s='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Corse al giorno per linea, 2016 e 2026">';
  for(var t=0;t<=mx;t+=passo)s+='<line x1="'+X(t)+'" x2="'+X(t)+'" y1="'+(top-6)+'" y2="'+(H-4)+'" stroke="#e3e3e3"/><text x="'+X(t)+'" y="'+(top-11)+'" text-anchor="middle" font-size="12" fill="#333">'+it(t)+'</text>';
  L.forEach(function(l,k){
    var y=top+k*rh+rh/2,c=l[3]<l[2]?BTCAL:BTCRE,nm=btNomeL(l),sel=btLinea===l[1]+l[0];
    if(sel)s+='<rect x="0" y="'+(y-rh/2+1)+'" width="'+W+'" height="'+(rh-2)+'" fill="#f1f3f5"/>';
    s+='<text x="0" y="'+(y+5)+'" font-size="14" font-weight="'+(sel?700:400)+'" fill="#111">'+esc(nm)+'</text>';
    s+='<line x1="'+X(l[2])+'" x2="'+X(l[3])+'" y1="'+y+'" y2="'+y+'" stroke="'+c+'" stroke-width="2.5"/>';
    s+='<circle cx="'+X(l[2])+'" cy="'+y+'" r="5" fill="#fff" stroke="#6b6b6b" stroke-width="2"/>';
    s+='<circle cx="'+X(l[3])+'" cy="'+y+'" r="5.5" fill="'+c+'" stroke="#fff" stroke-width="2"/>';
    s+='<text x="'+(W-2)+'" y="'+(y+5)+'" text-anchor="end" font-size="13" font-weight="700" fill="#111">'+btSg(100*l[5])+'</text>';
    s+='<rect x="0" y="'+(y-rh/2)+'" width="'+W+'" height="'+rh+'" fill="transparent" data-l="'+esc(l[1]+'|'+l[0])+'" style="cursor:pointer"/>';
  });
  $('bt-linee').innerHTML=s+'</svg>';
  $('bt-linee').onclick=function(e){var r=e.target.closest&&e.target.closest('rect[data-l]');if(r){var k=r.getAttribute('data-l').split('|');btLinea=k[0]+k[1];btLinee()}};
  var cur=L.filter(function(l){return l[1]+l[0]===btLinea})[0]||L[0],el=$('bt-info-c');
  if(!cur){el.innerHTML='';return}
  el.style.borderLeftColor=cur[3]<cur[2]?BTCAL:BTCRE;
  el.innerHTML='<b>'+esc(btNomeL(cur))+'</b> · corse al giorno, nei due versi: <b>'+it(cur[2])+'</b> nel 2016, '+(cur[4]!=null?it(cur[4])+' nel 2019, ':'')+'<b>'+it(cur[3])+'</b> nel 2026 ('+btSg(100*cur[5])+').';
}
/* tabella dei dati */
function btTabella(){
  $('bt-tab-q').querySelector('tbody').innerHTML=BT.q.slice().sort(function(a,b){return (a.p==null?1e9:a.p)-(b.p==null?1e9:b.p)}).map(function(q){
    return '<tr><td>'+esc(q.n)+'</td><td class="n">'+it(q.a)+'</td><td class="n">'+it(q.b)+'</td><td class="n">'+(q.p==null?'nuovo':btSg(q.p))+'</td></tr>'}).join('');
  var ord={tram:0,filobus:1,bus:2,bus_sub:3};
  $('bt-tab-l').querySelector('tbody').innerHTML=BT.L.slice().sort(function(a,b){return ord[a[1]]-ord[b[1]]||(parseInt(a[0].replace(/\D/g,''),10)||0)-(parseInt(b[0].replace(/\D/g,''),10)||0)||a[0].localeCompare(b[0])}).map(function(l){
    return '<tr><td>'+esc(btNomeL(l))+(l[1]==='bus_sub'?' (suburbano)':'')+'</td><td class="n">'+it(l[2])+'</td><td class="n">'+(l[4]==null?'–':it(l[4]))+'</td><td class="n">'+it(l[3])+'</td><td class="n">'+btSg(100*(l[3]-l[2])/l[2])+'</td></tr>'}).join('');
}
