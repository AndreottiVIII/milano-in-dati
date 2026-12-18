function mesi(){
  var ys=[];for(var y=2015;y<=2025;y++)ys.push(y);
  var Y0=2019,Y1=2024,Y2=2025,COL='#4f93cf',DK='#0b3a6f';
  var W=width('ch-mesi'),l=30,r=4,t=24,b=22,h=Math.round(Math.min(W*0.7,300)),pw=(W-l-r)/12,MAXV=1.8e6;
  function Yv(v){return t+(MAXV-v)/MAXV*(h-t-b)}
  var s=svgOpen(W,h),m;
  [0,0.5e6,1e6,1.5e6].forEach(function(v){s+=L(l,Yv(v),W-r,Yv(v),v?C.grid:C.axis,1)+T(l-4,Yv(v)+4,v?f1(v/1e6).replace(/,0$/,''):'0',{a:'end',c:'m'})});
  s+=T(0,t-12,'milioni di notti in un mese',{c:'m'});
  var imax=MT[Y2].indexOf(Math.max.apply(null,MT[Y2]));
  for(m=0;m<12;m++){
    var x=l+m*pw+pw/2,ott=m===9,a=MT[Y0][m],q=MT[Y1][m],c=MT[Y2][m],col=ott?DK:COL;
    var tp='<b>'+MESI[m]+'</b><br>2019: '+nfmt(a)+' di notti<br>2024: '+nfmt(q)+'<br>2025: '+nfmt(c);
    s+='<g'+tipa(tp)+'>';
    if(ott)s+='<rect x="'+r1(x-pw/2+1)+'" y="'+(t-18)+'" width="'+r1(pw-2)+'" height="'+(h-t-b+18)+'" fill="#eaf2fa"/>';
    s+=L(x,Yv(a),x,Yv(c),col,ott?4:3)+L(x-5,Yv(q),x+5,Yv(q),col,2.4);
    s+='<circle cx="'+r1(x)+'" cy="'+r1(Yv(a))+'" r="4" fill="#fff" stroke="'+col+'" stroke-width="2"/><circle cx="'+r1(x)+'" cy="'+r1(Yv(c))+'" r="'+(ott?6:4.5)+'" fill="'+col+'"/>';
    s+=T(x,h-6,MS[m],{a:'middle',c:ott?'b':'m'});
    s+='<rect x="'+r1(x-pw/2)+'" y="'+(t-18)+'" width="'+r1(pw)+'" height="'+(h-t-b+18)+'" fill="transparent"/></g>';
  }
  var xo=l+9*pw+pw/2;
  s+=T(Math.min(xo,W-r-tw(f2(MT[Y2][9]/1e6),13,true)/2),Yv(MT[Y2][9])-12,f2(MT[Y2][9]/1e6),{a:'middle',c:'b',st:'fill:'+DK});
  $('ch-mesi').innerHTML=s+'</svg>';
  /* il mese più pieno di ogni anno */
  var cnt={},NA=['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'],hh='';
  ys.forEach(function(y){var cov=y===2020||y===2021,i=MT[y].indexOf(Math.max.apply(null,MT[y]));
    if(!cov)cnt[i]=(cnt[i]||0)+1;
    hh+='<div class="c'+(cov?' cov':i===9?' ott':'')+'"><b>'+y+'</b><span>'+(cov?'Covid':NA[i])+'</span></div>'});
  $('ch-picco').innerHTML=hh;
  var best=Object.keys(cnt).sort(function(a,b){return cnt[b]-cnt[a]})[0],tot=Object.keys(cnt).reduce(function(a,k){return a+cnt[k]},0);
  $('t-mesi').textContent=MESI[best].charAt(0).toUpperCase()+MESI[best].slice(1)+' è il mese con più turisti a Milano in '+cnt[best]+' anni su '+tot;
  var ag=0,n=0;ys.forEach(function(y){if(y===2020||y===2021)return;ag+=MT[y][7]/MT[y][6];n++});
  var ogni=MT[Y2].every(function(v,i){return v>MT[Y0][i]});
  $('nt-mesi').innerHTML='Gli anni senza Covid sono '+tot+': dal 2015 al 2019 e dal 2022 al 2025. Nel 2023 il mese più pieno è luglio. D’estate Milano si svuota: agosto fa in media '+f0(ag/n*100)+' notti ogni 100 di luglio. '+(ogni?'Ogni mese del 2025 supera il suo 2019, ma ':'')+'dal 2025 il conteggio comprende anche gli affitti brevi privati: una parte del salto è di metodo. Ottobre vince di poco nel 2019 (aprile resta indietro di '+f0(MT[2019][9]-MT[2019][3])+' notti) e nel 2025 (maggio di '+f0(MT[2025][9]-MT[2025][4])+').';
}
