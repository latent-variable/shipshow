#!/bin/sh
# join.sh <out> <section...>: join finished sections, clean and subtitled, into $HARVEST_OUT (or out/)
cd "$(dirname "$0")" || exit 1
S="${HARVEST_OUT:-out}"; out=$1; shift
for v in "" -subs; do
  in=""; f=""; n=0
  for s in "$@"; do in="$in -i out/$s$v.mp4"; f="$f[$n:v][$n:a]"; n=$((n+1)); done
  ffmpeg -v error -y $in -filter_complex "${f}concat=n=$n:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart "cache/j$v.mp4" || exit 1
  mv "cache/j$v.mp4" "$S/$out$v.mp4"
done
