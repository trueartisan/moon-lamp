# Extra ground links between front and back, only where both sides are ground copper with room around
import json, math, pcbnew
b=pcbnew.LoadBoard('lamp_v2.kicad_pcb'); mm=pcbnew.FromMM; g=[z for z in b.Zones() if z.GetNetname()=='GND' and not z.GetIsRuleArea()]
poly={z.GetLayer():z.GetFilledPolysList(z.GetLayer()) for z in g}; have=[(pcbnew.ToMM(p.GetPosition().x),pcbnew.ToMM(p.GetPosition().y)) for p in b.GetPads() if p.GetNetname()=='GND']; out=[]
def ok(x,y,r):
    return all(poly[l].Contains(pcbnew.VECTOR2I(mm(x+r*math.cos(k*math.pi/8)),mm(y+r*math.sin(k*math.pi/8)))) for l in poly for k in range(16)) and all(poly[l].Contains(pcbnew.VECTOR2I(mm(x),mm(y))) for l in poly)
silk=[t.GetBoundingBox() for t in b.GetDrawings() if t.GetClass()=='PTEXT']
cand=[(x*.5,y*.5) for y in range(2,199) for x in range(2,91)]
cand=[c for c in cand if ok(*c,.75) and not any(q.Inflate(mm(.3)) or q.Contains(pcbnew.VECTOR2I(mm(c[0]),mm(c[1]))) for q in [pcbnew.EDA_RECT(s) if hasattr(pcbnew,'EDA_RECT') else s for s in []])]
while cand:
    d=lambda c:min(math.dist(c,h) for h in have+out); c=max(cand,key=d)
    if d(c)<6: break
    out.append(c)
json.dump(out,open('stitch.json','w')); print(len(out),'ground links')
