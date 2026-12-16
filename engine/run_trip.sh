#!/bin/bash
cd /home/claude/m3d
while pgrep -f run_ny2.sh >/dev/null; do sleep 20; done
python3 trip.py --threads 1 -- anim 0 3600 >> ltrip1.txt 2>&1 &
P1=$!
python3 trip.py --threads 1 -- anim 3600 7200 >> ltrip2.txt 2>&1 &
P2=$!
wait $P1 $P2
echo "done trip" >> run_ny.log
