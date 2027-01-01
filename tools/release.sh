# one go: ground links, rule check, factory files, beep test, copper loss
set -e
echo '[]' > stitch.json; python3 finish.py >/dev/null 2>&1; python3 stitch.py 2>&1 | grep -v swig; python3 finish.py 2>&1 | grep -v swig | tail -1; grep -E "unconnected|DRC violations" drc.txt
python3 jlc.py 2>&1 | grep -v swig
rm -rf gerber && mkdir gerber && kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts --subtract-soldermask -o gerber/ lamp_v2.kicad_pcb >/dev/null 2>&1; kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th -o gerber/ lamp_v2.kicad_pcb >/dev/null 2>&1
python3 beep.py 2>&1 | grep -v swig; python3 control.py 2>&1 | grep -v swig; python3 pinlist.py 2>&1 | grep -E "Amp SD|ESP32 48|R8"; python3 power.py 2>&1 | grep -E "lost at|peak"
python3 make_assembly.py 2>&1 | grep -v swig
