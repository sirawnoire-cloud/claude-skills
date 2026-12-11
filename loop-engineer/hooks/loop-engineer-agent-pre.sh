#!/usr/bin/env bash
# loop-engineer PreToolUse hook, matcher "Agent". Only acts while a loop is active (state file in cwd).
# Mechanically enforces the Delegation rules: no nested agents, per-iteration cap, required prompt header,
# read-only agent types for judge/research, snapshot before executor agents. Logs every spawn to a ledger.
# Team mode (state "team": true): each role must use its own agent type (coder / researcher / judge), which carries the
# model and tool limits; research may not ask for an expensive model.
# Usage guard: refuses any spawn while the plan's 5-hour (or weekly) usage is at/over LOOP_ENGINEER_USAGE_STOP percent
# (default 95; 0 = off), read from ~/.claude/usage-cache.json when that file is fresh.
# Kill switch: LOOP_ENGINEER_ENFORCE=0
set -u
dbg() { [ -n "${LOOP_ENGINEER_DEBUG_LOG:-}" ] && printf '%s %s %s\n' "$(date +%T)" "agent-pre" "$*" >> "$LOOP_ENGINEER_DEBUG_LOG"; return 0; }
command -v jq >/dev/null 2>&1 || exit 0
[ "${LOOP_ENGINEER_ENFORCE:-1}" = "0" ] && exit 0
INPUT=$(cat 2>/dev/null || true)
j() { printf '%s' "$INPUT" | jq -r "$1" 2>/dev/null; }
[ "$(j '.tool_name // ""')" = "Agent" ] || exit 0
CWD=$(j '.cwd // empty'); CWD=${CWD:-${CLAUDE_PROJECT_DIR:-$PWD}}
STATE="$CWD/.loop-engineer-state.json"
[ -f "$STATE" ] && jq -e . "$STATE" >/dev/null 2>&1 || exit 0
LEDGER="$CWD/.loop-engineer-agents.jsonl"
MAXA="${LOOP_ENGINEER_MAX_AGENTS:-5}"
READONLY="${LOOP_ENGINEER_READONLY_AGENTS:-Explore Plan claude-code-guide cavecrew-investigator cavecrew-reviewer loop-engineer-researcher loop-engineer-judge}"

deny() {
  dbg "DENY $1"
  jq -n --arg r "[loop-engineer] spawn blocked: $1" '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"deny",permissionDecisionReason:$r}}'
  exit 0
}

[ -n "$(j '.agent_id // empty')" ] && deny "nested subagents are not allowed while a loop is active; do the work inside this agent."

# usage guard: do not start new agents when the plan window is (nearly) exhausted
USAGE_FILE="${LOOP_ENGINEER_USAGE_FILE:-$HOME/.claude/usage-cache.json}"
USTOP="${LOOP_ENGINEER_USAGE_STOP:-95}"
if [ "$USTOP" != "0" ] && [ -f "$USAGE_FILE" ]; then
  NOW=$(date +%s)
  read -r UPD F_USED F_RESET W_USED W_RESET < <(jq -r '[(.updated_at // 0), (.five_hour.used // "-"), (.five_hour.resets_at // "-"), (.seven_day.used // "-"), (.seven_day.resets_at // "-")] | map(tostring) | join(" ")' "$USAGE_FILE" 2>/dev/null)
  case "${UPD:-}" in ''|*[!0-9]*) UPD=0 ;; esac
  if [ $((NOW - UPD)) -le 1800 ]; then
    clock() { date -r "$1" '+%H:%M' 2>/dev/null || date -d "@$1" '+%H:%M' 2>/dev/null || echo "later"; }
    over() { [ "$1" != "-" ] && awk -v u="$1" -v s="$USTOP" 'BEGIN{exit !((u+0) >= (s+0))}' && { [ "$2" = "-" ] || [ "${2%.*}" -gt "$NOW" ] 2>/dev/null; }; }
    if over "${F_USED:--}" "${F_RESET:--}"; then deny "plan usage is at ${F_USED}% of the 5-hour window (stop threshold ${USTOP}%). Starting more agents would hit the limit mid-task. Checkpoint memory + state now, tell the user the window resets at $(clock "${F_RESET%.*}"), and stop; the loop resumes from disk afterwards. (LOOP_ENGINEER_USAGE_STOP=0 disables this guard.)"; fi
    if over "${W_USED:--}" "${W_RESET:--}"; then deny "plan usage is at ${W_USED}% of the weekly window (stop threshold ${USTOP}%). Checkpoint memory + state and tell the user; the weekly window resets at $(clock "${W_RESET%.*}")."; fi
  fi
fi

PROMPT=$(j '.tool_input.prompt // ""')
TYPE=$(j '.tool_input.subagent_type // ""')
DESC=$(j '.tool_input.description // ""')
TUID=$(j '.tool_use_id // ""')
TASK=$(jq -r '.task // ""' "$STATE"); IT=$(jq -r '.iteration // 0' "$STATE")
field() { printf '%s\n' "$PROMPT" | grep -m1 -E "^$1:" | sed -E "s/^$1:[[:space:]]*//; s/[[:space:]]*\$//"; }
HDR="Put these header lines at the very top of the agent prompt (see the Delegation section of ~/.claude/skills/loop-engineer/SKILL.md): LOOP-ROLE: executor|judge|research; executor also needs ALLOWED-FILES: <comma-separated globs> and GUARDRAILS: no-delete-tests, no-hardcode, no-mock-target, no-narrow-criteria; judge also needs CRITERIA: and ARTIFACTS:."

ROLE=$(field 'LOOP-ROLE' | tr 'A-Z' 'a-z')
case "$ROLE" in executor|judge|research) ;; *) deny "missing or invalid LOOP-ROLE header. $HDR" ;; esac

# team mode: the role decides the agent type, and the agent type carries the model, effort and tool limits
if [ "$(jq -r '.team // false' "$STATE")" = "true" ]; then
  case "$ROLE" in
    executor) WANT="${LOOP_ENGINEER_TEAM_CODER:-loop-engineer-coder}" ;;
    research) WANT="${LOOP_ENGINEER_TEAM_RESEARCHER:-loop-engineer-researcher}" ;;
    judge)    WANT="${LOOP_ENGINEER_TEAM_JUDGE:-loop-engineer-judge}" ;;
  esac
  [ "$TYPE" = "$WANT" ] || deny "team mode is on: LOOP-ROLE $ROLE must use subagent_type '$WANT' (it carries the intended model and tool limits); got '${TYPE:-none}'. If '$WANT' is unknown, the team agents are not installed: tell the user to re-run the claude-skills install.sh, or turn team mode off in the state file."
  MODEL_REQ=$(j '.tool_input.model // ""' | tr 'A-Z' 'a-z')
  if [ "$ROLE" = "research" ] && [ "${LOOP_ENGINEER_TEAM_ALLOW_EXPENSIVE:-0}" != "1" ]; then
    case "$MODEL_REQ" in opus|fable) deny "research is the cheap role: model '$MODEL_REQ' was requested. Let the researcher use its own model (haiku), or set LOOP_ENGINEER_TEAM_ALLOW_EXPENSIVE=1." ;; esac
  fi
fi

is_readonly() { for t in $READONLY; do [ "$t" = "$TYPE" ] && return 0; done; return 1; }

ALLOWED=""
case "$ROLE" in
  executor)
    ALLOWED=$(field 'ALLOWED-FILES')
    [ -n "$ALLOWED" ] || deny "executor agent needs an ALLOWED-FILES header (comma-separated globs it may change). $HDR"
    G=$(field 'GUARDRAILS')
    for g in no-delete-tests no-hardcode no-mock-target no-narrow-criteria; do
      printf '%s' "$G" | grep -q -- "$g" || deny "executor GUARDRAILS header must include '$g'. $HDR"
    done
    [ -f "$CWD/.loop-engineer-snapshot.tsv" ] || deny "no snapshot yet. Run: ~/.claude/skills/loop-engineer/verify-diff.sh snapshot (in $CWD) before delegating executor work, then retry." ;;
  judge)
    [ -n "$(field 'CRITERIA')" ] && [ -n "$(field 'ARTIFACTS')" ] || deny "judge agent needs CRITERIA: and ARTIFACTS: headers (give it the work and the criteria, never your verdict). $HDR"
    is_readonly || deny "judge agents must be read-only; subagent_type '$TYPE' is not in: $READONLY" ;;
  research)
    is_readonly || deny "research agents must be read-only; subagent_type '$TYPE' is not in: $READONLY (use role executor for agents that edit files)." ;;
esac

N=$(jq -s --arg t "$TASK" --argjson i "${IT:-0}" '[.[] | select(.event=="spawn" and .task==$t and .iteration==$i)] | length' "$LEDGER" 2>/dev/null | head -n1)
case "$N" in ''|*[!0-9]*) N=0 ;; esac
[ "${N:-0}" -ge "$MAXA" ] && deny "agent cap reached ($MAXA per iteration, $N already spawned in iteration $IT). Do the rest yourself or finish the iteration."

jq -nc --arg ts "$(date '+%Y-%m-%dT%H:%M:%S%z')" --arg tu "$TUID" --arg task "$TASK" --argjson it "${IT:-0}" \
  --arg role "$ROLE" --arg d "$DESC" --arg al "$ALLOWED" --arg ty "$TYPE" \
  '{ts:$ts,event:"spawn",tool_use_id:$tu,task:$task,iteration:$it,role:$role,description:$d,allowed:$al,subagent_type:$ty}' >> "$LEDGER" 2>/dev/null || true
dbg "ALLOW role=$ROLE type=$TYPE"
exit 0
