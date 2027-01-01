# Builds the bare KiCad board (parts, holes, nets) from design.py
import pcbnew, math
from design import *
mm=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(mm(x),mm(y))
def make():
    b=pcbnew.BOARD(); b.SetCopperLayerCount(2); ds=b.GetDesignSettings()
    ds.m_MinClearance=mm(.2); ds.m_TrackMinWidth=mm(.25); ds.m_ViasMinSize=mm(.6); ds.m_CopperEdgeClearance=mm(.3); ds.m_MinThroughDrill=mm(.3); ds.m_HoleClearance=mm(.25); ds.m_HoleToHoleMin=mm(.25); ds.m_ViasMinAnnularWidth=mm(.13)
    ds.m_MinResolvedSpokes=1; ds.SetBoardThickness(mm(1.6)); nets={}
    def net(n):
        if n not in nets: nets[n]=pcbnew.NETINFO_ITEM(b,n); b.Add(nets[n])
        return nets[n]
    # outline with 2 mm round corners
    r=2.0
    def line(a,c):
        s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
    def arc(cx,cy,sx,sy,mx,my,ex,ey):
        s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(V(sx,sy),V(mx,my),V(ex,ey)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
    line((EDGE_L+r,EDGE_T),(EDGE_R-r,EDGE_T)); line((EDGE_R,EDGE_T+r),(EDGE_R,EDGE_B-r)); line((EDGE_R-r,EDGE_B),(EDGE_L+r,EDGE_B)); line((EDGE_L,EDGE_B-r),(EDGE_L,EDGE_T+r)); k=r*(1-math.sqrt(.5))
    arc(0,0,EDGE_L,EDGE_T+r,EDGE_L+k,EDGE_T+k,EDGE_L+r,EDGE_T); arc(0,0,EDGE_R-r,EDGE_T,EDGE_R-k,EDGE_T+k,EDGE_R,EDGE_T+r); arc(0,0,EDGE_R,EDGE_B-r,EDGE_R-k,EDGE_B-k,EDGE_R-r,EDGE_B); arc(0,0,EDGE_L+r,EDGE_B,EDGE_L+k,EDGE_B-k,EDGE_L,EDGE_B-r)
    def pad(f,num,x,y,netname,size=1.7,drill=1.0,rect=False,sy=None):
        p=pcbnew.PAD(f); p.SetNumber(num); p.SetShape(pcbnew.PAD_SHAPE_RECT if rect else (pcbnew.PAD_SHAPE_OVAL if sy else pcbnew.PAD_SHAPE_CIRCLE)); p.SetSize(pcbnew.VECTOR2I(mm(size),mm(sy or size))); p.SetDrillSize(pcbnew.VECTOR2I(mm(drill),mm(drill)))
        p.SetAttribute(pcbnew.PAD_ATTRIB_PTH); p.SetLayerSet(p.PTHMask()); f.Add(p); p.SetPosition(V(x,y)); p.SetPos0(V(x-ox,y-oy))
        if netname: p.SetNet(net(netname))
        return p
    def silk(f,pts,layer=pcbnew.F_SilkS,w=.15):
        for a,c in zip(pts,pts[1:]):
            s=pcbnew.FP_SHAPE(f); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer); s.SetWidth(mm(w)); s.SetStart0(V(a[0]-ox,a[1]-oy)); s.SetEnd0(V(c[0]-ox,c[1]-oy)); f.Add(s); s.SetDrawCoord()
    rectp=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)]
    def module(ref,value,x,y,pads,outlines,size=1.7,first=None):
        nonlocal_vars=None
        global ox,oy; ox,oy=x,y
        f=pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue(value); f.SetFPID(pcbnew.LIB_ID('lamp',value.replace(' ','_'))); f.SetPosition(V(x,y)); f.SetAttributes(pcbnew.FP_THROUGH_HOLE)
        for q in pads: pad(f,q[0],q[1],q[2],q[4],size,1.0,rect=(q[0]==first))
        for o in outlines: silk(f,o)
        b.Add(f); f.Reference().SetVisible(False); f.Value().SetVisible(False); return f
    module('U1','ESP32-S3 board',XL,Y0,esp_pads(),[rectp(XL-1.27,Y0-1.27,XL+1.27,Y0+21*P+1.27),rectp(XR-1.27,Y0-1.27,XR+1.27,Y0+21*P+1.27),[(9.23,56.9),(9.23,57.15),(37.17,57.15),(37.17,56.9)]],first='L1')
    module('U3','MAX98357A amp',AL+2.54,AT+1.27,amp_pads(),[[(AL,AT),(AL+AW,AT),(AL+AW,AT+AH-1.5),(AL+AW-1.5,AT+AH),(AL,AT+AH),(AL,AT)]],first='1')
    module('U4','Mini SD module',SL+3.04,ST+1.15,sd_pads(),[[(SL,ST+2.6),(SL,ST),(SL+SW,ST),(SL+SW,ST+SH),(SL,ST+SH),(SL,ST+2.6)]],first='1')
    for r,l,n,x,y,rot,nn,v,name,h in LIB:
        f=pcbnew.FootprintLoad(KL+l+'.pretty',n); f.SetReference(r); f.SetValue(v); f.SetFPID(pcbnew.LIB_ID(l,n)); b.Add(f); f.SetOrientationDegrees(rot); f.SetPosition(V(x,y))
        for p in f.Pads():
            if nn.get(p.GetNumber()): p.SetNet(net(nn[p.GetNumber()]))
            if 'JST_XH' in n:   # copies of this plug come with 2.50 or 2.54 mm spacing: bigger holes take both
                p.SetDrillSize(pcbnew.VECTOR2I(mm(1.15),mm(1.15))); p.SetSize(pcbnew.VECTOR2I(mm(1.8),mm(2.2)))
                if p.GetNumber()!='1': p.SetShape(pcbnew.PAD_SHAPE_OVAL)
            if 'JST_PH' in n: p.SetDrillSize(pcbnew.VECTOR2I(mm(.85),mm(.85))); p.SetSize(pcbnew.VECTOR2I(mm(1.35),mm(2.0)))
        if r[:2]=='TP':
            for g in list(f.GraphicalItems()):
                if g.GetLayer()==pcbnew.F_CrtYd: f.Remove(g)
        f.Reference().SetVisible(False); f.Value().SetVisible(False)
    for r,x,y,nn,name in FUSE:
        global ox,oy; ox,oy=x,y
        f=pcbnew.FOOTPRINT(b); f.SetReference(r); f.SetValue('RUEF090'); f.SetFPID(pcbnew.LIB_ID('lamp','RUEF090')); f.SetPosition(V(x,y)); f.SetAttributes(pcbnew.FP_THROUGH_HOLE)
        pad(f,'1',x,y,nn['1'],2.0,1.0); pad(f,'2',x+5.1,y,nn['2'],2.0,1.0); silk(f,rectp(x-1.3,y-1.6,x+6.4,y+1.6)); b.Add(f); f.Reference().SetVisible(False); f.Value().SetVisible(False)
    for r,x,y in HOLES:
        f=pcbnew.FootprintLoad(KL+'MountingHole.pretty','MountingHole_3.2mm_M3'); f.SetReference(r); f.SetValue('M3'); f.SetFPID(pcbnew.LIB_ID('MountingHole','MountingHole_3.2mm_M3')); b.Add(f); f.SetPosition(V(x,y)); f.Reference().SetVisible(False); f.Value().SetVisible(False)
    return b,nets
if __name__=='__main__':
    b,n=make(); pcbnew.SaveBoard('bare.kicad_pcb',b); b=pcbnew.LoadBoard('bare.kicad_pcb')
    print(len(b.GetFootprints()),'parts,',sum(len(f.Pads()) for f in b.GetFootprints()),'pads,',len([k for k in n]),'nets')
    for r in ('U1','U3','J5','J3','J6'):
        f=b.FindFootprintByReference(r); print(r,[(p.GetNumber(),round(pcbnew.ToMM(p.GetPosition().x),2),round(pcbnew.ToMM(p.GetPosition().y),2),p.GetNetname()) for p in list(f.Pads())[:9]])
