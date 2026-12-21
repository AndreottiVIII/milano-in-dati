/* ---------- la forbice tra casa e cibo: un piccolo grafico per area, Milano grande ---------- */
function csForbice(){
  var box=$('ch-cs1'),W=width('ch-cs1'),wide=W>=700,cols=wide?4:2,gap=wide?14:12,n=FO.mesi.length;
  var G={},ord=CSP.slice();
  CSP.forEach(function(a){G[a]=csCh(a,'04')-csCh(a,'01')});
  ord.sort(function(a,b){return a==='Milano'?-1:b==='Milano'?1:G[b]-G[a]});
  var pw=(W-gap*(cols-1))/cols,hs=Math.round(pw*.78),hMi=wide?2*hs+gap+22:Math.round(Math.min(W*.66,300));
  var i22=FO.mesi.indexOf('2022-01'),i22b=FO.mesi.indexOf('2022-12'),iMezzo=FO.mesi.indexOf('2021-06');
  var s='<div style="display:grid;grid-template-columns:repeat('+cols+',minmax(0,1fr));gap:14px '+gap+'px;align-items:start">';
  ord.forEach(function(a,k){
    var mi=a==='Milano',w=mi?(wide?2*pw+gap:W):pw,h=mi?hMi:hs,neg=G[a]<0;
    var ca=FO.v[a]['04'].map(function(v){return v-100}),ci=FO.v[a]['01'].map(function(v){return v-100});
    var m={l:4,r:mi?78:4,t:8,b:19},lo=-10,hi=80;
    function X(i){return m.l+i/(n-1)*(w-m.l-m.r)}
    function Y(v){return m.t+(hi-v)/(hi-lo)*(h-m.t-m.b)}
    var cwm=(w-m.l-m.r)/(n-1);
    var col=mi?IC.mi:'#1d64a8',cibo=mi?'#ef8a90':'#8fbbe3',area=mi?'#f7b4b8':'#cfe2f3',lil='#cdb4e0';
    var pc='',pi='',ra='';
    for(var i=0;i<n;i++){pc+=(i?'L':'M')+icR1(X(i))+' '+icR1(Y(ca[i]));pi+=(i?'L':'M')+icR1(X(i))+' '+icR1(Y(ci[i]))}
    for(i=n-1;i>=0;i--)ra+='L'+icR1(X(i))+' '+icR1(Y(ci[i]));
    var sup=pi+'L'+icR1(X(n-1))+' 0L'+icR1(X(0))+' 0Z',giu=pi+'L'+icR1(X(n-1))+' '+h+'L'+icR1(X(0))+' '+h+'Z';
    var o=icSv(w,h)+'<defs><clipPath id="fa'+k+'"><path d="'+sup+'"/></clipPath><clipPath id="fb'+k+'"><path d="'+giu+'"/></clipPath></defs>';
    /* il 2022, l'anno delle bollette, in giallo */
    o+=icRect(X(i22)-cwm/2,m.t-4,X(i22b)-X(i22)+cwm,h-m.t-m.b+4,'rgba(255,213,0,.25)');
    [0,40,80].forEach(function(v){o+=icLn(m.l,Y(v),w-m.r,Y(v),v?IC.grid:IC.axis,1);if(v)o+=icTx(m.l,Y(v)-3,'+'+v,{c:'m',st:ICH})});
    [[0,'start','2016'],[60,'middle','2021'],[n-1,'end','2025']].forEach(function(t){o+=icTx(X(t[0]),h-4,t[2],{a:t[1],c:'m'})});
    /* lo spazio tra le due linee: colorato dove la casa è sopra il cibo, lilla dove è sotto */
    o+='<path d="'+pc+ra+'Z" fill="'+area+'" clip-path="url(#fa'+k+')"/><path d="'+pc+ra+'Z" fill="'+lil+'" clip-path="url(#fb'+k+')"/>';
    o+='<path d="'+pi+'" fill="none" stroke="'+cibo+'" stroke-width="1.6" stroke-linejoin="round"/><path d="'+pc+'" fill="none" stroke="'+col+'" stroke-width="'+(mi?2.4:1.8)+'" stroke-linejoin="round"/>';
    if(mi){
      var ip=0;ca.forEach(function(v,i){if(v>ca[ip])ip=i});
      o+=icDot(X(n-1),Y(ca[n-1]),3.5,col)+icDot(X(n-1),Y(ci[n-1]),3.5,cibo);
      o+=icTx(X(n-1)+8,Y(ca[n-1])+4,'casa '+icS(ca[n-1],0)+'%',{c:'b',st:'fill:'+IC.mi})+icTx(X(n-1)+8,Y(ci[n-1])+4,'cibo '+icS(ci[n-1],0)+'%',{c:'b',st:'fill:#c2434b'});
      o+=icDot(X(ip),Y(ca[ip]),5,'#FFD500',' stroke="#0b0d12" stroke-width="1.5"')+icTx(X(ip)-9,Y(ca[ip])+4,CSM[+FO.mesi[ip].slice(5)-1]+' '+FO.mesi[ip].slice(0,4)+': '+icS(ca[ip],0)+'%',{a:'end',c:'b',st:ICH});
      var yb=Y(16);o+=icLn(X(0),yb,X(iMezzo),yb,IC.mut,1.5)+icLn(X(0),yb,X(0),yb+4,IC.mut,1.5)+icLn(X(iMezzo),yb,X(iMezzo),yb+4,IC.mut,1.5)+icTx(X(iMezzo/2),yb-5,'fino a metà 2021 insieme',{a:'middle',c:'m',st:ICH});
    }
    FO.mesi.forEach(function(me,i){o+=icRect(X(i)-cwm/2,m.t-4,cwm,h-m.t-m.b+4,'transparent',icTip('<b>'+(a==='Italia'?'Italia':'Provincia di '+a)+'</b>, '+CSM[+me.slice(5)-1]+' '+me.slice(0,4)+'<br>Casa: '+icS(ca[i],1)+'%<br>Cibo: '+icS(ci[i],1)+'%<br>Forbice: '+icS(ca[i]-ci[i],1)+' punti'))});
    s+='<div'+(mi?' style="grid-column:'+(wide?'span 2':'1/-1')+(wide?';grid-row:span 2':'')+'"':'')+'><h4 style="margin:0 0 2px;font-size:'+(mi?'1.1':'.98')+'rem;line-height:1.2;display:flex;justify-content:space-between;align-items:baseline;color:'+(mi?IC.mi:IC.ink)+'">'+(a==='Italia'?'Italia':a)+'<span style="font-size:.9rem;font-weight:800;color:'+(mi?IC.mi:neg?'#7B3FA0':IC.ink)+'">'+icS(G[a],0)+'</span></h4>'+o+'</svg></div>';
  });
  box.innerHTML=s+'</div>';
  /* titolo e nota calcolati dai dati */
  var mG=G.Milano,gMax=0;
  for(var i=0;i<=iMezzo;i++)gMax=Math.max(gMax,Math.abs(FO.v.Milano['04'][i]-FO.v.Milano['01'][i]));
  var gMin=1e9;for(i=i22;i<n;i++)gMin=Math.min(gMin,FO.v.Milano['04'][i]-FO.v.Milano['01'][i]);
  var primo=CSP.every(function(k){return k==='Milano'||G[k]<mG}),negs=CSP.filter(function(k){return G[k]<0});
  var cc=csCh('Milano','04'),cf=csCh('Milano','01');
  $('t-cs1').textContent=primo&&gMax<=7&&gMin>=10
    ?'Fino a metà 2021 a Milano casa e cibo salivano insieme. Poi, nel 2022, la casa è schizzata e la forbice non si è più chiusa: '+icN(mG,0)+' punti'
    :'Dal 2015 la casa è salita del '+icN(cc,0)+'% a Milano e il cibo del '+icN(cf,0)+'%: una forbice di '+icN(mG,0)+' punti';
  $('nt-cs1').innerHTML=(negs.length?'<b>'+negs.join('</b> e <b>')+'</b> '+(negs.length>1?'sono le sole aree dove':'è la sola area dove')+' oggi il cibo è salito più della casa (in lilla). A Milano succede il contrario'+(primo?', ed è la forbice più larga delle otto aree':'')+'. ':'')+'Sono aumenti rispetto al 2015, non prezzi: non dicono dove la casa o il cibo costano di più, ma dove sono saliti di più. Milano è la provincia di Milano.';
}
