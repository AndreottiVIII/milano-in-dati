/* ================= Neve e nebbia: ultima nevicata, quando nevica, gennaio 1985, giorni di gelo ================= */
var ULT=null,N85=null,MES=null;
function oggiRoma(){return new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Rome',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date())}
function gday(a,b){return Math.round((Date.parse(b+'T00:00:00Z')-Date.parse(a+'T00:00:00Z'))/86400000)}
function dl(s){var d=+s.slice(8);return (d===1?'1°':d)+' '+MESI[+s.slice(5,7)-1]+' '+s.slice(0,4)}
function dsh(s){return (+s.slice(8))+'/'+(+s.slice(5,7))+'/'+s.slice(0,4)}
function dal(s){var d=+s.slice(8);return (d===8||d===11)?'dall\'':'dal '}
function durata(n){if(n<60)return n+(n===1?' giorno':' giorni');var m=Math.round(n/30.4375);if(m<24)return m+' mesi';var a=Math.floor(m/12),r=m-a*12;return a+' anni'+(r?' e '+r+(r===1?' mese':' mesi'):'')}
function ore(n){return n===1?'un\'ora':n+' ore'}
function f1s(x){return f1(x).replace(',0','')}
function th(a){return '<th>'+a+'</th>'}
function tabella(cols,rows,cls){return '<div style="overflow-x:auto"><table class="tg'+(cls?' '+cls:'')+'"><thead><tr>'+cols.map(th).join('')+'</tr></thead><tbody>'+rows.map(function(r){return '<tr'+(r.cl?' class="'+r.cl+'"':'')+'>'+r.c.map(function(c){return '<td>'+c+'</td>'}).join('')+'</tr>'}).join('')+'</tbody></table></div>'}

/* ---------- L'ultima nevicata ---------- */
function ultima(){
  var el=$('ult-box');if(!el)return;
  if(!ULT){el.innerHTML='<p class="avv">I dati dell\'ultima nevicata non si sono caricati. Gli altri grafici della pagina funzionano.</p>';return}
  var oggi=oggiRoma(),LN=ULT.LINATE,M=ULT.MALPENSA,u=LN.ultima,v=LN.vera,rec=ULT.record;
  var gu=gday(u.data,oggi),gv=gday(v.data,oggi);
  var h='<div class="ult-g">'+
    '<div class="ult-c" style="--c:'+SNOW+'"><span class="ult-q">Da quanto non nevica a Milano?</span><b class="ult-n">'+f0(gu)+'<small> giorni</small></b>'+
    '<span class="ult-t">sono passati dall\'ultima neve a Linate, il '+dl(u.data)+': '+ore(u.ore)+(u.mista?' di pioggia mista a neve':' di neve')+'.</span></div>'+
    '<div class="ult-c" style="--c:'+INK+'"><span class="ult-q">E dall\'ultima nevicata vera?</span><b class="ult-n">'+durata(gv).replace(' e ','<small> e </small>').replace(/ (anni|mesi|mese|giorni|giorno)/g,'<small> $1</small>')+'</b>'+
    '<span class="ult-t">'+dal(v.data)+dl(v.data)+' ('+f0(gv)+' giorni): quel giorno la neve cadde per '+ore(v.ore)+'.</span></div></div>';
  var nuovo=gu>rec.giorni;
  h+='<p class="gfr">'+(nuovo?'È già il <b>periodo più lungo senza neve</b> a Linate da quando i dati sono completi (dal 1952): il precedente era di '+f0(rec.giorni)+' giorni, dal '+dl(rec.da)+' al '+dl(rec.a)+'.'
     :'Il periodo più lungo senza neve resta quello di '+f0(rec.giorni)+' giorni, dal '+dl(rec.da)+' al '+dl(rec.a)+'.')+' Negli anni 1988-90 a Linate si guardava solo ogni 3 ore: allora qualche giorno di neve può essere sfuggito.</p>';
  var ic=ULT.inverno_in_corso;
  h+='<p class="gfr">A Malpensa, 40 chilometri a nord-ovest, l\'ultima neve è del '+dl(M.ultima.data)+' ('+ore(M.ultima.ore)+').'+(ic?' Nell\'inverno '+(ic.etichetta-1)+'-'+String(ic.etichetta).slice(2)+', dal 1° novembre: '+ic.linate+(ic.linate===1?' giorno':' giorni')+' di neve a Linate e '+ic.malpensa+' a Malpensa.':'')+'</p>';
  h+=gday(ULT.dati_fino_al,oggi)>20?'<p class="avv"><b>Dati fino al '+dl(ULT.dati_fino_al)+'.</b> L\'aggiornamento è in ritardo: dopo questa data potrebbe aver nevicato.</p>':'<p class="note"><b>Dati fino al '+dl(ULT.dati_fino_al)+'.</b> Si aggiornano due volte al mese, il 2 e il 17: dopo una nevicata il conto può restare indietro fino a due settimane.</p>';
  h+='<div class="gfr" style="margin-top:1em"><b>I periodi più lunghi senza neve a Linate</b></div><div class="ch" id="ult-rank" role="img" aria-label="Barre: i periodi più lunghi tra due giorni con neve a Linate; quello in corso è il più lungo"></div>';
  h+='<div class="gfr" style="margin-top:1em"><b>Le nevicate degli ultimi quindici anni</b> a Linate: un\'asta per ogni giorno con neve, alta quanto le ore di neve (da 6 ore in su, più scura: nevicata «vera»)</div><div class="ch" id="ult-line" role="img" aria-label="Aste: i giorni con neve a Linate dal 2011, con le ore di neve; nessuna dopo il 21 novembre 2024"></div>';
  h+='<details class="piu"><summary>Come si decide cosa è una nevicata «vera»</summary><div class="in"><p>Un giorno conta come nevicata vera se a Linate la neve cade in almeno 6 ore diverse di quel giorno (ora di Greenwich), che sia di notte o di giorno. È una scelta nostra: con una soglia da 3 a 10 ore l\'ultima resterebbe la stessa, l\'8 dicembre 2021. Una nevicata «vera» non dice quanta neve è rimasta a terra: i centimetri nei dati non ci sono.</p><p>Il giorno senza neve ha un solo limite: un\'ora di neve mista a pioggia conta come un giorno con neve. Per questo la data dell\'ultima neve è più recente di quella dell\'ultima nevicata vera.</p></div></details>';
  var ult=ULT.giorni.LINATE.slice(-14).reverse();
  h+='<details class="piu"><summary>Tabella dei dati: gli ultimi giorni con neve e i periodi senza</summary><div class="in">'+tabella(['Giorno','Ore con neve','Tipo','Neve forte'],ult.map(function(g){return {c:[dsh(g[0]),String(g[1]),g[2]?'pioggia e neve':'neve',g[3]?'sì':'no'],cl:g[1]>=ULT.criterio.ore_vera?'ev':''}}))+'<p class="note">In grassetto le nevicate «vere» (almeno '+ULT.criterio.ore_vera+' ore). Dati fino al '+dl(ULT.dati_fino_al)+'.</p><p class="gfr"><b>I periodi più lunghi senza neve</b></p>'+tabella(['Dal','Al','Giorni'],[{c:[dsh(u.data),'oggi (in corso)',f0(gu)],cl:"ev"}].concat(rec.classifica.map(function(c){return {c:[dsh(c.da),dsh(c.a),f0(c.giorni)]}})))+'</div></details>';
  el.innerHTML=h;
  /* barre: i periodi piu' lunghi */
  var rows=[{da:u.data,a:oggi,g:gu,now:true}].concat(rec.classifica.map(function(c){return {da:c.da,a:c.a,g:c.giorni}}));
  var W=width('ult-rank'),RH=36,mx=Math.max.apply(null,rows.map(function(r){return r.g})),bw=W-52,s=svgOpen(W,rows.length*RH+4);
  rows.forEach(function(r,i){
    var y=i*RH,w=Math.max(2,r.g/mx*bw);
    s+=T(0,y+13,r.now?'Dal '+dsh(r.da)+', in corso':dsh(r.da)+' - '+dsh(r.a),{c:r.now?'b':'m'});
    s+='<rect x="0" y="'+(y+19)+'" width="'+r1(w)+'" height="11" rx="2" fill="'+(r.now?SNOW:'#b9c4d1')+'"/>';
    s+=T(w+7,y+29,f0(r.g),{c:'b'});
    s+='<rect x="0" y="'+y+'" width="'+W+'" height="'+RH+'" fill="transparent"'+tip('<b>'+(r.now?'Periodo in corso':'Dal '+dl(r.da)+' al '+dl(r.a))+'</b><br>'+f0(r.g)+' giorni senza neve a Linate')+'/>';
  });
  $('ult-rank').innerHTML=s+'</svg>';
  /* aste: giorni con neve dal 2011 */
  var G=ULT.giorni.LINATE,W2=width('ult-line'),H=170,ML=22,MR=8,top=16,base=H-34,ph=base-top-6,d0='2011-01-01',tot=gday(d0,oggi)+10,
      X=function(d){return ML+gday(d0,d)/tot*(W2-ML-MR)},Y=function(o){return base-o/24*ph},s2=svgOpen(W2,H);
  [0,6,12,24].forEach(function(o){s2+=L(ML,Y(o),W2-MR,Y(o),o===0?'#9aa1ad':GRID,1)+T(ML-5,Y(o)+4.5,String(o),{a:'end',c:'m'})});
  s2+=T(ML,10,'ore di neve in un giorno',{c:'m'});
  var xu=X(u.data),xo=X(oggi);
  s2+='<rect x="'+r1(xu)+'" y="'+top+'" width="'+r1(xo-xu)+'" height="'+(base-top)+'" fill="#f4f5f7"/>'+T(W2-MR,Y(21),f0(gu)+' giorni',{a:'end',c:'b',st:'font-size:14px'})+T(W2-MR,Y(21)+15,'senza neve',{a:'end',c:'m'});
  s2+=L(ML,base,W2-MR,base,'#9aa1ad',1);
  for(var y=2011;y<=2026;y++){var xx=X(y+'-01-01');s2+=L(xx,base,xx,base+4,'#9aa1ad',1);if(y%2===1||W2>520)s2+=T(xx,base+17,String(y),{a:'middle',c:'m'})}
  G.forEach(function(g){var x=X(g[0]),vera=g[1]>=ULT.criterio.ore_vera;
    s2+=L(x,Y(g[1]),x,base,vera?'#0b3a6f':'#4f93cf',vera?3:2)+'<rect x="'+r1(x-5)+'" y="'+top+'" width="10" height="'+(base-top)+'" fill="transparent"'+tip('<b>'+dl(g[0])+'</b><br>'+ore(g[1])+(g[2]?' di pioggia mista a neve':' di neve')+(g[3]?'<br>neve forte':'')+(vera?'<br>nevicata «vera»':''))+'/>'});
  var xv=X(v.data);s2+=T(Math.min(xv,W2-MR-70),Y(v.ore)-6,dsh(v.data),{a:xv>W2-MR-70?'start':'middle',c:'b halo'});
  s2+=T(Math.min(xu,W2-MR-10),Y(u.ore)-6-(Math.abs(xu-xv)<50?16:0),dsh(u.data),{a:'end',c:'b halo'});
  $('ult-line').innerHTML=s2+'</svg>';
}

/* ---------- Quando nevica ---------- */
function quando(){
  var el=$('ch-mesi');if(!el||!MES)return;
  var A=MES.LINATE.mesi,B=MES.LINATE.dal_2000.mesi,ms=[10,11,12,1,2,3,4],NM={10:'ott',11:'nov',12:'dic',1:'gen',2:'feb',3:'mar',4:'apr'};
  var W=width('ch-mesi'),H=200,ML=26,MR=6,top=22,base=H-26,mx=3,s=svgOpen(W,H),cw=(W-ML-MR)/ms.length,Y=function(v){return base-v/mx*(base-top)};
  [0,1,2,3].forEach(function(g){s+=L(ML,Y(g),W-MR,Y(g),g?GRID:'#9aa1ad',1)+T(ML-5,Y(g)+4.5,String(g),{a:'end',c:'m'})});
  s+=T(ML,12,'giorni di neve in un mese, in media',{c:'m'});
  ms.forEach(function(m,i){
    var x=ML+i*cw,bw=Math.min(16,cw*.32),cx=x+cw/2,a=A[m].media,b=B[m].media;
    s+='<rect x="'+r1(cx-bw-1)+'" y="'+r1(Y(a))+'" width="'+r1(bw)+'" height="'+r1(base-Y(a))+'" rx="2" fill="#4f93cf"/>';
    s+='<rect x="'+r1(cx+1)+'" y="'+r1(Y(b))+'" width="'+r1(bw)+'" height="'+r1(base-Y(b))+'" rx="2" fill="#0b3a6f"/>';
    s+=T(cx,base+16,NM[m],{a:'middle',c:'m'});
    s+='<rect x="'+r1(x)+'" y="'+top+'" width="'+r1(cw)+'" height="'+(base-top)+'" fill="transparent"'+tip('<b>'+MESI[m-1]+'</b><br>'+sw('#4f93cf')+'tutti gli inverni: '+f1(a)+' giorni<br>'+sw('#0b3a6f')+'dal 2000: '+f1(b)+' giorni')+'/>';
  });
  var cxg=ML+3*cw+cw/2;s+=T(cxg-Math.min(16,cw*.32)/2-1,Y(A[1].media)-5,f1(A[1].media),{a:'middle',c:'b halo'})+T(cxg+Math.min(16,cw*.32)/2+1,Y(B[1].media)-5,f1(B[1].media),{a:'middle',c:'b halo',f:'#0b3a6f'});
  el.innerHTML=s+'</svg>';
  var tot=0,inv=0;ms.forEach(function(m){tot+=A[m].n;if(m===12||m===1||m===2)inv+=A[m].n});
  $('t-quando').textContent='Quando nevica a Milano: '+Math.round(inv/tot*100)+' giorni di neve su 100 cadono tra dicembre e febbraio';
  $('tab-mesi').innerHTML=tabella(['Mese','Tutti gli inverni','Dal 2000'],ms.map(function(m){return {c:[MESI[m-1],f1(A[m].media),f1(B[m].media)]}}))+'<p class="note">Giorni di neve in un mese, in media per inverno completo ('+MES.LINATE.inverni+' inverni; '+MES.LINATE.dal_2000.inverni+' dal 2000). Linate.</p>';
}

/* ---------- Gennaio 1985 ---------- */
var GM='−9,4';
function giorno85(g){return +g.d.slice(8)}
function n85(){
  var el=$('ch-85');if(!el||!N85)return;
  var D=N85.giorni,B=N85.brera,W=width('ch-85'),ML=30,MR=6,cw=(W-ML-MR)/31,top=20,tb=130,bot=tb+112;
  var Y=function(t){return top+(12-t)/24*(tb-top)},X=function(d){return ML+(d-.5)*cw};
  var H=bot+60,s=svgOpen(W,H);
  /* banda 13-18 */
  s+='<rect x="'+r1(ML+12*cw)+'" y="'+(top-8)+'" width="'+r1(6*cw)+'" height="'+(H-top-26)+'" fill="#eaf3fb"/>'+T(ML+15*cw,top-1,'13-18: nevica',{a:'middle',c:'b',st:'font-size:12px'});
  [-10,0,10].forEach(function(t){s+=L(ML,Y(t),W-MR,Y(t),t===0?INK:GRID,t===0?1.2:1)+T(ML-5,Y(t)+4.5,(t<0?'−':'')+Math.abs(t),{a:'end',c:'m'})});
  s+=T(2,top-8,'°C',{c:'m'});
  D.forEach(function(g){var d=giorno85(g),gelo=g.tmax<0,x=X(d),bwid=Math.max(3,Math.min(8,cw*.5));
    s+='<rect x="'+r1(x-bwid/2)+'" y="'+r1(Y(g.tmax))+'" width="'+r1(bwid)+'" height="'+r1(Math.max(2,Y(g.tmin)-Y(g.tmax)))+'" rx="1.5" fill="'+(gelo?'#0b3a6f':'#4f93cf')+'"/>';
  });
  /* neve */
  var r0=bot-30;s+=T(ML,r0-14,'neve a Linate',{c:'m'})+T(ML,r0+36,'neve a Malpensa',{c:'m'});
  D.forEach(function(g){var d=giorno85(g),x=X(d),fr=Math.min(4.6,cw*.42);
    if(g.li)s+=flake(x,r0+2,fr,g.lih?INK:SNOW,g.lih?2.3:1.8);
    if(g.ma)s+=flake(x,r0+52,fr,g.mah?INK:SNOW,g.mah?2.3:1.8);
    s+='<rect x="'+r1(x-cw/2)+'" y="'+top+'" width="'+r1(cw)+'" height="'+(H-top-26)+'" fill="transparent"'+tip('<b>'+d+' gennaio 1985</b><br>Brera: minima '+f1(g.tmin)+' °C, massima '+f1(g.tmax)+' °C'+(g.tmax<0?'<br>gelo tutto il giorno':'')+'<br>Linate: '+(g.li?(g.lih?'neve forte':'neve'):'niente neve')+'<br>Malpensa: '+(g.ma?(g.mah?'neve forte':'neve'):'niente neve'))+'/>';
  });
  /* asse giorni */
  var ya=H-24;s+=L(ML,ya,W-MR,ya,'#9aa1ad',1);
  [1,5,10,15,20,25,31].forEach(function(d){s+=T(X(d),ya+16,String(d),{a:'middle',c:'m'})});
  /* etichette dirette */
  var gm=D.filter(function(g){return g.d===B.minima_data})[0],xm=X(giorno85(gm));
  s+=T(xm+8,Y(gm.tmin)+4,GM+' °C',{c:'b halo',st:'font-size:12px'});
  el.innerHTML=s+'</svg>';
  $('lg-85').innerHTML='<span><i style="background:#0b3a6f"></i>massima sotto zero</span><span><i style="background:#4f93cf"></i>massima sopra zero</span><span>'+flake(7,7,5,SNOW,1.8).replace('<path','<svg width="14" height="14" style="margin-right:5px;flex:none"><path').replace('/>','/></svg>')+'neve</span><span>'+flake(7,7,5,INK,2.3).replace('<path','<svg width="14" height="14" style="margin-right:5px;flex:none"><path').replace('/>','/></svg>')+'neve forte</span>';
  var fo=D.filter(function(g){return g.lih||g.mah}).map(giorno85);
  $('t-85').textContent='Gennaio 1985: circa 90 centimetri di neve a Milano, dopo '+B.serie_gelo+' giorni sempre sotto zero';
  $('tri-85').innerHTML='<div style="--c:'+SNOW+'"><span>di neve a Milano, secondo ARPA Lombardia</span><b>~90<small> cm</small></b></div>'+
    '<div style="--c:#0b3a6f"><span>di gelo tutto il giorno, dal '+(+B.gelo_da.slice(8))+' al '+(+B.gelo_a.slice(8))+' gennaio (massima sotto zero a Brera)</span><b>'+B.serie_gelo+'<small> giorni</small></b></div>'+
    '<div style="--c:#4f93cf"><span>la minima di Brera, l\''+(+B.minima_data.slice(8))+' gennaio</span><b>'+GM+'<small> °C</small></b></div>';
  $('p-85').innerHTML='Fu anche il <b>gennaio più freddo dal 1950</b> a Brera: '+f1(B.gen_medio).replace('-','−')+' °C di media, il quarto dal 1900 dopo il 1947, il 1945 e il 1940. La neve cadde dal 13 al 18 a Linate e a Malpensa, con neve forte il '+fo.join(' e il ')+'. A Milano si fermarono i mezzi pubblici, tranne la metropolitana, e crollò la copertura del velodromo Vigorelli (<a href="https://www.ilpost.it/2025/01/13/grande-nevicata-1985-italia/">Il Post</a>). I centimetri cambiano a seconda di chi li racconta (alcune ricostruzioni parlano di 70-80 in centro): qui si usa il dato di ARPA Lombardia.';
  $('tab-85').innerHTML=tabella(['Giorno','Minima °C','Massima °C','Linate','Malpensa'],D.map(function(g){return {c:[String(giorno85(g)),f1(g.tmin),f1(g.tmax),g.li?(g.lih?'neve forte':'neve'):'–',g.ma?(g.mah?'neve forte':'neve'):'–'],cl:g.li||g.ma?'ev':''}}))+'<p class="note">Brera: serie di Brera della pagina Temperature. Neve: codici di neve in atto (NOAA); Linate osservava ogni 3 ore, Malpensa ogni ora.</p>';
}
var MS=['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'];
function pshort(da,a){var d1=+da.slice(8),d2=+a.slice(8),m1=+da.slice(5,7)-1,m2=+a.slice(5,7)-1,y1=da.slice(0,4),y2=a.slice(0,4);
  if(m1===m2&&y1===y2)return d1+'-'+d2+' '+MS[m1]+' '+y1;if(y1===y2)return d1+' '+MS[m1]+' - '+d2+' '+MS[m2]+' '+y1;return d1+' '+MS[m1]+' '+y1+' - '+d2+' '+MS[m2]+' '+y2}
function tabEv(){
  var el=$('tab-ev');if(!el||!N85)return;
  var E=N85.eventi;
  var mx=E.reduce(function(a,b){return b.n>a.n?b:a}),e85=E.filter(function(e){return e.da==='1985-01-13'})[0];
  $('t-ev').textContent='Sei giorni di fila con la neve nel 1985, '+(mx.n===7?'sette':mx.n)+' nel gennaio '+mx.da.slice(0,4)+': le grandi nevicate a confronto';
  el.innerHTML=tabella(['Periodo','Giorni','Forte','Min.','Max.'],E.map(function(e){
    var b=e.da==='1985-01-13';
    var p=pshort(e.da,e.a);
    return {cl:b?'ev':'',c:[b?'<b>'+p+'</b>':p,b?'<b>'+e.n+'</b>':String(e.n),e.h?String(e.h):'–',f1(e.tmin).replace('-','−'),f1(e.tmax).replace('-','−')]};
  }),'wr');
}
function gelo(){
  var el=$('ch-gelo');if(!el||!N85)return;
  var G=N85.ghiaccio,W=width('ch-gelo'),H=190,ML=24,MR=6,top=26,base=H-28,mx=25,cw=(W-ML-MR)/G.length,s=svgOpen(W,H),Y=function(v){return base-v/mx*(base-top)};
  [0,10,20].forEach(function(g){s+=L(ML,Y(g),W-MR,Y(g),g?GRID:'#9aa1ad',1)+T(ML-5,Y(g)+4.5,String(g),{a:'end',c:'m'})});
  s+=T(ML,12,'giorni all\'anno con la massima sotto zero',{c:'m'});
  var lab={1956:1,1963:1,1985:1};
  G.forEach(function(g,i){var x=ML+i*cw,bw=Math.max(1.6,cw-1.4);
    if(g.n>0)s+='<rect x="'+r1(x+.7)+'" y="'+r1(Y(g.n))+'" width="'+r1(bw)+'" height="'+r1(base-Y(g.n))+'" rx="1" fill="'+(g.y===1985?'#0b3a6f':'#4f93cf')+'"/>';
    if(lab[g.y])s+=T(g.y===1954?x:x+cw/2,Y(g.n)-5,g.y+': '+g.n,{a:g.y===1954?'start':'middle',c:'b halo'});
    s+='<rect x="'+r1(x)+'" y="'+top+'" width="'+r1(cw)+'" height="'+(base-top)+'" fill="transparent"'+tip('<b>'+g.y+'</b><br>'+g.n+(g.n===1?' giorno':' giorni')+' con la massima sotto zero'+(g.y===2026?'<br>fino al 9 dicembre':''))+'/>';
  });
  s+=L(ML,base,W-MR,base,'#9aa1ad',1);
  [1960,1970,1980,1990,2000,2010,2020].forEach(function(y){var x=ML+(y-G[0].y)*cw+cw/2;s+=L(x,base,x,base+4,'#9aa1ad',1)+T(x,base+17,String(y),{a:'middle',c:'m'})});
    el.innerHTML=s+'</svg>';
  var B=N85.brera;
  var g56=G.filter(function(g){return g.y===1956})[0].n;$('t-gelo').textContent='Giorni interi sotto zero a Milano: '+g56+' nel 1956, '+B.giorni_max_sotto_zero+' nel 1985';
  var an=G.filter(function(g){return g.n>0});
  $('tab-gelo').innerHTML=tabella(['Anno','Giorni con la massima sotto zero'],an.map(function(g){return {c:[String(g.y),String(g.n)],cl:g.y===1985?'ev':''}}))+'<p class="note">Tutti gli altri anni dal 1951 hanno 0 giorni. Serie di Brera fino al 9 dicembre 2026.</p>';
}
function extra(){ultima();quando();n85();tabEv();gelo()}
