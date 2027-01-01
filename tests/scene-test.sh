#!/usr/bin/env bash
# Builds small places with known faults and proves that blender-craft/scripts/scene.sh finds each one and stays quiet on good ones.
set -u
cd "$(dirname "$0")/.."
python3 -c 'import numpy, PIL' 2>/dev/null || { echo "SKIP: no numpy or pillow"; exit 0; }
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; export T C=blender-craft/scripts/scene.sh
python3 tests/scene_places.py "$T" || exit 1
echo '{}' > "$T/nohero.json"
ls "$T"/*.json "$T"/*.glb | xargs -n1 basename | xargs -P 4 -n1 bash -c 'n=${0%.*}; h=; case "$0" in *.glb) h="--hero 1.8";; esac; bash "$C" "$T/$0" $h --out "$T/out-$n" >"$T/$n.out" 2>&1; echo $? >"$T/$n.rc"'
n=0; bad=0
ok() { n=$((n+1)); if [ "$(cat "$T/$1.rc")" = "$2" ] && grep -Eq "$3" "$T/$1.out"; then echo "ok   $1"; else bad=$((bad+1)); echo "FAIL $1"; sed 's/^/     /' "$T/$1.out"; fi; }
quiet() { n=$((n+1)); if grep -Eq "^(FAIL|WARN) *$2" "$T/$1.out" || [ "$(cat "$T/$1.rc")" != 0 ]; then bad=$((bad+1)); echo "FAIL $1 should be quiet"; sed 's/^/     /' "$T/$1.out"; else echo "ok   $1 is quiet"; fi; }
quiet good ''; quiet glbgood '(ways|narrow|shut|floating|buried|in the way|hides|repeats)'; quiet fades 'hides'
ok unreachable 1 'FAIL  ways.*gate \(54,20\)'
ok unreachable 1 'WARN  shut off'
ok narrow 0 'WARN  narrow.*gate'
ok floating 0 'WARN  floating: 1 of.*crate at 2[01],2[01]'
ok buried 0 'WARN  buried: 1 of.*crate'
ok slope 0 'WARN  floating: 1 of.*house'
ok intheway 0 'WARN  in the way: 1 things.*crate'
ok hides 0 'WARN  hides the hero.*house'
ok twins 0 'WARN  repeats.*twin'
ok rows 0 'WARN  even rows.*oak'
ok empty 0 'WARN  empty'
ok empty 0 'WARN  landmarks|skip  landmarks'
ok door 0 'WARN  doors.*house 1.70'
ok edge 0 'WARN  edge'
ok noshape 1 'FAIL  no shape.*statue'
ok double 0 'WARN  double: '
ok glbair 0 'WARN  floating: 1 of.*crate'
ok glbwall 1 'FAIL  ways.*goal gate'
ok broken 2 'COULD NOT RUN.*equally long'
ok nohero 2 'COULD NOT RUN'
n=$((n+1)); ls "$T"/out-good/map.png "$T"/out-good/report.json >/dev/null && echo "ok   map and report" || { bad=$((bad+1)); echo "FAIL map"; }
echo "$((n-bad)) of $n passed"; [ $bad = 0 ]
