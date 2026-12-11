/* ---------- frecce: tempo pieno 2015 -> 2024, 14 città e Italia ---------- */
function frecceTP(){
  var rows=D.tp14.map(function(r){return{n:r[0],a:r[4],b:r[1],st:r[2],mi:r[0]==='Milano',it:r[0]==='Italia'}}).sort(function(p,q){return q.b-p.b});
  var W=width('ch-tp'),lw=100,rr=44,rh=27,top=30,MX=90,H=top+rows.length*rh+8,s=svgOpen(W,H);
  function X(v){return lw+v/MX*(W-lw-rr)}
  [0,25,50,75].forEach(function(v){s+=L(X(v),top-8,X(v),H-2,C.grid,1)+T(X(v),top-14,String(v),{a:'middle',c:'m'})});
  rows.forEach(function(d,i){
    var y=top+i*rh+rh/2,c=d.mi?C.mi:d.it?C.ink:'#1d64a8',dd=d.b-d.a;
    var t='<b>'+esc(d.n)+'</b><br>'+f1(d.a)+'% nel 2015/16, '+f1(d.b)+'% nel 2024/25 ('+(dd>0?'+':'')+f1(dd)+' punti)';
    if(d.mi)s+='<rect x="0" y="'+r1(y-rh/2+1)+'" width="'+W+'" height="'+(rh-2)+'" fill="#fdeaec"/>';
    s+=T(lw-8,y+4.5,short(d.n),{a:'end',c:d.mi||d.it?'b':'',st:d.mi?'fill:'+C.mi:''});
    if(d.mi)s+='<circle cx="'+r1(X(d.b))+'" cy="'+r1(y)+'" r="6.5" fill="'+C.mi+'"/>';
    else{var xa=X(d.a),xb=X(d.b),hl=Math.min(8,xb-xa-2);
      s+='<circle cx="'+r1(xa)+'" cy="'+r1(y)+'" r="2.8" fill="#fff" stroke="'+c+'" stroke-width="1.5"/>';
      if(xb-xa>hl+4)s+=L(xa+2.8,y,xb-hl+1,y,c,2.6);
      s+='<polygon points="'+r1(xb)+','+r1(y)+' '+r1(xb-hl)+','+r1(y-3.8)+' '+r1(xb-hl)+','+r1(y+3.8)+'" fill="'+c+'"/>'}
    s+=T(X(Math.max(d.a,d.b))+(d.mi?11:9),y+4.5,(dd>0?'+':'')+f1(dd),{c:'b',st:'fill:'+c});
    s+='<rect x="0" y="'+r1(y-rh/2)+'" width="'+W+'" height="'+rh+'" fill="transparent"'+tip(t)+'/>'});
  $('ch-tp').innerHTML=s+'</svg>';
  var citta=rows.filter(function(r){return !r.it}),sale=citta.filter(function(r){return r.b-r.a>1}),mi=rows.filter(function(r){return r.mi})[0],fi=rows.filter(function(r){return r.n==='Firenze'})[0];
  var sopra=citta.filter(function(r){return r.b>mi.b}),ve=rows.filter(function(r){return r.n==='Venezia'})[0];
  $('t-tp').textContent=(sale.length===citta.length-1&&sale.every(function(r){return !r.mi})&&Math.abs(mi.b-mi.a)<0.5)?
    'Dal 2015 il tempo pieno è salito in '+sale.length+' grandi città su '+citta.length+'. Non a Milano, ferma a '+f0(mi.b)+' alunni su 100':
    'Milano è a '+f1(mi.b)+' alunni su 100 a tempo pieno; nel 2015 era a '+f1(mi.a)+'. Le grandi città che salgono di più di un punto sono '+sale.length+' su '+citta.length;
  $('nn-tp').innerHTML='Milano parte da così in alto che non ha quasi spazio per salire: nelle sue scuole statali il tempo pieno è già a '+f0(D.tp14.filter(function(r){return r[0]==='Milano'})[0][2])+' alunni su 100. Ma nel 2024 '+(sopra.length===1?'<b>'+sopra[0].n+' l’ha passata</b> ('+f1(sopra[0].b)+' contro '+f1(mi.b)+')':'<b>'+sopra.length+' città l’hanno passata</b>')+', e Venezia è a '+f1(mi.b-ve.b)+' punti.';
  $('ch-tp').setAttribute('aria-label','Frecce: tempo pieno nella primaria dal 2015/16 al 2024/25 nelle 14 grandi città e in Italia. '+sale.length+' città su '+citta.length+' salgono; Milano resta a '+f1(mi.b)+'.');
}
