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

echo; echo "passed $PASS, failed $FAIL"; [ "$FAIL" = 0 ]
