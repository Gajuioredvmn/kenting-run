#!/bin/bash
# everything still to render, one after another
cd /home/claude/kr/tools/art; PY=/home/claude/bvenv/bin/python; L=/home/claude/kr/logs; rm -f $L/queue.done
$PY gen_cars.py rosso vespa argento ballena bamboo blanco --what=race > $L/cars2.log 2>&1
$PY gen_nature.py --new > $L/nature.log 2>&1
$PY gen_street.py --new > $L/street.log 2>&1
$PY gen_rails.py --new > $L/rails.log 2>&1
$PY gen_more.py --new > $L/more.log 2>&1
$PY gen_marks.py --new > $L/marks.log 2>&1
$PY traffic.py > $L/traffic.log 2>&1
$PY gen_cars.py adler raiden arancia oro > $L/cars3.log 2>&1
echo ALLDONE > $L/queue.done
