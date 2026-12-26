#!/bin/bash
# night2.sh : fire, then the printing works draft and 1080p; racks, car, archive at 1080p; the archive's two close stills
cd "$(dirname "$0")"; enc() { ffmpeg -v error -y -r 30 -i "$1/%04d.png" $3 -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p "$2"; }
until [ -f prev/p2-snow/0059.png ]; do sleep 5; done; sleep 10
./oil.sh fire 0-62 1920x1080 48 p2-fire 1920
python3 - <<'P' || exit 1
import shutil, os
os.makedirs('prev/p2', exist_ok=True); n = 0
for s, k in (('snow', 60), ('hall', 84), ('table', 96), ('dig', 57), ('fire', 63)):
    for f in range(k): shutil.copy(f'prev/p2-{s}/{f:04d}.png', f'prev/p2/{n:04d}.png'); n += 1
print('SS printing works', n, 'frames', flush=True)
P
enc prev/p2 move-2.mp4 "-vf scale=960:540:flags=area"; enc prev/p2 move-2-1080.mp4
cp prev/p2-hall/0074.png frame-2.png; cp prev/p2-table/0062.png frame-2-object.png; cp prev/p2-dig/0056.png frame-2-abstract.png; cp prev/p2-fire/0040.png frame-2-fire.png; cp prev/p2-snow/0018.png frame-2-snow.png; echo SS move-2 ready
./chunk2.sh racks 0 311 39 && enc prev/racks-1080 move-5-racks-1080.mp4 && echo SS racks ready
./chunk2.sh car 0 269 45 && enc prev/car-1080 move-3-car-1080.mp4 && echo SS car ready
./chunk2.sh arch 0 329 55 && enc prev/arch-1080 move-1-1080.mp4 && echo SS archive ready
for k in wire ribs; do SHOT=$k ./run.sh anim.py s1b 197 1920x1080 200 s1-$k && python3 post1.py pass/s1-$k prev/s1-$k 1920x1080; done
cp prev/s1-wire/0197.png frame-1-object.png; cp prev/s1-ribs/0197.png frame-1-abstract.png; echo SS all done
