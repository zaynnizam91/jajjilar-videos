#!/bin/bash
cd /home/claude/m3d
cnt() { ls frames_v$1 2>/dev/null | awk -F'[f.]' -v a=$2 -v b=$3 '{n=$2+0; if(n>=a && n<b) c++} END{print c+0}'; }
seg() { M=$1; A=$2; B=$3
  if [ $(cnt $M $A $B) -ge $((B-A)) ]; then echo "done $M $A $B" >> run_vert.log; return; fi
  python3 ny2v.py --mode $M --threads 1 -- anim $A $B >> lv${M}1.txt 2>&1 &
  P1=$!
  python3 ny2v.py --mode $M --threads 1 -- anim $((B-1)) $((A-1)) >> lv${M}2.txt 2>&1 &
  P2=$!
  while [ $(cnt $M $A $B) -lt $((B-A)) ]; do sleep 15; done
  sleep 20; kill $P1 $P2 2>/dev/null; wait
  echo "done $M $A $B" >> run_vert.log
}
seg N 372 864
seg N 1332 1824
seg N 2292 2832
