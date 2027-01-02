#!/usr/bin/env bash
# Effekseer helper: writes, refuses what is broken, says when the program is missing; converts for real when the program is there.
set -u
cd "$(dirname "$0")/.."
python3 -c 'import numpy, PIL' 2>/dev/null || { echo "SKIP: no numpy or pillow"; exit 0; }
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; C=blender-craft/scripts/efk.sh; n=0; bad=0
t() { n=$((n+1)); if [ "$2" = "$3" ] && grep -Eq "$4" "$T/out"; then echo "ok   $1"; else bad=$((bad+1)); echo "FAIL $1 (rc $2, wanted $3)"; sed 's/^/     /' "$T/out"; fi; }
none() { env -u EFFEKSEER HOME="$T" EFFEKSEER="$T/none" bash "$C" "$@" >"$T/out" 2>&1; }
OUT="$T/a" none blender-craft/templates/effect.py; r=$?
if [ -d /Applications/Effekseer.app ]; then echo "note: program installed, 'missing program' not tried"; else t "program missing: exit 2, project written" $r 2 'Effekseer not found'; fi
python3 - "$T/a/effect/effect.efkproj" >"$T/out" 2>&1 <<'P'
import sys, xml.etree.ElementTree as E
ns = list(E.parse(sys.argv[1]).iter('Node')); by = {n.findtext('Name'): n for n in ns}
assert by['body'].findtext('CommonValues/Generation/GenerationTimeOffset/Center') == '78', 'start frame'
assert by['sign'].findtext('DrawingValues/Sprite/Billboard') == '2', 'sign must lie'
c = by['dark twin'].find('DrawingValues/ColorAll')
assert (c.findtext('Type'), c.findtext('Fixed/R')) == ('0', '110'), 'colour must sit beside the sprite'
assert int(by['all'].findtext('CommonValues/Life/Center')) == 200, 'parent lives as long as the effect'
print('good', len(ns))
P
t "start frames, lying sign, living parent" $? 0 good
rm "$T/a/effect/T/glint.png"; none "$T/a/effect/effect.efkproj"; t "picture missing" $? 1 'FAIL .*glint'
none "$T/nothing.py"; t "no such file" $? 2 'no file'
echo 'print(1/0)' > "$T/x.py"; none "$T/x.py"; t "script breaks" $? 1 'did not run'
echo 'pass' > "$T/y.py"; none "$T/y.py"; t "nothing saved" $? 1 'no project'
APP="${EFFEKSEER:-/Applications/Effekseer.app}"
if [ -e "$APP" ]; then
  OUT="$T/b c" EFFEKSEER="$APP" bash "$C" blender-craft/templates/effect.py >"$T/out" 2>&1; t "converts, also with a space in the path" $? 0 '^ok .*effect.efkefc'
  OUT="$T/h" EFFEKSEER="$APP" bash "$C" blender-craft/templates/hit.py >"$T/out" 2>&1; t "small example converts" $? 0 '^ok .*hit.efkefc'
  echo '<EffekseerProject/' > "$T/z.efkproj"; EFFEKSEER="$APP" bash "$C" "$T/z.efkproj" >"$T/out" 2>&1; t "broken project" $? 1 '.'
else echo "skip converting: Effekseer is not on this computer (set EFFEKSEER)"; fi
echo "$((n-bad)) of $n passed"; [ $bad = 0 ]
