# The old fault (amp stuck at full DC) with my 4 ohm speaker behind the two guard capacitors
import subprocess
n="""* dc fault, 4 ohm
Vfa f 0 PULSE(0 5.1 0.1 1u 1u 10 20)
Rob f o2 0.30
Cg1 o2 mid 470u
Rg mid m2 .17
Cg2 spk m2 470u
Rgl m2 0 1e6
Lsp spk a 0.2m
Rsp a 0 3.6
Rbl spk 0 10k
Bb pb 0 V=V(a)*V(a)/3.6
.control
tran 5u 3 0 5u uic
meas tran peak max v(pb) from=0.05 to=3
meas tran after avg v(pb) from=0.2 to=3
meas tran t1 when v(a)=0.5 fall=1
meas tran e integ v(pb) from=0.1 to=0.2
quit
.endc
.end"""
open('f4.cir','w').write(n); o=subprocess.run(['ngspice','-b','f4.cir'],capture_output=True,text=True).stdout
print([l for l in o.splitlines() if '=' in l and l.split()[0] in('peak','after','t1','e')])
