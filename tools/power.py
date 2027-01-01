# Voltage lost in the copper at full load: every bit of metal from the factory files becomes a resistor grid (0.2 mm cells)
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, math, json, cv2
from beep import *
import build, pcbnew
F,B,h=metal(); c=.2; n=int(c/R); ny,nx=HH//n,WW//n
for m in (F,B):
    for x,y,d in h: cv2.circle(m,(int((x+OX)/R*K),int((y+OY)/R*K)),int(d/2/R*K),0,-1,cv2.LINE_8,SH)
cov=[(m[:ny*n,:nx*n]>0).reshape(ny,n,nx,n).mean((1,3)) for m in (F,B)]
RS=1.72e-8*(1+.0039*30)/30e-6      # thin factory copper (30 um) at 50 C, ohm per square
idx=-np.ones((2,ny,nx),int); act=[k>.35 for k in cov]; idx[0][act[0]]=np.arange(act[0].sum()); idx[1][act[1]]=act[0].sum()+np.arange(act[1].sum()); N=int(act[0].sum()+act[1].sum())
I=[];J=[];G=[]
for l in (0,1):
    for ax in (0,1):
        a=idx[l][:-1] if ax==0 else idx[l][:,:-1]; b=idx[l][1:] if ax==0 else idx[l][:,1:]; ca=cov[l][:-1] if ax==0 else cov[l][:,:-1]; cb=cov[l][1:] if ax==0 else cov[l][:,1:]; ok=(a>=0)&(b>=0); I+=list(a[ok]);J+=list(b[ok]);G+=list(np.minimum(ca[ok],cb[ok])/RS)
bd,_=build.make(); pin={}
for f in bd.GetFootprints():
    for p in f.Pads(): pin[f.GetReference()+'.'+p.GetNumber()]=(pcbnew.ToMM(p.GetPosition().x),pcbnew.ToMM(p.GetPosition().y),p.GetNetname())
node={}; extra=N
for x,y,d in h:     # each plated hole is one point tied to the ring around it on both sides
    k=extra; extra+=1
    for q,(px_,py_,net) in pin.items():
        if math.hypot(px_-x,py_-y)<.05: node[q]=k
    ring=set()
    for t in range(64):
        for r in (d/2+.15,d/2+.3):
            i=int((x+OX+r*math.cos(t*math.pi/32))/c); j=int((y+OY+r*math.sin(t*math.pi/32))/c)
            for l in (0,1):
                if 0<=j<ny and 0<=i<nx and idx[l][j,i]>=0: ring.add((l,int(idx[l][j,i])))
    wall=1.72e-8*1.1*.8e-3/(math.pi*d*1e-3*20e-6)
    for l in (0,1):
        q=[a for m,a in ring if m==l]
        for a in q: I.append(k);J.append(a);G.append(1/(wall*len(q)+1e-6))
def comp(a,b,r): I.append(a);J.append(b);G.append(1/r)
FU=.11
for f in ('F1','F2','F3','F4','F5'): comp(node[f+'.1'],node[f+'.2'],FU)
esp_g=extra; extra+=1
for q in ('U1.L22','U1.R1','U1.R21','U1.R22'): comp(node[q],esp_g,.004)     # joined inside the ESP32 board
def solve(led,amp,esp):
    b=np.zeros(extra); 
    def load(p,g,i): b[p]-=i; b[g]+=i
    for p,g in (('J3.1','J3.4'),('J3.2','J3.5')): load(node[p],node[g],led/2)
    load(node['U3.7'],node['U3.6'],amp); load(node['U1.L21'],esp_g,esp); b[node['J1.1']]+=led+amp+esp; gnd=node['J1.2']
    A=sp.coo_matrix((G+G,(I+J,J+I)),shape=(extra,extra)).tocsr(); L=sp.diags(np.asarray(A.sum(1)).ravel()+1e-9)-A; keep=np.r_[0:gnd,gnd+1:extra]; v=np.zeros(extra); v[keep]=sl.spsolve(L.tocsr()[keep][:,keep].tocsc(),b[keep]); return v
v=solve(2.4,.6,.5); vin=v[node['J1.1']]; g=lambda q:v[node[q]]
print('sheet resistance used %.2f milliohm per square'%(RS*1e3))
r={}
for name,p,q,i in (('LED socket','J3.1','J3.5',2.4),('amp','U3.7','U3.6',.6),('ESP32','U1.L21',None,.5)):
    vg=v[esp_g] if q is None else g(q); loss=vin-(g(p)-vg); print(f'{name}: {loss*1e3:.0f} mV lost at full load ({i} A), ground side {vg*1e3:.1f} mV')
for f in ('F2','F3','F4'): print(f,'carries %.2f A'%((v[node[f+'.1']]-v[node[f+'.2']])/FU),end='  ')
print()
# hottest copper: current per mm of width
best=[]
for l in (0,1):
    V=np.full((ny,nx),np.nan); V[act[l]]=v[idx[l][act[l]]]; gx_=np.nan_to_num(np.diff(V,axis=1))*np.minimum(cov[l][:,:-1],cov[l][:,1:])/RS/c; gy_=np.nan_to_num(np.diff(V,axis=0))*np.minimum(cov[l][:-1],cov[l][1:])/RS/c; j=np.hypot(gx_[:-1,:],gy_[:,:-1]); j=cv2.blur(j,(3,3)); o=np.argsort(j.ravel())[::-1][:1]
    for k in o: y,x_=divmod(k,j.shape[1]); print('side',('front','back')[l],'peak %.2f A per mm at x %.1f y %.1f'%(j.ravel()[k],x_*c-OX,y*c-OY))
json.dump(dict(),open('/tmp/x','w'))
# separate paths for the circuit simulation
v0=vin
for nm,a in (('LED only',(1,0,0)),('amp only',(0,1,0)),('ESP32 only',(0,0,1))):
    w=solve(*a); vi=w[node['J1.1']]; gg=lambda q:w[node[q]]; print(nm,'1 A: LED %.1f  amp %.1f  ESP32 %.1f mV lost'%(1e3*(vi-gg('J3.1')+gg('J3.5')),1e3*(vi-gg('U3.7')+gg('U3.6')),1e3*(vi-gg('U1.L21')+w[esp_g])))
