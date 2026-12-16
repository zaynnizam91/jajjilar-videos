#!/bin/bash
cd /home/claude/m3d
for M in C N; do
  python3 ny2.py --mode $M --threads 1 -- anim 0 2880 >> l2${M}1.txt 2>&1 &
  P1=$!
  python3 ny2.py --mode $M --threads 1 -- anim 2879 -1 >> l2${M}2.txt 2>&1 &
  P2=$!
  while [ $(ls frames_ny2$M 2>/dev/null | wc -l) -lt 2880 ]; do sleep 20; done
  sleep 30; kill $P1 $P2 2>/dev/null; wait
  echo "done $M" >> run_ny2b.log
done
