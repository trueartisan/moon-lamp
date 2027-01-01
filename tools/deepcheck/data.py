# LED data line: light chip 5 V -> two 1k in parallel -> socket and wire -> first LED's input. Does every pulse arrive with the right length?
import subprocess
def run(wire,cin=15,r=500):
    c=30+60*wire+cin     # pF: socket and copper, wire (60 pF per metre), LED input
    n=f"""* data
V1 a 0 PULSE(0 4.7 0 5n 5n 0.35u 1.25u)
R0 a b 35
Rs b c {r}
Lw c d {0.6*wire}u
C1 d 0 {c}p
.control
tran 1n 5u
meas tran hi max v(d) from=1.3u to=2.4u
meas tran up trig v(a) val=2.35 rise=2 targ v(d) val=3.4 rise=2
meas tran w trig v(d) val=2.35 rise=2 targ v(d) val=2.35 fall=2
meas tran w35 trig v(d) val=3.4 rise=2 targ v(d) val=1.4 fall=2
quit
.endc
.end"""
    open('d.cir','w').write(n); o=subprocess.run(['ngspice','-b','d.cir'],capture_output=True,text=True).stdout; g={}
    for l in o.splitlines():
        w=l.split()
        if len(w)>2 and w[1]=='=':
            try:g[w[0]]=float(w[2])
            except:pass
    return g
for w in (.2,.5,1.0): g=run(w); print(f"wire {w} m: high level {g['hi']:.2f} V (LED needs 3.5 V), short pulse 350 ns arrives as {g['w']*1e9:.0f} ns, delay {g['up']*1e9:.0f} ns")
print('WS2812B short pulse window 250-550 ns' )
# Amp mute pin in every state (R8 1k to GPIO48, R1 10k to GND, 100k inside the chip, 1M to 5 V on the amp board)
def node(g48): 
    G=[(0,1/10e3),(0,1/100e3),(5.15,1/1e6)]+([(g48,1/1e3)] if g48 is not None else []); return sum(v*s for v,s in G)/sum(s for v,s in G)
for t,v in (('ESP32 starting or crashed (pin floating)',None),('muted by code (0 V)',0.),('playing (3.3 V)',3.3),('playing, weak pin 2.64 V',2.64)): print('%-42s amp SD pin %.3f V'%(t,node(v)))
print('amp: off below 0.08 V guaranteed, left channel above 1.5 V guaranteed')
i=(3.3-.3)/1.0; print('USB only, amp without power, code sets mute pin high: %.1f mA through R8 (amp pin allows 20 mA)'%i)
print('supply sensor: %.2f V at 5.15 V, %.2f V at 5.5 V (ESP32 pin limit 3.3 V)'%(5.15/2,5.5/2))
