#!/bin/bash
cd "$(dirname "$0")"
./run.sh notepass.py 24-324/50 960x540 24 n4b; python3 post4.py pass/n4b prev/n4b 960; python3 tile.py prev/n4b prev/n4b.png 3 960
./run.sh notepass.py 0-323 960x540 24 n4m; python3 post4.py pass/n4m prev/n4m 960; ffmpeg -v error -y -r 30 -i prev/n4m/%04d.png -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p move-4.mp4
for f in 38 178 215 285; do ./run.sh notepass.py $f 1920x1080 64 n4s; done; python3 post4.py pass/n4s prev/n4s 1920; cp prev/n4s/0285.png frame-4.png; cp prev/n4s/0038.png frame-4-object.png; cp prev/n4s/0215.png frame-4-abstract.png; cp prev/n4s/0178.png frame-4-doubling.png
