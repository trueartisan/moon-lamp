# Would each JLCPCB part physically drop into its holes? Take the position list (centre + spacing from the makers' data) and look for a hole under every lead
import csv, math, json
from trace import holes
H=[(x,-y,d) for x,y,d in holes('uploaded/lamp_v2-PTH.drl') if d>.5]
C={r['Designator']:r for r in csv.DictReader(open('../../hardware/fab/cpl-jlcpcb.csv'))}
row=lambda n,p:[((i-(n-1)/2)*p,0) for i in range(n)]
G={}      # lead spacing and lead size (diagonal for square leads), from the makers' pages
for r in 'C1 C2 C3 C4 C5'.split(): G[r]=(row(2,3.5),.6)
for r in 'C7 C8 C9'.split(): G[r]=(row(2,5.0),.55)
G['D1']=(row(2,12.7),.9)
for r in 'F1 F2 F3 F4 F5'.split(): G[r]=(row(2,5.1),.55)
G['J1']=(row(2,5.08),1.3); G['J2']=(row(2,2.0),.71); G['J3']=(row(5,2.5),.91); G['J4']=(row(3,2.5),.91); G['J5']=(row(8,2.5),.91); G['J6']=(row(6,2.5),.91)
for r in ('R1','R2','R3','R4','R5','R6','R7','R8'): G[r]=(row(2,10.16),.6)
G['U2']=([(-3.81,7.62-2.54*i) for i in range(7)]+[(3.81,7.62-2.54*i) for i in range(7)],.6)
G['H1']=G['H2']=(row(22,2.54),.91); G['H3']=(row(7,2.54),.91); G['H4']=(row(6,2.54),.91)
used=set(); worst=0; tight=9
for r,(pts,lead) in G.items():
    c=C[r]; x0,y0=float(c['Mid X'][:-2]),-float(c['Mid Y'][:-2]); ok=None
    for a in (0,90):      # leads must land for one of the two directions; which end is which is checked separately
        t=math.radians(a); q=[(x0+x*math.cos(t)+y*math.sin(t),y0-x*math.sin(t)+y*math.cos(t)) for x,y in pts]; m=[min(H,key=lambda h:math.hypot(h[0]-u,h[1]-v)) for u,v in q]; e=max(math.hypot(h[0]-u,h[1]-v) for h,(u,v) in zip(m,q))
        if e<.06: ok=(e,m)
    if not ok: print('NO FIT',r); continue
    worst=max(worst,ok[0]); play=min(h[2] for h in ok[1])-.08-lead; tight=min(tight,play); used|={h[:2] for h in ok[1]}
    if play<.05: print('  tight:',r,'hole',ok[1][0][2],'lead',lead,'play in the smallest allowed hole %.2f mm'%play)
print(len(G),'parts, all leads over a hole, worst offset %.3f mm, least play %.2f mm'%(worst,tight)); print('holes left empty for my own parts:',sorted((round(x,2),round(y,2)) for x,y,d in H if (x,y) not in used))
