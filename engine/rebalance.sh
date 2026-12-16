#!/bin/bash
cd /home/claude/m3d
while pgrep -f "anim 0 3600" >/dev/null; do sleep 30; done
python3 trip.py --threads 1 -- anim 7199 3600 >> ltrip3.txt 2>&1
echo "helper done" >> run_ny.log
