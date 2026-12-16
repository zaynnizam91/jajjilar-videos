#!/bin/bash
cd /home/claude/m3d/s15
for N in 1 2 3; do
  python3 short$N.py --threads 1 -- anim 0 360 >> l15_${N}a.txt 2>&1 &
  P1=$!
  python3 short$N.py --threads 1 -- anim 359 -1 >> l15_${N}b.txt 2>&1 &
  P2=$!
  while [ $(ls frames$N | wc -l) -lt 360 ]; do sleep 10; done
  sleep 15; kill $P1 $P2 2>/dev/null; wait
  python3 compose15.py $N >> c15.txt 2>&1
  echo "done $N" >> run15.log
done
