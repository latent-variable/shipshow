#!/bin/bash
# final.sh hall|car|racks : render, draw and encode one moving piece, and its still
cd "$(dirname "$0")"
enc() { ffmpeg -v error -y -r 30 -start_number 0 -i "prev/$1/%04d.png" -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p "$2"; }
case $1 in
hall) ./run.sh anim.py s3 150 3840x2160 40 s3s; python3 ink3.py pass/s3s prev/s3s 1920; ./run.sh anim.py s3 0-281 1440x810 14 s3m; python3 ink3.py pass/s3m prev/s3m 960; enc s3m move-3-hall.mp4;;
car) ./run.sh anim.py c3 150 3840x2160 64 c3s; python3 inkcar.py pass/c3s prev/c3s 1920; ./run.sh anim.py c3 0-269 1920x1080 20 c3m; python3 inkcar.py pass/c3m prev/c3m 960; enc c3m move-3-car.mp4;;
racks) ./run.sh anim.py s5 136 1920x1080 300 s5s; python3 post5.py pass/s5s prev/s5s 1920; ./run.sh anim.py s5 0-311 960x540 56 s5m; python3 post5.py pass/s5m prev/s5m 960; enc s5m move-5-racks.mp4;;
esac
