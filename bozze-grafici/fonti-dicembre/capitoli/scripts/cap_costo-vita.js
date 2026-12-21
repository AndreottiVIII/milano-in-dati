/* ---------- il pane e il lavoro, dal 1605 ---------- */
var SV,SVR={};
var SVC={mi:'#E30613',it:'#5f6673',uova:'#0072BC',burro:'#F58220',vino:'#7B3FA0',vitello:'#8C5A32',segale:'#8C5A32',frumento:'#F58220',rif:'#c3c8d0',buco:'rgba(11,13,18,.06)'};
var SVT={milano_pane:{dove:'Milano',cosa:'pane',col:SVC.mi},milano_frumento:{dove:'Milano',cosa:'frumento',col:SVC.mi},italia_pane_1:{dove:'Italia',cosa:'pane',col:SVC.it},italia_pane_2:{dove:'Italia',cosa:'pane',col:SVC.it},milano_oggi:{dove:'Milano',cosa:'pane',col:SVC.mi}};
function svN(x){return x>=10?icN(x,0):x>=1?icN(x,1):icN(x,2)}
function svMedia(a,i0,i1){var s=0,n=0;for(var i=i0;i<=i1;i++)if(a[i]!=null){s+=a[i];n++}return n?s/n:null}
function svInit(){
  SVR.y={};SV.lavoro_pane.forEach(function(r){SVR.y[r.anno]=r});
  var a=$('sv-anno');function on(){svGiorno()}a.addEventListener('input',on);a.addEventListener('change',on);
}
function svOre(r){return r.anno>=1953?' (circa '+icN(r.giornate_10kg_muratore*8,1)+' ore di lavoro)':''}
function svMoneta(r,v){var d=r.valuta==='euro'?2:r.valuta==='lire'&&v>=100?0:2;return icN(v,d)+' '+(r.valuta==='euro'?'€':r.valuta)}
/* 1. giornate di paga per 10 chili, dal 1605 */
function svLungo(){
  var box=$('ch-sv1'),W=width('ch-sv1'),mob=W<500,mL=30,mR=mob?48:64,top=44,pH=mob?230:280,Y0=1605,Y1=2025,YM=5,
      X=function(a){return mL+(a-Y0)/(Y1-Y0)*(W-mL-mR)},Y=function(v){return top+pH-v/YM*pH},base=top+pH,H=base+26,s=icSv(W,H),R=SV.lavoro_pane;
  /* anni senza dati */
  [[1913.5,1952.5],[2010.5,2021.5]].forEach(function(b){s+=icRect(X(b[0]),top,X(b[1])-X(b[0]),pH,SVC.buco)});
  var xm=(X(1913.5)+X(1952.5))/2;s+='<text x="'+icR1(xm+4)+'" y="'+icR1(top+pH/2)+'" text-anchor="middle" class="m" transform="rotate(-90 '+icR1(xm+4)+' '+icR1(top+pH/2)+')">nessun dato</text>';
  for(var v=0;v<=YM;v++)s+=icLn(mL,Y(v),W-mR+4,Y(v),v===0?IC.axis:IC.grid,1)+icTx(mL-5,Y(v)+4,String(v),{a:'end',c:'m'});
  [1650,1700,1750,1800,1850,1900,1950,2000].forEach(function(a){if(mob&&a%100!==0)return;s+=icLn(X(a),base,X(a),base+4,IC.axis,1)+icTx(X(a),base+17,String(a),{a:'middle',c:'m'})});
  /* tratti in alto: dove e cosa */
  function fascia(a0,a1,y,txt,col,anc){var x0=X(a0),x1=X(a1);s+=icRect(x0,y,Math.max(2,x1-x0),3,col);var tx=anc==='end'?x1:anc==='start'?x0:(x0+x1)/2;s+=icTx(tx,y-4,txt,{a:anc||'middle',c:'b',st:'font-size:12px;fill:'+col})}
  fascia(1605,1860.5,16,'Milano',SVC.mi);fascia(1860.5,2010.5,16,'Italia',SVC.it);s+=icRect(X(2021.5),16,X(2025)-X(2021.5),3,SVC.mi);
  fascia(1605,1700.5,36,'pane',IC.ink2);fascia(1700.5,1860.5,36,'frumento',IC.ink2);fascia(1860.5,2025,36,'pane',IC.ink2);
  [1700.5,1860.5].forEach(function(a){s+=icLn(X(a),top-4,X(a),base,IC.ink,1,' stroke-dasharray="3 3"')});
  /* linee */
  Object.keys(SVT).forEach(function(tr){var pts=[],prev=null;R.forEach(function(r){if(r.tratto!==tr)return;if(prev!==null&&r.anno!==prev+1&&tr!=='milano_oggi')pts.push(null);pts.push([X(r.anno),Y(r.giornate_10kg_muratore)]);prev=r.anno});
    s+='<path d="'+icPath(pts)+'" fill="none" stroke="'+SVT[tr].col+'" stroke-width="'+(tr==='milano_oggi'?2:1.8)+'" stroke-linejoin="round"/>';
    if(tr==='milano_pane'||tr==='milano_oggi')pts.forEach(function(p){if(p)s+=icDot(p[0],p[1],tr==='milano_oggi'?3.5:1.6,SVT[tr].col)})});
  /* valori scritti */
  var mx=R.reduce(function(m,r){return r.giornate_10kg_muratore>m.giornate_10kg_muratore?r:m},R[0]),last=icLast(R),first=R[0],y13=SVR.y[1913];
  function lab(r,txt,anc,dx,dy,col){s+=icTx(X(r.anno)+dx,Y(r.giornate_10kg_muratore)+dy,txt,{a:anc,c:'b',st:'font-size:12px;fill:'+(col||IC.ink)+';'+ICH})}
  lab(mx,mx.anno+': '+svN(mx.giornate_10kg_muratore),'middle',0,-8,SVC.mi);
  lab(y13,'1913: '+svN(y13.giornate_10kg_muratore),'middle',0,-10,SVC.it);
  s+=icTx(X(2025)+6,Y(last.giornate_10kg_muratore)+4,svN(last.giornate_10kg_muratore),{c:'b',st:'font-size:12px;fill:'+SVC.mi});
  s+=icTx(X(2025)+6,Y(last.giornate_10kg_muratore)+18,'Milano',{c:'m'})+icTx(X(2025)+6,Y(last.giornate_10kg_muratore)+32,'oggi',{c:'m'});
  /* tocco: un anno */
  var dx=(W-mL-mR)/(Y1-Y0);
  for(var a=Y0;a<=Y1;a++){var r=SVR.y[a],tt;
    if(r)tt='<b>'+a+', '+SVT[r.tratto].dove+'</b><br>10 kg di '+r.cosa+': '+svN(r.giornate_10kg_muratore)+' giornate di paga di un muratore'+svOre(r)+(r.giornate_10kg_manovale?'<br>per un manovale: '+svN(r.giornate_10kg_manovale):'')+'<br>'+r.cosa.charAt(0).toUpperCase()+r.cosa.slice(1)+': '+svMoneta(r,r.prezzo_kg)+' al chilo<br>Paga: '+svMoneta(r,r.paga_muratore_giorno)+' al giorno';
    else tt='<b>'+a+'</b><br>'+(a>=1914&&a<=1952?'Manca una paga degli edili in una fonte libera':a>=2011&&a<=2021?'Manca il prezzo del pane misurato':a>2021?'Ci sono solo il 2022 e il 2025':'Manca la paga del muratore di quell’anno');
    s+=icRect(X(a)-dx/2,top,Math.max(dx,1),pH,'transparent',icTip(tt))}
  box.innerHTML=s+'</svg>';
  $('lg-sv1').innerHTML='<span><i class="ln" style="background:'+SVC.mi+'"></i>Milano</span><span><i class="ln" style="background:'+SVC.it+'"></i>Italia (media)</span><span><i style="background:#e7e8ea"></i>anni senza dati</span>';
  var it=R.filter(function(r){return r.tratto==='italia_pane_2'}),mn=it.reduce(function(m,r){return r.giornate_10kg_muratore<m.giornate_10kg_muratore?r:m},it[0]),y10=SVR.y[2010];
  $('t-sv1').textContent='Per 10 chili di pane un muratore lavorava '+svN(first.giornate_10kg_muratore)+' giornate nel 1605 e '+svN(last.giornate_10kg_muratore)+' (circa '+icN(last.giornate_10kg_muratore*8,0)+' ore) a Milano nel '+last.anno+'; nel '+mx.anno+' ne servivano '+svN(mx.giornate_10kg_muratore);
  $('nt-sv1').textContent='Il punto più basso è nel '+mn.anno+', con la media italiana: '+svN(mn.giornate_10kg_muratore)+' giornate. Oggi a Milano il pane costa più della media italiana: '+icN(last.prezzo_kg,2)+' € al chilo nel '+last.anno+', contro '+icN(y10.prezzo_kg,2)+' € in Italia nel 2010; una giornata di 8 ore di un operaio edile qualificato vale '+icN(last.paga_muratore_giorno,0)+' € lordi. Fino al 1913 la giornata era più lunga di 8 ore, e la paga non arrivava nei giorni di festa e di pioggia.';
}
/* 2. un giorno di paga: burro, uova, vino, carne (1701-1860), disegnati in scala */
var SVG2=[{k:'burro_kg',n:'Burro',u:'kg',d:1,f:'blocco'},{k:'uova',n:'Uova',u:'uova',d:0,f:'cesto'},{k:'vino_l',n:'Vino bianco',u:'litri',d:1,f:'brocca'},{k:'vitello_kg',n:'Carne di vitello',u:'kg',d:1,f:'carne'}];
var SVK={on:{a:'#2f3440',b:'#5f6673',c:'#0b0d12'},off:{a:'#c3c8d0',b:'#dfe2e6',c:'#9aa1ad'}};
function svFmt(o,v){return icN(v,o.d)+' '+o.u}
function svCap(mx,st){return Math.ceil(mx/st)*st}
/* panetto di burro: l'area della faccia davanti è proporzionale ai chili */
function svBlocco(bx,by,cw,hb,v,mx,K){
  var hM=hb*0.6,wM=Math.min(cw-34,hM*1.9),dM=hM*0.3,kM=dM*0.9,x0=bx+6,base=by+hb,s=Math.sqrt(v/mx),w=wM*s,h=hM*s,dd=dM*s,sk=kM*s,o='';
  function P(a){return '<path d="M'+a.map(function(p){return icR1(p[0])+' '+icR1(p[1])}).join('L')+'Z"'}
  o+=P([[x0,base-hM],[x0+kM,base-hM-dM],[x0+kM+wM,base-hM-dM],[x0+kM+wM,base-dM],[x0+wM,base],[x0,base]])+' fill="none" stroke="'+IC.axis+'" stroke-width="1" stroke-dasharray="3 3"/>';
  o+=P([[x0,base-h],[x0+sk,base-h-dd],[x0+sk+w,base-h-dd],[x0+w,base-h]])+' fill="'+K.b+'"/>';
  o+=P([[x0+w,base-h],[x0+w+sk,base-h-dd],[x0+w+sk,base-dd],[x0+w,base]])+' fill="'+K.c+'"/>';
  o+=icRect(x0,base-h,w,h,K.a);
  return o;
}
/* pezzo di carne con l'osso: l'area è proporzionale ai chili */
var SVCARNE='M.08 .42C.02 .16 .3 .02 .55 .05C.82 .08 1 .26 .96 .52C.92 .8 .62 .86 .44 .8C.28 .75 .12 .66 .08 .42Z';
function svCarne(bx,by,cw,hb,v,mx,K){
  var wM=Math.min(cw-16,hb*1.25),hM=wM*0.8,x0=bx+6,base=by+hb,s=Math.sqrt(v/mx),o='';
  function tr(sc){return ' transform="translate('+icR1(x0)+' '+icR1(base-hM*sc*0.86)+') scale('+icR1(wM*sc)+' '+icR1(hM*sc)+')"'}
  o+='<path d="'+SVCARNE+'"'+tr(1)+' fill="none" stroke="'+IC.axis+'" stroke-width="1" stroke-dasharray="3 3" vector-effect="non-scaling-stroke"/>';
  o+='<path d="'+SVCARNE+'"'+tr(s)+' fill="'+K.a+'"/>';
  o+='<path d="M.2 .45C.3 .3 .5 .25 .7 .3" fill="none" stroke="'+K.b+'" stroke-width="2" vector-effect="non-scaling-stroke"'+tr(s)+'/>';
  o+='<circle cx=".68" cy=".52" r=".075"'+tr(s)+' fill="#fff"/>';
  return o;
}
/* brocca: il livello del vino è proporzionale ai litri (pareti dritte) */
function svBrocca(bx,by,cw,hb,v,cap,K){
  var jw=Math.min(cw-62,hb*0.72),jx=bx+12,jt=by+10,jb=by+hb,jh=jb-jt,lv=jh*v/cap,o='';
  o+=icRect(jx,jb-lv,jw,lv,K.a);
  o+='<path d="M'+icR1(jx-7)+' '+icR1(jt-6)+'L'+icR1(jx)+' '+icR1(jt+4)+'V'+icR1(jb-6)+'Q'+icR1(jx)+' '+icR1(jb)+' '+icR1(jx+6)+' '+icR1(jb)+'H'+icR1(jx+jw-6)+'Q'+icR1(jx+jw)+' '+icR1(jb)+' '+icR1(jx+jw)+' '+icR1(jb-6)+'V'+icR1(jt)+'H'+icR1(jx+4)+'" fill="none" stroke="'+K.c+'" stroke-width="2" stroke-linejoin="round"/>';
  o+='<path d="M'+icR1(jx+jw)+' '+icR1(jt+jh*0.15)+'C'+icR1(jx+jw+18)+' '+icR1(jt+jh*0.15)+' '+icR1(jx+jw+18)+' '+icR1(jt+jh*0.6)+' '+icR1(jx+jw)+' '+icR1(jt+jh*0.6)+'" fill="none" stroke="'+K.c+'" stroke-width="2"/>';
  for(var t=5;t<=cap;t+=5){var yy=jb-jh*t/cap;o+=icLn(jx+jw+20,yy,jx+jw+25,yy,IC.axis,1)+icTx(jx+jw+28,yy+4,t+' l',{c:'m'})}
  return o;
}
/* cesto: l'altezza delle uova è proporzionale al numero */
function svCesto(bx,by,cw,hb,v,cap,K){
  var jw=Math.min(cw-56,hb*0.8),jx=bx+10,jt=by+18,jb=by+hb,jh=jb-jt,lv=jh*v/cap,o='',r=6.5;
  o+='<path d="M'+icR1(jx+4)+' '+icR1(jt)+'C'+icR1(jx+4)+' '+icR1(by-6)+' '+icR1(jx+jw-4)+' '+icR1(by-6)+' '+icR1(jx+jw-4)+' '+icR1(jt)+'" fill="none" stroke="'+K.c+'" stroke-width="2"/>';
  if(lv>0){var top=jb-lv,d='M'+icR1(jx)+' '+icR1(jb)+'V'+icR1(top+r),n=Math.max(1,Math.round(jw/(2*r))),ww=jw/n;
    for(var i=0;i<n;i++)d+='A'+icR1(ww/2)+' '+icR1(r)+' 0 0 1 '+icR1(jx+(i+1)*ww)+' '+icR1(top+r);
    o+='<path d="'+d+'V'+icR1(jb)+'Z" fill="'+K.a+'"/>'}
  o+='<path d="M'+icR1(jx)+' '+icR1(jt)+'V'+icR1(jb-5)+'Q'+icR1(jx)+' '+icR1(jb)+' '+icR1(jx+5)+' '+icR1(jb)+'H'+icR1(jx+jw-5)+'Q'+icR1(jx+jw)+' '+icR1(jb)+' '+icR1(jx+jw)+' '+icR1(jb-5)+'V'+icR1(jt)+'" fill="none" stroke="'+K.c+'" stroke-width="2"/>';
  for(var t=20;t<=cap;t+=20){var yy=jb-jh*t/cap;o+=icLn(jx+jw+4,yy,jx+jw+9,yy,IC.axis,1)+icTx(jx+jw+12,yy+4,String(t),{c:'m'})}
  return o;
}
function svGiorno(){
  var G=SV.milano_giorno,y=+$('sv-anno').value,i=y-1701,box=$('ch-sv2'),W=width('ch-sv2'),mob=W<500,gap=mob?14:40,cw=Math.min((W-gap)/2,260),hb=mob?96:120,rh=24+hb+48,H=SVG2.length*rh,s=icSv(W,H);
  $('sv-anno-v').textContent=y;
  SVG2.forEach(function(o,k){var a=G[o.k],mx=Math.max.apply(null,a),y0=k*rh,v=a[i],v0=a[0],by=y0+26;
    var cap=o.f==='brocca'?svCap(mx,5):o.f==='cesto'?svCap(mx,20):mx;
    s+=icTx(0,y0+15,o.n,{c:'b',st:'font-size:14px'})+icTx(icTw(o.n,14,true)+8,y0+15,icS((v/v0-1)*100,0)+'% rispetto al 1701',{c:'m'});
    [[0,v0,SVK.off,1701],[1,v,SVK.on,y]].forEach(function(c){var bx=c[0]*(cw+gap),f=o.f==='blocco'?svBlocco:o.f==='carne'?svCarne:o.f==='brocca'?svBrocca:svCesto;
      s+=f(bx,by,cw,hb,c[1],cap,c[2]);
      s+=icTx(bx,by+hb+18,c[3]+': ',{c:c[0]?'b':'m',st:'font-size:'+(c[0]?13:12)+'px'})+icTx(bx+icTw(c[3]+': ',c[0]?13:12,!!c[0]),by+hb+18,svFmt(o,c[1]),{c:c[0]?'b':'m',st:'font-size:'+(c[0]?13:12)+'px'})});
    s+=icRect(0,y0,W,rh,'transparent',icTip('<b>'+o.n+'</b><br>Con un giorno di paga di un muratore:<br>'+y+': '+svFmt(o,v)+'<br>1701: '+svFmt(o,v0)+'<br>Il massimo è '+svFmt(o,mx)+' ('+G.anni[a.indexOf(mx)]+')'))});
  box.innerHTML=s+'</svg>';
  var m=G.paga_muratore_lire[i],mv=G.paga_manovale_lire[i];
  $('sv-big').innerHTML='Nel <b>'+y+'</b> la paga di un giorno era <b>'+icN(m,2)+' lire</b>: bastava per <b>'+svFmt(SVG2[0],G.burro_kg[i])+'</b> di burro, o <b>'+icN(G.uova[i],0)+' uova</b>, o <b>'+svFmt(SVG2[2],G.vino_l[i])+'</b> di vino, o <b>'+svFmt(SVG2[3],G.vitello_kg[i])+'</b> di carne di vitello. Un manovale prendeva '+icN(mv,2)+' lire, circa la metà.';
  if(svGiorno.fatto)return;svGiorno.fatto=1;
  var n=G.anni.length,parti=SVG2.map(function(o){var a=svMedia(G[o.k],0,9),b=svMedia(G[o.k],n-10,n-1);return o.n.toLowerCase().replace(' bianco','').replace('carne di vitello','carne')+' '+icS((b/a-1)*100,0)+'%'});
  $('t-sv2').textContent='In 150 anni un giorno di paga compra meno di tutto: '+parti.join(', ')+' (1851-1860 contro 1701-1710)';
  /* la paga ferma più a lungo */
  var p=G.paga_muratore_lire,best={l:0},st=0;for(var j=1;j<=n;j++){if(j===n||p[j]!==p[st]){if(j-st>best.l)best={l:j-st,a:G.anni[st],b:G.anni[j-1],v:p[st]};st=j}}
  $('nt-sv2').textContent='La paga del muratore è rimasta '+icN(best.v,2)+' lire al giorno per '+best.l+' anni, dal '+best.a+' al '+best.b+', mentre i prezzi salivano e scendevano con i raccolti. Sposta il cursore sugli anni di fame: 1801 e 1816-1817.';
}
/* 3. segale e frumento in argento, con gli eventi */
var SVEV=[
  {a:1629,su:1,n:'1628-1629: la carestia',t:'Raccolti scarsi e guerra: il pane manca e l’11 novembre 1628 a Milano la folla assalta i forni, il «tumulto di San Martino» raccontato nei Promessi sposi.'},
  {a:1632,su:0,n:'1630: la peste',t:'Si stima che sia morta circa metà della città. Negli anni dopo il prezzo crolla.'},
  {a:1709,su:1,n:'1709: il grande gelo',t:'L’inverno 1708-1709 è tra i più freddi d’Europa; Milano è appena passata all’Austria (1706), nella guerra di successione spagnola.'},
  {a:1734,su:1,n:'1733-1734: la guerra',t:'Guerra di successione polacca: alla fine del 1733 truppe francesi e piemontesi occupano Milano.'},
  {a:1801,su:1,n:'1799-1801: le guerre napoleoniche',t:'Nel 1799 arrivano Austriaci e Russi, dopo Marengo (giugno 1800) tornano i Francesi: Milano cambia padrone due volte in due anni.'},
  {a:1816,su:1,alto:1,n:'1816-1817: l’anno senza estate',t:'Nel 1815 l’eruzione del vulcano Tambora, in Indonesia, raffredda il clima: nel 1816 i raccolti vanno male in mezza Europa.'},
  {a:1847,su:1,n:'1846-1847: i raccolti scarsi',t:'Cattivi raccolti in tutta Europa; l’anno dopo, nel marzo 1848, le Cinque giornate.'}
];
function svArgento(){
  var A=SV.argento,box=$('ch-sv3'),W=width('ch-sv3'),mob=W<500,mL=34,mR=mob?62:84,top=34,pH=mob?220:260,Y0=1605,Y1=1860,YM=300,
      X=function(a){return mL+(a-Y0)/(Y1-Y0)*(W-mL-mR)},Y=function(v){return top+pH-v/YM*pH},base=top+pH,H=base+26,s=icSv(W,H),ix=function(a){return a-Y0};
  for(var v=0;v<=YM;v+=100)s+=icLn(mL,Y(v),W-mR+4,Y(v),v===0?IC.axis:IC.grid,1)+icTx(mL-5,Y(v)+4,String(v),{a:'end',c:'m'});
  [1650,1700,1750,1800,1850].forEach(function(a){s+=icLn(X(a),base,X(a),base+4,IC.axis,1)+icTx(X(a),base+17,String(a),{a:'middle',c:'m'})});
  function linea(arr,col,w){var pts=arr.map(function(v,i){return v==null?null:[X(A.anni[i]),Y(v)]});return '<path d="'+icPath(pts)+'" fill="none" stroke="'+col+'" stroke-width="'+w+'" stroke-linejoin="round"/>'}
  s+=linea(A.segale_g_moggio,SVC.segale,1.8)+linea(A.frumento_g_moggio,SVC.frumento,1.8);
  var n=A.anni.length,sl=A.segale_g_moggio[n-1],fl=A.frumento_g_moggio[n-1],e=[{y:Y(fl)+4,t:'frumento',c:SVC.frumento},{y:Y(sl)+4,t:'segale',c:SVC.segale}];icSpread(e,15,top,base);
  e.forEach(function(o){s+=icTx(X(Y1)+6,o.y,o.t,{c:'b',st:'font-size:12px;fill:'+o.c})});
  /* eventi numerati */
  SVEV.forEach(function(ev,k){var i=ix(ev.a),vv=Math.max(A.segale_g_moggio[i]||0,A.frumento_g_moggio[i]||0),x=X(ev.a),yy=ev.su?Math.max(top+2,Y(vv)-(ev.alto?36:16)):Math.min(base-12,Y(A.segale_g_moggio[i])+18);
    s+=icDot(x,yy,8,IC.ink)+icTx(x,yy+4,String(k+1),{a:'middle',c:'w',st:'font-size:12px'})+icDot(x,yy,13,'transparent',icTip('<b>'+ev.n+'</b><br>'+ev.t+'<br>Segale nel '+ev.a+': '+icN(A.segale_g_moggio[i],0)+' g d’argento al moggio'))});
  var dx=(W-mL-mR)/(Y1-Y0);
  A.anni.forEach(function(a,i){var sg=A.segale_g_moggio[i],fr=A.frumento_g_moggio[i];if(sg==null&&fr==null)return;
    s+=icRect(X(a)-dx/2,top+20,dx,pH-20,'transparent',icTip('<b>'+a+'</b><br>'+(sg!=null?icSw(SVC.segale)+'Segale: '+icN(sg,0)+' g d’argento al moggio<br>':'')+(fr!=null?icSw(SVC.frumento)+'Frumento: '+icN(fr,0)+' g<br>':'')+'Una lira conteneva '+icN(A.argento_g_per_lira[i],2)+' g d’argento'))});
  box.innerHTML=s+'</svg>';
  $('lg-sv3').innerHTML='<span><i class="ln" style="background:'+SVC.segale+'"></i>Segale</span><span><i class="ln" style="background:'+SVC.frumento+'"></i>Frumento (dal 1701)</span><span><i class="dot" style="background:'+IC.ink+'"></i>evento</span>';
  $('pp-sv3').innerHTML=SVEV.map(function(ev){return '<li><b>'+ev.n+'.</b> '+ev.t+'</li>'}).join('');
  var sg=A.segale_g_moggio.filter(function(v){return v!=null}).slice().sort(function(a,b){return a-b}),med=sg[Math.floor(sg.length/2)],imx=0;
  A.segale_g_moggio.forEach(function(v,i){if(v!=null&&v>A.segale_g_moggio[imx])imx=i});
  $('t-sv3').textContent='Il prezzo più alto in 250 anni è del '+A.anni[imx]+', l’«anno senza estate»: un moggio di segale costava '+icN(A.segale_g_moggio[imx],0)+' grammi d’argento, '+icN(A.segale_g_moggio[imx]/med,1).replace(',0','')+' volte un anno normale';
  var a0=svMedia(A.segale_g_moggio,0,4),a1=svMedia(A.segale_g_moggio,n-5,n-1),l0=svMedia(A.segale_lire_moggio,0,4),l1=svMedia(A.segale_lire_moggio,n-5,n-1);
  $('nt-sv3').textContent='Tolte le annate di fame, in argento la segale costava nel 1856-1860 quanto nel 1605-1609 ('+icN(a1,0)+' grammi contro '+icN(a0,0)+'); in lire invece '+icS((l1/l0-1)*100,0)+'%, perché la lira conteneva sempre meno argento. Un anno normale è la mediana dal 1605 al 1860: '+icN(med,0)+' grammi.';
}
