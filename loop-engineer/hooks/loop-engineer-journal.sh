#!/usr/bin/env bash
# loop-engineer PostToolUse hook (Write|Edit|MultiEdit|NotebookEdit).
# While a loop is active, append "<epoch>\t<tool>\t<relative path>" to .loop-engineer-journal.tsv.
# Purpose: if the session dies mid-step (usage limit, crash, closed lid) before the model checkpointed,
# the recovery hook can still say exactly which files were touched after the last checkpoint.
# Mechanical and model-independent. Silent: never prints, never blocks.
set -u
command -v jq >/dev/null 2>&1 || exit 0
INPUT=$(cat 2>/dev/null || true)
CWD=$(printf '%s' "$INPUT" | jq -r '.cwd // empty' 2>/dev/null)
CWD=${CWD:-${CLAUDE_PROJECT_DIR:-$PWD}}
[ -f "$CWD/.loop-engineer-state.json" ] || exit 0
TOOL=$(printf '%s' "$INPUT" | jq -r '.tool_name // "?"' 2>/dev/null)
F=$(printf '%s' "$INPUT" | jq -r '.tool_input.file_path // .tool_input.notebook_path // empty' 2>/dev/null)
[ -n "$F" ] || exit 0
case "$(basename "$F")" in .loop-engineer-*) exit 0 ;; esac
REL="${F#"$CWD"/}"
case "$REL" in *$'\t'*|*$'\n'*) exit 0 ;; esac
J="$CWD/.loop-engineer-journal.tsv"
printf '%s\t%s\t%s\n' "$(date +%s)" "$TOOL" "$REL" >> "$J" 2>/dev/null || exit 0
N=$(wc -l < "$J" 2>/dev/null | tr -d ' ')
case "$N" in ''|*[!0-9]*) exit 0 ;; esac
if [ "$N" -gt 400 ]; then tail -n 200 "$J" > "$J.tmp" 2>/dev/null && mv "$J.tmp" "$J"; fi
exit 0
