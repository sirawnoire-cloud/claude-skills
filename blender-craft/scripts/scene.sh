#!/usr/bin/env bash
# Look at a whole place (map, town, dungeon) and measure its faults.   scene.sh SCENE.json|SCENE.glb [--out DIR] [--hero 1.8] [--elev 50]
# What SCENE holds: top of scene.py. Needs python3 with numpy and pillow. Exit 0 fine or warnings, 1 a FAIL, 2 could not run.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ $# -gt 0 ] || { sed -n '2,3p' "$0"; exit 2; }
python3 -c 'import numpy, PIL' 2>/dev/null || { echo "CHECK COULD NOT RUN: python3 needs numpy and pillow (python3 -m pip install --user numpy pillow)" >&2; exit 2; }
exec python3 "$HERE/scene.py" "$@"
