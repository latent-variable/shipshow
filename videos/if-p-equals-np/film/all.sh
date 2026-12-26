#!/bin/bash
# every section, one after another; a section that fails is named, and the run then ends in failure
cd "$(dirname "$0")" || exit 1
bad=0
for f in 03-suppose 02-page 01-number 04-december cut; do echo "=== $f"; ./build.sh $f.toml final || { echo "FAILED $f"; bad=1; }; done
exit $bad
