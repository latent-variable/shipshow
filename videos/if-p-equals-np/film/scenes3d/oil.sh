#!/bin/bash
# oil.sh SHOT FRAMES RENDERSIZE SAMPLES NAME OUTWIDTH : render, paint and finish one shot of the oil sequence
cd "$(dirname "$0")"
./run.sh oilpass.py $1 $2 $3 $4 $5 || exit 1
[ $1 = fire ] && python3 unburn.py pass/$5
python3 paint/paint.py pass/$5 prev/$5-p --tags oiltags.json --workers 4 --size 1920x1080 | tail -1
if [ $1 = snow ] || [ $1 = fire ]; then python3 post2.py $1 prev/$5-p prev/$5 $6
else mkdir -p prev/$5; python3 -c "
import cv2,glob,os,sys
for p in glob.glob('prev/$5-p/*.png'): i=cv2.imread(p); cv2.imwrite('prev/$5/'+os.path.basename(p), i if $6==1920 else cv2.resize(i,($6,$6*9//16),interpolation=cv2.INTER_AREA))"; fi
