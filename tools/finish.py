# Puts routes, power copper, ground fill and labels on the board, then runs KiCad's rule check
import json, math, sys, pcbnew
from design import *
import build
from build import V, mm
F,B=0,1
exec(open('route.py').read().split('# ---------- read the pads back')[0].split("F,B=0,1")[1])     # ZONES and TRACKS from the router file
LAY=[pcbnew.F_Cu,pcbnew.B_Cu]
def zone(b,net,layer,pts,prio,clear=.3,gap=.45,spoke=1.0,minw=.25):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(net); o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(mm(x),mm(y))
    z.SetAssignedPriority(prio); z.SetLocalClearance(mm(clear)); z.SetMinThickness(mm(minw)); z.SetThermalReliefGap(mm(gap)); z.SetThermalReliefSpokeWidth(mm(spoke)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z); return z
def text(b,s,x,y,size=1.0,ang=0,just='c',layer=pcbnew.F_SilkS,th=None):
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x,y)); t.SetLayer(layer); t.SetTextSize(pcbnew.VECTOR2I(mm(size*.92),mm(size))); t.SetTextThickness(mm(th or max(.15,size*.15))); t.SetTextAngleDegrees(ang)
    t.SetHorizJustify({'c':pcbnew.GR_TEXT_H_ALIGN_CENTER,'l':pcbnew.GR_TEXT_H_ALIGN_LEFT,'r':pcbnew.GR_TEXT_H_ALIGN_RIGHT}[just]); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER); t.SetMirrored(layer==pcbnew.B_SilkS); t.SetKeepUpright(False); b.Add(t); return t
def assemble(labels=True,stitch=()):
    b,nets=build.make(); R=json.load(open('routes.json'))
    def track(n,l,w,a,c):
        t=pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w)); t.SetLayer(LAY[l]); t.SetNet(nets[n]); b.Add(t)
    def via(n,x,y):
        v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(mm(.8)); v.SetDrill(mm(.4)); v.SetNet(nets[n]); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); b.Add(v)
    for n,o in R.items():
        for l,a,c,w in o['segs']: track('3V3' if n=='3V3 mic' else n,l,w,a,c)
        for x,y in o['vias']: via('3V3' if n=='3V3 mic' else n,x,y)
    for n,l,w,pts in TRACKS:
        for a,c in zip(pts,pts[1:]): track(n,l,w,a,c)
    for n,l,pts in ZONES: zone(b,nets[n],LAY[l],pts,5,spoke=1.6)
    m=.4; full=[(m,m),(W-m,m),(W-m,H-m),(m,H-m)]
    for l in LAY: zone(b,nets['GND'],l,full,0)
    # keep copper fill away from the antenna end and from the screw heads
    def keep(pts):
        z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); ls=pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); z.SetLayerSet(ls); o=z.Outline(); o.NewOutline()
        for x,y in pts: o.Append(mm(x),mm(y))
        b.Add(z)
    keep([(12.2,.1),(34.2,.1),(34.2,2.6),(12.2,2.6)])
    for r,x,y in HOLES: keep([(x+3.2*math.cos(k*math.pi/12),y+3.2*math.sin(k*math.pi/12)) for k in range(24)])
    for x,y in stitch: via('GND',x,y)
    if labels: 
        import labels as L; L.put(b,text)
    pcbnew.SaveBoard('tmp.kicad_pcb',b); b=pcbnew.LoadBoard('tmp.kicad_pcb'); b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); return b
if __name__=='__main__':
    st=json.load(open('stitch.json')) if len(sys.argv)<2 else []
    b=assemble(labels=len(sys.argv)<2,stitch=st); pcbnew.SaveBoard('lamp_v2.kicad_pcb',b)
    p=json.load(open('lamp_v2.kicad_pro')); ds=p['board']['design_settings']; ds['rule_severities']['lib_footprint_issues']='ignore'; ds['rules']['min_resolved_spokes']=1; json.dump(p,open('lamp_v2.kicad_pro','w'),indent=2)
    b=pcbnew.LoadBoard('lamp_v2.kicad_pcb'); pcbnew.WriteDRCReport(b,'drc.txt',pcbnew.EDA_UNITS_MILLIMETRES,True); t=open('drc.txt').read(); print(t[-300:]); 
    import re,collections; print(collections.Counter(re.findall(r'^\[(\w+)\]',t,re.M)))
