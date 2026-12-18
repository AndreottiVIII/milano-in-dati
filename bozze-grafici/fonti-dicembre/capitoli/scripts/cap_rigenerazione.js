/* ---------- la superficie persa: due barre, contati e pesati ---------- */
function fabPersa(){
  var t3=FR.top3,al=FR.altri,W=width('ch-fab-persa'),bh=30,y1=38,y2=y1+bh+90,H=y2+bh+96;
  var n=FR.n_siti,nd=FR.n_demoliti,ha=FR.ha_siti,hd=FR.ha_persi,GR='#8fbbe3',AR='#F58220',COL=['#cf5a05','#F58220','#fbab63','#fdd9b0'];
  var pz=[];t3.forEach(function(x){pz.push({n:fBreve(x.n)+' ('+({'Montedison':'Rogoredo','Pirelli':'Bicocca','Alfa Romeo':'Portello'}[fBreve(x.n)]||'')+')',ha:x.ha,x:x})});
  pz.push({n:'altri '+al.n+' siti',ha:al.ha,altri:1});
  $('t-fab-persa').textContent='I siti industriali demoliti sono '+nd+' su '+n+', ma valevano il '+f0(100*hd/ha)+'% della superficie. Tre da soli ne fanno quattro quinti';
  var s=svgOpen(W,H),xa=W*(n-nd)/n,xb=W*(ha-hd)/ha;
  s+=T(0,y1-10,'Contati: '+n+' siti',{c:'b'})+T(0,y2-10,'Pesati: '+f0(ha)+' ettari',{c:'b'});
  s+='<rect x="0" y="'+y1+'" width="'+r1(xa-1)+'" height="'+bh+'" rx="3" fill="'+GR+'"'+tip('<b>Siti ancora in piedi</b><br>'+f0(n-nd)+' su '+n)+'/>';
  s+=T(8,y1+20,f0(n-nd)+' in piedi',{c:'b',st:'pointer-events:none'});
  s+='<rect x="'+r1(xa+1)+'" y="'+y1+'" width="'+r1(W-xa-1)+'" height="'+bh+'" rx="3" fill="'+AR+'"'+tip('<b>Siti demoliti</b><br>'+nd+' su '+n+' ('+f0(100*nd/n)+'%)')+'/>';
  s+=T(W,y1-10,nd+' demoliti = '+f0(100*nd/n)+'%',{a:'end',c:'b'});
  s+='<rect x="0" y="'+y2+'" width="'+r1(xb-1)+'" height="'+bh+'" rx="3" fill="'+GR+'"'+tip('<b>Superficie dei siti in piedi</b><br>'+f1(ha-hd)+' ettari')+'/>';
  s+=T(8,y2+20,f0(ha-hd)+' ettari in piedi',{c:'b',st:'pointer-events:none'});
  s+=T(W,y2-10,'demoliti = '+f0(100*hd/ha)+'%',{a:'end',c:'b'});
  s+='<path d="M'+r1(xa+1)+','+(y1+bh)+' L'+W+','+(y1+bh)+' L'+W+','+y2+' L'+r1(xb+1)+','+y2+'Z" fill="'+AR+'" fill-opacity=".2"/>';
  var x=xb+1;
  pz.forEach(function(p,i){var ww=p.ha/ha*W,t;
    if(p.altri)t='<b>Altri '+al.n+' siti</b> · '+f1(p.ha)+' ettari<br>'+al.elenco.map(function(e){return esc(e.n)+' · '+ha1(e.ha)+' ha'}).join('<br>');
    else t='<b>'+esc(p.n)+'</b> · '+f1(p.ha)+' ettari ('+f0(100*p.ha/hd)+'% della superficie demolita)<br>Oggi '+(p.x.am>=5?'dentro l’ambito «'+esc(p.x.an)+'» per il '+f0(p.x.am)+'%':'fuori dagli ambiti');
    s+='<rect x="'+r1(x)+'" y="'+y2+'" width="'+r1(Math.max(1,ww-2))+'" height="'+bh+'" rx="'+(i===3?3:0)+'" fill="'+COL[i]+'"'+(i===3?' stroke="#bb5b08"':'')+tip(t)+'/>';
    var cx=x+ww/2,ly=y2+bh+18+i*17;
    s+='<line x1="'+r1(cx)+'" x2="'+r1(cx)+'" y1="'+(y2+bh+2)+'" y2="'+(ly-12)+'" stroke="#5f6673"/>';
    s+=T(Math.min(cx,W-2),ly,esc(p.n)+' '+f0(p.ha)+' ha',{a:'end',c:i<3?'b':'',st:'font-size:12.5px'});
    x+=ww});
  $('ch-fab-persa').innerHTML=s+'</svg>';
  var A=FR.ambiti;
  $('nn-fab-persa').innerHTML='Le tre grandi aree erano città dentro la città: '+f0(t3[0].ha)+' ettari la Montedison di Rogoredo, '+f0(t3[1].ha)+' la Pirelli della Bicocca, '+f0(t3[2].ha)+' l’Alfa Romeo del Portello. Oggi tutte e tre stanno, almeno in parte, in un ambito di trasformazione avviato (Montecity, Bicocca, Portello). Gli altri '+al.n+' siti demoliti insieme fanno '+f0(al.ha)+' ettari, meno della sola Pirelli. Dei '+f0(hd)+' ettari persi, '+f0(A.ha_persi_dentro_ambiti)+' stanno oggi dentro un ambito di trasformazione.';
  var tb='<table class="kt"><caption>I '+nd+' siti demoliti, per ettari</caption><thead><tr><th style="text-align:left">Sito demolito</th><th>Ettari</th></tr></thead><tbody>';
  t3.concat(al.elenco).forEach(function(e){tb+='<tr><td style="text-align:left">'+esc(e.n)+'</td><td>'+f1(e.ha)+'</td></tr>'});
  tb+='<tr class="tot"><td style="text-align:left">Tutti i '+nd+' demoliti</td><td>'+f1(hd)+'</td></tr><tr class="tot"><td style="text-align:left">Tutti i '+n+' siti</td><td>'+f1(ha)+'</td></tr></tbody></table>';
  $('tb-fab-persa').innerHTML=tb;
}

