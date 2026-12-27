#!/bin/bash
# every section, one after another; a section that fails is named, and the run then ends in failure
cd "$(dirname "$0")" || exit 1
bad=0
for f in cut 01-number 02-page 03-doors 04-robbery 05-december; do echo "=== $f"; ./build.sh $f.toml final || { echo "FAILED $f"; bad=1; }; done
exit $bad
