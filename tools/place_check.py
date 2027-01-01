# Placement check: overlaps, height under the plug-in modules, room for the USB plug, lamp hole. Draws a quick picture.
import math, pcbnew
from design import *
from PIL import Image, ImageDraw
mm=pcbnew.ToMM; S=11; im=Image.new('RGB',(int(W*S)+8,int(H*S)+8),(18,60,40)); d=ImageDraw.Draw(im); bad=0
T=lambda x,y:(x*S+4,y*S+4)
solids=[]   # name, polygon-ish (list of circles or a box), z0, z1
def box(n,x0,y0,x1,y1,z0,z1,c=(240,240,200)): solids.append((n,'b',(x0,y0,x1,y1),z0,z1)); d.rectangle((*T(x0,y0),*T(x1,y1)),outline=c); d.text((x0*S+7,y0*S+5),n,fill=c)
def cyl(n,x,y,r,z0,z1,c=(240,240,200)): solids.append((n,'c',(x,y,r),z0,z1)); d.ellipse((*T(x-r,y-r),*T(x+r,y+r)),outline=c); d.text((x*S-6,y*S),n,fill=c)
pads=[]
for r,l,n,x,y,rot,nets,v,name,h in LIB:
    f=pcbnew.FootprintLoad(KL+l+'.pretty',n); f.SetOrientationDegrees(rot); f.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
    pp=[(mm(p.GetPosition().x),mm(p.GetPosition().y)) for p in f.Pads()]; pads+=[(r,*q,mm(p.GetSize().x)/2) for p,q in zip(f.Pads(),pp)]
    if n==CAP: cyl(r,sum(q[0] for q in pp)/2,sum(q[1] for q in pp)/2,4.15,0,h); continue
    b=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayerName()=='F.Courtyard']
    if h==0: continue
    m=.3 if r[0] in 'J' else .25; box(r,min(mm(q.GetLeft()) for q in b)+m,min(mm(q.GetTop()) for q in b)+m,max(mm(q.GetRight()) for q in b)-m,max(mm(q.GetBottom()) for q in b)-m,0,h)
for r,x,y,nets,name in FUSE: box(r,x-1.35,y-1.6,x+6.45,y+1.6,0,12.5,(255,160,120)); pads+=[(r,x,y,1),(r,x+5.1,y,1)]
# plug-in modules: socket strips 8.5 mm + 2.5 mm pin strip = underside at 11 mm
box('ESP32',XL-1.27,0,XR+1.27,57.15,11,16,(150,200,255)); box('sockL',XL-1.27,.6,XL+1.27,56.6,0,11,(90,140,200)); box('sockR',XR-1.27,.6,XR+1.27,56.6,0,11,(90,140,200))
box('AMP',AL,AT,AL+AW,AT+AH,11,14.2,(220,150,255)); box('sockA',AL+1.27,AT,AL+3.81,AT+AH,0,11,(170,110,200)); box('sockO',AL+14.2,AT+5.8,AL+16.8,AT+11.9,0,11,(170,110,200))
box('SD',SL,ST,SL+SW,ST+SH,9,13,(150,220,255)); box('card',SL+3,ST+SH,SL+14,ST+SH+3,9,11,(150,220,255)); box('sockS',SL+1.77,ST-.12,SL+17.0,ST+2.42,0,9,(110,170,200))
for n,x,y in HOLES: cyl(n,x,y,3.0,0,3,(255,255,255))
for q in esp_pads()+amp_pads()+sd_pads(): pads.append(('M',q[1],q[2],.85))
usb=('USB plug','b',(28.9-6.0,57.8,28.9+6.0,80.0),10.4,18.2); d.rectangle((*T(*usb[2][:2]),*T(*usb[2][2:])),outline=(255,90,90))
for p in pads: d.ellipse((*T(p[1]-p[3],p[2]-p[3]),*T(p[1]+p[3],p[2]+p[3])),fill=(220,180,60))
def gap(a,b):
    if a[1]=='c' and b[1]=='c': return math.dist(a[2][:2],b[2][:2])-a[2][2]-b[2][2]
    if a[1]=='c': a,b=b,a
    if b[1]=='c': x,y,r=b[2]; x0,y0,x1,y1=a[2]; return math.hypot(max(x0-x,0,x-x1),max(y0-y,0,y-y1))-r
    dx=max(a[2][0]-b[2][2],b[2][0]-a[2][2]); dy=max(a[2][1]-b[2][3],b[2][1]-a[2][3]); return max(dx,dy) if max(dx,dy)<0 or min(dx,dy)<0 else math.hypot(dx,dy)
fam={'ESP32':'E','sockL':'E','sockR':'E','AMP':'A','sockA':'A','sockO':'A','SD':'S','card':'S','sockS':'S'}
al=solids+[usb]; tight=[]
for i,a in enumerate(al):
    if a[1]=='b' and a[0]!='ESP32' and (a[2][0]<EDGE_L or a[2][1]<0 or a[2][2]>EDGE_R or a[2][3]>EDGE_B): print('outside the board:',a[0],a[2]); bad+=1
    for b in al[i+1:]:
        if fam.get(a[0]) and fam.get(a[0])==fam.get(b[0]): continue
        if a[3]>=b[4] or b[3]>=a[4]: 
            if gap(a,b)<0:
                c=max(a[3]-b[4],b[3]-a[4])
                if c<1.0: tight.append((a[0],b[0],'one above the other, %.1f mm apart'%c))
            continue
        g=gap(a,b)
        if g<0: print('hits: %s and %s by %.2f mm'%(a[0],b[0],-g)); bad+=1
        elif g<.3: tight.append((a[0],b[0],'%.2f mm side by side'%g))
# smallest round hole the finished board passes through (looking along its length): solder tips 2 mm below, board 1.6 mm
pt=[(x,z) for x in (EDGE_L,EDGE_R) for z in (-1.6,0)]+[(2.0,-3.6),(W-2.0,-3.6)]
for s in solids:
    if s[0].startswith('H'): continue
    x0,x1=(s[2][0]-s[2][2],s[2][0]+s[2][2]) if s[1]=='c' else (s[2][0],s[2][2]); pt+=[(x0,s[4]),(x1,s[4])]
best=min((max(math.hypot(x-cx/10,z-cz/10) for x,z in pt),cx/10,cz/10) for cx in range(200,260) for cz in range(-20,140)); print('needs a round hole of %.1f mm, the lamp has 52 mm'%(2*best[0]))
print('tight spots:',*(' | '.join(map(str,t)) for t in tight),sep='\n  '); print('problems:',bad); im.save('/tmp/place.png')
