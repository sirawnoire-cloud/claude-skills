#!/usr/bin/env bash
# Tests for loop-engineer 0.5.0 hooks: journal, cutoff, ctx helper, recover/nudge/precompact integration,
# install.sh (into a throwaway CLAUDE_HOME). Nothing real is touched.
set -u
HERE=$(cd "$(dirname "$0")/.." && pwd); LE="$HERE/loop-engineer"; HK="$LE/hooks"
W=$(mktemp -d); PASS=0; FAIL=0
trap 'rm -rf "$W"' EXIT
ok()  { PASS=$((PASS+1)); echo "ok   $1"; }
bad() { FAIL=$((FAIL+1)); echo "FAIL $1"; }
chk() { if eval "$2"; then ok "$1"; else bad "$1  [$2]"; fi; }

P="$W/proj"; mkdir -p "$P/src"; export TMPDIR="$W/tmp"; mkdir -p "$TMPDIR"
export LOOP_ENGINEER_SKILL_DIR="$W/skill"; mkdir -p "$W/skill"; cp "$LE/SKILL.md" "$LE/VERSION" "$W/skill/"
VER=$(cat "$LE/VERSION" | tr -d '[:space:]')

mkstate() { # with slices
cat > "$P/.loop-engineer-state.json" <<EOF
{"skill_version":"$VER","task":"build phase 2","criteria":"all green","max_iterations":3,"iteration":2,"phase":"executor","step":"writing S2 api","plan_source":"docs/PHASE2.md","current_slice":"S2","slices":[{"id":"S1","title":"schema","status":"done","depends_on":[],"iter":1},{"id":"S2","title":"api","status":"active","depends_on":["S1"],"iter":2},{"id":"S3","title":"ui","status":"pending","depends_on":["S2"],"iter":0}]}
EOF
echo "## Goal & criteria
phase 2
## Slice plan
| S1 | schema | done |
## Next
finish S2" > "$P/.loop-engineer-memory.md"
}
call() { echo "$2" | "$HK/$1" 2>/dev/null; }   # hook-name json

# ---- journal
echo '{"cwd":"'"$P"'","tool_name":"Write","tool_input":{"file_path":"'"$P"'/src/a.py"}}' > "$W/in1"
out=$("$HK/loop-engineer-journal.sh" < "$W/in1"); chk "journal: no state -> silent, no file" '[ -z "$out" ] && [ ! -e "$P/.loop-engineer-journal.tsv" ]'
mkstate; sleep 1.1
"$HK/loop-engineer-journal.sh" < "$W/in1"
echo '{"cwd":"'"$P"'","tool_name":"Edit","tool_input":{"file_path":"'"$P"'/src/b.py"}}' | "$HK/loop-engineer-journal.sh"
echo '{"cwd":"'"$P"'","tool_name":"Edit","tool_input":{"file_path":"'"$P"'/src/b.py"}}' | "$HK/loop-engineer-journal.sh"
echo '{"cwd":"'"$P"'","tool_name":"Write","tool_input":{"file_path":"'"$P"'/.loop-engineer-memory.md"}}' | "$HK/loop-engineer-journal.sh"
echo '{"cwd":"'"$P"'","tool_name":"NotebookEdit","tool_input":{"notebook_path":"'"$P"'/n.ipynb"}}' | "$HK/loop-engineer-journal.sh"
echo '{"cwd":"'"$P"'","tool_name":"Bash","tool_input":{"command":"ls"}}' | "$HK/loop-engineer-journal.sh"
chk "journal: relative paths recorded"      'grep -q "$(printf "\tWrite\tsrc/a.py")" "$P/.loop-engineer-journal.tsv"'
chk "journal: notebook path recorded"       'grep -q "n.ipynb" "$P/.loop-engineer-journal.tsv"'
chk "journal: skill's own files skipped"    '! grep -q "loop-engineer-memory" "$P/.loop-engineer-journal.tsv"'
chk "journal: non-file tool skipped"        '[ "$(wc -l < "$P/.loop-engineer-journal.tsv" | tr -d " ")" = 4 ]'
for i in $(seq 1 420); do printf '%s\tEdit\tf%s\n' "$(date +%s)" "$i"; done >> "$P/.loop-engineer-journal.tsv"
echo '{"cwd":"'"$P"'","tool_name":"Write","tool_input":{"file_path":"'"$P"'/z"}}' | "$HK/loop-engineer-journal.sh"
chk "journal: capped (rotates past 400 lines)" '[ "$(wc -l < "$P/.loop-engineer-journal.tsv" | tr -d " ")" -le 260 ]'
: > "$P/.loop-engineer-journal.tsv"; echo '{"cwd":"'"$P"'","tool_name":"Write","tool_input":{"file_path":"'"$P"'/src/a.py"}}' | "$HK/loop-engineer-journal.sh"
echo 'not json' | "$HK/loop-engineer-journal.sh"; chk "journal: garbage input does not crash" '[ $? -eq 0 ]'

# ---- cutoff
rm -f "$P/.loop-engineer-cutoff"
echo '{"cwd":"'"$P"'","hook_event_name":"StopFailure","error":"rate_limit"}' | "$HK/loop-engineer-cutoff.sh"
chk "cutoff: marker written with cause" '[ "$(jq -r .cause "$P/.loop-engineer-cutoff")" = rate_limit ]'
rm -f "$P/.loop-engineer-cutoff"; echo '{"cwd":"'"$P"'"}' | "$HK/loop-engineer-cutoff.sh"
chk "cutoff: unknown schema -> cause unknown" '[ "$(jq -r .cause "$P/.loop-engineer-cutoff")" = unknown ]'
rm -f "$P/.loop-engineer-cutoff"; mv "$P/.loop-engineer-state.json" "$W/st"; echo '{"cwd":"'"$P"'","error":"x"}' | "$HK/loop-engineer-cutoff.sh"
chk "cutoff: no loop -> no marker" '[ ! -e "$P/.loop-engineer-cutoff" ]'; mv "$W/st" "$P/.loop-engineer-state.json"

# ---- ctx helper
s=$("$HK/loop-engineer-ctx.sh" "$P" short)
chk "ctx short: slice summary" '[ "$s" = "slice S2 of 3 \"api\" (done: S1; remaining: S2,S3)" ]'
mv "$P/.loop-engineer-state.json" "$W/st"; echo '{"task":"x","iteration":1}' > "$P/.loop-engineer-state.json"
chk "ctx short: no slices -> empty" '[ -z "$("$HK/loop-engineer-ctx.sh" "$P" short)" ]'
cp "$W/st" "$P/.loop-engineer-state.json"; sleep 1.1   # checkpoint is now; next write is AFTER it
echo '{"cwd":"'"$P"'","tool_name":"Write","tool_input":{"file_path":"'"$P"'/src/a.py"}}' | "$HK/loop-engineer-journal.sh"
echo '{"cwd":"'"$P"'","error":"billing_error"}' | "$HK/loop-engineer-cutoff.sh"
x=$("$HK/loop-engineer-ctx.sh" "$P" extra)
chk "ctx extra: slice + journal + cutoff"  'printf "%s" "$x" | grep -q "Slice progress" && printf "%s" "$x" | grep -q "src/a.py" && printf "%s" "$x" | grep -q "cutoff.*billing_error"'
chk "ctx extra w/o consume keeps marker"    '[ -f "$P/.loop-engineer-cutoff" ]'
"$HK/loop-engineer-ctx.sh" "$P" extra consume >/dev/null
chk "ctx extra consume deletes marker"      '[ ! -f "$P/.loop-engineer-cutoff" ]'
touch "$P/.loop-engineer-state.json"; sleep 1.1; touch "$P/.loop-engineer-state.json"   # checkpoint happened after the journal entries
x=$("$HK/loop-engineer-ctx.sh" "$P" extra); chk "ctx extra: journal older than checkpoint not reported" '! printf "%s" "$x" | grep -q "AFTER the last checkpoint"'
chk "ctx: no loop -> nothing" '[ -z "$("$HK/loop-engineer-ctx.sh" "$W/nonexistent" extra)" ]'

# ---- recover (SessionStart) / nudge (UserPromptSubmit) / precompact
sleep 1.1; echo '{"cwd":"'"$P"'","tool_name":"Edit","tool_input":{"file_path":"'"$P"'/src/api.py"}}' | "$HK/loop-engineer-journal.sh"
echo '{"cwd":"'"$P"'","error":"rate_limit"}' | "$HK/loop-engineer-cutoff.sh"
j=$(echo '{"cwd":"'"$P"'","source":"resume","hook_event_name":"SessionStart"}' | "$HK/loop-engineer-recover.sh")
chk "recover: valid JSON"                   'printf "%s" "$j" | jq -e .hookSpecificOutput.additionalContext >/dev/null'
chk "recover: injects slice progress"      'printf "%s" "$j" | jq -r .hookSpecificOutput.additionalContext | grep -q "slice S2 of 3"'
chk "recover: injects half-done file"       'printf "%s" "$j" | jq -r .hookSpecificOutput.additionalContext | grep -q "src/api.py"'
chk "recover: injects cutoff notice"        'printf "%s" "$j" | jq -r .hookSpecificOutput.additionalContext | grep -q "loop-engineer cutoff"'
chk "recover: user-visible message has slice" 'printf "%s" "$j" | jq -r .systemMessage | grep -q "slice S2 of 3"'
chk "recover: consumed the cutoff marker"   '[ ! -f "$P/.loop-engineer-cutoff" ]'
j=$(echo '{"cwd":"'"$P"'","source":"resume","hook_event_name":"SessionStart"}' | "$HK/loop-engineer-recover.sh")
chk "recover: cutoff reported only once"    '! printf "%s" "$j" | jq -r .hookSpecificOutput.additionalContext | grep -q "loop-engineer cutoff"'

rm -f "$TMPDIR"/loop-engineer-*
echo '{"cwd":"'"$P"'","error":"rate_limit"}' | "$HK/loop-engineer-cutoff.sh"
j=$(echo '{"cwd":"'"$P"'","hook_event_name":"UserPromptSubmit"}' | "$HK/loop-engineer-nudge.sh")
chk "nudge: cutoff reported on prompt"      'printf "%s" "$j" | jq -r .hookSpecificOutput.additionalContext | grep -q "loop-engineer cutoff"'
chk "nudge: line carries slice"            'printf "%s" "$j" | jq -r .hookSpecificOutput.additionalContext | grep -q "slice S2 of 3"'
echo '{"cwd":"'"$P"'","error":"rate_limit"}' | "$HK/loop-engineer-cutoff.sh"
j=$(echo '{"cwd":"'"$P"'","hook_event_name":"UserPromptSubmit"}' | "$HK/loop-engineer-nudge.sh")   # inside 10-min throttle
chk "nudge: cutoff NOT throttled"           'printf "%s" "$j" | jq -r .hookSpecificOutput.additionalContext | grep -q "loop-engineer cutoff"'
j=$(echo '{"cwd":"'"$P"'","hook_event_name":"UserPromptSubmit"}' | "$HK/loop-engineer-nudge.sh")
chk "nudge: throttled and quiet afterwards" '[ -z "$j" ]'

pc=$(echo '{"cwd":"'"$P"'"}' | "$HK/loop-engineer-precompact.sh")
chk "precompact: mentions slice plan"      'printf "%s" "$pc" | grep -q "slice S2 of 3" && printf "%s" "$pc" | grep -q "slice plan"'

# ---- stale rules still injected whole (size under the raised cap)
sed -i.bak 's/"skill_version":"[^"]*"/"skill_version":"0.0.1"/' "$P/.loop-engineer-state.json"; rm -f "$P/.loop-engineer-state.json.bak"
j=$(echo '{"cwd":"'"$P"'","source":"compact"}' | "$HK/loop-engineer-recover.sh")
body=$(printf "%s" "$j" | jq -r .hookSpecificOutput.additionalContext)
chk "stale rules: full text incl. slice section injected" 'printf "%s" "$body" | grep -q "Big work: plan slices" && printf "%s" "$body" | grep -q "Final report"'
chk "SKILL.md: resume accepts only explicit plans"   'grep -q "is NOT a plan" "$LE/SKILL.md" && grep -q "no slice plan found" "$LE/SKILL.md"'
chk "SKILL.md: run log carries slices + stale-line fix" 'grep -q "plan_source. and .slices: \[{id, title, status}\]" "$LE/SKILL.md" && grep -q "keep the line true" "$LE/SKILL.md"'
chk "SKILL.md: no leftover sprint-as-field names"  '! grep -q -E "current_sprint|phase_source|\.sprints|## Sprint plan" "$LE/SKILL.md"'
chk "SKILL.md fits the injection cap" '[ "$(awk "/^---\$/{c++; next} c>=2" "$LE/SKILL.md" | wc -c | tr -d " ")" -le 32000 ]'

# ---- verify-diff clean
( cd "$P" && "$LE/verify-diff.sh" clean >/dev/null; )
chk "verify-diff clean removes journal + cutoff" '[ ! -e "$P/.loop-engineer-journal.tsv" ] && [ ! -e "$P/.loop-engineer-cutoff" ]'

# ---- install.sh into a throwaway CLAUDE_HOME
CH="$W/claude"; mkdir -p "$CH"; echo '{"model":"x","hooks":{"PostToolUse":[{"matcher":"Write|Edit","hooks":[{"type":"command","command":"/other/validator.sh"}]}],"StopFailure":[{"hooks":[{"type":"command","command":"/other/notify.sh"}]}]}}' > "$CH/settings.json"
CLAUDE_HOME="$CH" "$LE/install.sh" >/dev/null; CLAUDE_HOME="$CH" "$LE/install.sh" >/dev/null
S="$CH/settings.json"
chk "install: valid JSON, unrelated keys kept" 'jq -e ".model == \"x\"" "$S" >/dev/null'
chk "install: foreign PostToolUse + StopFailure hooks kept" 'jq -e "([.hooks.PostToolUse[].hooks[].command] | any(. == \"/other/validator.sh\")) and ([.hooks.StopFailure[].hooks[].command] | any(. == \"/other/notify.sh\"))" "$S" >/dev/null'
chk "install: journal hook registered once"   '[ "$(jq "[.hooks.PostToolUse[].hooks[].command | select(contains(\"loop-engineer-journal\"))] | length" "$S")" = 1 ]'
chk "install: journal matcher covers Write|Edit|MultiEdit|NotebookEdit" 'jq -e "[.hooks.PostToolUse[] | select(.hooks[0].command | contains(\"loop-engineer-journal\")) | .matcher] == [\"Write|Edit|MultiEdit|NotebookEdit\"]" "$S" >/dev/null'
chk "install: cutoff hook registered once"    '[ "$(jq "[.hooks.StopFailure[].hooks[].command | select(contains(\"loop-engineer-cutoff\"))] | length" "$S")" = 1 ]'
chk "install: all 10 hook scripts present+exec" '[ "$(ls "$CH"/hooks/loop-engineer-*.sh | wc -l | tr -d " ")" = 10 ] && [ -x "$CH/hooks/loop-engineer-ctx.sh" ]'
chk "install: skill files copied"             '[ "$(cat "$CH/skills/loop-engineer/VERSION")" = "$VER" ]'

# ======== 0.6.0: team mode, usage guard, agents ========
T="$W/team"; mkdir -p "$T"
echo '{"task":"t","iteration":1}' > "$T/.loop-engineer-state.json"; echo x > "$T/.loop-engineer-snapshot.tsv"
export LOOP_ENGINEER_MAX_AGENTS=100 LOOP_ENGINEER_USAGE_FILE="$W/no-usage.json"
ap() { jq -nc --arg cwd "$T" --arg ty "$1" --arg pr "$2" --arg model "${3:-}" \
  '{tool_name:"Agent",cwd:$cwd,tool_use_id:"tu1",tool_input:({subagent_type:$ty,prompt:$pr,description:"d"} + (if $model != "" then {model:$model} else {} end))}' \
  | "$HK/loop-engineer-agent-pre.sh"; }
denied() { printf '%s' "$1" | jq -e '.hookSpecificOutput.permissionDecision=="deny"' >/dev/null 2>&1; }
reason() { printf '%s' "$1" | jq -r '.hookSpecificOutput.permissionDecisionReason // ""'; }
EXEC=$'LOOP-ROLE: executor\nALLOWED-FILES: src/*\nGUARDRAILS: no-delete-tests, no-hardcode, no-mock-target, no-narrow-criteria\nGOAL: x'
RES=$'LOOP-ROLE: research\nGOAL: find x'
JUD=$'LOOP-ROLE: judge\nCRITERIA: c\nARTIFACTS: a.txt'

o=$(ap general-purpose "$EXEC"); chk "non-team: executor on any agent type allowed" '[ -z "$o" ]'
o=$(ap Explore "$RES");          chk "non-team: research on Explore allowed"       '[ -z "$o" ]'
o=$(ap general-purpose "$RES");  chk "non-team: research on a non-read-only type denied" 'denied "$o"'
o=$(ap loop-engineer-researcher "$RES"); chk "researcher agent counts as read-only" '[ -z "$o" ]'
o=$(ap loop-engineer-judge "$JUD");      chk "judge agent counts as read-only"      '[ -z "$o" ]'

jq '.team=true' "$T/.loop-engineer-state.json" > "$T/s" && mv "$T/s" "$T/.loop-engineer-state.json"
o=$(ap general-purpose "$EXEC"); chk "team: executor must use the coder agent" 'denied "$o" && reason "$o" | grep -q "loop-engineer-coder"'
o=$(ap loop-engineer-coder "$EXEC"); chk "team: executor on loop-engineer-coder allowed" '[ -z "$o" ]'
o=$(ap Explore "$RES");          chk "team: research on Explore denied (wants researcher)" 'denied "$o" && reason "$o" | grep -q "loop-engineer-researcher"'
o=$(ap loop-engineer-researcher "$RES"); chk "team: researcher allowed" '[ -z "$o" ]'
o=$(ap loop-engineer-researcher "$RES" haiku); chk "team: researcher with haiku allowed" '[ -z "$o" ]'
o=$(ap loop-engineer-researcher "$RES" opus);  chk "team: research asking for opus denied" 'denied "$o" && reason "$o" | grep -q "cheap role"'
o=$(ap loop-engineer-researcher "$RES" Fable); chk "team: research asking for fable denied (case-insensitive)" 'denied "$o"'
o=$(LOOP_ENGINEER_TEAM_ALLOW_EXPENSIVE=1 ap loop-engineer-researcher "$RES" opus); chk "team: expensive research allowed with the override" '[ -z "$o" ]'
o=$(ap loop-engineer-coder "$EXEC" opus); chk "team: coder may be given a stronger model for a hard slice" '[ -z "$o" ]'
o=$(ap loop-engineer-judge "$JUD");  chk "team: judge allowed" '[ -z "$o" ]'
o=$(ap Explore "$JUD");              chk "team: judge on Explore denied" 'denied "$o"'
o=$(ap loop-engineer-coder "$JUD");  chk "team: judge on the coder denied" 'denied "$o"'
o=$(ap loop-engineer-coder $'LOOP-ROLE: executor\nGOAL: x'); chk "team: headers still required (ALLOWED-FILES missing)" 'denied "$o" && reason "$o" | grep -q "ALLOWED-FILES"'
o=$(ap loop-engineer-coder "no header at all");            chk "team: LOOP-ROLE still required" 'denied "$o"'
chk "ledger records the agent type" 'grep -q "\"subagent_type\":\"loop-engineer-coder\"" "$T/.loop-engineer-agents.jsonl"'
o=$(jq -nc --arg cwd "$T" --arg pr "$EXEC" '{tool_name:"Agent",cwd:$cwd,agent_id:"a1",tool_input:{subagent_type:"loop-engineer-coder",prompt:$pr,description:"d"}}' | "$HK/loop-engineer-agent-pre.sh")
chk "nested spawn from inside an agent denied" 'denied "$o" && reason "$o" | grep -q "nested"'
o=$(LOOP_ENGINEER_TEAM_CODER=my-coder ap my-coder "$EXEC"); chk "team: coder type is overridable via env" '[ -z "$o" ]'

# usage guard
NOWE=$(date +%s)
usage() { printf '{"v":1,"updated_at":%s,"five_hour":{"used":%s,"resets_at":%s},"seven_day":{"used":%s,"resets_at":%s}}' "$1" "$2" "$3" "$4" "$5" > "$W/usage.json"; export LOOP_ENGINEER_USAGE_FILE="$W/usage.json"; }
usage "$NOWE" 96 $((NOWE+3600)) 40 $((NOWE+400000)); o=$(ap loop-engineer-coder "$EXEC")
chk "usage: 5h at 96% -> spawn denied with reset clock" 'denied "$o" && reason "$o" | grep -q "96% of the 5-hour" && reason "$o" | grep -q -E "[0-9]{2}:[0-9]{2}"'
usage "$NOWE" 80 $((NOWE+3600)) 40 $((NOWE+400000)); o=$(ap loop-engineer-coder "$EXEC"); chk "usage: 80% -> allowed" '[ -z "$o" ]'
usage "$NOWE" 94.9 $((NOWE+3600)) 40 $((NOWE+400000)); o=$(ap loop-engineer-coder "$EXEC"); chk "usage: 94.9% (just under) -> allowed" '[ -z "$o" ]'
usage "$NOWE" 95 $((NOWE+3600)) 40 $((NOWE+400000)); o=$(ap loop-engineer-coder "$EXEC"); chk "usage: exactly 95% -> denied" 'denied "$o"'
usage $((NOWE-3600)) 99 $((NOWE+3600)) 40 $((NOWE+400000)); o=$(ap loop-engineer-coder "$EXEC"); chk "usage: stale data (1h old) ignored" '[ -z "$o" ]'
usage "$NOWE" 99 $((NOWE-60)) 40 $((NOWE+400000)); o=$(ap loop-engineer-coder "$EXEC"); chk "usage: window already reset -> ignored" '[ -z "$o" ]'
usage "$NOWE" 10 $((NOWE+3600)) 99 $((NOWE+400000)); o=$(ap loop-engineer-coder "$EXEC"); chk "usage: weekly at 99% -> denied (weekly message)" 'denied "$o" && reason "$o" | grep -q "weekly"'
usage "$NOWE" 99 $((NOWE+3600)) 99 $((NOWE+400000)); o=$(LOOP_ENGINEER_USAGE_STOP=0 ap loop-engineer-coder "$EXEC"); chk "usage: STOP=0 disables the guard" '[ -z "$o" ]'
usage "$NOWE" 96 $((NOWE+3600)) 10 $((NOWE+400000)); o=$(LOOP_ENGINEER_USAGE_STOP=99 ap loop-engineer-coder "$EXEC"); chk "usage: custom threshold respected" '[ -z "$o" ]'
usage "$NOWE" 99 $((NOWE+3600)) 10 $((NOWE+400000)); o=$(ap loop-engineer-researcher "$RES"); chk "usage: guard also stops research agents" 'denied "$o"'
echo 'garbage' > "$W/usage.json"; o=$(ap loop-engineer-coder "$EXEC"); chk "usage: unreadable file -> allowed (fail open)" '[ -z "$o" ]'
printf '{"updated_at":%s,"five_hour":{"used":99}}' "$NOWE" > "$W/usage.json"; o=$(ap loop-engineer-coder "$EXEC"); chk "usage: no reset time, over threshold -> denied" 'denied "$o"'
printf '{"updated_at":%s,"seven_day":{"used":20}}' "$NOWE" > "$W/usage.json"; o=$(ap loop-engineer-coder "$EXEC"); chk "usage: only one window present -> fine" '[ -z "$o" ]'
export LOOP_ENGINEER_USAGE_FILE="$W/no-usage.json"
o=$(LOOP_ENGINEER_ENFORCE=0 ap general-purpose "no header"); chk "kill switch still bypasses everything" '[ -z "$o" ]'

# team rules survive compaction/resume
cp "$LE/team.md" "$W/skill/team.md"
echo "{\"task\":\"t\",\"iteration\":1,\"team\":true,\"skill_version\":\"$VER\"}" > "$T/.loop-engineer-state.json"
j=$(echo '{"cwd":"'"$T"'","source":"compact"}' | "$HK/loop-engineer-recover.sh")
chk "recover: injects team rules when team is on" 'printf "%s" "$j" | jq -r .hookSpecificOutput.additionalContext | grep -q "TEAM MODE is ON" && printf "%s" "$j" | jq -r .hookSpecificOutput.additionalContext | grep -q "Orchestrator"'
chk "recover: user-visible line mentions team mode" 'printf "%s" "$j" | jq -r .systemMessage | grep -q "team mode"'
rm -f "$TMPDIR"/loop-engineer-nudge-*
j=$(echo '{"cwd":"'"$T"'","hook_event_name":"UserPromptSubmit"}' | "$HK/loop-engineer-nudge.sh")
chk "nudge: mentions team mode" 'printf "%s" "$j" | jq -r .hookSpecificOutput.additionalContext | grep -q "TEAM MODE is on"'
pc=$(echo '{"cwd":"'"$T"'"}' | "$HK/loop-engineer-precompact.sh"); chk "precompact: mentions team mode" 'printf "%s" "$pc" | grep -q "TEAM MODE on"'
echo "{\"task\":\"t\",\"iteration\":1,\"skill_version\":\"$VER\"}" > "$T/.loop-engineer-state.json"
j=$(echo '{"cwd":"'"$T"'","source":"compact"}' | "$HK/loop-engineer-recover.sh")
chk "recover: no team text when team is off" '! printf "%s" "$j" | jq -r .hookSpecificOutput.additionalContext | grep -q "TEAM MODE is ON"'

# agent definitions
for a in coder researcher judge; do
  f="$LE/agents/loop-engineer-$a.md"
  chk "agent $a: frontmatter name matches file" 'head -1 "$f" | grep -q "^---$" && grep -q "^name: loop-engineer-'"$a"'$" "$f"'
  chk "agent $a: has description + a model alias" 'grep -q "^description: .\{40,\}" "$f" && grep -q -E "^model: (sonnet|haiku|opus)$" "$f"'
  chk "agent $a: never used proactively (stated in description)" 'grep "^description:" "$f" | grep -q -i "never use proactively"'
done
chk "coder: sonnet, effort high, cannot spawn agents"  'grep -q "^model: sonnet$" "$LE/agents/loop-engineer-coder.md" && grep -q "^effort: high$" "$LE/agents/loop-engineer-coder.md" && grep -q "^disallowedTools: Agent$" "$LE/agents/loop-engineer-coder.md"'
chk "researcher: haiku, read-only tools only"          'grep -q "^model: haiku$" "$LE/agents/loop-engineer-researcher.md" && grep "^tools:" "$LE/agents/loop-engineer-researcher.md" | grep -v -q -E "Edit|Write|Bash|NotebookEdit|Agent"'
chk "judge: opus high, read-only tools only"           'grep -q "^model: opus$" "$LE/agents/loop-engineer-judge.md" && grep -q "^effort: high$" "$LE/agents/loop-engineer-judge.md" && grep "^tools:" "$LE/agents/loop-engineer-judge.md" | grep -v -q -E "Edit|Write|Bash|NotebookEdit|Agent"'
chk "SKILL.md points to team.md + digest line"         'grep -q "read \`~/.claude/skills/loop-engineer/team.md\`" "$LE/SKILL.md" 2>/dev/null || grep -q "skills/loop-engineer/team.md" "$LE/SKILL.md"; grep -q "^- team mode: on automatically for 3+ slices still to do" "$LE/SKILL.md"'
chk "auto team: conditions written in team.md"      'grep -q "3 or more slices" "$LE/team.md" && grep -q "test -f ~/.claude/agents/loop-engineer-coder.md" "$LE/team.md" && grep -q "85 or more" "$LE/team.md" && grep -q "solo" "$LE/team.md"'
chk "auto team: SKILL.md says on automatically + solo opt-out + decided after the plan" 'grep -q "automatically\*\* when a big task has 3 or more slices still to do" "$LE/SKILL.md" && grep -q "\"solo\"" "$LE/SKILL.md" && grep -q "then decide team mode" "$LE/SKILL.md"'
chk "auto team: re-evaluated at a slice boundary for running loops" 'grep -q "slice boundary" "$LE/team.md" && grep -q "slice boundary" "$LE/SKILL.md" && grep -q "never mid-slice" "$LE/SKILL.md"'
chk "auto team: counts slices still to do, never overrides solo" 'grep -q "still to do" "$LE/team.md" && grep -q "never overridden" "$LE/team.md" && grep -q "never override an explicit" "$LE/SKILL.md"'
chk "auto team: small plans stay solo (stated)"    'grep -q "1-2 slices" "$LE/team.md" && grep -q "1-2 slices" "$LE/SKILL.md"'
chk "auto team: Thai opt-out phrase present"       'grep -q "ทำเอง" "$LE/team.md"'
chk "team.md covers: roles, never-delegate, brief, usage guard" 'grep -q "## The team" "$LE/team.md" && grep -q "never delegate" "$LE/team.md" && grep -q "## Briefing" "$LE/team.md" && grep -q "## Usage guard" "$LE/team.md"'
chk "manifest: agents install-only, team.md auto"      'jq -e "[.skills[\"loop-engineer\"].files[] | select(.path|startswith(\"agents/\")) | .auto] | (length==3 and all(.==false))" "$HERE/manifest.json" >/dev/null && jq -e ".skills[\"loop-engineer\"].files[] | select(.path==\"team.md\") | .auto" "$HERE/manifest.json" >/dev/null'

# install: agents land in ~/.claude/agents (and skill dir), differing copy is backed up, foreign agents untouched
CH2="$W/claude2"; mkdir -p "$CH2/agents"; echo "mine" > "$CH2/agents/my-own-agent.md"
echo "old edited coder" > "$CH2/agents/loop-engineer-coder.md"
CLAUDE_HOME="$CH2" "$LE/install.sh" >/dev/null
chk "install: 3 agents installed"                'for a in coder researcher judge; do cmp -s "$LE/agents/loop-engineer-$a.md" "$CH2/agents/loop-engineer-$a.md" || exit 1; done'
chk "install: agent copies also in skill dir"    '[ "$(ls "$CH2/skills/loop-engineer/agents" | wc -l | tr -d " ")" = 3 ]'
chk "install: team.md installed"                 'cmp -s "$LE/team.md" "$CH2/skills/loop-engineer/team.md"'
chk "install: differing coder backed up"         'grep -q "old edited coder" "$CH2"/.skills-install-backup/agents/loop-engineer-coder.md.*'
chk "install: foreign agent untouched"           '[ "$(cat "$CH2/agents/my-own-agent.md")" = mine ]'
CLAUDE_HOME="$CH2" "$LE/install.sh" >/dev/null
chk "install: second run makes no new backup"    '[ "$(ls "$CH2/.skills-install-backup/agents" | wc -l | tr -d " ")" = 1 ]'

echo; echo "passed $PASS, failed $FAIL"; [ "$FAIL" = 0 ]
