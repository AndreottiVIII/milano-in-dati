/* ---------- minuto per minuto ---------- */
var MMK={i1:'#8aa2d0',i2:C.inter,m1:'#ec808d',m2:C.milan,p:'#e3e6eb',v:'#4f93cf',vp:'#cfe2f3'};
var MM={ready:false,rows:[],out:[],sel:0,min:90,only:false,g:null};
var MMW=['','','due','tre','quattro','cinque','sei','sette','otto','nove','dieci','undici','dodici'];
function mmSg(d){return d>0?1:d<0?2:0}
function mmCol(d){return d===0?MMK.p:d===1?MMK.i1:d>1?MMK.i2:d===-1?MMK.m1:MMK.m2}
/* percentuali intere che sommano 100 */
function mmPc(a){var s=a.reduce(function(x,y){return x+y},0),f=a.map(function(v){return v/s*100}),r=f.map(Math.floor),k=100-r.reduce(function(x,y){return x+y},0);
  f.map(function(v,i){return{i:i,d:v-Math.floor(v)}}).sort(function(a,b){return b.d-a.d}).slice(0,k).forEach(function(o){r[o.i]++});return r}
function mmPrep(){
  if(MM.ready)return;MM.ready=true;
  var by={};GO.forEach(function(g){(by[g.id]=by[g.id]||[]).push(g)});
  var tot=[0,0,0],cg=0,vi=0,pa=0,pe=0;
  P.forEach(function(p){
    var gs=by[p.id]||[];
    if(gs.length!==p.hg+p.ag||gs.some(function(g){return g.mn==null})){MM.out.push(p);return}
    var ev=gs.map(function(g){return{m:Math.min(g.mn,90),t:g.team==='Inter'?'I':'M',s:g.mtxt}}).sort(function(a,b){return a.m-b.m||(a.t<b.t?-1:a.t>b.t?1:0)});
    var d=0,t=0,lost=false;
    ev.forEach(function(e){tot[mmSg(d)]+=e.m-t;t=e.m;d+=e.t==='I'?1:-1});
    tot[mmSg(d)]+=90-t;
    if(ev.length){cg++;var f=mmSg(d),first=ev[0].t==='I'?1:2;if(f===0)pa++;else if(f===first)vi++;else{pe++;lost=true}}
    MM.rows.push({p:p,ev:ev,lost:lost});
  });
  MM.tot=tot;MM.cg=cg;MM.vi=vi;MM.pa=pa;MM.pe=pe;
  var k=-1;MM.rows.forEach(function(r,i){if(r.p.date==='2001-05-11')k=i});MM.sel=k>=0?k:MM.rows.length-1;
  var box=$('ch-mm');
  function pick(e){
    var sv=$('mm-svg');if(!sv||!sv.contains(e.target))return;
    var b=sv.getBoundingClientRect(),g=MM.g,k=g.W/b.width;
    var i=Math.floor(((e.clientY-b.top)*k-g.top)/g.rh),m=Math.max(0,Math.min(90,Math.round(((e.clientX-b.left)*k-g.L)/g.cw*90)));
    if(i<0||i>=MM.rows.length)return;
    if(i!==MM.sel||m!==MM.min){MM.sel=i;MM.min=m;mmUpd()}
  }
  box.addEventListener('pointerdown',pick);
  box.addEventListener('pointermove',function(e){if(e.pointerType==='mouse'||e.buttons)pick(e)});
  $('mm-sl').addEventListener('input',function(){MM.min=+this.value;mmUpd()});
  $('mm-prev').addEventListener('click',function(){if(MM.sel>0){MM.sel--;mmUpd()}});
  $('mm-next').addEventListener('click',function(){if(MM.sel<MM.rows.length-1){MM.sel++;mmUpd()}});
  $('mm-lost').addEventListener('click',function(){MM.only=!MM.only;mmOnly()});
  mmOnly();
}
function mmOnly(){
  var b=$('mm-lost');b.setAttribute('aria-pressed',MM.only?'true':'false');
  b.textContent=MM.only?'Mostra tutti i derby':'Evidenzia i '+MM.pe+' derby in cui chi ha segnato per primo ha perso';
  [].forEach.call(document.querySelectorAll('#ch-mm .mr'),function(g){var r=MM.rows[+g.getAttribute('data-i')];if(MM.only&&!r.lost)g.setAttribute('opacity','.16');else g.removeAttribute('opacity')});
}
function mmDraw(){
  mmPrep();
  var box=$('ch-mm'),W=width('ch-mm'),R=MM.rows,rh=W<560?2:3,L0=40,RM=18,top=22,cw=W-L0-RM,H=top+R.length*rh+6;
  MM.g={W:W,rh:rh,L:L0,cw:cw,top:top};
  function X(m){return L0+m/90*cw}
  var s='<svg id="mm-svg" width="'+W+'" height="'+H+'" viewBox="0 0 '+W+' '+H+'" aria-hidden="true" style="touch-action:pan-y;cursor:crosshair">';
  [[0,'0′','start'],[45,'45′','middle'],[90,'90′','end']].forEach(function(a){s+=T(X(a[0]),12,a[1],{a:a[2],c:'m'})});
  var ticks=[1909,1930,1950,1970,1990,2010,2026],ti=0,dots='';
  R.forEach(function(r,i){
    var y=top+i*rh,d=0,t=0,g='';
    function seg(a,b,dd){if(b>a)g+='<rect x="'+r1(X(a))+'" y="'+y+'" width="'+r1(X(b)-X(a)+.3)+'" height="'+rh+'" fill="'+mmCol(dd)+'"/>'}
    r.ev.forEach(function(e){seg(t,e.m,d);t=e.m;d+=e.t==='I'?1:-1});seg(t,90,d);
    s+='<g class="mr" data-i="'+i+'">'+g+'</g>';
    if(r.lost)dots+='<circle cx="'+r1(L0+cw+10)+'" cy="'+r1(y+rh/2)+'" r="3" fill="'+C.ink+'"/>';
    var yr=+r.p.date.slice(0,4);
    while(ti<ticks.length&&yr>=ticks[ti]){s+=L(L0-4,y+rh/2,L0,y+rh/2,C.axis,1)+T(L0-7,y+rh/2+4,ticks[ti],{a:'end',c:'m'});ti++}
  });
  s+=L(X(45),top,X(45),top+R.length*rh,'#fff',1)+dots;
  s+='<rect id="mm-hl" x="'+(L0-2)+'" y="0" width="'+(cw+4)+'" height="'+(rh+5)+'" fill="none" stroke="'+C.ink+'" stroke-width="1.6"/><line id="mm-ln" x1="0" x2="0" y1="0" y2="0" stroke="'+C.ink+'" stroke-width="2.4"/>';
  box.innerHTML=s+'</svg>';
  $('lg-mm').innerHTML=
    '<span><i style="background:'+MMK.i1+';border-radius:2px"></i>Inter avanti di 1</span><span><i style="background:'+MMK.i2+';border-radius:2px"></i>di 2 o più</span>'+
    '<span><i style="background:'+MMK.m1+';border-radius:2px"></i>Milan avanti di 1</span><span><i style="background:'+MMK.m2+';border-radius:2px"></i>di 2 o più</span>'+
    '<span><i style="background:'+MMK.p+';border-radius:2px"></i>pari</span><span><i style="background:'+C.ink+'"></i>chi ha segnato per primo ha perso</span>';
  var k=Math.round(MM.cg/MM.pe);
  $('t-mm').textContent='Nel derby chi segna per primo perde una volta su '+(MMW[k]||k);
  $('nt-mm1').innerHTML='Nei <b>'+f0(MM.cg)+'</b> derby con almeno un gol, chi ha segnato per primo ha vinto <b>'+f0(MM.vi)+'</b> volte, ha pareggiato <b>'+f0(MM.pa)+'</b> e ha perso <b>'+f0(MM.pe)+'</b>. Su 100 derby:';
  $('src-mm').textContent='Restano fuori '+MM.out.length+' derby, perché il minuto di qualche gol non si conosce o i gol scritti non coincidono con il risultato.';
  mmOnly();mmUpd();
}
function mmUpd(){
  var r=MM.rows[MM.sel],g=MM.g,y=g.top+MM.sel*g.rh,x=g.L+MM.min/90*g.cw,p=r.p,hl=document.getElementById('mm-hl'),ln=document.getElementById('mm-ln');
  if(hl)hl.setAttribute('y',y-2.5);
  if(ln){ln.setAttribute('x1',x);ln.setAttribute('x2',x);ln.setAttribute('y1',y-7);ln.setAttribute('y2',y+g.rh+7)}
  var gi=0,gm=0;r.ev.forEach(function(e){if(e.m<=MM.min){if(e.t==='I')gi++;else gm++}});
  $('mm-si').textContent=gi;$('mm-sm').textContent=gm;$('mm-mn').textContent=MM.min+'′';
  $('mm-sl').value=MM.min;
  $('nt-mm').innerHTML='<b>'+dl(p.date)+' · '+esc(score(p))+'</b> (risultato finale)<br>'+esc(cname(p.comp))+(r.ev.length?' · gol: '+r.ev.map(function(e){return e.s+'′ '+(e.t==='I'?'Inter':'Milan')}).join(', '):' · nessun gol')+(r.lost?'<br><b>Chi ha segnato per primo ha perso.</b>':'');
  $('mm-prev').disabled=MM.sel===0;$('mm-next').disabled=MM.sel===MM.rows.length-1;
}
/* una barra divisa: parts = [{n,w,c,tc,l,t}] con w = peso, n = numero scritto dentro */
function mmBar(W,y,h,parts){
  var tot=parts.reduce(function(a,p){return a+p.w},0),x=0,s='';
  parts.forEach(function(p){var w=W*p.w/tot;
    s+='<rect x="'+r1(x)+'" y="'+y+'" width="'+r1(Math.max(0,w-1.5))+'" height="'+h+'" fill="'+p.c+'"'+tipa(p.t)+'/>'+
       T(x+6,y-6,esc(p.l),{c:'m'})+T(x+w/2-0.7,y+h/2+7,String(p.n),{a:'middle',st:'font-size:20px;font-weight:800;fill:'+p.tc});
    x+=w});
  return s;
}
function mm1(){
  var W=width('ch-mm1'),pc=mmPc([MM.vi,MM.pa,MM.pe]),H=62,s=svgOpen(W,H);
  s+=mmBar(W,22,34,[
    {w:MM.vi,n:pc[0],c:MMK.v,tc:'#fff',l:'vince',t:'<b>Vince</b><br>'+f0(MM.vi)+' derby su '+f0(MM.cg)},
    {w:MM.pa,n:pc[1],c:MMK.vp,tc:C.ink,l:'pareggia',t:'<b>Pareggia</b><br>'+f0(MM.pa)+' derby su '+f0(MM.cg)},
    {w:MM.pe,n:pc[2],c:C.ink,tc:'#fff',l:'perde',t:'<b>Perde</b><br>'+f0(MM.pe)+' derby su '+f0(MM.cg)}]);
  $('ch-mm1').innerHTML=s+'</svg>';
}
function mm2(){
  var W=width('ch-mm2'),t=MM.tot,pc=mmPc([t[1],t[0],t[2]]),H=62,s=svgOpen(W,H);
  s+=mmBar(W,22,34,[
    {w:t[1],n:pc[0],c:C.inter,tc:'#fff',l:'Inter avanti',t:'<b>Inter avanti</b><br>'+f0(t[1])+' minuti su '+f0(t[0]+t[1]+t[2])},
    {w:t[0],n:pc[1],c:MMK.p,tc:C.ink,l:'pari',t:'<b>In parità</b><br>'+f0(t[0])+' minuti su '+f0(t[0]+t[1]+t[2])},
    {w:t[2],n:pc[2],c:C.milan,tc:'#fff',l:'Milan avanti',t:'<b>Milan avanti</b><br>'+f0(t[2])+' minuti su '+f0(t[0]+t[1]+t[2])}]);
  $('ch-mm2').innerHTML=s+'</svg>';
  $('t-mm2').textContent='Su 100 minuti di derby, '+pc[1]+' passano in parità';
  $('nt-mm2').textContent='L’Inter è stata avanti per '+pc[0]+' minuti su 100, il Milan per '+pc[2]+'. Sono '+f0(MM.rows.length)+' derby di 90 minuti, cioè '+f0(MM.rows.length*90)+' minuti in tutto.';
}

