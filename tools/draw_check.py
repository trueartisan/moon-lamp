# Quick picture of the placement, plus overlap and lamp-hole checks, before any routing
import math, pcbnew
from design import *
from PIL import Image, ImageDraw
mm=pcbnew.ToMM; S=9; im=Image.new('RGB',(int(W*S)+360,int(H*S)+20),(18,60,40)); d=ImageDraw.Draw(im)
boxes=[]
def rect(n,x0,y0,x1,y1,c): d.rectangle((x0*S+4,y0*S+4,x1*S+4,y1*S+4),outline=c); d.text((x0*S+7,y0*S+6),n,fill=c)
for r,l,n,x,y,rot,nets,v,name in LIB:
    f=pcbnew.FootprintLoad(KL+l+'.pretty',n); f.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(0),pcbnew.FromMM(0))); f.SetOrientationDegrees(rot); f.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
    b=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayerName()=='F.Courtyard']
    x0=min(mm(q.GetLeft()) for q in b);x1=max(mm(q.GetRight()) for q in b);y0=min(mm(q.GetTop()) for q in b);y1=max(mm(q.GetBottom()) for q in b)
    boxes.append((r,x0,y0,x1,y1)); rect(r,x0,y0,x1,y1,(240,240,200))
    for p in f.Pads(): q=p.GetPosition(); a=mm(p.GetSize().x)/2; d.ellipse(((mm(q.x)-a)*S+4,(mm(q.y)-a)*S+4,(mm(q.x)+a)*S+4,(mm(q.y)+a)*S+4),fill=(220,180,60))
for r,x,y,rot,nets,v,name in FUSE: boxes.append((r,x-1.35,y-1.75,x+6.45,y+1.75)); rect(r,x-1.35,y-1.75,x+6.45,y+1.75,(255,160,120))
rect('ESP32',23.2-13.97,0,23.2+13.97,57.15,(150,200,255)); rect('AMP',AL,AT,AL+17.78,AT+19.05,(220,150,255)); rect('SD',SL,ST,SL+17.7,ST+17.2,(150,220,255)); rect('card',SL+3,ST+17.2,SL+14,ST+20.2,(150,220,255))
boxes+=[('AMP',AL,AT,AL+17.78,AT+19.05),('SD',SL,ST,SL+17.7,ST+20.2)]
for q in esp_pads()+amp_pads()+sd_pads(): d.ellipse(((q[1]-.85)*S+4,(q[2]-.85)*S+4,(q[1]+.85)*S+4,(q[2]+.85)*S+4),fill=(220,180,60))
for x,y in HOLES: d.ellipse(((x-1.6)*S+4,(y-1.6)*S+4,(x+1.6)*S+4,(y+1.6)*S+4),outline=(255,255,255)); boxes.append(('hole',x-2.2,y-2.2,x+2.2,y+2.2))
d.rectangle((4,4,W*S+4,H*S+4),outline=(255,255,0))
bad=0
for i,a in enumerate(boxes):
    if a[1]<0 or a[2]<0 or a[3]>W or a[4]>H: print('outside the board:',a[0],[round(v,2) for v in a[1:]]); bad+=1
    for b in boxes[i+1:]:
        if a[1]<b[3]-.01 and b[1]<a[3]-.01 and a[2]<b[4]-.01 and b[2]<a[4]-.01: print('overlap:',a[0],b[0],[round(v,1) for v in a[1:]],[round(v,1) for v in b[1:]]); bad+=1
socket=[('ESP row',XL-1.3,.6,XL+1.3,56.6),('ESP row',XR-1.3,.6,XR+1.3,56.6)]
for a in boxes:
    for b in socket:
        if a[0] not in('AMP','SD') and a[1]<b[3] and b[1]<a[3] and a[2]<b[4] and b[2]<a[4]: print('hits ESP socket:',a[0],[round(v,1) for v in a[1:]]); bad+=1
print('placement problems:',bad); im.save('/tmp/place.png')
