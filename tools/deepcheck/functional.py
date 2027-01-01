# Function check. Everything typed here comes from the makers' documents and my own tested wiring, NOT from our design file.
#  ESP32 pin order: Espressif DevKitC-1 v1.1 guide, tables J1/J3 (fetched today); 74AHCT125 pins: TI; amp pins: Adafruit's own board file (read today); amp plugged label side up.
import json, math
G=json.load(open('groups.json')); 
def net(x,y):
    r=[i for i,g in enumerate(G) for X,Y,d in g if math.hypot(X-x,Y-y)<.06 and d>.5]; assert len(r)==1,(x,y,r); return r[0]
J1='3V3 3V3 RST 4 5 6 7 15 16 17 18 8 3 46 9 10 11 12 13 14 5V G'.split(); J3='G TX RX 1 2 42 41 40 39 38 37 36 35 0 45 48 47 21 20 19 G G'.split()
E={}
for i,(a,b) in enumerate(zip(J1,J3)): E.setdefault(a,[]).append(net(10.5,1.905+2.54*i)); E.setdefault(b,[]).append(net(35.9,1.905+2.54*i))
io=lambda n:E[str(n)][0]
GND=net(4.5,96.48); IN5=net(4.5,91.4)
bad=[]
def ok(t,a,b): 
    print(('ok   ' if a==b else 'WRONG'),t); 
    if a!=b: bad.append(t)
for k in E['G']: ok('ESP32 ground pin',k,GND)
ok('both ESP32 3V3 pins joined',E['3V3'][0],E['3V3'][1])
# printed socket names, read by eye from the printed side, top to bottom
S={'SCREEN':(3.9,7.07,2.5,'VCC GND DIN CLK CS DC RST BL'.split()),'MOTION':(3.9,34.97,2.5,'5V OUT GND'.split()),'MIC':(42.1,9.6,2.5,'3V3 GND SCK WS SD L/R'.split()),'LED':(22.3,61.0,2.5,'GND GND DIN 5V 5V'.split()),
   'SD':(3.64,59.55,0,'3V3 CS MOSI CLK MISO GND'.split()),'AMP':(28.94,82.97,2.54,'LRC BCLK DIN GAIN SD GND VIN'.split())}
P={}
for n,(x,y,s,l) in S.items():
    for i,a in enumerate(l): P.setdefault((n,a),[]).append(net(x+(2.54*i if s==0 else 0),y+s*i))
p=lambda n,a:P[(n,a)][0]
print('\nSame pins as my tested lamp:')
for a,g in zip('DIN CLK CS DC RST BL'.split(),(5,6,7,15,16,17)): ok(f'screen {a} = GPIO{g}',p('SCREEN',a),io(g))
ok('screen VCC = 3.3 V',p('SCREEN','VCC'),E['3V3'][0]); ok('screen GND',p('SCREEN','GND'),GND)
for a,g in zip('CS MOSI CLK MISO'.split(),(10,11,12,13)): ok(f'SD {a} = GPIO{g}',p('SD',a),io(g))
ok('SD 3V3',p('SD','3V3'),E['3V3'][0]); ok('SD GND',p('SD','GND'),GND)
ok('amp BCLK = GPIO47',p('AMP','BCLK'),io(47)); ok('amp DIN = GPIO21',p('AMP','DIN'),io(21))
print('\nLED strip:')
U=[net(14.6,9+2.54*i) for i in range(7)]+[net(22.22,9+2.54*i) for i in range(6,-1,-1)]     # chip pins 1..14
ok('GPIO4 goes to the booster input (chip pin 2)',io(4),U[1]); ok('booster switched on (chip pin 1 to GND)',U[0],GND); ok('booster ground (7)',U[6],GND)
ok('booster output (3) to both 1k',U[2],net(26,13.6)); ok('   second 1k',U[2],net(29.4,13.6)); ok('both 1k to LED DIN',net(26,23.76),p('LED','DIN')); ok('   second 1k',net(29.4,23.76),p('LED','DIN'))
ok('both 5V pins joined',*P[('LED','5V')]); ok('both GND pins',P[('LED','GND')][0],GND); ok('both GND pins',P[('LED','GND')][1],GND)
for y,f in ((80.4,'F2'),(83.75,'F3'),(87.1,'F4')): ok(f+' from +5 V in',net(2.2,y),IN5); ok(f+' to LED 5V',net(7.3,y),P[('LED','5V')][0])
ok('unused booster inputs tied to GND',{U[4],U[8],U[11],U[3],U[9],U[12]},{GND})
print('\nNew or moved:')
ok('motion OUT = GPIO9',p('MOTION','OUT'),io(9)); ok('motion GND',p('MOTION','GND'),GND); ok('motion 5V = ESP32 branch',p('MOTION','5V'),E['5V'][0]); ok('booster supply (14) = ESP32 branch',U[13],E['5V'][0])
ok('F5 feeds that branch',net(15.8,88.0),E['5V'][0]); ok('F5 from +5 V in',net(10.7,88.0),IN5)
ok('amp LRC = GPIO38',p('AMP','LRC'),io(38)); ok('GPIO48 to 1k',io(48),net(39,30.2)); ok('1k to amp SD',net(39,40.36),p('AMP','SD')); ok('10k from amp SD',net(33.94,96.6),p('AMP','SD')); ok('10k to GND',net(44.1,96.6),GND)
ok('amp GND',p('AMP','GND'),GND); ok('F1 to amp VIN',net(15.8,91.6),p('AMP','VIN')); ok('F1 from +5 V in',net(10.7,91.6),IN5); ok('amp GAIN left open (9 dB)',len(G[p('AMP','GAIN')]),1)
for a,g in (('SCK',42),('WS',41),('SD',40)): ok(f'mic {a} = GPIO{g}',p('MIC',a),io(g))
ok('mic 3V3',p('MIC','3V3'),E['3V3'][0]); ok('mic GND',p('MIC','GND'),GND); ok('mic L/R to GND',p('MIC','L/R'),GND)
ok('supply sensor middle = GPIO8',net(13.4,29),io(8)); ok('   10k to 5 V',net(23.56,29),E['5V'][0]); ok('   10k to GND',net(23.56,32.3),GND); ok('   100nF',{net(13.4,35.6),net(18.4,35.6)},{io(8),GND})
print('\nSpeaker (amp + is 10.59, amp - is 7.09 mm along the amp, Adafruit file):')
ap,an=net(26.4+15.494,81.7+10.59),net(26.4+15.494,81.7+7.09)
ok('amp + to guard C4 plus side',ap,net(41.2,78.25)); ok('C4 minus to C5 minus',net(41.2,74.75),net(41.2,69.25)); ok('C5 plus to speaker plug',net(41.2,65.75),net(40.2,58.7)); ok('amp - to speaker plug',an,net(42.2,58.7))
ok('test points on amp + and amp -',{net(37.8,72),net(44.6,72)},{ap,an}); ok('speaker never on ground or 5 V',bool({ap,an,net(40.2,58.7)}&{GND,IN5,p('AMP','VIN')}),False)
print('\nParts with a plus and minus:')
for n,(a,b,plus) in {'C1':((4.4,46),(4.4,49.5),E['5V'][0]),'C2':((19.95,94.9),(23.45,94.9),p('AMP','VIN')),'C3':((16.65,81.6),(20.15,81.6),P[('LED','5V')][0])}.items(): ok(n+' printed + on its 5 V',net(*a),plus); ok(n+' white half on GND',net(*b),GND)
ok('guard diode band side (K) on +5 V in',net(3.5,69.5),IN5); ok('guard diode other side on GND',net(16.2,69.5),GND)
print('\nPins that must stay free on this ESP32:')
for g in ('RST','0','3','45','46','35','36','37','19','20','TX','RX'): ok(f'{g} touches nothing',len(G[io(g)]),1)
five={IN5,E['5V'][0],p('AMP','VIN'),P[('LED','5V')][0],U[2],p('LED','DIN')}; used=[k for k in E if k not in('5V','G')]
ok('no 5 V line on any ESP32 signal pin',[k for k in used if E[k][0] in five],[])
sig=[E[k][0] for k in used if k!='3V3']; ok('no two ESP32 pins joined together',len(sig),len(set(sig)))

print('\nFull comparison, every soldered pin on the board (nothing missing, nothing extra):')
W={}
def pin(name,*pts):
    for q in pts: W.setdefault(name,[]).append(q)
L=lambda i:(10.5,1.905+2.54*(i-1)); R=lambda i:(35.9,1.905+2.54*(i-1)); UL=lambda i:(14.6,9+2.54*(i-1)) if i<8 else (22.22,9+2.54*(14-i)); A=lambda i:(28.94,82.97+2.54*(i-1)); SD=lambda i:(3.64+2.54*(i-1),59.55); SC=lambda i:(3.9,7.07+2.5*(i-1)); MO=lambda i:(3.9,34.97+2.5*(i-1)); MI=lambda i:(42.1,9.6+2.5*(i-1)); LE=lambda i:(22.3,61+2.5*(i-1)); BT=lambda i:(29.9,62+2.54*(i-1))
AP,AN=(26.4+15.494,81.7+10.59),(26.4+15.494,81.7+7.09)
pin('GND',(4.5,96.48),L(22),R(1),R(21),R(22),*[UL(i) for i in(1,4,5,7,9,10,12,13)],A(6),SD(6),SC(2),MO(3),MI(2),MI(6),LE(1),LE(2),BT(2),(16.2,69.5),(4.4,49.5),(23.45,94.9),(20.15,81.6),(30.6,9),(18.4,35.6),(9.6,65.4),(44.1,96.6),(23.56,32.3),(23.56,4.4))
pin('5V in',(4.5,91.4),(3.5,69.5),(10.7,91.6),(10.7,88),(2.2,80.4),(2.2,83.75),(2.2,87.1)); pin('5V LEDs',(7.3,80.4),(7.3,83.75),(7.3,87.1),(16.65,81.6),LE(4),LE(5)); pin('5V amp',(15.8,91.6),(19.95,94.9),A(7))
pin('5V ESP32',(15.8,88),L(21),MO(1),UL(14),BT(1),(4.4,46),(25.6,9),(23.56,29)); pin('3V3',L(1),L(2),SC(1),MI(1),SD(1),(4.6,65.4))
pin('LED data 3V',L(4),UL(2),(13.4,4.4)); pin('LED data 5V',UL(3),(26,13.6),(29.4,13.6)); pin('LED DIN',(26,23.76),(29.4,23.76),LE(3))
for n,g,q in (('DIN',5,3),('CLK',6,4),('CS',7,5),('DC',8,6),('RST',9,7),('BL',10,8)): pin('screen '+n,L(g),SC(q))
for n,g,q in (('CS',16,2),('MOSI',17,3),('CLK',18,4),('MISO',19,5)): pin('SD '+n,L(g),SD(q))
pin('motion',L(15),MO(2)); pin('5V sense',L(12),(13.4,29),(13.4,32.3),(13.4,35.6)); pin('mic SCK',R(6),MI(3)); pin('mic WS',R(7),MI(4)); pin('mic SD',R(8),MI(5))
pin('amp LRC',R(10),A(1)); pin('amp BCLK',R(17),A(2)); pin('amp DIN',R(18),A(3)); pin('mute',R(16),(39,30.2)); pin('amp SD',(39,40.36),A(5),(33.94,96.6))
pin('BT BCK',R(4),BT(3)); pin('BT LRC',R(5),BT(4)); pin('BT DIN',R(9),BT(5))
pin('amp +',AP,(41.2,78.25),(37.8,72)); pin('between guards',(41.2,74.75),(41.2,69.25)); pin('speaker +',(41.2,65.75),(40.2,58.7),(39,55.2)); pin('amp -',AN,(42.2,58.7),(44.6,72),(39,45.04))
for n,q in [('free %d'%k,q) for k,q in enumerate([L(3),L(11),L(13),L(14),L(20),R(2),R(3),R(11),R(12),R(13),R(14),R(15),R(19),R(20),UL(6),UL(8),UL(11),A(4)])]: pin(n,q)
got={n:{net(*q) for q in v} for n,v in W.items()}
for n,v in got.items():
    if len(v)!=1: print('WRONG',n,'is broken into',len(v),'pieces'); bad.append(n)
own={}
for n,v in got.items():
    for k in v: own.setdefault(k,[]).append(n)
for k,v in own.items():
    if len(v)>1: print('WRONG short between',v); bad.append('short '+'/'.join(v))
total=sum(len(v) for v in W.values()); holes=sum(d>.5 for g in G for x,y,d in g)
if total!=holes: print('WRONG pins listed',total,'holes on board',holes); bad.append('count')
stray=[g for g in G if all(d<.5 for x,y,d in g)]
if stray: print('WRONG copper islands with only small holes',stray); bad.append('stray')
print(total,'pins listed,',holes,'pin holes on the board,',len(W),'separate connections expected,',len(G),'found')
print('\nTOTAL wrong:',len(bad),bad)
