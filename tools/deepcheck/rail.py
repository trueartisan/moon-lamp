# Whole lamp on the 12 V adapter + XL4015, now with MY 4 ohm speaker. New against the earlier model: 4 ohm coil with inductance, and the LEDs as they really work:
# each WS2812B switches fully on and off many times a second, so even at 60 % brightness the current comes in full 2.4 A pulses.
import subprocess, math
def sim(vset=5.15,rsup=.047,lsup=.8e-6,leds=40,flash=1.0,base=.05,pwm=2000,vol=1.0,re=3.6,bass=70,T=2.0,rl=.072,ra=.137,resp=.138,name='r.cir',drop=.45,ldo=1.15):
    I=leds*.060; env="exp(-(time-0.5*floor(time/0.5))/0.12)"; duty=f"({base}+({flash}-{base})*{env})"; ph=f"(time*{pwm}-floor(time*{pwm}))"
    n=f"""* rail with 4 ohm speaker
Vs s 0 {vset}
Rs s s2 {rsup}
Ls s2 rail {lsup}
Rl rail ledv {rl}
Ra rail ampv {ra}
Re rail espv {resp}
Cl ledv lc 470u
Rcl lc 0 .12
Ca ampv ac 470u
Rca ac 0 .12
Ca2 ampv 0 10u
Ce espv ec 470u
Rce ec 0 .12
Ce2 espv 0 10u
Bled ledv 0 I={I}*(0.5+0.5*tanh(({duty}-{ph})*400))
Bout outp 0 V=max(-V(ampv),min(V(ampv),{vol}*5.07*({env})*sin(2*3.14159*{bass}*time)))
Vm outp o1 0
Ro o1 o2 .30
Cg1 o2 mid 470u
Rg1 mid mid2 .17
Cg2 mid2 spk 470u
Rgl mid 0 1e6
Lsp spk sp2 0.2m
Rsp sp2 0 {re}
Rbl spk 0 10k
Bamp ampv 0 I=0.0024+max(0,V(outp)*I(Vm))/(0.93*max(V(ampv),1))
Besp espv 0 I=0.20+0.30*(((time*9)-floor(time*9))<0.05)
B33 v33 0 V=min(3.3,V(espv)-{drop}-{ldo})
Bpsp psp 0 V=V(sp2)*V(sp2)/{re}
.options reltol=0.003 method=gear
.control
tran 20u {T} 0 20u uic
meas tran emin min v(espv) from=0.5 to={T}
meas tran v33 min v(v33) from=0.5 to={T}
meas tran lmin min v(ledv) from=0.5 to={T}
meas tran amin min v(ampv) from=0.5 to={T}
meas tran ipk min i(vs) from=0.5 to={T}
meas tran iav avg i(vs) from=0.5 to={T}
meas tran psp avg v(psp) from=0.5 to={T}
meas tran psx max v(psp) from=0.5 to={T}
meas tran irms rms i(vm) from=0.5 to={T}
quit
.endc
.end"""
    open(name,'w').write(n); o=subprocess.run(['ngspice','-b',name],capture_output=True,text=True); g={}
    for l in (o.stdout+o.stderr).splitlines():
        w=l.split()
        if len(w)>=3 and w[1]=='=':
            try: g[w[0]]=float(w[2])
            except: pass
    if 'irms' not in g: print((o.stdout+o.stderr)[-1500:])
    return g
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    C=[('40 LEDs flash 100 %, full volume',{}),('same, flash 60 %',dict(flash=.6)),('steady 60 % white + full volume',dict(flash=.6,base=.6)),('older LEDs that switch slowly (430 Hz), 100 %',dict(pwm=430)),
       ('XL4015 set to 5.00 V instead of 5.15',dict(vset=5.0)),('XL4015 set to 5.20 V',dict(vset=5.2)),('long thin supply wires (0.10 ohm)',dict(rsup=.10)),('volume 80 %',dict(vol=.8)),('no sound',dict(vol=0)),('speaker with only 3.2 ohm coil',dict(re=3.2))]
    print('case'.ljust(48),'ESP32 5V  3.3V rail  LED 5V  amp 5V  peak A  avg A  speaker avg W  coil rms A')
    with ThreadPoolExecutor(2) as ex:
        for (t,k),g in zip(C,ex.map(lambda q:sim(name='r%d.cir'%abs(hash(q[0])),**q[1]),C)):
            print(t.ljust(48),f"{g['emin']:.2f}      {g['v33']:.2f}       {g['lmin']:.2f}    {g['amin']:.2f}    {-g['ipk']:.2f}    {-g['iav']:.2f}   {g['psp']:.2f}           {g['irms']:.2f}")
