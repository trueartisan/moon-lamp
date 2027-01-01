# Does the new tracer really notice faults? Three faults are put into copies of the factory files on purpose.
import re, shutil, subprocess, os
def test(name,fn):
    shutil.rmtree('bad',ignore_errors=True); shutil.copytree('uploaded','bad'); fn()
    o=subprocess.run('cp groups.json keep.json; python3 trace.py bad >/dev/null 2>&1; python3 functional.py | grep -E "WRONG|TOTAL|Error"; cp keep.json groups.json',shell=True,capture_output=True,text=True); print('==',name); print((o.stdout+o.stderr)[:700])
def add(line,f='bad/lamp_v2-F_Cu.gtl'):
    t=open(f).read(); d=re.search(r'%ADD(\d+)C,0\.3\d*\*%',t) or re.search(r'%ADD(\d+)C,[0-9.]+\*%',t); (a,b)=line; g=lambda p:'X%dY%d'%(round(p[0]*1e6),round(-p[1]*1e6)); i=t.rindex('M02*'); open(f,'w').write(t[:i]+'D%s*\n%sD02*\n%sD01*\n'%(d[1],g(a),g(b))+t[i:])
def scale(f='bad/lamp_v2-F_Cu.gtl'): return re.search(r'%FSLAX(\d)(\d)Y',open(f).read())[0]
print('number format',subprocess.run("grep -o 'FSLAX[0-9]*Y[0-9]*' uploaded/lamp_v2-F_Cu.gtl",shell=True,capture_output=True,text=True).stdout.strip())
test('short between LED DIN and LED 5V',lambda:add(((22.3,66.0),(22.3,68.5))))
test('short between GPIO38 and GPIO39',lambda:add(((35.9,22.225),(35.9,24.765))))
def cut():      # remove every track piece that touches the screen CS pin
    for f in ('bad/lamp_v2-F_Cu.gtl','bad/lamp_v2-B_Cu.gbl'):
        t=open(f).read(); t2=re.sub(r'X3900000Y-12070000D02\*\n','X3900000Y-12070000D02*\n',t); L=t.split('\n'); out=[]
        for k,l in enumerate(L):
            if re.fullmatch(r'X\d+Y-1206\d+D01\*',l) or re.fullmatch(r'X\d+Y-1207\d+D01\*',l): continue
            out.append(l)
        open(f,'w').write('\n'.join(out))
test('screen DIN track removed',cut)
test('short between screen CLK and CS',lambda:add(((3.9,14.57),(3.9,17.07))))
test('speaker line touching ground',lambda:add(((42.2,58.7),(45.4,58.7))))
test('LED 5V touching 5V in (fuse bypassed)',lambda:add(((2.2,80.4),(7.3,80.4))))
