# Same as widen.py (two long edges 1 mm outwards), plus the whole outline 0.04 mm down, so the amp socket at the bottom edge also clears 0.3 mm. Nothing else is touched.
import pcbnew
EX,DY,W=1.0,.04,46.0; F=pcbnew.FromMM
b=pcbnew.LoadBoard('lamp_v2.kicad_pcb')
def mv(p): return pcbnew.VECTOR2I(p.x+(F(-EX) if pcbnew.ToMM(p.x)<W/2 else F(EX)),p.y+F(DY))
for d in list(b.GetDrawings()):
    if d.GetLayerName()!='Edge.Cuts': continue
    if d.GetShape()==pcbnew.SHAPE_T_ARC: s,m,e=d.GetStart(),d.GetArcMid(),d.GetEnd(); d.SetArcGeometry(mv(s),mv(m),mv(e))
    else: s,e=d.GetStart(),d.GetEnd(); d.SetStart(mv(s)); d.SetEnd(mv(e))
pcbnew.SaveBoard('lamp_v2_48.kicad_pcb',b); pcbnew.WriteDRCReport(b,'drc48.txt',pcbnew.EDA_UNITS_MILLIMETRES,True)
