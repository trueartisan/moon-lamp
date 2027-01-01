# Copper ring around every hole size, and the real lead size that has to go through it
import warnings; warnings.filterwarnings('ignore')
from trace import *
import collections
F,B,H,L,at,find,k=trace('uploaded')
def ring(m,x,y,d):
    r=d/2
    while r<d/2+2 and all(m.contains(Point(x+(r+.005)*math.cos(a*math.pi/24),y+(r+.005)*math.sin(a*math.pi/24))) for a in range(48)): r+=.005
    return r-d/2
# to ignore copper areas and tracks touching the pad, use the solder-mask opening (= pad size) as a second measure
M,_=layer('uploaded/lamp_v2-F_Mask.gts')
R=collections.defaultdict(list)
for x,y,d in H: R[d].append((round(min(ring(F,x,y,d),ring(B,x,y,d)),3),round(ring(M,x,y,d),3),round(x,2),round(-y,2)))
for d in sorted(R): v=sorted(R[d]); print('hole %.2f mm  x%-3d smallest copper ring %.3f  mask opening beyond hole %.3f  at %s'%(d,len(v),v[0][0],min(q[1] for q in v),v[0][2:]))
