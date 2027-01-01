import csv, sys, os
sys.path.insert(0,'/usr/lib/python3/dist-packages')
import pcbnew
mm=pcbnew.ToMM
b=pcbnew.LoadBoard(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lamp_v2.kicad_pcb'))
fp={f.GetReference():f for f in b.GetFootprints()}
def box(pads):
    xs=[mm(p.GetPosition().x) for p in pads]; ys=[mm(p.GetPosition().y) for p in pads]
    return (min(xs)+max(xs))/2,(min(ys)+max(ys))/2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from design import JLC as PART, JLC_TURN as FIX
pos={}
for r,f in fp.items():
    x,y=box(list(f.Pads())); pos[r]=(x,y,f.GetOrientationDegrees()%360)
u1=list(fp['U1'].Pads()); u3=list(fp['U3'].Pads()); u4=list(fp['U4'].Pads())
L=[p for p in u1 if abs(mm(p.GetPosition().x)-10.5)<.01]; R=[p for p in u1 if abs(mm(p.GetPosition().x)-35.9)<.01]
A=[p for p in u3 if abs(mm(p.GetPosition().x)-28.94)<.01]
assert (len(L),len(R),len(A),len(u4))==(22,22,7,6)
pos['H1']=(*box(L),270); pos['H2']=(*box(R),270); pos['H3']=(*box(A),270); pos['H4']=(*box(u4),0)
for r,a in FIX.items(): x,y,o=pos[r]; pos[r]=(x,y,(o+a)%360)
with open('Lamp_board_v2_BOM_JLCPCB.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Comment','Designator','Footprint','JLCPCB Part #'])
    for c,(refs,foot,num,n) in PART.items(): w.writerow([c,','.join(refs),foot,num])
with open('Lamp_board_v2_CPL_JLCPCB.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
    for c,(refs,*_) in PART.items():
        for r in refs:
            x,y,a=pos[r]; w.writerow([r,f'{x:.4f}mm',f'{-y:.4f}mm','Top',f'{a:.0f}'])
placed=[r for v in PART.values() for r in v[0]]
print('lines',len(PART),'parts',len(placed),'joints',sum(len(v[0])*v[3] for v in PART.values()))
print('left out on purpose:',sorted(set(fp)-set(placed)))
