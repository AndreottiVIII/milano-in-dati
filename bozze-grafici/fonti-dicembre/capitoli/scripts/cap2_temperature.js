/* ---------- in alto: le risposte alle domande più cercate ---------- */
/* ultimi inverni (dicembre, gennaio, febbraio): media delle tre medie mensili, solo mesi validi (come records.json) */
var MEN={};
function invAnno(y){var a=MEN[(y-1)+'-12'],b=MEN[y+'-1'],c=MEN[y+'-2'];if(a==null||b==null||c==null)return null;return {anno:y,t:(a+b+c)/3,m:[a,b,c]}}
function invUltimi(n){var out=[];for(var y=AC;y>AC-60&&out.length<n;y--){var w=invAnno(y);if(w)out.unshift(w)}return out}
function invNorma(y0,y1){var v=[];for(var y=y0;y<=y1;y++){var w=invAnno(y);if(w)v.push(w.t)}return mean(v)}
var CORR_SENSORE=0.65; /* °C in più del sensore di Brera dall'11/12/2007 al 29/9/2016 (limiti dei dati) */

function risposte(){
  MEN={};D.mensile.righe.forEach(function(r){if(r[6])MEN[r[0]+'-'+r[1]]=r[2]});
  var E=D.records.giorni_estremi,Rc=D.records,fr=E.tmin_bassa[0],fr2=E.tmin_bassa[1];
  var ca=E.tmax_alta.filter(function(x){return x.valore===E.tmax_alta[0].valore});
  var a2=D.annuale.anni.filter(function(a){return a.anno===AC})[0];
  var cm=D.clima.clima_mensile,imf=0;cm.forEach(function(c,i){if(c.serie_intera.tmedia<cm[imf].serie_intera.tmedia)imf=i});
  var mf=Rc.mesi_freddi[0];
  var t1=per(AC-30,AC-1,'tmedia'),t0=per(AC-60,AC-31,'tmedia');
  var n91=D.clima.normali.filter(function(n){return n.periodo==='1991-2020'})[0].tmedia;
  var W=invUltimi(20),wf=W[0],wc=W[0];W.forEach(function(w){if(w.t<wf.t)wf=w;if(w.t>wc.t)wc=w});
  var wm=mean(W.map(function(w){return w.t})),wr=Rc.inverni_freddi[0];
  D.inv=W;
  var Q=[
    {c:'#0b3a6f',h:'record',vai:'I record',q:'Qual è stato il giorno più freddo a Milano?',n:f1(fr.valore),u:'°C',d:dmese(fr.data),
     p:'È la minima più bassa dal '+D.meta.primo_giorno.slice(0,4)+' a Brera; quel giorno la massima non andò oltre '+f1(fr.tmax)+' °C. Il secondo giorno più freddo è il '+dmese(fr2.data)+': '+f1(fr2.valore)+' °C.'},
    {c:'#F58220',h:'record',vai:'I record',q:'Qual è stato il giorno più caldo a Milano?',n:f1(ca[0].valore),u:'°C',d:ca.map(function(x){return dmese(x.data)}).join(' e '),
     p:(ca.length>1?'È la massima più alta dal '+D.meta.primo_giorno.slice(0,4)+' a Brera, a pari merito tra '+ca.length+' giorni. ':'È la massima più alta dal '+D.meta.primo_giorno.slice(0,4)+' a Brera. ')+'Nel '+AC+' il massimo è stato '+f1(a2.max_ass)+' °C, il '+dgm(a2.max_data)+'.'},
    {c:'#1d64a8',h:'mesi',vai:'Mese per mese',q:'Qual è il mese più freddo a Milano?',n:f1(cm[imf].serie_intera.tmedia),u:'°C',d:MESI[imf]+', in media dal '+D.meta.primo_giorno.slice(0,4),
     p:'Il singolo mese più freddo di sempre è '+MESI[mf.mese-1]+' '+mf.anno+': '+f1(mf.tmedia)+' °C di media. Un '+MESI[imf]+' tipico di oggi (media 1991-2020) è a '+f1(cm[imf]['1991_2020'].tmedia)+' °C.'},
    {c:'#00A651',h:'t-anni',vai:'Anno per anno',q:'Qual è la temperatura media di Milano negli ultimi 30 anni?',n:f1(t1),u:'°C',d:(AC-30)+'-'+(AC-1),
     p:'Nei 30 anni prima ('+(AC-60)+'-'+(AC-31)+') era '+f1(t0)+' °C: '+sg1(t1-t0)+' °C. Le medie di 30 anni usate come metro: '+f1(n91)+' °C nel 1991-2020, '+f1(NORM61)+' °C nel 1961-1990.'},
    {c:'#4f93cf',h:'t-inverni',vai:'Gli ultimi inverni',q:'Qual è stato l’inverno più freddo degli ultimi 20 anni?',n:f1(wf.t),u:'°C',d:'dicembre '+(wf.anno-1)+' - febbraio '+wf.anno,
     p:'Media di dicembre, gennaio e febbraio. Gli ultimi '+W.length+' inverni hanno in media '+f1(wm)+' °C; il più mite è quello finito nel '+wc.anno+' ('+f1(wc.t)+' °C). Il più freddo di sempre è quello finito nel '+wr.anno+': '+f1(wr.tmedia)+' °C.'}
  ];
  $('dom').innerHTML=Q.map(function(t){return '<a class="dq" href="#'+t.h+'" style="--c:'+t.c+'"><h3 class="q">'+t.q+'</h3><b class="n">'+t.n+'<small>'+t.u+'</small></b><span class="d">'+t.d+'</span><p>'+t.p+'</p><span class="vai">↓ '+t.vai+'</span></a>'}).join('');
}

/* ---------- gli ultimi 20 inverni ---------- */
function inverni(){
  var W=D.inv;if(!W||!W.length)return;
  var box=$('ch-inverni'),Wd=width('ch-inverni'),n=W.length,m={l:28,r:6,t:22,b:24},hh=170,H=m.t+hh+m.b,slot=(Wd-m.l-m.r)/n,bw=Math.max(8,Math.min(22,slot-4));
  var vmax=Math.ceil(Math.max.apply(null,W.map(function(w){return w.t}))+0.6),sc=hh/vmax,y0=m.t+hh;
  var wf=W[0],wc=W[0];W.forEach(function(w){if(w.t<wf.t)wf=w;if(w.t>wc.t)wc=w});
  var norma=invNorma(1991,2020);
  var s=svgOpen(Wd,H);
  for(var v=0;v<=vmax;v+=2){var yy=y0-v*sc;s+=L(m.l,yy,Wd-m.r,yy,v?C.grid:C.axis)+T(m.l-5,yy+4,v,{a:'end',c:'m'})}
  W.forEach(function(w,i){
    var x=m.l+i*slot+(slot-bw)/2,froz=w===wf,cor=w.anno>=2008&&w.anno<=2016;
    s+=vbar(x,bw,y0,y0-w.t*sc,froz?'#0b3a6f':'#8fbbe3');
    if(w===wf||w===wc||i===n-1)s+=T(x+bw/2,y0-w.t*sc-5,f1(w.t),{a:'middle',c:'b'});
    if((n-1-i)%4===0)s+=T(x+bw/2,H-6,w.anno,{a:'middle',c:'m'});
    s+='<rect x="'+r1(m.l+i*slot)+'" y="'+m.t+'" width="'+r1(slot)+'" height="'+hh+'" fill="transparent"'+tip('<b>Inverno '+(w.anno-1)+'-'+w.anno+'</b><br>media '+f1(w.t)+' °C<br>dicembre '+f1(w.m[0])+' · gennaio '+f1(w.m[1])+' · febbraio '+f1(w.m[2])+(cor?'<br>sensore un po’ alto (limiti dei dati)':''))+'/>';
  });
  var yn=y0-norma*sc;
  s+=L(m.l,yn,Wd-m.r,yn,C.ink,1.5);
  $('lg-inverni').innerHTML='<span>'+sw('#0b3a6f')+'il più freddo</span><span>'+sw('#8fbbe3')+'gli altri inverni</span><span><i class="ln" style="background:'+C.ink+'"></i>media degli inverni 1991-2020: '+f1(norma)+' °C</span>';
  box.innerHTML=s+'</svg>';
  var mia=wf.anno>=2008&&wf.anno<=2016,resta=true,mn=1e9,wmn=null;
  W.forEach(function(w){var t=w.t-(w.anno>=2008&&w.anno<=2016?CORR_SENSORE:0);if(t<mn){mn=t;wmn=w}});
  resta=wmn===wf;
  $('t-inverni').textContent='L’inverno più freddo degli ultimi '+n+' è stato il '+(wf.anno-1)+'-'+wf.anno+': '+f1(wf.t)+' °C di media, contro '+f1(mean(W.map(function(w){return w.t})))+' °C';
  $('nt-inverni').textContent=(mia?'Il sensore di Brera dal 2008 al 2016 segna circa '+f1(CORR_SENSORE)+' °C in più: '+(resta?'anche togliendo quella differenza l’inverno '+(wf.anno-1)+'-'+wf.anno+' resta il più freddo ('+f1(wf.t-CORR_SENSORE)+' °C). ':'togliendo quella differenza il più freddo sarebbe l’inverno '+(wmn.anno-1)+'-'+wmn.anno+'. '):'')+'La media degli inverni 1991-2020 è '+f1(norma)+' °C: '+(wf.t<norma?'il più freddo degli ultimi '+n+' è '+f1(norma-wf.t)+' °C sotto, il più mite '+f1(wc.t-norma)+' °C sopra.':'anche il più freddo è sopra.');
  $('tab-inverni').innerHTML='<thead><tr><th>Inverno</th><th>Dicembre</th><th>Gennaio</th><th>Febbraio</th><th>Media</th></tr></thead><tbody>'+W.slice().reverse().map(function(w){return '<tr'+(w===wf?' class="sel"':'')+'><td>'+(w.anno-1)+'-'+w.anno+'</td><td>'+f1(w.m[0])+'</td><td>'+f1(w.m[1])+'</td><td>'+f1(w.m[2])+'</td><td>'+f1(w.t)+'</td></tr>'}).join('')+'</tbody>';
}

/* ---------- l'ultimo giorno misurato a Brera (si aggiorna col giro mensile, 2 e 17 del mese) ---------- */
function giorniFra(a,b){return Math.round((Date.UTC(+b.slice(0,4),+b.slice(5,7)-1,+b.slice(8,10))-Date.UTC(+a.slice(0,4),+a.slice(5,7)-1,+a.slice(8,10)))/864e5)}
/* l'ultimo giorno della serie della pagina */
function ieriDaSerie(){
  var U=D.meta.ultimo_giorno,f=D.dec;if(!f||U.slice(0,3)!==f.da.slice(0,3))return null;
  var r=f.r[giorniFra(f.da,U)],g=riga(+U.slice(5,7),+U.slice(8,10));if(!r||!g||r[0]==null||r[1]==null)return null;
  return {giorno:U,tmin:r[0],tmax:r[1],tmedia:r[2],normale_9120:{tmin:g[GX.tn_9120],tmax:g[GX.tx_9120],tmedia:g[GX.tm_9120]},
    record:{tmax:g[GX.tx_rec],tmax_anno:g[GX.tx_rec_anno],tmin:g[GX.tn_rec],tmin_anno:g[GX.tn_rec_anno]},da_serie:true,primo_anno:+D.meta.primo_giorno.slice(0,4)};
}
function ieri(){
  var S=ieriDaSerie();D.ieriv=S;
  if(!S){$('ieri-num').innerHTML='<p class="avv">L’ultimo giorno non è disponibile in questo momento.</p>';return}
  /* posto tra tutti gli stessi giorni del calendario */
  getJ(DATA+'giorni/ordinati/'+String(+S.giorno.slice(5,7)).padStart(2,'0')+'.json').then(function(o){
    var tms=o.g[+S.giorno.slice(8,10)].tm,tm=S.tmedia;
    if(tm!=null){S.posto_dal_piu_caldo=1+tms.filter(function(x){return x>tm}).length;S.n_anni_confronto=tms.length}
  }).catch(function(){}).then(function(){draw(ieriDraw)});
}
function ieriDraw(){
  var y=D.ieriv;if(!y)return;
  var N=y.normale_9120,R=y.record,tm=y.tmedia!=null?y.tmedia:(y.tmin+y.tmax)/2;
  var nome=(+y.giorno.slice(8,10))+' '+MESI[+y.giorno.slice(5,7)-1],quando='Il '+nome;
  function dl(v,n){var d=v-n;return '<em>normale '+f1(n)+' °C<br><span class="'+(d>=0.05?'su':d<=-0.05?'giu':'')+'">'+sg1(d)+' °C</span></em>'}
  $('ieri-num').innerHTML='<p class="gd">'+esc(dlung(y.giorno))+'</p><div class="tri"><div style="--c:'+C.cold+'"><span>Minima</span><b>'+f1(y.tmin)+'<small>°C</small></b>'+dl(y.tmin,N.tmin)+'</div><div style="--c:'+C.ink+'"><span>Media</span><b>'+f1(tm)+'<small>°C</small></b>'+dl(tm,N.tmedia)+'</div><div style="--c:#F58220"><span>Massima</span><b>'+f1(y.tmax)+'<small>°C</small></b>'+dl(y.tmax,N.tmax)+'</div></div>';
  /* fascia a barre */
  var box=$('ch-ieri'),W=width('ch-ieri');
  var rows=[
    {n:'Record del '+nome+' (dal '+(y.primo_anno||1763)+')',a:R.tmin,b:R.tmax,la:f1(R.tmin)+' ('+R.tmin_anno+')',lb:f1(R.tmax)+' ('+R.tmax_anno+')',kind:'rec'},
    {n:'Media 1991-2020 del '+nome,a:N.tmin,b:N.tmax,la:f1(N.tmin),lb:f1(N.tmax),kind:'nor'},
    {n:quando,a:y.tmin,b:y.tmax,la:f1(y.tmin),lb:f1(y.tmax),kind:'day'}];
  var ml=Math.max.apply(null,rows.map(function(r){return tw(r.la,12,true)}))+10,mr=Math.max.apply(null,rows.map(function(r){return tw(r.lb,12,true)}))+10;
  var mn=Math.min.apply(null,rows.map(function(r){return r.a})),mx=Math.max.apply(null,rows.map(function(r){return r.b}));
  var st=(mx-mn)>38?10:5,lo=Math.floor(mn/st)*st,hi=Math.ceil(mx/st)*st,top=4,rh=46,H=top+rows.length*rh+24;
  var X=function(v){return ml+(v-lo)/(hi-lo)*(W-ml-mr)};
  var s=svgOpen(W,H);
  for(var v=lo;v<=hi;v+=st)s+=L(X(v),top,X(v),top+rows.length*rh,v===0?C.axis:C.grid)+T(X(v),H-6,(v<0?'−':'')+Math.abs(v),{a:'middle',c:'m'});
  s+=T(W,H-6,'°C',{a:'end',c:'m'});
  rows.forEach(function(r,i){
    var yb=top+i*rh+20,col=r.kind==='day'?'#0b3a6f':r.kind==='nor'?'#8fbbe3':'#c3c8d0',th=r.kind==='rec'?4:14,x0=X(r.a),x1=X(r.b);
    s+=T(0,top+i*rh+13,esc(r.n),{c:r.kind==='day'?'b':'m',st:r.kind==='day'?'':''});
    s+='<rect x="'+r1(x0)+'" y="'+r1(yb+(14-th)/2)+'" width="'+r1(Math.max(2,x1-x0))+'" height="'+th+'" rx="'+(th/2>4?4:th/2)+'" fill="'+col+'"/>';
    s+=T(x0-5,yb+11,r.la,{a:'end',c:'b'})+T(x1+5,yb+11,r.lb,{c:'b'});
    s+='<rect x="0" y="'+(top+i*rh)+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tip('<b>'+esc(r.n)+'</b><br>da '+r.la+' °C a '+r.lb+' °C')+'/>';
  });
  box.innerHTML=s+'</svg>';
  /* frase */
  var dif=tm-N.tmedia,quanto=Math.abs(dif)<0.05?'uguale alla':(dif>0?f1(dif)+' °C più alta della':f1(-dif)+' °C più bassa della');
  var t=quando+' la temperatura media è stata di <b>'+f1(tm)+' °C</b>: '+quanto+' media 1991-2020 del '+nome+' ('+f1(N.tmedia)+' °C).';
  if(y.posto_dal_piu_caldo){var al=y.posto_dal_piu_caldo,ba=y.n_anni_confronto-al+1;
    t+=' Tra tutti i '+nome+' dal '+y.primo_anno+' è <b>'+(al<=ba?(al===1?'il più caldo':'il '+ord(al)+' più caldo'):(ba===1?'il più freddo':'il '+ord(ba)+' più freddo'))+'</b> ('+y.n_anni_confronto+' con dati).'}
  $('nt-ieri').innerHTML=t;
  $('tab-ieri').innerHTML='<thead><tr><th>'+esc(nome)+'</th><th>Minima</th><th>Massima</th><th>Media</th></tr></thead><tbody><tr class="sel"><td>'+y.giorno.slice(0,4)+'</td><td>'+f1(y.tmin)+'</td><td>'+f1(y.tmax)+'</td><td>'+f1(tm)+'</td></tr><tr><td>Media 1991-2020</td><td>'+f1(N.tmin)+'</td><td>'+f1(N.tmax)+'</td><td>'+f1(N.tmedia)+'</td></tr><tr><td>Record</td><td>'+f1(R.tmin)+' <small>('+R.tmin_anno+')</small></td><td>'+f1(R.tmax)+' <small>('+R.tmax_anno+')</small></td><td></td></tr></tbody>';
  $('src-ieri').innerHTML='Fonte: serie di Brera di questa pagina (ARPA Lombardia, CC0). Il giorno si aggiorna due volte al mese, il 2 e il 17: qui si vede l’ultimo giorno già nella serie. Minima e massima sono prese dalle letture allo scoccare dell’ora: la massima vera è un po’ più alta.';
}

