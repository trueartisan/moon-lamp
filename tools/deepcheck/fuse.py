# What do the three LED fuses really carry (heating value, so rms)? Hold values per fuse from the maker's table: 0.90 A at 20 C, 0.73 A at 40 C, 0.65 A at 50 C, 0.58 A at 60 C
src=open('rail.py').read().replace("Rl rail ledv {rl}","Vl rail lx 0\nRl lx ledv {rl}").replace("meas tran irms","meas tran ledr rms i(vl) from=0.5 to={T}\nmeas tran leda avg i(vl) from=0.5 to={T}\nmeas tran irms")
ns={'__name__':'x'}; exec(src,ns); sim=ns['sim']
print('LED setting'.ljust(44),'average A   heating A   per fuse A')
for t,k in (('beats: full flash fading every half second',{}),('steady 30 % white',dict(flash=.3,base=.3,vol=0)),('steady 60 % white',dict(flash=.6,base=.6,vol=0)),('steady 100 % white',dict(flash=1,base=1,vol=0))):
    g=sim(name='fu.cir',T=1.5,**k); print(t.ljust(44),'%.2f        %.2f        %.2f'%(g['leda'],g['ledr'],g['ledr']/3))
