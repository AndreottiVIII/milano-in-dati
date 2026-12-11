/* ---------- 3. quante volte al giorno esce un mezzo: quattro piccoli grafici uguali, 2020-2025 (giro opus-5, prototipo j06) ---------- */
function punti(){
  var box=$('ch-punti'),W=width('ch-punti'),cols=W>=640?4:2,gap=14,pw=Math.floor((W-gap*(cols-1))/cols);
  var ord=['auto_libere','monopattini','scooter','bici'];
  var COL={bici:C.teal,monopattini:C.ora,scooter:C.m5,auto_libere:C.auto},NAM={bici:'Bici',monopattini:'Monopattini',scooter:'Scooter',auto_libere:'Auto libere'};
  function fr(x){return x<1?f2(x):f1(x)}
  var h=150,m={l:18,r:46,t:16,b:22},ph=h-m.t-m.b,pl_=pw-m.l-m.r,vmax=4;
  function X(a){return m.l+(a-2020)/5*pl_}function Y(v){return m.t+(1-v/vmax)*ph}
  var out='<div class="pns" style="grid-template-columns:repeat('+cols+',minmax(0,1fr));gap:20px '+gap+'px">';
  ord.forEach(function(k){
    var p=D.traccia[k].punti,a=p[0],z=p[p.length-1];
    function rr(q){return q===z&&D.mezzi25[k]?D.mezzi25[k].noleggi_per_mezzo_giorno:q.noleggi/q.mezzi}
    var s=svgOpen(pw,h);
    [0,2,4].forEach(function(v){s+=L(m.l,Y(v),pw-m.r+8,Y(v),v===0?C.ink:C.grid,v===0?1.4:1)+T(m.l-5,Y(v)+4,v,{a:'end',c:'m'})});
    s+=L(m.l,Y(1),pw-m.r+8,Y(1),C.mut,1.4,' stroke-dasharray="4 3"')+T(m.l-5,Y(1)+4,'1',{a:'end',st:'font-size:12px;font-weight:700;fill:#2f3440'});
    s+='<polyline points="'+p.map(function(q){return r1(X(q.anno))+','+r1(Y(rr(q)))}).join(' ')+'" fill="none" stroke="'+COL[k]+'" stroke-width="3.4" stroke-linejoin="round" stroke-linecap="round"/>';
    var imax=0;p.forEach(function(q,i){if(rr(q)>rr(p[imax]))imax=i});
    p.forEach(function(q,i){
      var t='<b>'+NAM[k]+' '+q.anno+'</b><br>'+f0(q.mezzi)+' mezzi in strada<br>'+f0(q.noleggi)+' noleggi al giorno<br>'+f2(rr(q))+' noleggi per mezzo';
      var ult=i===p.length-1;
      s+='<circle cx="'+r1(X(q.anno))+'" cy="'+r1(Y(rr(q)))+'" r="'+(ult?5.5:3)+'" fill="'+COL[k]+'" pointer-events="none"/>';
      s+='<circle cx="'+r1(X(q.anno))+'" cy="'+r1(Y(rr(q)))+'" r="12" fill="#fff" fill-opacity="0"'+tip(t)+'/>';
    });
    s+=T(X(z.anno)+9,Y(rr(z))+6,fr(rr(z)),{c:'h',st:'font-size:17px;font-weight:800'});
    if(imax!==p.length-1&&imax!==0&&rr(p[imax])-rr(z)>0.3)s+=T(X(p[imax].anno),Y(rr(p[imax]))-9,fr(rr(p[imax])),{a:'middle',c:'m',st:'font-weight:700'});
    else if(imax===0&&rr(p[0])-rr(z)>0.3)s+=T(X(p[0].anno)+2,Y(rr(p[0]))-9,fr(rr(p[0])),{a:'start',c:'m',st:'font-weight:700'});
    s+=T(m.l,h-4,'2020',{a:'start',c:'m'})+T(X(2025),h-4,'2025',{a:'middle',c:'m'});
    out+='<div class="pn" style="--c:'+COL[k]+'"><h4>'+NAM[k]+'</h4><p class="pm">nel 2020: '+fr(rr(a))+' al giorno</p>'+s+'</svg><p class="pm">mezzi in strada:<br><b>'+f0(a.mezzi)+' → '+f0(z.mezzi)+'</b></p></div>';
  });
  box.innerHTML=out+'</div>';
  var mo=D.mezzi25.monopattini,bi=D.mezzi25.bici,tm=D.traccia.monopattini.punti,t0=tm[0],t5=tm[tm.length-1];
  var q0=t0.noleggi/t0.mezzi,vol=mo.noleggi_per_mezzo_giorno/q0;
  $('t-punti').textContent='Un monopattino in condivisione esce '+f1(mo.noleggi_per_mezzo_giorno)+' volte al giorno, '+(vol>=2?'più del doppio':vol>=1.75?'quasi il doppio':f1(vol)+' volte')+' del 2020. Una bici, '+(bi.noleggi_per_mezzo_giorno<1?'meno di una':f2(bi.noleggi_per_mezzo_giorno));
  var sc=D.traccia.scooter.punti,au=D.traccia.auto_libere.punti;
  $('nn-punti').textContent='Gli scooter sono quasi dimezzati ('+f0(sc[0].mezzi)+' nel 2020, '+f0(sc[sc.length-1].mezzi)+' nel 2025) ma i loro noleggi sono saliti; le auto libere hanno più o meno gli stessi mezzi ('+f0(au[0].mezzi)+' e '+f0(au[au.length-1].mezzi)+') e meno noleggi ('+f0(au[0].noleggi)+' contro '+f0(au[au.length-1].noleggi)+'). I monopattini sono '+f1(t5.mezzi/t0.mezzi)+' volte più numerosi del 2020 e i loro noleggi '+f1(t5.noleggi/t0.noleggi)+' volte.';
}
