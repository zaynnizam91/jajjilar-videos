#!/bin/bash
cd /home/claude/m3d
run() { # mode total
  M=$1; N=$2; H=$((N/2))
  python3 ny.py --mode $M --threads 1 -- anim 0 $H > lny${M}1.txt 2>&1 &
  P1=$!
  python3 ny.py --mode $M --threads 1 -- anim $H $N > lny${M}2.txt 2>&1 &
  P2=$!
  wait $P1 $P2
  echo "done $M" >> run_ny.log
}
run A 324
run B 324
run L 1440
