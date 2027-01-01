# Factory limits, measured on the uploaded files themselves: thinnest track, smallest gap between different connections, rings around holes, distance to the edge, narrowest copper in the power path
import math, json, warnings; warnings.filterwarnings('ignore')
from trace import *
F,B,H,L,at,find,k=trace('uploaded'); e,_=layer('uploaded/lamp_v2-Edge_Cuts.gm1'); o=max(getattr(e,'geoms',[e]),key=lambda g:g.area); board=Polygon(o.exterior).buffer(-.05); print('board size %.2f x %.2f mm'%(board.bounds[2]-board.bounds[0],board.bounds[3]-board.bounds[1]))
root={}
for l in (0,1):
    for i,g in enumerate(L[l]): root[(l,i)]=find((l,i))
for l,n in ((0,'front'),(1,'back')):
    t=STRtree(L[l]); best=(9,None)
    for i,g in enumerate(L[l]):
        for j in t.query(g.buffer(.6)):
            if j>i and root[(l,i)]!=root[(l,int(j))]:
                d=g.distance(L[l][j]); best=min(best,(d,(g.centroid.coords[0],L[l][j].centroid.coords[0])),key=lambda q:q[0])
    m=[F,B][l]; gapE=min(board.exterior.distance(g) for g in L[l]); w=9
    print(n,'smallest gap between two different connections %.3f mm'%best[0],'| copper to board edge %.3f mm'%gapE)
    # thinnest copper: shrink by r and see from which width a piece that joins pins starts to fall apart
hp=[(x,y,d) for x,y,d in H]
print('hole to hole wall min %.3f mm'%min(math.hypot(a[0]-b[0],a[1]-b[1])-a[2]/2-b[2]/2 for i,a in enumerate(hp) for b in hp[i+1:]),'| hole wall to board edge min %.3f mm'%min(board.exterior.distance(Point(x,y))-d/2 for x,y,d in hp))
def ring(m,x,y,d):      # smallest copper ring around the hole, in all directions, ignoring where it runs on into tracks
    r=d/2
    while r<d/2+2 and all(m.contains(Point(x+(r+.01)*math.cos(a*math.pi/12),y+(r+.01)*math.sin(a*math.pi/12))) for a in range(24)): r+=.01
    return r-d/2
F0,B0=F,B; print('ring around holes min front %.2f back %.2f mm'%(min(ring(F0,*h) for h in hp),min(ring(B0,*h) for h in hp)))
# hole to copper of another connection (JLCPCB wants 0.2 mm or more for plated holes)
best=9
for (x,y,d),ids in zip(H,at):
    me=find(ids[0])
    for l in (0,1):
        for i,g in enumerate(L[l]):
            if root[(l,i)]!=me: best=min(best,g.distance(Point(x,y))-d/2)
print('hole wall to foreign copper min %.3f mm'%best)
G=json.load(open('groups.json')); 
def pins(g): return [(x,y) for x,y,d in g if d>=.5]
def joined(r,a,b,g):     # still connected when every bit of copper is made 2r narrower?
    par={}
    def f(q):
        while par.setdefault(q,q)!=q: q=par[q]
        return q
    pcs=[]
    for l in (0,1):
        for i,p in enumerate(L[l]):
            if root[(l,i)]==g:
                q=p.buffer(-r); pcs+=[(l,z) for z in getattr(q,'geoms',[q]) if not z.is_empty]
    for (x,y,d),ids in zip(H,at):
        if find(ids[0])!=g: continue
        c=Point(x,y).buffer(d/2+r+.25); hit=[n for n,(l,z) in enumerate(pcs) if z.intersects(c)]
        for n in hit: par[f(n)]=f(('h',round(x,2),round(-y,2)))
        f(('h',round(x,2),round(-y,2)))
    return f(('h',*a))==f(('h',*b))
def neck(a,b):
    g=[find(ids[0]) for (x,y,d),ids in zip(H,at) if math.hypot(x-a[0],-y-a[1])<.05][0]; lo,hi=.02,4
    while hi-lo>.02:
        m=(lo+hi)/2
        if joined(m/2,a,b,g): lo=m
        else: hi=m
    return lo
P={'+5 V in to LED fuse F2':((4.5,91.4),(2.2,80.4)),'F3':((4.5,91.4),(2.2,83.75)),'F4':((4.5,91.4),(2.2,87.1)),'to amp fuse F1':((4.5,91.4),(10.7,91.6)),'to ESP32 fuse F5':((4.5,91.4),(10.7,88.0)),
 'F2 to LED plug 5V a':((7.3,80.4),(22.3,71.0)),'F4 to LED plug 5V b':((7.3,87.1),(22.3,68.5)),'LED plug GND a to minus in':((22.3,63.5),(4.5,96.48)),'LED plug GND b':((22.3,61.0),(4.5,96.48)),
 'F1 to amp VIN':((15.8,91.6),(28.94,98.21)),'amp GND to minus in':((28.94,95.67),(4.5,96.48)),'F5 to ESP32 5V':((15.8,88.0),(10.5,52.7)),'ESP32 GND to minus in':((10.5,55.25),(4.5,96.48)),
 'amp + to guard C4':((41.89,92.29),(41.2,78.25)),'guard C5 to speaker plug':((41.2,65.75),(40.2,58.7)),'amp - to speaker plug':((41.89,88.79),(42.2,58.7)),'C4 to C5':((41.2,74.75),(41.2,69.25))}
hs={(round(x,2),round(-y,2)) for x,y,d in H}
for n,(a,b) in P.items():
    a=min(hs,key=lambda q:math.hypot(q[0]-a[0],q[1]-a[1])); b=min(hs,key=lambda q:math.hypot(q[0]-b[0],q[1]-b[1])); print('  %-28s one continuous path at least %.2f mm wide'%(n,neck(a,b)))
