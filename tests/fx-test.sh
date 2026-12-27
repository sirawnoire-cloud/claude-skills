#!/usr/bin/env bash
# Draws effects with known faults and proves that blender-craft/scripts/fx.sh finds each one and stays quiet on a good one.
set -u
cd "$(dirname "$0")/.."
python3 -c 'import numpy, PIL' 2>/dev/null || { echo "SKIP: no numpy or pillow"; exit 0; }
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; export T C=blender-craft/scripts/fx.sh
python3 tests/fx_shots.py "$T" || exit 1
echo '{"shots":[{"id":"x","group":"g","kind":"hit","turn":90,"ahead":[1,0],"sheet":"none.png","cell":9,"cols":1,"rows":1,"times":[0]}]}' > "$T/broken.json"
ls "$T"/*.json | xargs -n1 basename | sed 's/.json//' | xargs -P 4 -n1 bash -c 'bash "$C" "$T/$0.json" --out "$T/out-$0" >"$T/$0.out" 2>&1; echo $? >"$T/$0.rc"'
n=0; bad=0
ok() { n=$((n+1)); if { [ "$2" = - ] || [ "$(cat "$T/$1.rc")" = "$2" ]; } && grep -Eq "$3" "$T/$1.out"; then echo "ok   $1"; else bad=$((bad+1)); echo "FAIL $1"; sed 's/^/     /' "$T/$1.out"; fi; }
quiet() { n=$((n+1)); if grep -Eq '^(FAIL|WARN)' "$T/$1.out" || [ "$(cat "$T/$1.rc")" != 0 ]; then bad=$((bad+1)); echo "FAIL $1 should be quiet"; sed 's/^/     /' "$T/$1.out"; else echo "ok   $1 is quiet"; fi; }
quiet good; quiet buff
ok nothing 1 'FAIL  nothing'
ok behind 1 'FAIL  behind.*right.*left'
ok backwards 1 'FAIL  behind.*striking left'
ok misses 0 'WARN  misses'
ok late 0 'WARN  timing.*the hit is at 160'
ok hides 0 'WARN  hides'
ok crowded 0 'WARN  crowded.*72 pieces'
ok white 0 'WARN  white'
ok ground 0 'WARN  ground.*#3a4032'
ok lingers 0 'WARN  lingers'
ok cutoff 0 'WARN  cut off.*at 320'
ok noreaction 0 'WARN  no reaction'
ok flicker 0 'WARN  flicker'
ok alike 0 'WARN  alike.*one \(and two'
ok oneside - 'WARN  one side.*striking left'
ok loud 0 'WARN  too loud.*cut'
ok broken 2 'COULD NOT RUN'
n=$((n+1)); ls "$T"/out-good/fx-job.png "$T"/out-good/report.json >/dev/null && echo "ok   sheet and report" || { bad=$((bad+1)); echo "FAIL sheet"; }
echo "$((n-bad)) of $n passed"; [ $bad = 0 ]
