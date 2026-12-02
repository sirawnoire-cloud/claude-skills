#!/usr/bin/env bash
# Tests for tools/claude-skills-update.sh + claude-skills-sync.sh (ETag, cooldown, "latest" message).
# Everything runs against a throwaway fake repo on 127.0.0.1 and a throwaway HOME-like dir; nothing real is touched.
set -u
HERE=$(cd "$(dirname "$0")/.." && pwd)
W=$(mktemp -d); PASS=0; FAIL=0; PORT=${PORT:-18765}
ok()  { PASS=$((PASS+1)); echo "ok   $1"; }
bad() { FAIL=$((FAIL+1)); echo "FAIL $1"; }
chk() { if eval "$2"; then ok "$1"; else bad "$1  [$2]"; fi; }

R="$W/repo"; SK="$W/skills"; ST="$W/state"; REQ="$W/req.log"
mkdir -p "$R/tools" "$R/demo" "$SK/demo" "$ST"
cp "$HERE/tools/release.sh" "$R/tools/"
mkpub() { # version
  echo "# demo v$1" > "$R/demo/SKILL.md"; echo "$1" > "$R/demo/VERSION"; echo "- $1 change" > "$R/demo/CHANGELOG.md"
  (cd "$R" && bash tools/release.sh >/dev/null)
}
mkpub 1.0.0
cp "$R/demo/"* "$SK/demo/"
python3 "$HERE/tests/etag_server.py" "$R" "$PORT" "$REQ" & SRV=$!
trap 'kill $SRV 2>/dev/null; rm -rf "$W"' EXIT
sleep 0.7
export CLAUDE_SKILLS_DIR="$SK" CLAUDE_SKILLS_STATE="$ST" CLAUDE_SKILLS_REPO_RAW="http://127.0.0.1:$PORT"
UPD="$HERE/tools/claude-skills-update.sh"; SYNC="$HERE/tools/claude-skills-sync.sh"
reset_cd() { rm -f "$ST/last-check"; }          # simulate the cooldown having passed

# 1. first check: 200, no update needed -> "latest" line
out=$("$UPD"); chk "first check prints latest line" '[ "$out" = "[claude-skills latest] demo v1.0.0" ]'
chk "first check was a 200 (curl sends an empty If-None-Match, harmless)"                 'grep -q "^200 /manifest.json" "$REQ"'
chk "etag + cache stored"                   '[ -s "$ST/manifest.etag" ] && [ -s "$ST/manifest.cache" ]'

# 2. inside the cooldown: no network, no output
: > "$REQ"; out=$("$UPD"); chk "cooldown: silent" '[ -z "$out" ]'; chk "cooldown: zero requests" '[ ! -s "$REQ" ]'

# 3. cooldown over, unchanged repo: 304 + latest line
reset_cd; : > "$REQ"; out=$("$UPD")
chk "unchanged: 304 sent with If-None-Match" 'grep -q "^304 /manifest.json INM" "$REQ"'
chk "unchanged: only the manifest was requested" '[ "$(wc -l < "$REQ" | tr -d " ")" = 1 ]'
chk "unchanged: latest line again"           '[ "$out" = "[claude-skills latest] demo v1.0.0" ]'

# 4. new version published: 200, files fetched, updated, backup, no latest line for demo
mkpub 1.1.0; reset_cd; out=$("$UPD")
chk "update notice printed"      'printf "%s" "$out" | grep -q "^\[claude-skills updated\] demo v1.0.0 -> v1.1.0"'
chk "skill replaced on disk"     '[ "$(cat "$SK/demo/VERSION")" = 1.1.0 ] && grep -q "v1.1.0" "$SK/demo/SKILL.md"'
chk "backup kept"                '[ -f "$SK/demo/.bak-1.0.0/SKILL.md" ]'
chk "no latest line for updated skill" '! printf "%s" "$out" | grep -q "claude-skills latest"'
chk "update.log written"         'grep -q "updated demo 1.0.0 -> 1.1.0" "$ST/update.log"'
chk "etag changed after publish" 'grep -q "^200 /manifest.json" "$REQ"'

# 5. back to current: 304, latest
reset_cd; out=$("$UPD"); chk "after update: latest 1.1.0" '[ "$out" = "[claude-skills latest] demo v1.1.0" ]'

# 6. corrupted cache + 304 -> self-heals (drops cache, silent this round, next round refetches)
reset_cd; echo "garbage" > "$ST/manifest.cache"; out=$("$UPD"); chk "corrupt cache: no crash, no output" '[ -z "$out" ]'
chk "corrupt cache removed" '[ ! -e "$ST/manifest.cache" ]'
reset_cd; out=$("$UPD"); chk "recovers with fresh fetch" '[ "$out" = "[claude-skills latest] demo v1.1.0" ]'

# 7. cache deleted while etag exists -> plain refetch, not a blind 304
reset_cd; rm -f "$ST/manifest.cache"; : > "$REQ"; out=$("$UPD")
chk "missing cache: full 200 refetch, not a blind 304" 'grep -q "^200 /manifest.json" "$REQ"'

# 8. server unreachable: silent, stamp still honoured
kill $SRV 2>/dev/null; sleep 0.3; reset_cd; out=$("$UPD"); chk "offline: silent" '[ -z "$out" ]'
python3 "$HERE/tests/etag_server.py" "$R" "$PORT" "$REQ" & SRV=$!; sleep 0.7

# 9. tampered manifest sha: update refused, skill untouched
mkpub 1.2.0; echo "# evil" > "$R/demo/SKILL.md"; reset_cd; out=$("$UPD")
chk "sha mismatch refused"   '[ "$(cat "$SK/demo/VERSION")" = 1.1.0 ]'
chk "no update notice on mismatch" '! printf "%s" "$out" | grep -q "claude-skills updated"'
mkpub 1.2.0; rm -f "$ST/fails"

# 10. kill switches + quiet
reset_cd; out=$(CLAUDE_SKILLS_NO_UPDATE=1 "$UPD"); chk "kill switch silent" '[ -z "$out" ]'
reset_cd; out=$(CLAUDE_SKILLS_QUIET=1 "$UPD"); chk "QUIET still updates" '[ "$(cat "$SK/demo/VERSION")" = 1.2.0 ]'
reset_cd; out=$(CLAUDE_SKILLS_QUIET=1 "$UPD"); chk "QUIET hides latest line" '[ -z "$out" ]'

# 11. symlinked skill never touched
mkpub 1.3.0; mkdir -p "$W/third"; cp "$R/demo/"* "$W/third/"; echo 0.0.1 > "$W/third/VERSION"
rm -rf "$SK/demo"; ln -s "$W/third" "$SK/demo"; reset_cd; "$UPD" >/dev/null
chk "symlinked skill untouched" '[ "$(cat "$W/third/VERSION")" = 0.0.1 ]'
rm -f "$SK/demo"; mkdir "$SK/demo"; echo 1.2.0 > "$SK/demo/VERSION"; echo "# demo v1.2.0" > "$SK/demo/SKILL.md"

# 12. sync wrapper JSON shapes
reset_cd; j=$(echo '{"hook_event_name":"UserPromptSubmit"}' | "$SYNC")
chk "wrapper: update -> additionalContext + systemMessage" 'printf "%s" "$j" | jq -e ".hookSpecificOutput.additionalContext and (.systemMessage|test(\"updated: demo\"))" >/dev/null'
reset_cd; j=$(echo '{"hook_event_name":"UserPromptSubmit"}' | "$SYNC")
chk "wrapper: latest -> systemMessage only" 'printf "%s" "$j" | jq -e "(.hookSpecificOutput == null) and (.systemMessage|test(\"already latest .*demo v1.3.0.* skipped update\"))" >/dev/null'
j=$(echo '{"hook_event_name":"UserPromptSubmit"}' | "$SYNC"); chk "wrapper: cooldown -> no output" '[ -z "$j" ]'

echo; echo "passed $PASS, failed $FAIL"; [ "$FAIL" = 0 ]
