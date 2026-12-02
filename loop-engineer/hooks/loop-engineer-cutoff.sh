#!/usr/bin/env bash
# loop-engineer StopFailure hook: the turn ended because of an API error (rate/usage limit, billing, server error,
# max output tokens...). Claude Code discards a StopFailure hook's output, so this only leaves a marker on disk:
# .loop-engineer-cutoff. The recover (SessionStart) and nudge (UserPromptSubmit) hooks report it once, then delete it,
# so the next turn knows the previous one was cut off and the in-flight step is unfinished.
# The input schema is not fully documented, so field names are read defensively.
set -u
command -v jq >/dev/null 2>&1 || exit 0
INPUT=$(cat 2>/dev/null || true)
CWD=$(printf '%s' "$INPUT" | jq -r '.cwd // empty' 2>/dev/null)
CWD=${CWD:-${CLAUDE_PROJECT_DIR:-$PWD}}
[ -f "$CWD/.loop-engineer-state.json" ] || exit 0
CAUSE=$(printf '%s' "$INPUT" | jq -r '(.error // .error_type // .matcher // .reason // .stop_reason // "unknown") | tostring | .[0:80]' 2>/dev/null)
jq -n --arg ts "$(date '+%Y-%m-%dT%H:%M:%S%z')" --arg cause "${CAUSE:-unknown}" '{ts:$ts,cause:$cause}' > "$CWD/.loop-engineer-cutoff" 2>/dev/null || true
exit 0
