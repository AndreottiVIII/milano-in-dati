/* ---------- i quattro controlli: un asse solo, il pallino di Milano e la freccia «senza il caso più pesante» ---------- */
function qtw(s,size,bold){var c=qtw.c||(qtw.c=document.createElement('canvas').getContext('2d'));c.font=(bold?'700 ':'400 ')+size+'px system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif';return c.measureText(s).width}
function qwrap(s,maxw,size){var p=s.split(' '),out=[],cur='';p.forEach(function(w){var t=cur?cur+' '+w:w;if(cur&&qtw(t,size)>maxw){out.push(cur);cur=w}else cur=t});if(cur)out.push(cur);return out}
function quadranti(){
  var C=controlli(),box=$('ch-rc'),m=mil(),so=soMi(),lv=lvMi(),pm=pnMi(),pi=pnIt();
  var cw=Math.max(300,Math.floor(box.clientWidth));
  var EX=[
   {t:'Un solo offerente',d:'lotti di gare con bando con una sola impresa in gara (ARIA è la centrale acquisti della Regione): Milano '+pc(m.quota,1)+', atteso '+pc(m.quota_attesa,1),bl:'senza ARIA'},
   {t:'Appena sotto la soglia',d:'acquisti senza gara appena sotto la cifra oltre cui serve la gara: Milano '+pc(so.quota,1)+', atteso '+pc(so.quota_attesa,1),bl:'senza i 5 enti più alti'},
   {t:'Lavori senza fine',d:'lavori che dovevano essere finiti da sei mesi, senza una data di fine: Milano '+pc(lv.senza_fine,1)+', atteso '+pc(lv.senza_fine_attesa,1),bl:'nessun caso che pesa da solo'},
   {t:'Lavori del PNRR',d:'lavori pagati con il Piano di ripresa, confronto con l’Italia: Milano '+pc(pm.quota_pnrr,1)+', Italia '+pc(pi.quota_pnrr,1),bl:'senza l’operatore della fibra'}];
  var ml=8,pw=cw-2*ml;
  function X(v){return ml+(lg2(Math.max(0.5,Math.min(4,v)))+1)/3*pw}
  var TK=[[0.5,'metà'],[1,'come l’atteso'],[2,'il doppio'],[4,'4 volte']];
  var s='',y=0,yy;
  s+='<defs><marker id="fr-rc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="'+INK+'"/></marker></defs>';
  C.forEach(function(c,i){
    var e=EX[i],lines=qwrap(e.d,cw,13),top=y;
    if(i)s+=L(0,y-8,cw,y-8,GRID,1);
    s+=T(0,y+14,esc(e.t),{c:'b',st:'font-size:15px'});
    lines.forEach(function(l,k){s+=T(0,y+34+k*16,esc(l),{c:'m',st:'font-size:13px'})});
    yy=y+34+(lines.length-1)*16+40;
    TK.forEach(function(k){var x=X(k[0]);s+=L(x,yy-26,x,i===C.length-1?yy+30:yy+14,k[0]===1?INK:GRID,k[0]===1?2:1)});
    if(c.lo)s+='<rect x="'+r1(X(c.lo))+'" y="'+(yy-9)+'" width="'+r1(X(c.hi)-X(c.lo))+'" height="18" fill="#cfe2f3"/>';
    if(c.b!=null){var x2=X(c.b)+(c.b<c.a?9:-9);
      s+='<line x1="'+r1(X(c.a))+'" y1="'+yy+'" x2="'+r1(x2)+'" y2="'+yy+'" stroke="'+INK+'" stroke-width="2" marker-end="url(#fr-rc)"/>';
      s+='<circle cx="'+r1(X(c.b))+'" cy="'+yy+'" r="6.5" fill="#fff" stroke="'+INK+'" stroke-width="2.4"/>'}
    s+='<circle cx="'+r1(X(c.a))+'" cy="'+yy+'" r="8" fill="'+MI+'"/>';
    var lab=fx(c.a,2)+' volte',lw=qtw(lab,15,true),ra=X(c.a)+12+lw>cw;
    s+='<text x="'+r1(X(c.a)+(ra?-12:12))+'" y="'+(yy-13)+'" text-anchor="'+(ra?'end':'start')+'" style="font-size:15px;font-weight:800;fill:'+MI+';paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round">'+lab+'</text>';
    var tb=c.b!=null?e.bl+': '+fx(c.b,2)+' volte':e.bl,tx=X(c.b!=null?c.b:c.a),tl=qtw(tb,13),an=tx+tl>cw?'end':'start';
    s+='<text x="'+r1(an==='end'?Math.min(cw,tx+6):Math.max(0,tx-6))+'" y="'+(yy+27)+'" text-anchor="'+an+'" class="m" style="font-size:13px;paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round">'+esc(tb)+'</text>';
    var bot=yy+40;
    s+='<rect x="0" y="'+(top-4)+'" width="'+cw+'" height="'+(bot-top+4)+'" fill="transparent"'+tip(c.t.replace(/×/g,' volte').replace('più su','più alti'))+'/>';
    y=bot+16;
  });
  var ya=y-8;
  TK.forEach(function(k){s+=T(X(k[0]),ya+8,esc(k[1]),{a:k[0]===0.5?'start':k[0]===4?'end':'middle',c:k[0]===1?'b':'m',st:'font-size:12px'})});
  var H=ya+22;
  box.innerHTML=svgOpen(cw,H)+s+'</svg>';
  var ok=C.filter(function(c){return c.a>=1.2}).length===2&&C.filter(function(c){return c.a>=1.2}).every(function(c){return c.b!=null&&c.b<1.1});
  $('t-rc').textContent=ok?'Due controlli su quattro mettono Milano nettamente sopra l’atteso. Togliendo un solo caso, tornano vicini o sotto':'Quattro controlli su Milano: due sembrano alti ('+rx(C[0].a)+' e '+rx(C[3].a)+'), ma scendono a '+rx(C[0].b)+' e '+rx(C[3].b)+' togliendo un solo caso.';
  var fib=pm.lavori_pnrr_di_operatore_fibra,tot=pm.lavori_pnrr;
  $('nt-rc').innerHTML='Il caso più netto è il PNRR: <b>'+f0(100*fib/tot)+' lavori PNRR su 100 di Milano sono di un solo operatore della fibra ottica</b>, con sede in città ma attivo in tutta Italia. Senza di lui Milano ha meno lavori PNRR della media italiana. Un valore fuori dalla norma è un punto da guardare negli atti, non la prova di una colpa di nessuno.';
  $('pp-rc').innerHTML='<p><b>Atteso.</b> Quanto si avrebbe se gli enti di Milano si comportassero come la media italiana, per lo stesso tipo di appalto.</p>'+
   '<p><b>Un solo offerente.</b> Gare con bando in cui si è fatta avanti una sola impresa. «Senza ARIA» toglie la centrale acquisti della Regione Lombardia: compra per tutta la regione, non solo per Milano.</p>'+
   '<p><b>Appena sotto la soglia.</b> Acquisti senza gara con un importo appena sotto la cifra oltre la quale la legge chiede la gara. La fascia chiara, da '+fx(so.rapporto_intervallo_basso,2)+' a '+fx(so.rapporto_intervallo_alto,2)+' volte, comprende «come l’atteso»: per questo non lo contiamo tra i controlli sopra l’atteso. «Senza i 5 enti più alti» toglie i cinque enti con la quota più alta.</p>'+
   '<p><b>Lavori senza fine.</b> Lavori che dovevano essere finiti da almeno sei mesi ma non hanno nessuna data di fine registrata. Nessun caso pesa da solo.</p>'+
   '<p><b>Lavori PNRR.</b> Lavori pagati con il Piano nazionale di ripresa e resilienza (o con il piano complementare, PNC): fondi per grandi investimenti. Il confronto è con l’Italia. «Senza l’operatore della fibra» toglie i lavori di un solo operatore della fibra ottica: da solo fa '+f0(fib)+' lavori PNRR su '+f0(tot)+' di Milano.</p>';
}
