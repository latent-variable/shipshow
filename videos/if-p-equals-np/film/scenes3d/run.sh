#!/bin/bash
# run.sh SCRIPT ARGS...: one headless Blender process; it waits for the machine's drawing turn itself
cd "$(dirname "$0")" && python3 others.py && blender -b --factory-startup --offline-mode --python-exit-code 3 --python "$1" -- "${@:2}" 2>&1 | grep -E "Error|error|Traceback|line |SS |DBG"
exit ${PIPESTATUS[0]}
