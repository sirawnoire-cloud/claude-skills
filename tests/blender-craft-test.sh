#!/usr/bin/env bash
# Builds small models with known faults and proves that blender-craft/scripts/check.sh finds each one, and stays quiet on the
# clean one. Needs Blender; skips without it.
set -u
cd "$(dirname "$0")/.."
C=blender-craft/scripts/check.sh
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
"$C" --measure /nonexistent >"$T/x" 2>&1; grep -q "Blender not found" "$T/x" && { echo "SKIP: no Blender"; exit 0; }
B="${BLENDER:-$(command -v blender || echo /Applications/Blender.app/Contents/MacOS/Blender)}"
"$B" -b --factory-startup --python tests/blender_craft_models.py -- "$T" >"$T/build.log" 2>&1 || { cat "$T/build.log"; exit 1; }
n=0; bad=0
# every case is a Blender of its own; four at a time
case_() { local id=$1; shift; "$C" "$@" --out "$T/$id" >"$T/$id.out" 2>&1; echo $? >"$T/$id.rc"; }
export -f case_; export C T
{
cat <<EOF
good $T/good.glb --budget 8000
budget $T/good.glb --clips none --budget 100
floating $T/floating.glb --clips none
halo $T/floating.glb --clips none --floating-ok halo
insideout $T/insideout.glb --clips none
buried $T/buried.glb --clips none
sunk $T/sunk.glb --clips none
hover $T/sunk.glb --clips none --hover
plainback $T/plainback.glb --clips none
painted $T/painted.glb --clips none
worn $T/worn.glb --clips none
noweight $T/noweight.glb --clips none
arm $T/arm_in_body.glb
stretch $T/stretch.glb
against $T/good.glb --clips none --against $T/good2.glb $T/tall.glb
prev $T/good.glb --clips none --prev $T/tall.glb
ref $T/good.glb --clips none --ref $T/ref_good.png
refbad $T/tall.glb --clips none --ref $T/ref_good.png
topple $T/topple.glb
wings $T/wings.glb
runner $T/runner.glb
steady $T/steady.glb
pose $T/good.glb --clips none --ref $T/ref_good.png --ref-pose Walk@0
nopose $T/good.glb --clips none --ref $T/ref_good.png --ref-pose Jump@0.5
missing $T/none.glb
EOF
} | xargs -P 4 -L 1 bash -c 'case_ "$@"' _
"$C" --measure "$T/ref_good.png" >"$T/measure.out" 2>&1; echo $? >"$T/measure.rc"
ok() { # case, what, exit code or -, pattern that must be there (! = must not)
  n=$((n+1)); local f="$T/$1.out" good=1
  [ "$3" = - ] || [ "$(cat "$T/$1.rc")" = "$3" ] || good=0
  case "$4" in !*) grep -Eq "${4#!}" "$f" && good=0 ;; *) grep -Eq "$4" "$f" || good=0 ;; esac
  if [ $good = 1 ]; then echo "ok   $2"; else bad=$((bad+1)); echo "FAIL $2"; sed 's/^/     /' "$f"; fi
}
ok good "clean model says nothing" 0 '!^(FAIL|WARN)'
for s in turn.png shape.png moves/Walk.png report.json; do n=$((n+1)); [ -s "$T/good/$s" ] && echo "ok   sheet $s" || { bad=$((bad+1)); echo "FAIL sheet $s"; }; done
ok budget "over budget" 1 'FAIL  triangles'
ok floating "floating piece" 1 'FAIL  floating: 1 groups'
ok halo "a piece that is meant to float" 0 'ok +floating'
ok insideout "inside-out piece" 1 'FAIL  inside out: 1'
ok buried "buried piece" 0 'WARN  buried: 1'
ok sunk "stands under the floor" 0 'WARN  ground'
ok hover "hover: floor not asked" 0 '!ground'
ok plainback "plain back" 0 'WARN  plain back'
ok painted "clothes that are only colour, front only" 0 'WARN  painted on: 1 places: shirt is only colour.*FRONT ONLY'
ok worn "clothes that are a piece" 0 'ok +painted on'
ok noweight "points without a bone" 1 'FAIL  weights'
ok arm "arm sinks into the body in a clip" 0 'WARN  sinks.*Punch'
ok arm "loop that jumps" 0 'WARN  loop.*Walk'
ok arm "copied clip" 0 'WARN  same moves.*Cut = Cut2'
ok stretch "stretched skin" 0 'WARN  stretch'
ok against "same black shape is told" 0 'WARN  told apart.*good2'
ok against "different black shape passes" 0 'ok +told apart.*tall'
ok prev "before-after sheet" 0 'before-after.png'
ok ref "matches its own picture" 0 'ok +reference: outline matches (9[0-9]|100)%'
ok refbad "does not match another picture" - '(FAIL|WARN) +reference'
ok measure "measure a picture" 0 'colours: #'
ok wings "arms that do not answer the legs on a run" - 'WARN  arms.*Run'
ok runner "arms that swing on a run" - 'ok +arms'
ok stretch "the widest moment of a move is on its sheet" 0 'moves/Reach.png'
ok topple "weight outside the feet" - 'WARN  balance.*Idle'
ok steady "weight over the feet" 0 'ok +balance'
ok pose "a moment of a clip against a picture" 0 'ok +reference: outline matches (8[5-9]|9[0-9]|100)%'
ok nopose "a clip that does not exist is named" 2 'no clip called Jump; there are: Walk'
ok missing "missing file: exit 2" 2 'COULD NOT RUN'
echo "$((n-bad)) of $n passed"; [ $bad = 0 ]
