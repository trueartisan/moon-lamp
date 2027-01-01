# Compare two sets of factory files by shape, not by text: area that is in one but not in the other
import sys,glob,warnings; warnings.filterwarnings('ignore')
from trace import *
a,b=sys.argv[1:3]
for k in ('F_Cu.gtl','B_Cu.gbl','F_Mask.gts','B_Mask.gbs','F_Silkscreen.gto','B_Silkscreen.gbo','Edge_Cuts.gm1'):
    r=[]
    for d in (a,b):
        L=layer(f'{d}/lamp_v2-{k}')[0]; r.append(L.buffer(0))
    x=r[0].symmetric_difference(r[1]); w=[g for g in getattr(x,'geoms',[x]) if not g.buffer(-.005).is_empty]
    print('%-20s area %.2f / %.2f mm2 | different %.4f mm2 | pieces wider than 0.01 mm: %d'%(k,r[0].area,r[1].area,x.area,len(w)), [tuple(round(v,1) for v in g.bounds) for g in w[:4]])
