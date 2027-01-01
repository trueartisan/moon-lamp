# Writes the JLCPCB part number, maker name and extra turn into every part of the KiCad board. Copper is not touched.
import pcbnew
from design import JLC,JLC_TURN,SOCKETS
b=pcbnew.LoadBoard('lamp_v2.kicad_pcb'); fp={f.GetReference():f for f in b.GetFootprints()}; n=0
for name,(refs,_,num,_) in JLC.items():
    for r in refs:
        if r in fp:
            f=fp[r]; f.SetProperty('LCSC',num); f.SetProperty('Part',name); f.SetProperty('JLCPCB Rotation Offset',str(JLC_TURN.get(r,0))); n+=1
for r,s in SOCKETS.items(): fp[r].SetProperty('Socket LCSC',s)
pcbnew.SaveBoard('lamp_v2.kicad_pcb',b); print(n,'parts labelled')
