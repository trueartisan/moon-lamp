# Second, independent tracer: gerbonara reads the uploaded factory files, shapely rebuilds the metal. Nothing from our own design or KiCad is used here.
import math, json, sys, warnings; warnings.filterwarnings('ignore')
from gerbonara import GerberFile, ExcellonFile, MM
from gerbonara import graphic_primitives as gp
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
D=sys.argv[1] if len(sys.argv)>1 else 'uploaded'
def shape(p):
    if isinstance(p,gp.Circle): return Point(p.x,p.y).buffer(p.r,32)
    if isinstance(p,gp.Line):   return LineString([(p.x1,p.y1),(p.x2,p.y2)]).buffer(p.width/2,16) if (p.x1,p.y1)!=(p.x2,p.y2) else Point(p.x1,p.y1).buffer(p.width/2,32)
    if isinstance(p,gp.ArcPoly):
        try: q=p.approximate_arcs(max_error=.005)
        except Exception: q=p
        return Polygon(q.outline).buffer(0)
    if isinstance(p,gp.Rectangle):
        c,s=math.cos(p.rotation),math.sin(p.rotation); return Polygon([(p.x+u*p.w/2*c-v*p.h/2*s,p.y+u*p.w/2*s+v*p.h/2*c) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
    if isinstance(p,gp.Arc):
        cx,cy=p.cx,p.cy; r=math.hypot(p.x1-cx,p.y1-cy); a0=math.atan2(p.y1-cy,p.x1-cx); a1=math.atan2(p.y2-cy,p.x2-cx)
        t=-((a0-a1)%(2*math.pi)) if p.clockwise else (a1-a0)%(2*math.pi); n=max(8,int(abs(t)*r/.05)); return LineString([(cx+r*math.cos(a0+t*i/n),cy+r*math.sin(a0+t*i/n)) for i in range(n+1)]).buffer(p.width/2,16)
    raise SystemExit('unknown shape %r'%type(p))
def layer(fn):
    g=GerberFile.open(fn); m=None; run=[]; pol=True; kinds={}
    out=[]
    for o in g.objects:
        for p in o.to_primitives(MM):
            kinds[type(p).__name__]=kinds.get(type(p).__name__,0)+1; out.append((p.polarity_dark,shape(p)))
    for dark,s in out+[(None,None)]:
        if dark!=pol:
            u=unary_union(run) if run else None; run=[]
            if u is not None: m=u if (m is None and pol) else (m.union(u) if pol else m.difference(u))
            pol=dark
        if s is not None: run.append(s)
    return m,kinds
def holes(fn):
    e=ExcellonFile.open(fn); r=[]
    for o in e.objects: r.append((round(o.x,3),round(o.y,3),round(o.tool.diameter,3)))
    return r
def trace(D):
    F,kf=layer(D+'/lamp_v2-F_Cu.gtl'); B,kb=layer(D+'/lamp_v2-B_Cu.gbl'); H=holes(D+'/lamp_v2-PTH.drl')
    drill=unary_union([Point(x,y).buffer(d/2,32) for x,y,d in H]); L=[]
    for m in (F.difference(drill),B.difference(drill)): L.append([g for g in getattr(m,'geoms',[m])])
    par={}
    def find(a):
        while par.setdefault(a,a)!=a: par[a]=par[par[a]]; a=par[a]
        return a
    T=[STRtree(l) for l in L]; at=[]
    for x,y,d in H:
        ring=Point(x,y).buffer(d/2+.12,48).difference(Point(x,y).buffer(d/2+.02,48)); ids=[]
        for k in (0,1):
            for i in T[k].query(ring):
                if L[k][i].intersection(ring).area>.25*ring.area*.2: ids.append((k,int(i)))
        at.append(ids)
        for q in ids[1:]: par[find(q)]=find(ids[0])
    return F,B,H,L,at,find,(kf,kb)
if __name__=='__main__':
    F,B,H,L,at,find,k=trace(D); print('shapes read front',k[0],'back',k[1]); print(len(H),'plated holes; separate copper pieces front',len(L[0]),'back',len(L[1]))
    G={}
    for (x,y,d),ids in zip(H,at):
        if not ids: print('hole without copper',x,y,d); continue
        G.setdefault(find(ids[0]),[]).append((x,-y,d))
    G=sorted(G.values(),key=lambda v:-len(v)); print(len(G),'separate connections'); json.dump(G,open('groups.json','w'))
    for i,g in enumerate(G): print(i,len(g),[tuple(q) for q in g][:14])
