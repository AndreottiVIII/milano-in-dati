/* attrezzi dei capitoli del 22/12: il riquadro al tocco è quello della pagina ([data-t]) */
function $(id){return document.getElementById(id)}
function punti(s){return s.replace(/\B(?=(\d{3})+(?!\d))/g,'.')}
function fd(x,d){var s=Math.abs(x).toFixed(d||0).split('.');return (x<0?'−':'')+punti(s[0])+(d?','+s[1]:'')}
function f0(x){return fd(x,0)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function tipa(h){return ' data-t="'+esc(h)+'"'}
function r1(v){return Math.round(v*10)/10}
var cvs4=document.createElement('canvas').getContext('2d');
function tw(s,size,bold){cvs4.font=(bold?'700 ':'400 ')+(size||12)+'px system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif';return cvs4.measureText(String(s)).width}
function T(x,y,s,o){o=o||{};return '<text x="'+r1(x)+'" y="'+r1(y)+'"'+(o.a?' text-anchor="'+o.a+'"':'')+(o.c?' class="'+o.c+'"':'')+(o.st?' style="'+o.st+'"':'')+'>'+s+'</text>'}
function L(x1,y1,x2,y2,col,w,extra){return '<line x1="'+r1(x1)+'" y1="'+r1(y1)+'" x2="'+r1(x2)+'" y2="'+r1(y2)+'" stroke="'+col+'" stroke-width="'+(w||1)+'"'+(extra||'')+'/>'}
function svgOpen(W,H){return '<svg width="'+W+'" height="'+H+'" viewBox="0 0 '+W+' '+H+'" aria-hidden="true">'}
function larg(id){return Math.max(300,Math.floor($(id).clientWidth))}
function tabella(id,testa,righe,nota){
  $(id).innerHTML='<div class="sc"><table><thead><tr>'+testa.map(function(c){return '<th scope="col">'+c+'</th>'}).join('')+'</tr></thead><tbody>'
    +righe.map(function(r){return '<tr>'+r.map(function(c,i){return i?'<td>'+c+'</td>':'<th scope="row">'+c+'</th>'}).join('')+'</tr>'}).join('')+'</tbody></table></div>'+(nota?'<p>'+nota+'</p>':'');
}
/* disegna subito e di nuovo quando cambia la larghezza */
var RD4=[],lw4=window.innerWidth,rt4;
function disegna(f){f();RD4.push(f)}
window.addEventListener('resize',function(){if(window.innerWidth===lw4)return;lw4=window.innerWidth;clearTimeout(rt4);rt4=setTimeout(function(){RD4.forEach(function(f){f()})},150)});
function carica(file,fatto,dove){
  fetch('data/'+file,{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error(file);return r.json()}).then(fatto)
    .catch(function(e){console.error(e);$(dove).innerHTML='<p class="note">Dati non caricati.</p>'});
}
/* etichette dei punti senza sovrapposizioni: P = [{x,y,r,t,b,size}] nell'ordine di importanza; torna le posizioni */
function etichette(P,xmin,xmax,ymin,ymax){
  var box=P.map(function(p){return [p.x-p.r,p.y-p.r,p.x+p.r,p.y+p.r]});
  function libera(b){return b[0]>=xmin&&b[2]<=xmax&&b[1]>=ymin&&b[3]<=ymax&&box.every(function(o){return b[2]<=o[0]||b[0]>=o[2]||b[3]<=o[1]||b[1]>=o[3]})}
  return P.map(function(p){
    if(!p.t)return null;
    var w=tw(p.t,p.size||12,p.b),h=16,d=p.r+3;
    var prove=[[p.x+d,p.y-h/2],[p.x-d-w,p.y-h/2],[p.x-w/2,p.y-d-h],[p.x-w/2,p.y+d],[p.x+d-2,p.y-d-h+4],[p.x+d-2,p.y+d-4],[p.x-d-w+2,p.y-d-h+4],[p.x-d-w+2,p.y+d-4]];
    for(var k=2;k<=5;k++)prove.push([p.x-w/2,p.y-d-h*k],[p.x-w/2,p.y+d+h*(k-1)],[p.x+d,p.y-d-h*k],[p.x+d,p.y+d+h*(k-1)],[p.x-d-w,p.y-d-h*k],[p.x-d-w,p.y+d+h*(k-1)]);
    for(var i=0;i<prove.length;i++){var b=[prove[i][0],prove[i][1],prove[i][0]+w,prove[i][1]+h];if(libera(b)){box.push(b);return{x:b[0],y:b[1]+12,w:w,lontana:i>7,px:p.x,py:p.y}}}
    return null;
  });
}
