import math, beep, build, pcbnew
from beep import *
F,B,h=metal(); lf,lb,nf,find,H=groups(F,B,h); b,_=build.make()
NAME={'J5':('Screen',['VCC','GND','DIN','CLK','CS','DC','RST','BL']),'J4':('Motion',['5V','OUT','GND']),'J6':('Mic',['L/R','SD','WS','SCK','GND','3V3']),'J3':('LED strip',['5V','5V','DIN','GND','GND']),'U4':('SD module',['3v3','CS','MOSI','CLK','MISO','GND']),'U3':('Amp',['LRC','BCLK','DIN','GAIN','SD','GND','VIN','OUT-','OUT+']),'J7':('Bluetooth holes',['5V','GND','BCK','LRC','DIN']),'J2':('Speaker plug',['1','2']),'J1':('Power',['+','-']),
 'U2':('74AHCT125',['1OE','1A','1Y','2OE','2A','2Y','GND','3Y','3A','3OE','4Y','4A','4OE','VCC'])}
g={}
for f in b.GetFootprints():
    for p in f.Pads():
        x,y=pcbnew.ToMM(p.GetPosition().x),pcbnew.ToMM(p.GetPosition().y); c=[q for q in H if math.hypot(q[0]-x,q[1]-y)<.05][0]; g[f.GetReference()+'.'+p.GetNumber()]=find(c[3][0])
lab={f'L{i+1}':n for i,n in enumerate(LEFT)}|{f'R{i+1}':n for i,n in enumerate(RIGHT)}
def nice(k):
    r,n=k.split('.'); 
    if r=='U1': return 'ESP32 '+lab[n]
    if r in NAME: return NAME[r][0]+' '+NAME[r][1][int(n)-1]
    return k
seen=set()
for k in g:
    if g[k] in seen: continue
    seen.add(g[k]); m=[nice(q) for q in g if g[q]==g[k]]
    if len(m)>1: print(' - '.join(sorted(set(m),key=lambda s:(not s.startswith('ESP32'),s))))
