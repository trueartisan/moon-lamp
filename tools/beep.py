# Independent "beep test": reads only the factory files (copper + drill), rebuilds the metal, and compares with the list of wanted connections
import re, math, glob, numpy as np, cv2, sys
from design import *
R=.025; SH=4; K=1<<SH; OX,OY=1.0,1.0; WW,HH=int((W+2)/R),int((H+2)/R)
def gerber(fn):
    img=np.zeros((HH,WW),np.uint8); ap={}; mac={}; txt=open(fn).read(); dark=True
    pt=lambda x,y:(int(round((x+OX)/R*K)),int(round((-y+OY)/R*K)))
    # aperture macros
    for m in re.finditer(r'%AM([^*]+)\*(.*?)%',txt,re.S): mac[m[1]]=[p.strip() for p in m[2].replace('\n','').split('*') if p.strip()]
    for m in re.finditer(r'%ADD(\d+)([^,*%]+)(?:,([^*%]*))?\*%',txt): ap[int(m[1])]=(m[2],[float(v) for v in m[3].split('X')] if m[3] else [])
    def poly(pts,c): cv2.fillPoly(img,[np.array(pts,np.int32)],c,cv2.LINE_8,SH)
    def circ(x,y,d,c): cv2.circle(img,pt(x,y),int(round(d/2/R*K)),c,-1,cv2.LINE_8,SH)
    def line(x0,y0,x1,y1,w,c):
        circ(x0,y0,w,c); circ(x1,y1,w,c); L=math.hypot(x1-x0,y1-y0)
        if L>0: ux,uy=(x1-x0)/L*w/2,(y1-y0)/L*w/2; poly([pt(x0-uy,y0+ux),pt(x1-uy,y1+ux),pt(x1+uy,y1-ux),pt(x0+uy,y0-ux)],c)
    def flash(d,x,y,c):
        t,a=ap[d]
        if t=='C': circ(x,y,a[0],c)
        elif t=='R': poly([pt(x+u*a[0]/2,y+v*a[1]/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))],c)
        elif t=='O':
            w,h=a[:2]; r=min(w,h); dx,dy=(w-r)/2,(h-r)/2; line(x-dx,y-dy,x+dx,y+dy,r,c)
        else:
            for p in mac[t]:
                if p[0]=='0': continue
                v=[]
                for q in p.split(','):
                    q=re.sub(r'\$(\d+)',lambda m:'(%r)'%a[int(m[1])-1],q).replace('x','*'); v.append(eval(q))
                k=int(v[0])
                if k==1: circ(x+v[3],y+v[4],v[2],c)
                elif k==4:
                    n=int(v[2]); pts=v[3:3+2*(n+1)]; an=math.radians(v[3+2*(n+1)]); poly([pt(x+pts[i]*math.cos(an)-pts[i+1]*math.sin(an),y+pts[i]*math.sin(an)+pts[i+1]*math.cos(an)) for i in range(0,2*n,2)],c)
                elif k==20:
                    w,x0,y0,x1,y1,an=v[2:8]; an=math.radians(an); f=lambda X,Y:(x+X*math.cos(an)-Y*math.sin(an),y+X*math.sin(an)+Y*math.cos(an)); L=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L*w/2,(y1-y0)/L*w/2; poly([pt(*f(x0-uy,y0+ux)),pt(*f(x1-uy,y1+ux)),pt(*f(x1+uy,y1-ux)),pt(*f(x0+uy,y0-ux))],c)
                else: raise SystemExit('macro primitive %d not handled'%k)
    m=re.search(r'%FSLAX(\d)(\d)Y',txt); sc=10**-int(m[2]); x=y=0.; d=None; reg=False; pts=[]; mode_='G01'
    body=re.sub(r'%.*?%',lambda m:'' if not m[0].startswith('%LP') else ('LPD*' if 'LPD' in m[0] else 'LPC*'),txt,flags=re.S)
    for s in body.replace('\n','').split('*'):
        if s.startswith('G04') or not s: continue
        if s=='LPD': dark=True; continue
        if s=='LPC': dark=False; continue
        if s=='G36': reg=True; pts=[]; continue
        if s=='G37':
            if len(pts)>2: poly([pt(*p) for p in pts],255 if dark else 0)
            reg=False; pts=[]; continue
        m=re.fullmatch(r'(?:G54)?D(\d+)',s)
        if m and int(m[1])>=10: d=int(m[1]); continue
        m0=re.fullmatch(r'G0([123])',s)
        if m0: mode_='G0'+m0[1]; continue
        m=re.fullmatch(r'(G0[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?(?:D0([123]))?',s)
        if not m: continue
        if m[1]: mode_=m[1]
        nx=float(m[2])*sc if m[2] else x; ny=float(m[3])*sc if m[3] else y; op=m[6]
        if op=='2':
            if reg and len(pts)>2: poly([pt(*p) for p in pts],255 if dark else 0)
            if reg: pts=[(nx,ny)]
        elif op=='1':
            way=[(nx,ny)]
            if mode_ in('G02','G03') and (m[4] or m[5]):     # curved piece: walk along the circle in small steps
                cx,cy=x+float(m[4] or 0)*sc,y+float(m[5] or 0)*sc; r=math.hypot(x-cx,y-cy); a0=math.atan2(y-cy,x-cx); a1=math.atan2(ny-cy,nx-cx); t=(a1-a0)%(2*math.pi) if mode_=='G03' else -((a0-a1)%(2*math.pi)); t=t or (2*math.pi if mode_=='G03' else -2*math.pi)
                k=max(4,int(abs(t)*r/.1)); way=[(cx+r*math.cos(a0+t*i/k),cy+r*math.sin(a0+t*i/k)) for i in range(1,k)]+[(nx,ny)]
            px_,py_=x,y
            for q in way:
                if reg: pts.append(q)
                else: line(px_,py_,*q,ap[d][1][0],255 if dark else 0)
                px_,py_=q
        elif op=='3': flash(d,nx,ny,255 if dark else 0)
        x,y=nx,ny
    return img
def drill(fn):
    t=open(fn).read(); tool={m[1]:float(m[2]) for m in re.finditer(r'^T(\d+)C([\d.]+)',t,re.M)}; cur=None; out=[]
    for l in t.split('%',1)[1].splitlines():
        m=re.fullmatch(r'T(\d+)',l); 
        if m: cur=m[1]; continue
        m=re.fullmatch(r'X(-?[\d.]+)Y(-?[\d.]+)',l)
        if m: out.append((float(m[1]),-float(m[2]),tool[cur]))
    return out
def metal(folder='gerber'):
    f=glob.glob(folder+'/*F_Cu*')[0]; b=glob.glob(folder+'/*B_Cu*')[0]; h=drill(glob.glob(folder+'/*-PTH.drl')[0]); return gerber(f),gerber(b),h
def groups(F,B,holes):
    F=F.copy();B=B.copy()
    for x,y,d in holes:                       # the hole itself is empty, its wall joins both sides
        for m in (F,B): cv2.circle(m,(int((x+OX)/R*K),int((y+OY)/R*K)),int(d/2/R*K),0,-1,cv2.LINE_8,SH)
    nf,lf=cv2.connectedComponents(F,connectivity=4); nb,lb=cv2.connectedComponents(B,connectivity=4); par=list(range(nf+nb))
    def find(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    H=[]
    for x,y,d in holes:
        ids=set()
        for k in range(48):
            r=d/2+.08; i=int((x+OX+r*math.cos(k*math.pi/24))/R); j=int((y+OY+r*math.sin(k*math.pi/24))/R)
            if lf[j,i]: ids.add(int(lf[j,i]))
            if lb[j,i]: ids.add(nf+int(lb[j,i]))
        ids=sorted(ids); H.append((x,y,d,ids))
        for q in ids[1:]: par[find(q)]=find(ids[0])
    return lf,lb,nf,find,H
if __name__=='__main__':
    F,B,h=metal(); lf,lb,nf,find,Hh=groups(F,B,h); print(len(h),'plated holes read; copper front %.0f %%, back %.0f %%'%(100*(F>0).sum()*R*R/(W*H),100*(B>0).sum()*R*R/(W*H)))
    import build; b,_=build.make(); import pcbnew
    pads=[(f.GetReference()+'.'+p.GetNumber(),p.GetNetname(),pcbnew.ToMM(p.GetPosition().x),pcbnew.ToMM(p.GetPosition().y)) for f in b.GetFootprints() for p in f.Pads()]
    who={}; bad=0
    for n,net,x,y in pads:
        c=[q for q in Hh if math.hypot(q[0]-x,q[1]-y)<.05]
        if len(c)!=1 or not c[0][3]: print('no plated hole for',n); bad+=1; continue
        who[n]=(net,find(c[0][3][0]))
    nets={}
    for n,(net,g) in who.items(): nets.setdefault(net,{}).setdefault(g,[]).append(n)
    for net,gs in nets.items():
        if net and len(gs)>1: print('BROKEN:',net,gs); bad+=1
    own={}
    for net,gs in nets.items():
        for g,ps in gs.items():
            for p in ps: own.setdefault(g,set()).add(net or 'unused '+p)
    for g,s in own.items():
        if len(s)>1: print('SHORT:',s); bad+=1
    print(len(pads),'pins,',len([n for n in nets if n]),'connections,',len(nets.get('',{})),'unused pins alone | problems:',bad)
