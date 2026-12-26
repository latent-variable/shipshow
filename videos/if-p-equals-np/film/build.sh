#!/bin/sh
# ./build.sh [cut list] [draft] [shot ids]   where the material lives is set in env.sh (not kept in the repo) or in cut.toml
cd "$(dirname "$0")" || exit 1
[ -f env.sh ] && . ./env.sh
exec python3 build.py "$@"
