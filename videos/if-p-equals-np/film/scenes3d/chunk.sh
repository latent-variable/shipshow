#!/bin/bash
# chunk.sh KIND FIRST LAST STEP : a long 1080p render in short turns, so others can draw between them; the bulky light data goes as soon as it is drawn
cd "$(dirname "$0")"; k=$1; o=prev/$k-1080; mkdir -p $o
for ((a=$2; a<=$3; a+=$4)); do b=$((a+$4-1)); ((b>$3)) && b=$3; p=pass/big-$k-$a; [ -f $o/$(printf %04d $b).png ] && continue
  case $k in
  hall) ./run.sh anim.py s3 $a-$b 2880x1620 14 big-$k-$a && python3 ink3.py $p $o 1920;;
  field) ./run.sh notepass.py $a-$b 1920x1080 24 big-$k-$a && NP=2 python3 post4.py $p $o 1920;;
  char) ./run.sh anim.py s6 $a-$b 1920x1080 32 big-$k-$a && python3 ink6.py $p $o 1920;;
  esac || exit 1
  ~/.agents/bin/scratch-drop $PWD/$p; done
