#!/bin/bash
# The thumbnails' pictures (thumbnail.html, thumbnail-b.html, thumbnail-c.html). Run from anywhere: bash videos/riemann-claude/art/thumb-gen.sh
# Prompts are art/thumb-*.txt; pictures land in assets/thumbnail/ (never committed). The portrait is the Commons photo the
# video already uses (public domain, sources.md), cut out of its white background.
set -e
cd "$(dirname "$0")/.."
G=~/.agents/bin/gpubox
R=assets/thumbnail/raw
mkdir -p $R
[ -f $R/riemann.jpg ] || cp ~/.cache/shipshow/commons/Georg_Friedrich_Bernhard_Riemann-*/image.jpeg $R/riemann.jpg
[ -n "$(ls $R/riemann-cut* 2>/dev/null)" ] || $G run qwen-remove-bg -p image=$R/riemann.jpg --name riemann-cut --out $R
for n in chalk machine; do
  [ -n "$(ls $R/$n-* 2>/dev/null)" ] || $G run moss-t2i -p prompt=@art/thumb-$n.txt -p width=1792 -p height=1024 --name $n --out $R
done
python3 -I art/thumb-dehalo.py $(ls $R/riemann-cut*.png | head -1) assets/thumbnail/riemann-clean.png 12
for n in chalk machine; do sips -s format jpeg -s formatOptions 88 $(ls $R/$n-*.png | head -1) --out assets/thumbnail/$n.jpg >/dev/null; done
ls -la assets/thumbnail
