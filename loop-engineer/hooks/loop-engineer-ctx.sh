#!/usr/bin/env bash
# Shared helper for the recover / nudge / precompact hooks (not a hook itself).
#   loop-engineer-ctx.sh <project-dir> short            -> one-line slice summary (or nothing)
#   loop-engineer-ctx.sh <project-dir> extra [consume]  -> slice progress, files written after the last
#                                                          checkpoint (journal), and a cutoff notice.
#                                                          "consume" deletes the cutoff marker after reporting it.
set -u
command -v jq >/dev/null 2>&1 || exit 0
CWD=${1:-}; MODE=${2:-extra}; CONSUME=${3:-}
STATE="$CWD/.loop-engineer-state.json"
{ [ -n "$CWD" ] && [ -f "$STATE" ] && jq -e . "$STATE" >/dev/null 2>&1; } || exit 0

slice_short() {
  jq -r '
    (.slices // []) as $s
    | if ($s | length) == 0 then empty else
        (.current_slice // "?") as $c
        | ($s | map(select(.status == "done") | (.id | tostring)) | join(",")) as $d
        | ($s | map(select(.status != "done") | (.id | tostring)) | join(",")) as $p
        | ($s | map(select((.id | tostring) == ($c | tostring))) | .[0].title // "") as $t
        | "slice \($c) of \($s | length) \"\($t)\" (done: \(if $d == "" then "-" else $d end); remaining: \(if $p == "" then "-" else $p end))"
      end' "$STATE" 2>/dev/null
}

if [ "$MODE" = short ]; then slice_short; exit 0; fi

OUT=""
SP=$(slice_short)
[ -n "$SP" ] && OUT="Slice progress: $SP. The whole slice plan is in the memory file under '## Slice plan' — continue the CURRENT slice; do not re-plan and do not redo slices marked done."

J="$CWD/.loop-engineer-journal.tsv"
if [ -f "$J" ]; then
  CP=$(stat -c %Y "$STATE" 2>/dev/null || stat -f %m "$STATE" 2>/dev/null || echo 0)
  FILES=$(awk -F'\t' -v cp="$CP" '($1 + 0) > (cp + 0) { print $3 }' "$J" | awk '!seen[$0]++' | head -n 15 | paste -sd',' - | sed 's/,/, /g')
  [ -n "$FILES" ] && OUT="${OUT:+$OUT
}Files written AFTER the last checkpoint (journal, recorded by a hook, so reliable even if the session died mid-step): $FILES. The step that wrote them may be half-done — read them and re-run the slice's checks before trusting them."
fi

C="$CWD/.loop-engineer-cutoff"
if [ -f "$C" ]; then
  CAUSE=$(jq -r '.cause // "unknown"' "$C" 2>/dev/null); TS=$(jq -r '.ts // ""' "$C" 2>/dev/null)
  OUT="${OUT:+$OUT
}[loop-engineer cutoff] the previous turn was cut off by an API/usage error (cause: ${CAUSE:-unknown}${TS:+, at $TS}). Whatever step was in flight is UNFINISHED. Do not assume it completed: re-read the state and memory files, check the journal files above, re-run the evaluator for the current slice, then continue."
  [ "$CONSUME" = consume ] && rm -f "$C"
fi

[ -n "$OUT" ] && printf '%s\n' "$OUT"
exit 0
