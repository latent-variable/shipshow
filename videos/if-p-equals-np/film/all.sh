#!/bin/bash
# every section, one after another
for f in 03-suppose 02-page 01-number 04-december cut; do echo "=== $f"; ./build.sh $f.toml final || echo "FAILED $f"; done; echo ALLDONE
