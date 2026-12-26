#!/bin/bash
# move2.sh : the whole oil sequence, 12 s
cd "$(dirname "$0")"
./oil.sh snow 0-59 960x540 48 m2-snow 960; ./oil.sh hall 0-83 960x540 64 m2-hall 960; ./oil.sh table 0-95 960x540 48 m2-table 960; ./oil.sh fire 0-62 960x540 48 m2-fire 960; python3 digits.py prev/m2-dig 960
mkdir -p prev/m2; python3 - <<'P'
import shutil, os
n = 0
for s, k in (('snow', 60), ('hall', 84), ('table', 96), ('dig', 57), ('fire', 63)):
    for f in range(k): shutil.copy(f'prev/m2-{s}/{f:04d}.png', f'prev/m2/{n:04d}.png'); n += 1
print('SS', n, 'frames')
P
ffmpeg -v error -y -r 30 -i prev/m2/%04d.png -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p move-2.mp4
./oil.sh hall 74 1920x1080 128 ol-hall 1920; cp prev/ol-hall/0074.png frame-2.png; ./oil.sh table 62 1920x1080 96 ol-table 1920; cp prev/ol-table/0062.png frame-2-object.png; ./oil.sh fire 34 1920x1080 96 ol-fire 1920; cp prev/ol-fire/0034.png frame-2-fire.png; ./oil.sh snow 18 1920x1080 96 ol-snow 1920; cp prev/ol-snow/0018.png frame-2-snow.png; python3 digits.py prev/dg2 1920 10 30 56; cp prev/dg2/0056.png frame-2-abstract.png
