# Routes the board: wide power shapes by hand (exact), every signal by search with rip-up and retry
import numpy as np, cv2, ctypes, math, json, sys, time, pcbnew
from design import *
import build
lib=ctypes.CDLL('./astar.so'); F32=np.ctypeslib.ndpointer(np.float32,flags='C'); U8=np.ctypeslib.ndpointer(np.uint8,flags='C'); I32=np.ctypeslib.ndpointer(np.int32,flags='C')
lib.route.argtypes=[F32,F32,U8,U8,ctypes.c_int,ctypes.c_int,ctypes.c_float,ctypes.c_float,I32,ctypes.c_int]
G=.1; NX,NY=int(W/G)+1,int(H/G)+1; R=.05; RX,RY=int(W/R)+1,int(H/R)+1; SH=4; K=1<<SH
CL=.27                                        # clearance used while searching (rule check later at 0.25)
F,B=0,1
# ---------- hand-drawn power copper: (net, layer, polygon) and (net, layer, width, points)
ZONES=[
 ('5V',F,[(.5,67.9),(4.9,67.9),(4.9,71.3),(4.1,72.5),(4.1,88.7),(9.3,88.7),(9.3,86.5),(12.3,86.5),(12.3,93.6),(6.9,94.2),(.5,94.2)]),
 ('5V',B,[(.5,79.3),(4.3,79.3),(4.3,88.9),(12.1,88.9),(12.1,93.6),(6.9,94.2),(.5,94.2)]),
 ('5V_ESP',B,[(.5,33.6),(5.5,33.6),(5.5,36.2),(2.8,36.4),(2.8,44.7),(5.5,44.9),(5.5,47.2),(2.8,47.4),(2.8,51.35),(11.7,51.35),(11.7,54.05),(4.9,54.05),(4.9,75.4),(15.4,75.4),(15.4,86.2),(17.1,86.6),(17.1,89.2),(14.2,89.2),(13.4,88.0),(13.4,78.5),(.5,78.5)]),
 ('5V_LED',F,[(5.9,73.6),(18.6,73.6),(18.6,67.2),(23.7,67.2),(23.7,72.5),(19.5,77.6),(19.5,83.6),(17.6,85.7),(8.7,85.7),(8.7,88.1),(5.9,88.1)]),
 ('5V_AMP',F,[(14.5,90.2),(17.2,90.2),(17.2,92.6),(21.3,93.4),(21.3,96.5),(30.3,96.9),(30.3,99.5),(18.0,99.5),(18.0,95.6),(14.5,93.0)]),
]
TRACKS=[
 ('5V_LED',F,1.6,[(7.3,87.1),(7.3,76.0)]),('5V',F,1.6,[(2.2,80.4),(2.2,87.1)]),('5V',F,1.6,[(10.7,88.0),(10.7,91.6)]),('GND',B,1.2,[(28.94,95.67),(25.8,95.67)]),
 ('SPK_P',F,2.0,[(41.894,92.29),(39.4,89.8),(39.4,80.05),(41.2,78.25)]),('SPK_P',F,1.0,[(39.4,80.05),(37.8,78.45),(37.8,72.0)]),
 ('SPK_N',F,2.0,[(41.894,88.79),(44.6,86.08),(44.6,61.7)]),('SPK_N',F,1.2,[(44.6,61.7),(44.6,61.1),(42.2,58.7)]),('SPK_N',F,.6,[(42.2,58.7),(42.2,48.24),(39.0,45.04)]),
 ('SPK_MID',F,2.0,[(41.2,74.75),(41.2,69.25)]),
 ('SPK_OUT',F,2.0,[(41.2,65.75),(40.2,63.4)]),('SPK_OUT',F,1.2,[(40.2,63.4),(40.2,58.7)]),('SPK_OUT',F,.6,[(40.2,58.7),(39.0,57.5),(39.0,55.2)]),
 ('5V_AMP',F,1.6,[(15.8,91.6),(19.1,94.9),(19.95,94.9),(19.95,96.6),(21.56,98.21),(28.94,98.21)]),
 ('5V_ESP',B,1.5,[(15.8,88.0),(14.4,86.6),(14.4,77.0)]),('5V_ESP',B,1.5,[(10.5,52.705),(3.9,52.705)]),
]
WIDTH={'3V3':.8,'5V_ESP':.8}; w_of=lambda n: WIDTH.get(n,.3)
# ---------- read the pads back from the board
b,nets=build.make(); pads=[]
for f in b.GetFootprints():
    for p in f.Pads():
        q=p.GetPosition(); s=p.GetSize(); a=p.GetOrientation().AsRadians(); pads.append(dict(ref=f.GetReference(),num=p.GetNumber(),net=p.GetNetname(),x=pcbnew.ToMM(q.x),y=pcbnew.ToMM(q.y),sx=pcbnew.ToMM(s.x),sy=pcbnew.ToMM(s.y),a=a,shape=p.GetShape(),drill=pcbnew.ToMM(p.GetDrillSize().x),npth=p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH))
px=lambda v:int(round(v/R*K))
def cap(m,a,c,w): # track with round ends, exact edge
    th=w/2/R; n=max(1,int(math.dist(a,c)/.02)); pts=[(a[0]+(c[0]-a[0])*i/n,a[1]+(c[1]-a[1])*i/n) for i in (0,n)]
    for q in pts: cv2.circle(m,(px(q[0]),px(q[1])),int(round(th*K)),255,-1,cv2.LINE_8,SH)
    L=math.dist(a,c)
    if L>1e-6:
        ux,uy=(c[0]-a[0])/L*w/2,(c[1]-a[1])/L*w/2; cv2.fillPoly(m,[np.array([[px(a[0]-uy),px(a[1]+ux)],[px(c[0]-uy),px(c[1]+ux)],[px(c[0]+uy),px(c[1]-ux)],[px(a[0]+uy),px(a[1]-ux)]],np.int32)],255,cv2.LINE_8,SH)
def drawpad(m,p):
    c,s=math.cos(-p['a']),math.sin(-p['a']); hx,hy=p['sx']/2,p['sy']/2
    if p['shape']==pcbnew.PAD_SHAPE_CIRCLE: cv2.circle(m,(px(p['x']),px(p['y'])),int(round(hx/R*K)),255,-1,cv2.LINE_8,SH)
    elif p['shape']==pcbnew.PAD_SHAPE_OVAL:
        r=min(hx,hy); dx,dy=hx-r,hy-r; e=(dx*c-dy*s,dx*s+dy*c); cap(m,(p['x']-e[0],p['y']-e[1]),(p['x']+e[0],p['y']+e[1]),2*r)
    else: cv2.fillPoly(m,[np.array([[px(p['x']+u*c-v*s),px(p['y']+u*s+v*c)] for u,v in ((-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy))],np.int32)],255,cv2.LINE_8,SH)
blank=lambda:np.zeros((RY,RX),np.uint8)
gx,gy=np.meshgrid(np.arange(NX)*G,np.arange(NY)*G); edge=np.minimum(np.minimum(gx,W-gx),np.minimum(gy,H-gy))
for cx,cy in ((2,2),(W-2,2),(2,H-2),(W-2,H-2)):   # round corners
    m=(np.abs(gx-cx)<=2)&(np.abs(gy-cy)<=2)&((gx<2)|(gx>W-2))&((gy<2)|(gy>H-2)); edge[m]=(2-np.hypot(gx-cx,gy-cy))[m]
def fixed(net): # copper of everybody else that never moves, per layer
    M=[blank(),blank()]
    for p in pads:
        if p['net']!=net or not p['net']:
            for m in M: drawpad(m,p) if not p['npth'] else cv2.circle(m,(px(p['x']),px(p['y'])),int(round(3.1/R*K)),255,-1,cv2.LINE_8,SH)
    for n,l,pts in ZONES:
        if n!=net: cv2.fillPoly(M[l],[np.array([[px(x),px(y)] for x,y in pts],np.int32)],255,cv2.LINE_8,SH)
    for n,l,w,pts in TRACKS:
        if n!=net:
            for a,c in zip(pts,pts[1:]): cap(M[l],a,c,w)
    return M
def dist(m): return cv2.distanceTransform(255-m,cv2.DIST_L2,5)[::2,::2]*R
holes=blank()
for p in pads: cv2.circle(holes,(px(p['x']),px(p['y'])),int(round(p['drill']/2/R*K)),255,-1,cv2.LINE_8,SH)
hole_d=dist(holes)
VIA_D,VIA_H=.8,.4
REAL=lambda n:'3V3' if n=='3V3 mic' else n
def netpads(n):
    if n=='3V3 mic': return [p for p in pads if (p['ref'],p['num']) in (('U1','L2'),('J6','6'))]
    return [p for p in pads if p['net']==n and not (n=='3V3' and p['ref']=='J6')]
def cell(x,y): return int(round(x/G)),int(round(y/G))
def disk(arr,x,y,r):
    i,j=cell(x,y); k=int(r/G)
    for v in range(-k,k+1):
        for u in range(-k,k+1):
            if u*u+v*v<=k*k and 0<=j+v<NY and 0<=i+u<NX: arr[j+v,i+u]=1
LB=1.6; VIAC=34.0      # tracks on the back cost more, so the ground copper there stays whole
class Net:
    def __init__(s,n): s.n=n; s.w=w_of(n); s.fd=[dist(m) for m in fixed(REAL(n))]; s.segs=[]; s.vias=[]; s.fail=0
nets_to_route=[n for n in nets if n not in ('GND','5V','5V_LED','5V_AMP','SPK_P','SPK_N','SPK_MID','SPK_OUT')]+['3V3 mic']
N={n:Net(n) for n in nets_to_route}; hist=np.zeros((2,NY,NX),np.float32)
def own_mask(o):  # raster of one routed net
    M=[blank(),blank()]
    for l,a,c,w in o.segs: cap(M[l],a,c,w)
    for x,y in o.vias:
        for m in M: cv2.circle(m,(px(x),px(y)),int(round(VIA_D/2/R*K)),255,-1,cv2.LINE_8,SH)
    return M
def route_net(n,pen):
    o=N[n]; hard=[(o.fd[l]<o.w/2+CL)|(edge<o.w/2+.35) for l in (0,1)]; soft=[np.zeros((NY,NX),np.float32) for _ in (0,1)]; vs=np.zeros((NY,NX),np.float32); vh=(np.minimum(o.fd[0],o.fd[1])<VIA_D/2+CL)|(edge<VIA_D/2+.35)|(hole_d<VIA_H/2+.35); who=[]
    for m,q in N.items():
        if m==n or not q.segs or REAL(m)==REAL(n): continue
        d=[dist(k) for k in q.mask]
        for l in (0,1): hit=d[l]<o.w/2+CL; soft[l][hit]+=pen
        hv=np.minimum(*d)<VIA_D/2+CL; vs[hv]+=pen*3; who.append((m,d))
    near=[o.fd[l].copy() for l in (0,1)]
    for m,d in who:
        k=.5 if m[:3]=='I2S' and n[:3]=='I2S' else 0
        for l in (0,1): near[l]=np.minimum(near[l],d[l]-k)
    halo=[.8*np.clip(1-(near[l]-(o.w/2+CL))/.6,0,1) for l in (0,1)]
    cost=np.stack([np.where(hard[l],1e9,(1+soft[l]+hist[l]+halo[l])*(LB if l==B else 1)) for l in (0,1)]).astype(np.float32); vc=np.where(vh,1e9,VIAC+vs).astype(np.float32)
    ps=netpads(n); zone_ok=n=='5V_ESP'
    grp=[]           # pads already joined by hand-drawn copper count as one group
    if zone_ok:
        z=[blank(),blank()]
        for zn,l,pts in ZONES:
            if zn==n: cv2.fillPoly(z[l],[np.array([[px(x),px(y)] for x,y in pts],np.int32)],255,cv2.LINE_8,SH)
        inz=[p for p in ps if any(z[l][int(round(p['y']/R)),int(round(p['x']/R))] for l in (0,1))]; grp=[inz]+[[p] for p in ps if p not in inz]
    else: grp=[[p] for p in ps]
    segs=[];vias=[]
    done=grp.pop(0)
    while grp:
        src=np.zeros((2,NY,NX),np.uint8); dst=np.zeros((2,NY,NX),np.uint8)
        for p in done:
            for l in (0,1): i,j=cell(p['x'],p['y']); src[l,j,i]=1; cost[l,j,i]=1
        for l,a,c,w in segs:
            k=max(1,int(math.dist(a,c)/G))
            for t in range(k+1): i,j=cell(a[0]+(c[0]-a[0])*t/k,a[1]+(c[1]-a[1])*t/k); src[l,j,i]=1
        for x,y in vias: i,j=cell(x,y); src[:,j,i]=1
        for g in grp:
            for p in g:
                for l in (0,1): i,j=cell(p['x'],p['y']); dst[l,j,i]=1; cost[l,j,i]=1
        out=np.zeros(200000,np.int32); k=lib.route(cost,vc,src,dst,NX,NY,4.0,14.0,out,200000)
        if not k: return None
        path=[(int(c)//(NX*NY),(int(c)%(NX*NY))%NX,(int(c)%(NX*NY))//NX) for c in out[:k]][::-1]
        def snap(l,i,j):   # ends go to the exact pad centre
            for p in ps:
                if cell(p['x'],p['y'])==(i,j): return (p['x'],p['y'])
            return (round(i*G,3),round(j*G,3))
        s=0
        while s<len(path)-1:
            if path[s][0]!=path[s+1][0]: vias.append((round(path[s][1]*G,3),round(path[s][2]*G,3))); s+=1; continue
            e=s+1; d=(path[e][1]-path[s][1],path[e][2]-path[s][2])
            while e+1<len(path) and path[e+1][0]==path[s][0] and (path[e+1][1]-path[e][1],path[e+1][2]-path[e][2])==d: e+=1
            segs.append((path[s][0],snap(*path[s]),snap(*path[e]),o.w)); s=e
        end=path[-1][1:]
        for g in grp:
            if any(cell(p['x'],p['y'])==end for p in g): done=done+g; grp.remove(g); break
    o.segs,o.vias=segs,vias; o.mask=own_mask(o); hit=[]
    for m,d in who:   # which nets did we run over?
        bad=False
        for l,a,c,w in segs:
            k=max(1,int(math.dist(a,c)/G))
            for t in range(k+1):
                i,j=cell(a[0]+(c[0]-a[0])*t/k,a[1]+(c[1]-a[1])*t/k)
                if d[l][j,i]<w/2+CL-.02: bad=True; hist[l,max(0,j-2):j+3,max(0,i-2):i+3]+=.15
        for x,y in vias:
            i,j=cell(x,y)
            if min(d[0][j,i],d[1][j,i])<VIA_D/2+CL-.02: bad=True
        if bad: hit.append(m)
    return hit
def length(n):
    ps=netpads(n); return sum(min(math.dist((p['x'],p['y']),(q['x'],q['y'])) for q in ps if q is not p) for p in ps)
import random
seed=int(sys.argv[1]); random.seed(seed); best=None; t0=time.time()
for rnd in range(int(sys.argv[2])):
    hist[:]=0
    for o in N.values(): o.segs=[];o.vias=[]
    sp=0 if rnd==0 else .25+.1*rnd; key={n:((0 if n[:3]=='I2S' else 3 if n in('5V_ESP','3V3') else 2 if n[:3]=='BT_' else 1) if random.random()>.12*(rnd>0) else random.randint(0,3),length(n)*random.uniform(1-min(sp,.8),1+sp)) for n in N}; queue=sorted(N,key=key.get); tries=0; dead=False
    while queue and tries<260:
        n=queue.pop(0); tries+=1; hit=route_net(n,2.5+tries*.05)
        if hit is None: dead=True; break
        for m in hit:
            N[m].segs=[];N[m].vias=[]
            if m not in queue: queue.append(m)
    if dead or queue: continue
    L=lambda q:sum(math.dist(a,c)*(1.8 if l==B else 1) for l,a,c,w in q.segs)
    score=sum((L(o)+9*len(o.vias))*(.45 if n[:3]=='BT_' else 1.6 if n in('LED_DIN','I2S_LRC','I2S_BCLK','I2S_DIN') else 1) for n,o in N.items())
    if best is None or score<best[0]: best=(score,{n:dict(segs=o.segs,vias=o.vias) for n,o in N.items()},sum(len(o.vias) for o in N.values())); print('seed',seed,'round',rnd,'score %.0f'%score,'layer changes',best[2],'%.0f s'%(time.time()-t0),flush=True)
json.dump(dict(score=best[0],r=best[1]),open(f'best{seed}.json','w'))
