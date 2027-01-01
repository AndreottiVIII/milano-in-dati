"""Linee delle vie del 1881 (tracciati di oggi) e strade di oggi in sottofondo, in metri attorno al Duomo, semplificate. Usato da prepara.py."""
import json,math
from vie import ALIAS,leggi,VO,P as CARTELLA
def trasforma(D):
    KX=math.cos(math.radians(45.465))*111320
    pr=lambda c:(round((c[0]-9.19)*KX),round((45.465-c[1])*111132))
    def dp(P,e):
        if len(P)<3: return P
        (ax,ay),(bx,by)=P[0],P[-1];L=math.hypot(bx-ax,by-ay);m=0;k=0
        for i in range(1,len(P)-1):
            x,y=P[i];d=abs((bx-ax)*(ay-y)-(ax-x)*(by-ay))/L if L else math.hypot(x-ax,y-ay)
            if d>m: m=d;k=i
        return dp(P[:k+1],e)[:-1]+dp(P[k:],e) if m>e else [P[0],P[-1]]
    def traccia(P):
        s='M%d %d'%P[0];a=P[0]
        for p in P[1:]:
            if p!=a: s+='l%d %d'%(p[0]-a[0],p[1]-a[1]);a=p
        return s
    G=json.load(open(CARTELLA+'vie_linee.geojson',encoding='utf-8'));ln={}
    for f in G['features']: ln.setdefault(ALIAS.get(f['properties']['via_1881'],f['properties']['via_1881']),[]).extend([[pr(c) for c in l] for l in f['geometry']['coordinates']])
    O=json.load(open(CARTELLA+'strade.json',encoding='utf-8'))
    if 'Verziere' not in ln and 'Via Verziere' in O: ln['Verziere']=[[pr(c) for c in l] for l in O['Via Verziere']]
    pt={ALIAS.get(r['via_1881'],r['via_1881']):(pr((float(r['lon']),float(r['lat']))),'stimata' in r['nota']) for r in leggi(VO) if r['lat'] and 'centro del Quadro' not in r['nota']}
    senza=[]
    for v in D['vie']:
        n=v['n']
        if n in ln: v['l']=''.join(traccia(dp(l,2)) for l in ln[n]); L=max(ln[n],key=lambda l:sum(math.dist(a,b) for a,b in zip(l,l[1:])));t=sum(math.dist(a,b) for a,b in zip(L,L[1:]))/2
        if n in ln:
            for a,b in zip(L,L[1:]):
                d=math.dist(a,b)
                if d>=t and d: v['c']=[round(a[0]+(b[0]-a[0])*t/d),round(a[1]+(b[1]-a[1])*t/d)];break
                t-=d
            v.setdefault('c',list(L[0]))
        elif n in pt: v['c']=list(pt[n][0]);v['s']=1 if pt[n][1] else 0
        else: senza.append((n,len(v['r'])))
    print('sulla mappa: linee',sum('l' in v for v in D['vie']),'punti',sum('s' in v for v in D['vie']),'senza posto',senza)
    x0,y0=pr((9.1485,45.4955));x1,y1=pr((9.2285,45.4365));b=''
    for k,LL in O.items():
        for l in LL:
            P=[pr(c) for c in l];P=[p for p in P if x0<=p[0]<=x1 and y0<=p[1]<=y1]
            if len(P)>1: b+=traccia(dp(P,5))
    D['base']=b;print('strade di oggi',len(b)//1000,'kB')
    luoghi=[('Duomo',9.1915,45.4642),('Castello',9.1795,45.4705),('Porta Venezia',9.20531,45.4746),('Porta Garibaldi',9.18698,45.48072),('Porta Romana',9.20243,45.4521),('Porta Ticinese',9.18017,45.45249),('Porta Vittoria',9.20715,45.46226),('Porta Magenta',9.1651,45.4664)]
    D['lu']=[[n,*pr((a,b))] for n,a,b in luoghi]; return D
