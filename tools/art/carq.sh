#!/bin/bash
cd /home/claude/kr/tools/art; PY=/home/claude/bvenv/bin/python; L=/home/claude/kr/logs
for c in $2; do rm -f $L/x; $PY ink_cars.py $c >> $L/inkc$1.log 2>&1; done; echo ALLDONE > $L/carq$1.done
