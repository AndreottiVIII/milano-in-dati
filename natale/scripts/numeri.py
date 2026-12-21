"""Stampa i numeri chiave dal file dati della pagina (controllo, non scrive nulla)."""
import json, os, statistics as S
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
J = json.load(open(os.path.join(R, 'bozze-grafici', 'natale-v2', 'data', 'natale.json'), encoding='utf-8'))
B = J['brera']
def tm(x): return None if x is None or x[0] is None or x[1] is None else (x[0]+x[1])/2
n25 = [(b['a'], b['t'][1]) for b in B if b['t'][1]]
print('anni con 25/12:', len(n25))
for lab, key in (('min', lambda x: x[1][0]), ('max', lambda x: x[1][1]), ('media', lambda x: tm(x[1]))):
    s = sorted([x for x in n25 if key(x) is not None], key=key)
    print(lab, 'piu freddi', [(a, t) for a, t in s[:5]], 'piu caldi', [(a, t) for a, t in s[-5:]])
# trentenni a ritroso dal 2025
per = []
e = 2025
while e - 29 >= 1763:
    per.append((e-29, e)); e -= 30
per.append((1763, e))
for a0, a1 in reversed(per):
    xs = [b for b in B if a0 <= b['a'] <= a1]
    mn = S.mean(b['t'][1][0] for b in xs if b['t'][1] and b['t'][1][0] is not None); mx = S.mean(b['t'][1][1] for b in xs if b['t'][1] and b['t'][1][1] is not None)
    wk = [tm(b['t'][i]) for b in xs for i in range(1, 8) if tm(b['t'][i]) is not None]
    gelo = [b['t'][i][0] < 0 for b in xs for i in range(1, 8) if b['t'][i] and b['t'][i][0] is not None]
    gelo25 = sum(1 for b in xs if b['t'][1] and b['t'][1][0] is not None and b['t'][1][0] < 0)
    sotto0max = sum(1 for b in xs if b['t'][1] and b['t'][1][1] is not None and b['t'][1][1] < 0)
    print(a0, a1, len(xs), 'min25 %.1f max25 %.1f  sett.media %.1f  notti gelo sett %.0f%%  natali con gelo %d  massima<0 %d' % (mn, mx, S.mean(wk), 100*sum(gelo)/len(gelo), gelo25, sotto0max))
N = J['neve']
for st in 'lm':
    print('stazione', st)
    v = [(n['a'], n[st]) for n in N if st in n]
    print(' anni con dato 25/12:', sum(1 for a, c in v if c[1] is not None), 'su', len(N))
    print(' nevicava il 25:', [a for a, c in v if c[1] == 2], ' neve per terra il 25:', [a for a, c in v if c[1] == 1])
    print(' nevicava nella settimana 24/12-1/1:', [(a, sum(1 for x in c if x == 2)) for a, c in v if 2 in c])
    print(' neve per terra nella settimana:', [(a, sum(1 for x in c if x == 1)) for a, c in v if 1 in c])
    print(' anni senza dato 25:', [a for a, c in v if c[1] is None], [n['a'] for n in N if st not in n])
