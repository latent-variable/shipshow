#!/bin/bash
# Generated pictures for riemann-claude (illustrations, never evidence). Run from the video folder:
#   bash art/gen.sh
# Prompts are art/<name>.txt; pictures land in assets/art/ (never committed). sources.md, *Generated pictures*, records each seed.
set -e
cd "$(dirname "$0")/.."
G=~/.agents/bin/gpubox
mkdir -p assets/art/raw
run() { [ -n "$(ls assets/art/raw/$1* 2>/dev/null)" ] || $G run moss-t2i -p prompt=@art/$1.txt -p width=$2 -p height=$3 --name $1 --out assets/art/raw; }
run stack 1024 1792
run vise 1792 1024
run loupe 1456 1456
run book 1456 1456
run flag 1456 1456
cut() { [ -n "$(ls assets/art/raw/$1-cut* 2>/dev/null)" ] || $G run qwen-remove-bg -p image=$(ls assets/art/raw/$1*.png | grep -v cut | head -1) --name $1-cut --out assets/art/raw; }
cut vise
cut loupe
cut book
cut flag
# The files scenes.html draws, from the raw outputs (the build restores raw/ from the picture cache in a fresh worktree).
fin() { [ -f "assets/art/$2" ] || sips -s format "$3" "assets/art/raw/$1" --out "assets/art/$2" >/dev/null; }
fin loupe-cut-image.png loupe.png png
fin book-cut-image.png book.png png
fin stack-image.png stack.jpg jpeg
ls -la assets/art/raw assets/art
