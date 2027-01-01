# How warm does the air in a closed 150 mm ball get? Hand calculation: outside air film + heat radiation, 3 mm plastic wall, inside air film. Rough, about +-8 degrees.
import math
D=.15; Di=.144; Ao=math.pi*D*D; Ai=math.pi*Di*Di
def film(dT,Tm,L): 
    b=1/Tm; nu=1.6e-5*(Tm/300)**1.75; al=nu/.71; Ra=9.81*b*max(dT,.1)*L**3/(nu*al); return (2+.589*Ra**.25/(1+(.469/.71)**(9/16))**(4/9))*.0265*(Tm/300)**.8/L
def inside(P,Ta,conv=.6):      # conv = share of the heat that first goes into the air (rest shines straight to the wall)
    To=Ta+5
    for _ in range(200): h=film(To-Ta,(To+Ta)/2,D)+.9*5.67e-8*((To+273)**2+(Ta+273)**2)*((To+273)+(Ta+273)); To+=.3*(Ta+P/(h*Ao)-To)
    Twi=To+P*.003/(.2*Ai); Ti=Twi+5
    for _ in range(300): h=film(Ti-Twi,(Ti+Twi)/2+273,Di)*1.0; Ti+=.2*(Twi+conv*P/(h*Ai)-Ti)
    return Ti
def film(dT,Tm,L):
    Tm=Tm if Tm>200 else Tm+273; b=1/Tm; nu=1.6e-5*(Tm/300)**1.75; al=nu/.71; Ra=9.81*b*max(dT,.1)*L**3/(nu*al); return (2+.589*Ra**.25/(1+(.469/.71)**(9/16))**(4/9))*.0265*(Tm/300)**.8/L
print('LED setting'.ljust(34),'heat W   air inside at 25 C room   at 35 C room')
for t,led in (('off, only screen and ESP32',0),('warm glow, 0.5 A',2.5),('30 % white, 0.72 A',3.6),('60 % white all the time, 1.44 A',7.2),('100 % white all the time, 2.4 A',12.0)):
    P=led*.8+1.6+.2+(led+2.0)*.13; print(t.ljust(34),'%.1f'%P,'     about %.0f C                about %.0f C'%(inside(P,25),inside(P,35)))
