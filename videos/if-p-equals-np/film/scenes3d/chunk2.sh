#!/bin/bash
# chunk2.sh KIND FIRST LAST STEP : as chunk.sh, for the racks and the car (kinds racks | car | arch)
cd "$(dirname "$0")"; k=$1; o=prev/$k-1080; mkdir -p $o
for ((a=$2; a<=$3; a+=$4)); do b=$((a+$4-1)); ((b>$3)) && b=$3; p=pass/big-$k-$a; [ -f $o/$(printf %04d $b).png ] && continue
  case $k in
  racks) ./run.sh anim.py s5 $a-$b 1920x1080 64 big-$k-$a && python3 post5.py $p $o 1920;;
  car) ./run.sh anim.py c3 $a-$b 2880x1620 20 big-$k-$a && python3 inkcar.py $p $o 1920;;
  arch) ./run.sh anim.py s1 $a-$b 1920x1080 64 big-$k-$a && python3 post1.py $p $o 1920x1080;;
  esac || exit 1
  ~/.agents/bin/scratch-drop $PWD/$p; done
