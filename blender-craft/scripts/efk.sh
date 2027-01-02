#!/usr/bin/env bash
# Make playable Effekseer effects.   efk.sh EFFECT.py | NAME.efkproj ...
# A .py (see templates/effect.py) is run first and says which projects it wrote. Writes NAME.efkefc beside each project, no window, no network.
# The program: $EFFEKSEER (the .app or the program itself), else /Applications or ~/Applications. Exit 0 fine, 1 an effect is broken, 2 could not run.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ $# -gt 0 ] || { sed -n '2,4p' "$0"; exit 2; }
APP=""
for a in "${EFFEKSEER:-}" /Applications/Effekseer.app "$HOME/Applications/Effekseer.app"; do
  [ -n "$a" ] || continue
  [ -d "$a" ] && a="$a/Contents/Resources/Effekseer"
  [ -f "$a" ] && [ -x "$a" ] && { APP="$a"; break; }
done
list=()
for f in "$@"; do
  [ -f "$f" ] || { echo "CHECK COULD NOT RUN: no file $f" >&2; exit 2; }
  case "$f" in
    *.py) out=$(PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$HERE" python3 "$f") || { echo "FAIL  $f did not run" >&2; exit 1; }
          while IFS= read -r l; do case "$l" in "PROJECT "*) list+=("${l#PROJECT }") ;; *) [ -n "$l" ] && echo "$l" ;; esac; done <<< "$out" ;;
    *.efkproj) list+=("$(cd "$(dirname "$f")" && pwd)/$(basename "$f")") ;;
    *) echo "CHECK COULD NOT RUN: neither .py nor .efkproj: $f" >&2; exit 2 ;;
  esac
done
[ ${#list[@]} -gt 0 ] || { echo "FAIL  no project was written (call save(...) in the .py)" >&2; exit 1; }
PYTHONDONTWRITEBYTECODE=1 python3 "$HERE/efk.py" "${list[@]}" || exit 1
[ -n "$APP" ] || { echo "CHECK COULD NOT RUN: Effekseer not found. Projects are written, not yet playable. Get it from github.com/effekseer/Effekseer/releases (free), or set EFFEKSEER=/path/Effekseer.app" >&2; exit 2; }
run=("$APP"); command -v sandbox-exec >/dev/null 2>&1 && run=(sandbox-exec -p '(version 1)(allow default)(deny network*)' "$APP")
bad=0
for p in "${list[@]}"; do
  o="${p%.efkproj}.efkefc"; t="${o%.efkefc}.new.efkefc"; rm -f "$t"
  msg=$(cd "$(dirname "$p")" && "${run[@]}" -cui -in "$p" -o "$t" 2>&1)
  if [ -s "$t" ] && [ "$(head -c 4 "$t")" = EFKE ] && LC_ALL=C grep -q BIN_ "$t"; then mv "$t" "$o"; echo "ok    $o"; else rm -f "$t"; bad=1; echo "FAIL  $p was not converted: $msg"; fi
done
exit $bad
