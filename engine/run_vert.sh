#!/bin/bash
cd /home/claude/m3d
while pgrep -f "ny2.py --mode N" >/dev/null; do sleep 20; done
seg() { M=$1; A=$2; B=$3
  python3 ny2v.py --mode $M --threads 1 -- anim $A $B >> lv${M}1.txt 2>&1 &
  P1=$!
  python3 ny2v.py --mode $M --threads 1 -- anim $((B-1)) $((A-1)) >> lv${M}2.txt 2>&1 &
  P2=$!
  while [ $(ls frames_v$M 2>/dev/null | awk -F'[f.]' -v a=$A -v b=$B '{n=$2+0; if(n>=a && n<b) c++} END{print c+0}') -lt $((B-A)) ]; do sleep 15; done
  sleep 20; kill $P1 $P2 2>/dev/null; wait
  echo "done $M $A $B" >> run_vert.log
}
seg C 180 528
seg C 852 1200
seg C 2196 2832
seg N 132 864
seg N 1332 1824
seg N 2052 2832
