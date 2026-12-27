#!/bin/sh
# join.sh <out> <section...>: join finished sections, and their subtitles into one .srt, into $HARVEST_OUT (or out/)
cd "$(dirname "$0")" || exit 1
S="${HARVEST_OUT:-out}"; out=$1; shift
mkdir -p cache
in=""; f=""; n=0
for s in "$@"; do in="$in -i out/$s.mp4"; f="$f[$n:v][$n:a]"; n=$((n+1)); done
ffmpeg -v error -y $in -filter_complex "${f}concat=n=$n:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart cache/j.mp4 || exit 1
mv cache/j.mp4 "$S/$out.mp4" && python3 srt_join.py "$S/$out.srt" "$@"
