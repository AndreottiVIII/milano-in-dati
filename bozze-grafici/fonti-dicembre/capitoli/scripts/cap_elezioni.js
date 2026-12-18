/* ---------- capitolo nuovo: il seggio che vota come tutta Milano (voti per sezione, Comune di Milano) ---------- */
var SG=null,SGG=null,SGP=null,SGSEL=null,SGB=['#0b3a6f','#1d64a8','#4f93cf','#8fbbe3','#cfe2f3'],SGLAB=['meno di 5','5-7','7-9','9-12','12 e più'];
function sgCls(d){return d<5?0:d<7?1:d<9?2:d<12?3:4}
function sgNorm(s){return String(s).normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[’'.\-]/g,' ').replace(/\s+/g,' ').trim()}
function sgOrd(n){return f0(n)}
function sgLazy(el,fn){
  if('IntersectionObserver' in window){var o=new IntersectionObserver(function(es){if(es[0].isIntersecting){o.disconnect();fn()}},{rootMargin:'900px 0px'});o.observe(el)}else fn();
}
function seggioInit(){
  var cm=false,cg=false;
  function caricaMappa(){if(cm)return;cm=true;
    getJ(DATA+'seggio_mappa.json').then(function(r){SG=r;
      try{sgMappa();draw(sgStriscia);sgTabella();if(SGP)sgMarca(SGP)}catch(e){console.error(e);$('seg-info').textContent='Errore nella mappa: '+e.message}
    }).catch(function(e){console.error(e);$('seg-info').textContent='Dati della mappa non caricati'});
  }
  window.sgCaricaGioco=function(){if(SGG)return Promise.resolve(SGG);if(cg)return cg;
    cg=getJ(DATA+'seggio_gioco.json').then(function(r){SGG=sgPrep(r);sgEstremi();return SGG});return cg};
  sgLazy($('seggio'),caricaMappa);
  sgLazy($('t-segg'),function(){window.sgCaricaGioco().catch(function(e){console.error(e);$('sg-msg').textContent='Dati del gioco non caricati'})});
  sgForm();
}
/* ---------- la mappa ---------- */
function sgMappa(){
  var S=SG,g=S.sez.filter(function(z){return z.s===1245})[0],ce=S.sez.filter(function(z){return z.s===79})[0];
  var s='<svg id="sgmap" viewBox="-10 -10 1020 '+(S.H+20)+'" aria-hidden="true"><path d="'+S.confine+'" fill="#f4f5f7" stroke="#9aa1ad" stroke-width="1.5"/>';
  S.sez.forEach(function(z){s+='<path class="s" data-s="'+z.s+'" d="'+z.p+'" fill="'+SGB[sgCls(z.d)]+'"/>'});
  var H='style="paint-order:stroke;stroke:#fff;stroke-width:9px;stroke-linejoin:round"';
  var lx=g.c[0]-40,ly=g.c[1]-130;
  s+='<g id="sgfix"><circle cx="'+g.c[0]+'" cy="'+g.c[1]+'" r="20" fill="none" stroke="#fff" stroke-width="9"/><circle cx="'+g.c[0]+'" cy="'+g.c[1]+'" r="20" fill="none" stroke="#000" stroke-width="4"/>'+
    '<line x1="'+(g.c[0]-10)+'" y1="'+(g.c[1]-18)+'" x2="'+(lx+4)+'" y2="'+(ly+52)+'" stroke="#000" stroke-width="3"/>'+
    '<text x="'+lx+'" y="'+ly+'" text-anchor="end" font-size="40" font-weight="800" '+H+'>Sezione 1245</text>'+
    '<text x="'+lx+'" y="'+(ly+44)+'" text-anchor="end" font-size="38" '+H+'>via Gluck: '+f1(g.d)+' punti</text>'+
    '<text x="'+ce.c[0]+'" y="'+(ce.c[1]+10)+'" text-anchor="middle" font-size="38" font-weight="700" '+H+'>centro: fino a 22 punti</text></g>';
  s+='<g id="sgtu"></g></svg>';
  $('ch-segmap').innerHTML=s;
  $('lg-segmap').innerHTML=SGB.map(function(c,i){return '<span><i style="background:'+c+'"></i>'+SGLAB[i]+'</span>'}).join('')+'<span class="m">punti di scarto dal voto di Milano</span>';
  var by={};S.sez.forEach(function(z){by[z.s]=z});
  var svg=$('sgmap');
  function mostra(e){var p=e.target;if(!p.getAttribute||p.getAttribute('class')!=='s'&&p.getAttribute('class')!=='s sel')return;var z=by[p.getAttribute('data-s')];if(!z)return;
    if(SGSEL){SGSEL.setAttribute('class','s')}SGSEL=p;p.setAttribute('class','s sel');svg.insertBefore(p,$('sgfix'));
    $('seg-info').innerHTML='<b>Sezione '+z.s+'</b> · '+esc(z.n||'municipio '+z.m)+' (municipio '+z.m+')<br>scarto medio <b>'+f1(z.d)+' punti</b> · posto '+sgOrd(z.r)+' su '+sgOrd(S.N)+' per somiglianza a Milano'}
  svg.addEventListener('click',mostra);
  svg.addEventListener('pointerover',function(e){if(e.pointerType==='mouse')mostra(e)});
}
function sgMarca(s){
  var z=SG.sez.filter(function(q){return q.s===s})[0],box=$('sgtu');if(!z||!box)return;
  box.innerHTML='<circle cx="'+z.c[0]+'" cy="'+z.c[1]+'" r="17" fill="none" stroke="#fff" stroke-width="11"/><circle cx="'+z.c[0]+'" cy="'+z.c[1]+'" r="17" fill="none" stroke="#E30613" stroke-width="6"/>'+
    '<text x="'+z.c[0]+'" y="'+(z.c[1]-30)+'" text-anchor="middle" font-size="40" font-weight="800" style="paint-order:stroke;stroke:#fff;stroke-width:9px;stroke-linejoin:round">tu</text>';
}
/* ---------- 1.187 seggi in fila ---------- */
function sgStriscia(){
  var box=$('ch-segstrip'),W=width('ch-segstrip'),H=W<500?230:250,l=8,r=W-8,xm=24,top=46,base=H-54,S=SG,tab=S.tab;
  function X(d){return l+(r-l)*Math.min(d,xm)/xm}
  var bins={},mx=0;S.sez.forEach(function(z){var b=Math.floor(z.d/0.25);bins[b]=(bins[b]||0)+1;if(bins[b]>mx)mx=bins[b]});
  var dy=Math.min(3.6,(base-top-4)/mx),rr=Math.max(1,Math.min(1.7,dy*0.52));
  var s=svgOpen(W,H);
  s+='<rect x="'+r1(X(tab.caso_zona[0]))+'" y="'+top+'" width="'+r1(X(tab.caso_zona[1])-X(tab.caso_zona[0]))+'" height="'+(base-top)+'" fill="#d6dae0"/>';
  var cnt={};
  S.sez.slice().sort(function(a,b){return a.d-b.d}).forEach(function(z){var b=Math.floor(z.d/0.25);cnt[b]=(cnt[b]||0)+1;
    s+='<circle cx="'+r1(X(b*0.25+0.125))+'" cy="'+r1(base-rr-1-(cnt[b]-1)*dy)+'" r="'+r1(rr)+'" fill="'+SGB[sgCls(z.d)]+'"/>'});
  s+=L(l,base,r,base,C.axis,1);
  for(var v=0;v<=xm;v+=4)s+=L(X(v),base,X(v),base+5,C.axis,1)+T(X(v),base+20,v,{a:v===0?'start':v===xm?'end':'middle',c:'m'});
  s+=T(r,H-6,'punti di scarto dal voto di Milano',{a:'end',c:'m'});
  var g=1245,gs=S.sez.filter(function(z){return z.s===g})[0],br=S.sez.filter(function(z){return z.s===82})[0];
  s+=L(X(gs.d),18,X(gs.d),base,C.ink,1.2)+T(X(gs.d)+5,14,'1245, via Gluck: '+f1(gs.d),{c:'b'});
  s+=L(X(S.mediana),38,X(S.mediana),base,C.ink,1.2)+T(X(S.mediana)+5,34,'seggio tipico: '+f1(S.mediana),{c:'b'});
  s+=L(X(br.d),18,X(br.d),base-6,C.ink,1.2)+T(X(br.d)-5,14,'Brera: '+f1(br.d),{a:'end',c:'b'});
  box.innerHTML=s+'</svg>';
  $('lg-segstrip').innerHTML='<span><i class="dot" style="background:'+SGB[2]+'"></i>un seggio</span><span><i style="background:#d6dae0"></i>fascia del caso: '+f1(tab.caso_zona[0])+'-'+f1(tab.caso_zona[1])+' punti</span>';
}
function sgTabella(){
  var S=SG,t=S.tab,h='';
  function righe(a){return a.map(function(x){return '<tr><td>'+sgOrd(x[4])+'</td><td>'+x[0]+'</td><td>'+esc(x[1])+'</td><td>'+x[2]+'</td><td>'+f1(x[3])+'</td></tr>'}).join('')}
  var th='<tr><th>Posto</th><th>Sezione</th><th>Quartiere</th><th>Municipio</th><th>Scarto</th></tr>';
  h+='<p class="note"><b>I 13 seggi che votano come un campione a caso</b> (scarto medio in punti, 16 elezioni)</p><div class="scr"><table class="kt">'+th+righe(t.caso)+'</table></div>';
  h+='<p class="note"><b>I 5 più lontani da Milano</b></p><div class="scr"><table class="kt">'+th+righe(t.lontane)+'</table></div>';
  h+='<p class="note"><b>Per municipio</b>: la mediana degli scarti delle sue sezioni</p><div class="scr"><table class="kt"><tr><th>Municipio</th><th>Scarto mediano</th></tr>'+t.municipi.map(function(m){return '<tr><td>'+m[0]+(m[0]===1?' (centro)':'')+'</td><td>'+f1(m[1])+'</td></tr>'}).join('')+'<tr><td>Tutta Milano (1.187 sezioni)</td><td>'+f1(S.mediana)+'</td></tr></table></div>';
  function d2(x){return x.toFixed(2).replace('.',',')}
  h+='<p class="note"><b>Le due sezioni a pari merito.</b> Sezione 1245: scarto medio '+d2(t.p1245.media)+', migliore '+d2(t.p1245.migliore)+', peggiore '+d2(t.p1245.peggiore)+'. Sezione 1420: scarto medio '+d2(t.p1420.media)+'. Contando le liste una per una, al posto delle famiglie, la 1245 è sesta e prima è la 736 (via Sacchini, NoLo). Contando anche chi non vota, la 1245 scende al '+t.liste.ast1245+'° posto.</p>';
  $('tab-seg').innerHTML=h;
}
/* ---------- il gioco: dalla via e dal numero alla sezione ---------- */
var SGTIPI={via:'via',v:'via',viale:'viale',vle:'viale',piazza:'piazza',pza:'piazza',p:'piazza',piazzale:'piazzale',ple:'piazzale',corso:'corso',cso:'corso',largo:'largo',lgo:'largo',vicolo:'vicolo',strada:'strada',alzaia:'alzaia',bastioni:'bastioni',foro:'foro',galleria:'galleria',passaggio:'passaggio',ripa:'ripa',cavalcavia:'cavalcavia',giardino:'giardino',parco:'parco'};
var SGPART={di:1,del:1,della:1,dei:1,delle:1,degli:1,dello:1,d:1,da:1,dal:1,dalla:1,dell:1,e:1,il:1,la:1,lo:1,le:1,i:1,gli:1,l:1};
function sgPrep(r){
  var all=Object.keys(r.sez).map(function(k){var v=r.sez[k];return {s:+k,d:v[0],r:v[1],n:v[2],m:v[3],e:v.slice(4)}}).sort(function(a,b){return a.d-b.d});
  var by={};all.forEach(function(z){by[z.s]=z});
  var med=r.el.map(function(_,i){var v=all.map(function(x){return x.e[i]}).filter(function(x){return x!=null}).sort(function(a,b){return a-b});return v[Math.floor(v.length/2)]});
  var nomi=Object.keys(r.vie),tok=nomi.map(function(n){return sgNorm(n).split(' ')});
  return {raw:r,all:all,by:by,med:med,N:r.N,nomi:nomi,tok:tok,caso:r.caso}
}
function sgTrova(q,max){
  var G=SGG;if(!G)return [];
  var t=sgNorm(q).split(' ').filter(Boolean),tipo=null;
  if(t.length&&SGTIPI[t[0]]){tipo=SGTIPI[t[0]];if(t.length>1||t[0].length>2)t=t.slice(1)}
  t=t.filter(function(x){return !SGPART[x]});
  if(!t.length)return [];
  var out=[];
  G.tok.forEach(function(nt,i){
    if(tipo&&nt[0].indexOf(tipo.slice(0,Math.min(tipo.length,3)))!==0)return;
    var pos=0,ok=true;
    for(var k=0;k<t.length;k++){var f=-1;for(var j=0;j<nt.length;j++)if(nt[j].indexOf(t[k])===0){f=j;break}
      if(f<0){ok=false;break}pos+=f}
    if(ok)out.push([pos*10+nt.length,i])});
  out.sort(function(a,b){return a[0]-b[0]||a[1]-b[1]});
  return out.slice(0,max).map(function(o){return G.nomi[o[1]]});
}
function sgCivico(nome,n){
  var R=SGG.raw.vie[nome],best=null,bd=1e9;if(!R)return null;
  for(var i=0;i<R.length;i++){var r=R[i],a=r[0],b=r.length===3?r[1]:r[0],s=r[r.length-1];
    if(n>=a&&n<=b)return {s:s,esatto:true};
    var dd=Math.min(Math.abs(n-a),Math.abs(n-b));if(dd<bd){bd=dd;best=s}}
  return {s:best,esatto:false};
}
function sgForm(){
  var via=$('sg-via'),civ=$('sg-civ'),sug=$('sg-sug'),msg=$('sg-msg');
  function chiudi(){sug.style.display='none';sug.innerHTML=''}
  function suggerisci(){
    var q=via.value;if(sgNorm(q).length<2){chiudi();return}
    window.sgCaricaGioco().then(function(){
      if(via.value!==q)return;var h=sgTrova(q,6);
      sug.innerHTML=h.map(function(n){return '<button type="button" data-v="'+esc(n)+'">'+esc(n)+'</button>'}).join('');sug.style.display=h.length?'block':'none'
    }).catch(function(){})
  }
  via.addEventListener('input',suggerisci);
  sug.addEventListener('mousedown',function(e){e.preventDefault()});
  via.addEventListener('blur',chiudi);civ.addEventListener('focus',chiudi);
  sug.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;via.value=b.getAttribute('data-v');chiudi();civ.focus()});
  document.addEventListener('click',function(e){if(!e.target.closest||!e.target.closest('.sgw'))chiudi()});
  via.addEventListener('keydown',function(e){if(e.key==='Escape')chiudi()});
  $('sg-f').addEventListener('submit',function(e){
    e.preventDefault();chiudi();
    var q=via.value.trim(),n=parseInt(civ.value,10),m=q.match(/^(.*?)[\s,]+(\d{1,4})\s*[A-Za-z]?$/);
    if(m&&isNaN(n)){q=m[1];n=parseInt(m[2],10);via.value=q;civ.value=n}
    if(sgNorm(q).length<2){msg.className='warn';msg.textContent='Scrivi il nome della via o della piazza.';return}
    window.sgCaricaGioco().then(function(){
      var nomi=sgTrova(q,1);
      if(!nomi.length){msg.className='warn';msg.textContent='Via non trovata: prova solo il cognome o la parola principale (per esempio «Gluck»).';return}
      if(isNaN(n)){msg.className='warn';msg.textContent='Scrivi anche il numero civico.';return}
      var nome=nomi[0],c=sgCivico(nome,n);via.value=nome;
      sgMostra(c.s,nome+' '+n,c.esatto,nome);
      if(document.activeElement&&document.activeElement.blur)document.activeElement.blur();
    }).catch(function(){msg.className='warn';msg.textContent='Dati del gioco non caricati. Riprova.'});
  });
}
function sgMostra(s,lab,esatto,nome){
  var G=SGG,msg=$('sg-msg'),x=G.by[s];
  if(!x){msg.className='warn';msg.textContent='Il seggio di '+lab+' (sezione '+s+') non è in classifica: è un ospedale, un carcere o una sezione nata dopo il 2001.';$('sg-res').hidden=true;return}
  msg.className='inf';msg.textContent=(lab&&esatto===false)?'Il numero '+lab.replace(/^.* /,'')+' non è nello stradario: ho preso il civico più vicino di '+nome+'.':'';
  $('sg-res').hidden=false;
  var N=G.N,best=G.all[0],worst=G.all[G.all.length-1],caso=G.caso.indexOf(s)>=0,pct=Math.round(100*(N-x.r)/(N-1));
  $('sg-t').textContent=(lab?lab+' · ':'')+'sezione '+x.s+' · '+(x.n||'municipio '+x.m);
  $('sg-n').innerHTML=f1(x.d)+'<small>punti da Milano</small>';
  var f=x.s===best.s?'È il seggio più vicino al voto di Milano, a pari merito con la 1420 di Corvetto: vota come un campione estratto a caso dalla città.'
    :caso?'Vota come un campione estratto a caso dalla città: è tra i 13 seggi su '+f0(N)+' che ci riescono. Posto '+f0(x.r)+' su '+f0(N)+'.'
    :'È più simile a Milano di '+pct+' seggi su 100 (posto '+f0(x.r)+' su '+f0(N)+'). Il più simile, in via Gluck, ha '+f1(best.d)+'; il più lontano, a Brera, '+f1(worst.d)+'.';
  $('sg-p').innerHTML=esc(f)+' <a href="#ch-segmap">È cerchiato in rosso sulla mappa.</a>';
  SGP=s;if(SG)sgMarca(s);
  var rs=function(){sgScala(x);sgSpark(x)};rs();
  if(!sgMostra.reg){sgMostra.reg=true;RD.push(function(){if(SGP&&!$('sg-res').hidden){var z=SGG.by[SGP];sgScala(z);sgSpark(z)}})}
}
function sgScala(x){
  var G=SGG,box=$('ch-sgscala'),W=width('ch-sgscala'),H=112,l=8,r=W-8,xm=24,y0=48,y1=76;
  function X(d){return l+(r-l)*Math.min(d,xm)/xm}
  var s=svgOpen(W,H);
  G.all.forEach(function(z){s+=L(X(z.d),y0,X(z.d),y1,'#c3c8d0',.8)});
  s+=L(l,y1,r,y1,C.ink,1);
  for(var v=0;v<=xm;v+=4)s+=T(X(v),y1+16,v,{a:v===0?'start':v===xm?'end':'middle',c:'m'});
  var b=G.all[0],w=G.all[G.all.length-1];
  s+=L(X(b.d),y0-12,X(b.d),y0,C.ink,1.2)+T(X(b.d)+4,16,'via Gluck: '+f1(b.d),{c:'b'});
  s+=L(X(w.d),y0-12,X(w.d),y0,C.ink,1.2)+T(X(w.d)-4,16,'Brera: '+f1(w.d),{a:'end',c:'b'});
  var med=SG?SG.mediana:G.raw.med;
  s+=L(X(med),y0-4,X(med),y0,C.ink,1.2)+T(X(med),y0-8,'tipico '+f1(med),{a:'middle',c:'m'});
  s+='<rect x="'+r1(X(x.d)-3)+'" y="'+(y0-6)+'" width="6" height="'+(y1-y0+12)+'" fill="#0b3a6f" stroke="#fff" stroke-width="1.5"/>';
  var xa=X(x.d),an=xa>W-70?'end':xa<60?'start':'middle';
  s+=T(xa,H-6,'il tuo seggio: '+f1(x.d),{a:an,c:'b',f:'#0b3a6f'});
  box.innerHTML=s+'</svg>';
}
function sgSpark(x){
  var G=SGG,box=$('ch-sgspark'),W=width('ch-sgspark'),H=170,l=30,r=W-4,B=H-34,n=x.e.length,bw=(r-l)/n,el=G.raw.el;
  var vals=x.e.filter(function(v){return v!=null}).concat(G.med),ym=Math.max(8,Math.ceil(Math.max.apply(null,vals)/4)*4);
  function Y(v){return B-(B-10)*v/ym}
  var s=svgOpen(W,H);
  [0,ym/2,ym].forEach(function(v){s+=L(l,Y(v),r,Y(v),v?C.grid:C.axis,1)+T(l-5,Y(v)+4,f0(v),{a:'end',c:'m'})});
  x.e.forEach(function(v,i){var cx=l+i*bw,tp='<b>'+esc(el[i])+'</b><br>il tuo seggio: '+(v==null?'n.d.':f1(v)+' punti')+'<br>seggio tipico: '+f1(G.med[i])+' punti';
    if(v!=null)s+='<rect x="'+r1(cx+1.5)+'" y="'+r1(Y(v))+'" width="'+r1(bw-3)+'" height="'+r1(B-Y(v))+'" fill="#4f93cf"'+tip(tp)+'/>';
    s+=L(cx+1,Y(G.med[i]),cx+bw-1,Y(G.med[i]),C.ink,2.4);
    s+='<rect x="'+r1(cx)+'" y="10" width="'+r1(bw)+'" height="'+(B-10)+'" fill="transparent"'+tip(tp)+'/>';
    if(i%2===0)s+=T(cx+bw/2,B+16,el[i].slice(-4),{a:'middle',c:'m'})});
  s+=L(l,B,r,B,C.ink,1)+T(l,H-6,'punti di scarto dal voto di Milano',{c:'m'});
  box.innerHTML=s+'</svg>';
  $('lg-sgspark').innerHTML='<span><i style="background:#4f93cf"></i>il tuo seggio</span><span><i style="background:#0b0d12;height:3px;vertical-align:3px"></i>il seggio tipico di quella elezione</span>';
}
function sgEstremi(){
  var G=SGG;
  function riga(z){return '<button type="button" data-s="'+z.s+'" title="Sezione '+z.s+'"><b>'+f1(z.d)+'</b> '+z.s+' · '+esc(z.n||'municipio '+z.m)+'</button>'}
  $('sg-top').innerHTML=G.all.slice(0,5).map(riga).join('');
  $('sg-bot').innerHTML=G.all.slice(-5).reverse().map(riga).join('');
  [$('sg-top'),$('sg-bot')].forEach(function(b){b.addEventListener('click',function(e){var q=e.target.closest('button');if(!q)return;
    sgMostra(+q.getAttribute('data-s'),'',true,'');$('sg-res').scrollIntoView({behavior:'smooth',block:'start'})})});
}
