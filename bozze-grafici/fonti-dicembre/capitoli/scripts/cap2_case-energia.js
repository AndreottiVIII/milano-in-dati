/* ---------- 2. dalla A alla G, epoca per epoca: barre al 100% (k01) ---------- */
function pianoRow(i){
  if(SEL!=null){var r=TC.nil[SEL];if(r&&r[i]&&r[i][0]>=30)return r[i];return null}
  return TC.citta[i];
}
function fgRow(r){var t=sum(r.slice(1,8));return 100*(r[6]+r[7])/t}
var PAL_COL=['#1d64a8','#4f93cf','#8fbbe3','#e1e5ea','#fdd0a6','#F58220','#bb5b08'],PAL_TXT=['#fff','#0b0d12','#0b0d12','#0b0d12','#0b0d12','#0b0d12','#fff'];
var PAL_FOC=false;
function palazzo(){
  var box=$('ch-palazzo'),W=width('ch-palazzo'),B=TC.bande,nm=SEL!=null?nomeNil(SEL):'',bw=W-54,bh=22,rh=SEL!=null?70:52,top=4,H=top+7*rh+4;
  if(!PAL_FOC){PAL_FOC=true;
    box.addEventListener('focusin',function(e){var el=e.target.closest&&e.target.closest('[data-t]');if(!el)return;var r=el.getBoundingClientRect();showTip({pageX:r.left+window.scrollX+r.width/2,pageY:r.top+window.scrollY},el)});
    box.addEventListener('focusout',function(){TIP.style.display='none'})}
  /* la scala, che fa anche da legenda: A -> G, con le due parole ai capi */
  var sw=Math.max(300,Math.floor($('lg-classi').clientWidth||W)),cw=(sw-54)/7,ls=svgOpen(sw,42);
  CL.forEach(function(k,i){ls+='<rect x="'+r1(i*cw)+'" y="0" width="'+r1(cw-2)+'" height="20" rx="2" fill="'+PAL_COL[i]+'"/>'+T(i*cw+cw/2-1,15,k,{a:'middle',c:'b',st:'fill:'+PAL_TXT[i]})});
  ls+=T(0,36,'← consuma poco',{c:'m'})+T(sw-54-2,36,'consuma molto →',{a:'end',c:'m'})+T(sw,15,'F+G',{a:'end',c:'b'});
  $('lg-classi').innerHTML=ls+'</svg>'+(SEL!=null?'<span style="margin-top:4px"><i style="background:#e1e5ea;border:1px solid #9aa1ad"></i>barra sottile: '+esc(nm)+' (grigio pieno: meno di 30 attestati)</span>':'');
  var s=svgOpen(W,H),pcs=[],qpcs=[];
  for(var i=0;i<7;i++){
    var y=top+i*rh,yb=y+20,r=TC.citta[i],t=sum(r.slice(1,8)),lab=bn(B[i]),cnt=r.slice(1,8),x=0,fg=fgRow(r);pcs[i]=fg;
    s+=T(0,y+13,lab.charAt(0).toUpperCase()+lab.slice(1),{c:'b'})+T(bw,y+13,f0(t)+' attestati',{a:'end',c:'m'});
    cnt.forEach(function(v,k){
      var ww=v/t*bw,q=100*v/t,wr=Math.max(0,ww-(k?2:0)),x1=x+(k?1:0);
      s+='<g tabindex="0" role="img" aria-label="Classe '+CL[k]+', '+esc(lab)+': '+f1(q)+'% degli attestati"'+tip('<b>Classe '+CL[k]+' · '+esc(lab)+'</b><br>'+f1(q)+'% degli attestati<br>'+f0(v)+' attestati')+'>';
      s+='<rect x="'+r1(x1)+'" y="'+yb+'" width="'+r1(wr)+'" height="'+bh+'" fill="'+PAL_COL[k]+'"'+(k===0||k===6?' rx="3"':'')+'/>';
      if((k===0||k===6)&&ww>40)s+=T(k===0?x+6:x+ww-6,yb+15.5,f0(q)+'%',{a:k===0?'start':'end',c:'b',st:'fill:'+PAL_TXT[k]+';font-size:12px'});
      s+='<rect x="'+r1(x)+'" y="'+(yb-4)+'" width="'+r1(Math.max(ww,2))+'" height="'+(bh+8)+'" fill="transparent"/></g>';
      x+=ww;
    });
    s+=T(W,yb+16,f0(fg)+'%',{a:'end',st:'font-size:16px;font-weight:800'});
    if(SEL!=null){
      var qr=pianoRow(i),yq=yb+bh+6,hq=10;
      if(!qr){qpcs[i]=null;s+='<g tabindex="0" role="img" aria-label="'+esc(nm)+', '+esc(lab)+': meno di 30 attestati"'+tip('<b>'+esc(nm)+' · '+esc(lab)+'</b><br>Meno di 30 attestati')+'><rect x="0" y="'+yq+'" width="'+r1(bw)+'" height="'+hq+'" fill="#c3c8d0"/><rect x="0" y="'+(yq-3)+'" width="'+r1(bw)+'" height="'+(hq+6)+'" fill="transparent"/></g>'}
      else{
        var qc=qr.slice(1,8),qt=sum(qc),xq=0,qf=fgRow(qr);qpcs[i]=qf;
        qc.forEach(function(v,k){var w2=v/qt*bw;s+='<rect x="'+r1(xq+(k?1:0))+'" y="'+yq+'" width="'+r1(Math.max(0,w2-(k?2:0)))+'" height="'+hq+'" fill="'+PAL_COL[k]+'"/>';xq+=w2});
        s+='<g tabindex="0" role="img" aria-label="'+esc(nm)+', '+esc(lab)+': '+f0(qf)+'% in classe F o G"'+tip('<b>'+esc(nm)+' · '+esc(lab)+'</b><br>'+f0(qt)+' attestati<br>'+CL.map(function(k,j){return k+': '+f1(100*qc[j]/qt)+'%'}).join('<br>')+'<br>F o G: '+f0(qf)+'%')+'><rect x="0" y="'+(yq-3)+'" width="'+r1(bw)+'" height="'+(hq+6)+'" fill="transparent"/></g>';
        s+=T(W,yq+hq,f0(qf)+'%',{a:'end',c:'m'});
      }
    }
  }
  box.innerHTML=s+'</svg>';
  /* titolo e note, tutti dai numeri dei dati */
  var a6=100*TC.citta[6][1]/sum(TC.citta[6].slice(1,8)),worst=0;
  for(i=1;i<7;i++)if(pcs[i]>pcs[worst])worst=i;
  function quando(i){return i===0?'prima del 1930':i===6?'dopo il 2006':'nel periodo '+bn(B[i])}
  var tt,nt,nt2;
  if(SEL==null)tt='Prima del 1930, '+(pcs[0]>=45&&pcs[0]<=55?'una casa su due':'il '+f0(pcs[0])+'% delle case')+' è in classe F o G. Dopo il 2006, '+(a6>=65&&a6<75?'sette su dieci':'il '+f0(a6)+'%')+' sono in A';
  else{
    var first=-1,last=-1;for(i=0;i<7;i++)if(qpcs[i]!=null){if(first<0)first=i;last=i}
    tt=first<0?'A '+esc(nm)+' ci sono troppo pochi attestati per epoca di costruzione per fare le barre':'A '+esc(nm)+', case costruite '+quando(first)+': il '+f0(qpcs[first])+'% in F o G'+(last!==first?'; '+quando(last)+', il '+f0(qpcs[last])+'%':'');
  }
  nt='Il punto peggiore sono le case del '+bn(B[worst])+' ('+f0(pcs[worst])+' su 100 in F o G). Quelle del '+bn(B[4])+' stanno già meglio di quelle del boom ('+f0(pcs[4])+' contro '+f0(pcs[3])+'), ma il vero salto arriva con le regole del 2006. Una casa vecchia può essere in classe buona se è stata rifatta: l’attestato misura la casa com’è oggi, non quando è nata.';
  nt2='Ogni barra è una epoca di costruzione e vale 100 attestati; i colori vanno dal blu (A, consuma poco) all’arancio scuro (G, consuma molto), con il grigio chiaro al centro (D). A destra, quanti attestati su 100 sono in F o G. Le case costruite dopo il 2006 sono in classe A nel '+f0(a6)+'% dei casi.'+(SEL!=null?' La barra sottile sotto ogni epoca è il quartiere scelto; con meno di 30 attestati è grigia.':'');
  $('t-palazzo').innerHTML=tt;
  $('s-palazzo').textContent='Attestati delle case dal 2016, per epoca di costruzione: ogni barra è 100 attestati, dalla classe A (consuma poco) alla G (consuma molto). Tocca un pezzo per i numeri.';
  $('nn-palazzo').textContent=nt;
  $('pp-palazzo').textContent=nt2;
  var th='<tr><th>Epoca</th><th>Attestati</th>'+CL.map(function(k){return '<th>'+k+'</th>'}).join('')+'<th>F+G %</th></tr>';
  function righe(get){var o='';for(var j=0;j<7;j++){var rr=get(j);if(!rr){o+='<tr><td>'+esc(bn(B[j]))+'</td><td colspan="9">meno di 30 attestati</td></tr>';continue}var tq=sum(rr.slice(1,8));o+='<tr><td>'+esc(bn(B[j]))+'</td><td>'+f0(tq)+'</td>'+rr.slice(1,8).map(function(v){return '<td>'+f1(100*v/tq)+'</td>'}).join('')+'<td>'+f1(fgRow(rr))+'</td></tr>'}return o}
  $('tb-palazzo').innerHTML='<div class="sc"><table><caption>Tutta Milano, quote su 100 attestati di ogni epoca (A comprende le classi da A1 ad A4)</caption>'+th+righe(function(j){return TC.citta[j]})+'</table></div>'+(SEL!=null?'<div class="sc"><table><caption>'+esc(nm)+'</caption>'+th+righe(pianoRow)+'</table></div>':'');
}

