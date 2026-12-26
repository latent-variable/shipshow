#!/bin/bash
# night.sh : after the doubling field's draft: its 1080p, the mining hall at 1080p, then tests of the oil and charcoal
cd "$(dirname "$0")"; enc() { ffmpeg -v error -y -r 30 -i "$1/%04d.png" -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p "$2"; }
until [ -f frame-4-doubling.png ]; do sleep 5; done
[ -f prev/redo4 ] || { ./run.sh notepass.py 0-74 960x540 24 n4r && ./run.sh notepass.py 231-323 960x540 24 n4r && python3 post4.py pass/n4r prev/n4m 960 && enc prev/n4m move-4.mp4 && touch prev/redo4; }
./chunk.sh field 0 323 27 && enc prev/field-1080 move-4-1080.mp4
./chunk.sh hall 0 281 47 && enc prev/hall-1080 move-3-hall-1080.mp4
./oil.sh fire 8-56/16 960x540 48 of2 960; ./oil.sh hall 30-80/50 960x540 48 oh2 960; ./t6.sh 10-330/40 c6u
