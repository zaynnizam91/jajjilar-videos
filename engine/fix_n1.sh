#!/bin/bash
cd /home/claude/m3d
while pgrep -f run_vert3.sh >/dev/null; do sleep 20; done
mkdir -p old_n1; for f in $(seq 636 827); do mv frames_vN/f$(printf %04d $f).jpg old_n1/ 2>/dev/null; done
python3 ny2v.py --mode N --threads 1 -- anim 636 828 >> lvN1.txt 2>&1 &
P1=$!
python3 ny2v.py --mode N --threads 1 -- anim 827 635 >> lvN2.txt 2>&1 &
P2=$!
while [ $(ls frames_vN | awk -F'[f.]' '{n=$2+0; if(n>=636 && n<828) c++} END{print c+0}') -lt 192 ]; do sleep 15; done
sleep 20; kill $P1 $P2 2>/dev/null; wait
echo "done fix N1" >> run_vert.log
