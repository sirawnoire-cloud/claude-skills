#!/usr/bin/env bash
# Look at a 3D model and measure its faults, in a Blender without a window. Options: see check.py.
#   check.sh MODEL [options]        check.sh --measure PICTURE
# Finds Blender in $BLENDER, on the PATH, or in the usual places. An open Blender window is not touched.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
B="${BLENDER:-}"
if [ -z "$B" ]; then
  for c in "$(command -v blender 2>/dev/null || true)" /Applications/Blender.app/Contents/MacOS/Blender \
           "$HOME/Applications/Blender.app/Contents/MacOS/Blender" /snap/bin/blender /usr/bin/blender; do
    [ -n "$c" ] && [ -x "$c" ] && { B="$c"; break; }
  done
fi
[ -n "$B" ] && [ -x "$B" ] || { echo "CHECK COULD NOT RUN: Blender not found; set BLENDER=/path/to/blender" >&2; exit 2; }
[ $# -gt 0 ] || { sed -n '2,4p' "$0"; exit 2; }
"$B" -b --factory-startup --python-exit-code 2 --python "$HERE/check.py" -- "$@" 2>&1 \
  | grep -v -E '^(Blender [0-9]|Fra:|Saved: |Time: | ?\(Saving|Read blend|[0-9:. |]+(INFO|render +\||blend +\|)|$)'
exit "${PIPESTATUS[0]}"
