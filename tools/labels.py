# Every printed word on the board
import pcbnew
from design import *
F_,B_=pcbnew.F_SilkS,pcbnew.B_SilkS
def put(b,T):
    S=.8
    for i,n in enumerate(['VCC','GND','DIN','CLK','CS','DC','RST','BL']): T(b,n,7.95,7.07+2.5*i,S)
    for i,n in enumerate(['5V','OUT','GND']): T(b,n,7.95,34.97+2.5*i,S)
    for i,n in enumerate(['3V3','GND','SCK','WS','SD','L/R']): T(b,n,38.45,9.6+2.5*i,S)
    for i,n in enumerate(['5V','5V','DIN','GND','GND']): T(b,n,27.2,71.0-2.5*i,S)
    for i,n in enumerate(['5V','GND','BCK','LRC','DIN']): T(b,n,31.6,62.0+2.54*i,S,just='l')
    T(b,'SCREEN',3.9,28.4,1.0); T(b,'MOTION',3.9,30.9,1.0); T(b,'MIC',42.1,26.0,1.0); T(b,'SPEAKER',41.1,62.35,.8); T(b,'LED STRIP',22.7,75.2,1.0)
    T(b,'BLUETOOTH',30.6,58.5,.8); T(b,'LATER',30.6,59.8,.8)
    T(b,'AMP TEST',33.0,75.6,.8); T(b,'MUST BE 0V',33.0,76.9,.8)
    T(b,'IN 5.1-5.2V',12.75,95.0,.82); T(b,'+ = UPPER',12.4,96.7,.8); T(b,'- = LOWER',12.4,98.1,.8); T(b,'+',7.4,91.4,1.2); T(b,'-',7.4,96.48,1.2)
    for r,x,y,nn,name in FUSE: T(b,r,x+2.55,y,.8)
    for n,x,y in (('C1',6.9,45.7),('C2',19.8,92.3),('C3',16.5,79.0),('C4',43.4,78.9),('C5',43.4,65.2)): T(b,n,x,y,.8)
    for n,x,y,a in (('10k',18.5,29.0,0),('10k',18.5,32.3,0),('10k',18.5,4.4,0),('1k',26.0,18.7,90),('1k',29.4,18.7,90),('10k',39.0,96.6,0),('10k',39.0,50.1,90),('1k',39.0,35.3,90)): T(b,n,x,y,1.0,a)
    for x,y in ((28.1,9.0),(15.9,35.6),(7.1,65.4)): T(b,'104',x,y,.9)
    T(b,'P6KE6.8A',10.6,69.5,.8); T(b,'74AHCT125',18.4,17.5,1.0,90)
    T(b,'ANTENNA THIS END',23.2,1.55,1.0); T(b,'USB THIS END',24.0,55.6,1.0)
    T(b,'AMP MAX98357A',39.0,83.4,.9)
    for i,n in enumerate(['LRC','BCLK','DIN','GAIN','SD','GND','VIN']): T(b,n,30.1,AT+1.27+P*i,S,just='l')
    T(b,'-',43.6,AT+7.09,1.0); T(b,'+',43.6,AT+10.59,1.0)
    for p in sd_pads(): T(b,p[3].upper(),p[1],ST+3.75,.8,90)
    T(b,'SD CARD',9.4,73.3,1.0)
    y=39.6
    for t,z in (('LAMP BOARD V2',1.5),('26 DEC 2026',.9),('',.6),('C1-C5 470uF 16V',.9),('F1-F5 RUEF090',.9),('',.6),('FIRST POWER-ON:',.9),('SPEAKER UNPLUGGED',.9)):
        if t: T(b,t,24.6,y,z)
        y+=1.35*z+.45
    # solder side
    for p in esp_pads(): T(b,p[3] if p[3] in('GND','RST','TX','RX','5V','3V3') else p[3],7.7 if p[0][0]=='L' else 33.2,p[2],.8,layer=B_)
    for t,x,y,z in (('LAMP BOARD V2',22.9,42.0,1.4),('SOLDER SIDE',22.9,44.4,1.1),('SCREEN',3.9,28.4,.9),('MOTION',3.9,30.9,.9),('MIC',42.1,26.0,.9),('SPEAKER',41.1,61.0,.8),('LED STRIP',22.3,74.2,.9),('+5V',7.85,91.4,.8),('GND',8.6,96.48,.9),('AMP',35.5,90.4,1.2),('SD CARD',9.4,63.0,.9),('AMP TEST 0V',41.2,72.0-1.0+1.0,.55)):
        if t!='AMP TEST 0V': T(b,t,x,y,z,layer=B_)
