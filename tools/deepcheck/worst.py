# Same lamp, hardest case: a loud steady tone in the voice range (no pauses) while the LEDs flash fully and WiFi sends. Also the guard capacitors' current and what F1 carries.
import rail, re, subprocess
src=open('rail.py').read().replace("{vol}*5.07*({env})*sin","{vol}*5.07*sin").replace("meas tran irms","meas tran ampi avg v(ai) from=0.5 to={T}\nmeas tran irms").replace("Bpsp psp","Bai ai 0 V=0.0024+max(0,V(outp)*I(Vm))/(0.93*max(V(ampv),1))\nBpsp psp")
ns={'__name__':'x'}; exec(src,ns); sim=ns['sim']
print('case'.ljust(52),'ESP32 5V  3.3V  LED 5V  peak A  avg A  speaker W  guard cap A rms  F1 A avg')
for t,k in (('300 Hz tone 100 % volume, flash 100 %',dict(bass=300)),('300 Hz tone 80 % volume, flash 100 %',dict(bass=300,vol=.8)),('300 Hz tone 100 % volume, steady 60 % white',dict(bass=300,flash=.6,base=.6)),('1 kHz tone 100 % volume, flash 100 %',dict(bass=1000)),
            ('steady 100 % white (code must not allow this)',dict(bass=300,flash=1,base=1)),('300 Hz, 100 %, supply set 5.10',dict(bass=300,vset=5.10)),('300 Hz, 100 %, regulator needing 1.3 V headroom',dict(bass=300,ldo=1.3))):
    g=sim(name='w.cir',**k); print(t.ljust(52),f"{g['emin']:.2f}      {g['v33']:.2f}  {g['lmin']:.2f}    {-g['ipk']:.2f}    {-g['iav']:.2f}   {g['psp']:.2f}       {g['irms']:.2f}             {g['ampi']:.2f}   -> adapter {(-g['iav']*5.15/.87/12.2):.2f} A of 2")
