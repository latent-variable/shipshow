#!/bin/bash
# extra.sh : the object and abstract stills for the hall and the racks
cd "$(dirname "$0")"
./run.sh anim.py s3 140 3840x2160 40 s3o; python3 ink3.py pass/s3o prev/s3o 1920; cp prev/s3o/0140.png frame-3-hall-object.png
./run.sh anim.py s3 270 3840x2160 40 s3x; python3 ink3.py pass/s3x prev/s3x 1920; cp prev/s3x/0270.png frame-3-hall-abstract.png
./run.sh anim.py s5 60 1920x1080 300 s5o; python3 post5.py pass/s5o prev/s5o 1920; cp prev/s5o/0060.png frame-5-racks-object.png
./run.sh anim.py s5 225 1920x1080 200 s5x; python3 post5.py pass/s5x prev/s5x 1920; cp prev/s5x/0225.png frame-5-racks-abstract.png
