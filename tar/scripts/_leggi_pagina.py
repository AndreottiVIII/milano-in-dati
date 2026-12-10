import re,sys
t=open(sys.argv[1],encoding='utf-8').read()
print(re.findall(r'<title>(.*?)</title>',t,re.S))
for m in sorted(set(re.findall(r'href="([^"]+)"',t))):
    if any(k in m.lower() for k in ('download','licen','creativecommons','resource')): print(m)
s=re.sub(r'<(script|style).*?</\1>','',t,flags=re.S)
s=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s))
for k in ('Licenza','License','licenza','Ultimo aggiornamento','Last updated'):
    for m in re.finditer(k,s): print('...',s[max(0,m.start()-100):m.start()+250])
