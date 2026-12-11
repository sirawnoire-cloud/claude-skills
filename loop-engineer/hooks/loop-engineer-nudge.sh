#!/usr/bin/env bash
# loop-engineer UserPromptSubmit hook.
# While a loop is active: a cheap re-anchor reminder (throttled 10 min), and — once per installed version
# per project — the full current rules text if the loop's skill_version is stale.
# (Skill self-update is done by the separate claude-skills-sync hook.)
set -u
command -v jq >/dev/null 2>&1 || exit 0
INPUT=$(cat 2>/dev/null || true)
CWD=$(printf '%s' "$INPUT" | jq -r '.cwd // empty' 2>/dev/null)
CWD=${CWD:-${CLAUDE_PROJECT_DIR:-$PWD}}
SK="${LOOP_ENGINEER_SKILL_DIR:-$HOME/.claude/skills/loop-engineer}"

rules_body() { awk '/^---$/{c++; next} c>=2' "$SK/SKILL.md" 2>/dev/null | head -c 32000; }

OUT=""
SYS=""

STATE="$CWD/.loop-engineer-state.json"
if [ -f "$STATE" ]; then
  KEY=$(printf '%s' "$CWD" | shasum | cut -c1-12)
  TMP="${TMPDIR:-/tmp}"
  CUR=$(cat "$SK/VERSION" 2>/dev/null | tr -d '[:space:]')
  LOOPV=$(jq -r '.skill_version // empty' "$STATE" 2>/dev/null)
  STALE=0; [ -n "$CUR" ] && [ -n "$LOOPV" ] && [ "$CUR" != "$LOOPV" ] && STALE=1

  # full rules: only when changed/updated, and only once per installed version per project
  RSTAMP="$TMP/loop-engineer-rules-$KEY-${CUR:-x}"
  if [ "$STALE" = 1 ] && [ ! -f "$RSTAMP" ]; then
    RB=$(rules_body)
    if [ -n "$RB" ]; then
      touch "$RSTAMP" 2>/dev/null || true
      OUT="${OUT:+$OUT

}[loop-engineer rules, CURRENT (v${CUR:-?})] A loop is in progress in $CWD. The text below REPLACES any earlier copy of the loop-engineer rules in this conversation; follow it from now on.
$RB"
    fi
  fi

  # a cutoff marker (usage limit / API error ended the previous turn) is reported once, never throttled
  if [ -f "$CWD/.loop-engineer-cutoff" ]; then
    EX=$("$(dirname "$0")/loop-engineer-ctx.sh" "$CWD" extra consume 2>/dev/null || true)
    [ -n "$EX" ] && OUT="${OUT:+$OUT

}$EX"
  fi

  STAMP="$TMP/loop-engineer-nudge-$KEY"
  if [ ! -f "$STAMP" ] || [ -z "$(find "$STAMP" -mmin -10 2>/dev/null)" ]; then
    touch "$STAMP" 2>/dev/null || true
    IT=$(jq -r '.iteration // "?"' "$STATE" 2>/dev/null)
    PH=$(jq -r '.phase // "?"' "$STATE" 2>/dev/null)
    ST=$(jq -r '.step // ""' "$STATE" 2>/dev/null)
    SPS=$("$(dirname "$0")/loop-engineer-ctx.sh" "$CWD" short 2>/dev/null || true)
    TEAMNOTE=""; [ "$(jq -r '.team // false' "$STATE" 2>/dev/null)" = "true" ] && TEAMNOTE=" TEAM MODE is on: you orchestrate, workers are the loop-engineer-coder/researcher/judge agents; rules in $SK/team.md."
    MSG="[loop-engineer active] iteration $IT, phase $PH${ST:+, step: $ST}${SPS:+, $SPS}.$TEAMNOTE If you do not clearly remember what is already done, read $CWD/.loop-engineer-state.json and $CWD/.loop-engineer-memory.md before acting, and continue the loop instead of starting over."
    if [ "$STALE" = 1 ]; then
      MSG="$MSG [loop-engineer rules changed] this loop was created under skill v$LOOPV but v$CUR is installed. Use the current rules (full text injected once per version; otherwise re-read $SK/SKILL.md), rewrite the Rules digest block in $CWD/.loop-engineer-memory.md to match, set skill_version to \"$CUR\" in $CWD/.loop-engineer-state.json, then continue the loop where it was (no restart, keep the iteration count)."
    fi
    OUT="${OUT:+$OUT

}$MSG"
  fi
fi

[ -z "$OUT" ] && exit 0
jq -n --arg c "$OUT" --arg s "$SYS" '{hookSpecificOutput:{hookEventName:"UserPromptSubmit",additionalContext:$c}} + (if $s != "" then {systemMessage:$s} else {} end)'
