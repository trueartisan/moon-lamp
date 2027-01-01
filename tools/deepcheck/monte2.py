# Not the textbook lamp, but 240 "unlucky" lamps: every part value drawn at random inside its real spread, all with a loud steady tone, full LED flashes and WiFi sending at once
import random, re, json, sys
src=open('rail.py').read().replace("{vol}*5.07*({env})*sin","{vol}*5.07*sin")
src=src.replace("Cl ledv lc 470u","Cl ledv lc {cl}u").replace("Ca ampv ac 470u","Ca ampv ac {ca}u").replace("Ce espv ec 470u","Ce espv ec {ce}u").replace("Rcl lc 0 .12","Rcl lc 0 {esr}").replace("Rca ac 0 .12","Rca ac 0 {esr}").replace("Rce ec 0 .12","Rce ec 0 {esr}")
src=src.replace("I=leds*.060","I=leds*iled").replace("I=0.20+0.30*(((time*9)-floor(time*9))<0.05)","I={ib}+{iw}*(((time*9)-floor(time*9))<0.05)").replace("Lsp spk sp2 0.2m","Lsp spk sp2 {lsp}m").replace("name='r.cir',","name='r.cir',cl=470,ca=470,ce=470,esr=.12,iled=.060,ib=.20,iw=.30,lsp=.2,")
ns={'__name__':'x'}; exec(src,ns); sim=ns['sim']; R=random.Random(7); U=R.uniform
def draw(vol):
    f=lambda:U(.07,.12)
    return dict(vset=U(5.15,5.25),rsup=U(.015,.06),lsup=U(.3e-6,2e-6),rl=1/sum(1/f() for _ in range(3))+U(.02,.04),ra=f()+U(.03,.05),resp=f()+U(.03,.05),iled=U(.036,.060),pwm=R.choice((430,1000,2000)),cl=470*U(.8,1.2),ca=470*U(.8,1.2),ce=470*U(.8,1.2),esr=U(.05,.25),
      re=U(3.2,4.0),lsp=U(.1,.5),drop=U(.35,.50),ldo=U(1.0,1.3),ib=U(.15,.25),iw=U(.25,.45),bass=R.choice((120,200,300,600,1000)),vol=vol,flash=1.0,base=U(.05,.3),T=1.0)
from concurrent.futures import ThreadPoolExecutor
N=int(sys.argv[1]) if len(sys.argv)>1 else 240; J=[draw(.8) for _ in range(N)]
def one(q): i,k=q; return k,sim(name='n%d.cir'%(i%2),**k)
import threading; lk=[threading.Lock(),threading.Lock()]
def safe(q):
    with lk[q[0]%2]: return one(q)
with ThreadPoolExecutor(2) as ex: O=list(ex.map(safe,enumerate(J)))
json.dump([(k,g) for k,g in O],open('monte2.json','w'))
O=[(k,g) for k,g in O if 'v33' in g and 'ipk' in g]; print(len(O),'lamps simulated')
for n,t,lim in (('v33','lowest 3.3 V rail',3.0),('emin','lowest ESP32 5 V',4.2),('lmin','lowest LED 5 V',3.7),('amin','lowest amp 5 V',2.5)):
    v=sorted(g[n] for k,g in O); print('%-20s worst %.2f V, 1 in 20 below %.2f V, typical %.2f V, must stay above %.1f V'%(t,v[0],v[len(v)//20],v[len(v)//2],lim))
v=sorted(-g['ipk'] for k,g in O); a=sorted(-g['iav'] for k,g in O); print('highest peak from the converter %.2f A (5 A part), highest average %.2f A = %.2f A from the 12 V adapter (2 A)'%(v[-1],a[-1],a[-1]*5.2/.85/12))
w=min(O,key=lambda q:q[1]['v33']); print('unluckiest one:',{k:(round(x,3) if isinstance(x,float) else x) for k,x in w[0].items()})
