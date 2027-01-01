# Can the beep test see a fault? Damage the metal on purpose and run it again
import cv2, math, beep, build, pcbnew
from beep import *
F,B,h=metal(); b,_=build.make(); pads=[(f.GetReference()+'.'+p.GetNumber(),p.GetNetname(),pcbnew.ToMM(p.GetPosition().x),pcbnew.ToMM(p.GetPosition().y)) for f in b.GetFootprints() for p in f.Pads()]
def run(F,B):
    lf,lb,nf,find,H=groups(F,B,h); g={}; bad=[]
    for n,net,x,y in pads:
        c=[q for q in H if math.hypot(q[0]-x,q[1]-y)<.05][0]; g[n]=(net or 'unused '+n,find(c[3][0]))
    a={};o={}
    for n,(net,k) in g.items(): a.setdefault(net,set()).add(k); o.setdefault(k,set()).add(net)
    return ['broken '+k for k,v in a.items() if len(v)>1]+['short '+' + '.join(sorted(v)) for v in o.values() if len(v)>1]
X=lambda x,y:(int((x+OX)/R),int((y+OY)/R))
print('untouched:',run(F,B) or 'no fault')
G=F.copy(); cv2.circle(G,X(7.2,14.6),16,0,-1); print('screen clock track cut:',run(G,B))
G=F.copy(); cv2.line(G,X(7.2,12.06),X(7.2,14.6),255,6); print('solder bridge between two screen tracks:',run(G,B))
G=F.copy(); cv2.line(G,X(28.94,82.97),X(28.94,85.51),255,6); print('two amp pins bridged:',run(G,B))
