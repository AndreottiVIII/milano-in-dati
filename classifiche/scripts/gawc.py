"""GaWC: legge le pagine 'The World According to GaWC' (raw/gawc_<anno>.html) e scrive livello e ordine di Milano.
Livelli: Alpha++, Alpha+, Alpha, Alpha-, Beta+, Beta, Beta-, Gamma+, Gamma, Gamma-, High Sufficiency, Sufficiency."""
import os, json
from bs4 import BeautifulSoup
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw')
LIV = ['Alpha++','Alpha+','Alpha','Alpha-','Alpha −','Beta+','Beta','Beta-','Gamma+','Gamma','Gamma-','High Sufficiency','Sufficiency']
out = {}
for y in [2000,2004,2008,2010,2012,2016,2018,2020,2022,2024,2026]:
    s = BeautifulSoup(open(os.path.join(R,'gawc_%d.html'%y),encoding='utf-8',errors='ignore').read(),'html.parser')
    toks = [t.strip().replace('\u2212','-').replace('\u2013','-') for t in s.get_text('|').split('|') if t.strip()]
    i = toks.index('Alpha++')
    cur=None; cities=[]
    for t in toks[i:]:
        if t in ['Alpha++','Alpha+','Alpha','Alpha-','Beta+','Beta','Beta-','Gamma+','Gamma','Gamma-','High Sufficiency','Sufficiency']:
            cur=t; continue
        if t.startswith('The World') or t in ('Download','Contact') or len(t)>40 or t.startswith('©') or t.lower().startswith('gawc'): break
        cities.append((cur,t))
    lv=[c for c in cities if c[1]=='Milan'][0][0]
    pos=[c[1] for c in cities].index('Milan')+1
    nl={}; [nl.__setitem__(c[0],nl.get(c[0],0)+1) for c in cities]
    out[y]={'livello':lv,'posizione_in_elenco':pos,'citta_in_elenco':len(cities),'per_livello':nl,'ultime':cities[-3:]}
    print(y,lv,pos,len(cities),nl.get('Alpha++'),nl.get('Alpha+'),nl.get('Alpha'),cities[-2:])
json.dump(out,open(os.path.join(R,'gawc_milano.json'),'w'),indent=1)
