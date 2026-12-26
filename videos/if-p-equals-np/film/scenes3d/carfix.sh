#!/bin/bash
# carfix.sh FRAMES... : redraw single frames of the 1080p car
cd "$(dirname "$0")"; for n in "$@"; do ./run.sh anim.py c3 $n-$n 2880x1620 20 cf-$n && python3 inkcar.py pass/cf-$n prev/car-1080 1920; done
