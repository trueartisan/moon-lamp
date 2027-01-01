# A4 sheet with the board at true size, to lay the real parts on before ordering
# The drawing it uses: kicad-cli pcb export svg --layers F.Mask,F.SilkS,Edge.Cuts --page-size-mode 2 --exclude-drawing-sheet --black-and-white -o /tmp/print.svg lamp_v2.kicad_pcb
import re, subprocess, base64
from design import *
import build, pcbnew
s=open('/tmp/print.svg').read(); vb=[float(v) for v in re.search(r'viewBox="([^"]+)"',s)[1].split()]; body=s[s.index('>',s.index('<svg'))+1:s.rindex('</svg>')]
b,_=build.make(); X0,Y0_=30,62
holes=[(pcbnew.ToMM(p.GetPosition().x),pcbnew.ToMM(p.GetPosition().y),pcbnew.ToMM(p.GetDrillSize().x)) for f in b.GetFootprints() for p in f.Pads()]
T=lambda x,y,t,z=4,w=400,a='start':f'<text x="{x}" y="{y}" font-family="Inter,DejaVu Sans,sans-serif" font-size="{z}" font-weight="{w}" text-anchor="{a}">{t}</text>'
o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297"><rect width="210" height="297" fill="#fff"/>',T(20,20,'Lamp board v2, 48 mm wide, real size',8,700),T(20,28,'Print on A4 at 100 %. Turn off "fit to page". Then measure the line below: it must be exactly 100 mm.',3.7)]
o.append('<g stroke="#000" stroke-width=".25">'+f'<line x1="20" y1="38" x2="120" y2="38"/>'+''.join(f'<line x1="{20+i}" y1="38" x2="{20+i}" y2="{38-(4 if i%10==0 else 2.6 if i%5==0 else 1.5)}"/>' for i in range(101))+'</g>'+''.join(T(20+i*10,43,str(i*10),3,400,'middle') for i in range(11)))
def board(x,y,holes_only=False):
    q=[f'<g transform="translate({x},{y})">']
    if not holes_only: q.append(f'<g transform="translate({EDGE_L-.05},{EDGE_T-.05})"><svg x="0" y="0" width="{vb[2]}" height="{vb[3]}" viewBox="{" ".join(map(str,vb))}">{body}</svg></g>')
    q.append(''.join(f'<circle cx="{a:.3f}" cy="{c:.3f}" r="{d/2:.2f}" fill="#fff" stroke="#000" stroke-width=".12"/>' for a,c,d in holes))
    q.append(f'<path d="M{XL+3.6} -6.35H{XR-3.6}V0H{XL+3.6}Z" fill="none" stroke="#777" stroke-width=".2" stroke-dasharray="1 .8"/>'); q.append('</g>'); return ''.join(q)
o.append(board(X0,Y0_)); o.append(f'<path d="M{X0-9} {Y0_+78.8}H{X0+19}" fill="none" stroke="#000" stroke-width=".7" stroke-dasharray="2.4 1.2"/>'+T(X0-10,Y0_+77.4,'card',2.8,700,'end')+T(X0-10,Y0_+80.8,'limit',2.8,700,'end')); o.append(T(X0+23,Y0_-8.5,'antenna sticks out to here',2.8,400,'middle'))
steps=['Do this before you pay:','','1. ESP32, antenna up. Push its pins','    through the paper. All 44 must hit the','    circles in the two long rows. The pins','    must be straight, free of old solder and','    stick out 5 mm or more below the strip.','','2. SD module, label side up, memory card','    in. Its six holes sit on 3V3, CS, MOSI,','    CLK, MISO, GND. The card must end','    above the thick dashed line.','','3. Cut the board out along its edge, with','    the antenna part. Stick it on cardboard','    and stand it up inside the lamp.','','If one thing does not fit, stop and','send a photo.','','Later, the new amp: 7 pins on the left','row. Two short wires go from its screw','terminal to the holes - and + on the right.']
for i,t in enumerate(steps): o.append(T(92,64+i*5.6,t,4.1,700 if i==0 else 400))
o.append(T(20,212,'What each part is',5,700)); 
rows=[('J1','5.20 V from the XL4015, upper hole is +, two thick wires, 10 cm or less'),('F1 to F5','resettable fuses RUEF090'),('C1 to C5','470 uF 16 V, long leg in the square hole, stripe on the filled half'),('10k, 1k','resistors, either way round'),('104','small discs, either way round'),('P6KE6.8A','white band at K'),('74AHCT125','notch at the top')]
for i,(a,c) in enumerate(rows): o+= [T(20,220+i*6,a,4,700),T(48,220+i*6,c,4)]
o.append('</svg>'); open('paper.svg','w').write(''.join(o)); subprocess.run(['rsvg-convert','-f','pdf','-o','Lamp_board_v2_paper_check.pdf','paper.svg'],check=True); subprocess.run('pdfinfo Lamp_board_v2_paper_check.pdf | grep -E "Page size|Pages"; pdftoppm -r 110 -png Lamp_board_v2_paper_check.pdf /tmp/paper; pdftoppm -r 600 -gray -png Lamp_board_v2_paper_check.pdf /tmp/paper600',shell=True)
# prove the scale: measure the ruler and the board on the printed sheet itself
import numpy as np, cv2, glob
im=cv2.imread(glob.glob('/tmp/paper600*.png')[0],0); mm=600/25.4; row=im[int(38*mm)-2:int(38*mm)+3].min(0); c=np.where(row<128)[0]; print('ruler on the sheet: %.2f mm'%((c.max()-c.min())/mm))
