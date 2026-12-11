# Changelog

## 0.6.0
- HOOKS + AGENTS CHANGED — re-run the repo's `install.sh` (updates agent-pre/recover/nudge/precompact and installs three agent definitions into `~/.claude/agents/`; any differing existing copy is backed up to `~/.claude/.skills-install-backup/agents/`). The SKILL.md and team.md parts auto-update; the agent files never do (they set tool permissions).
- Team mode: turns on automatically when the slice plan of a big task has 3 or more slices (only if the agents are installed, plan usage is under 85%, and the user has not said "solo"), or on request (`/loop-engineer team <task>`, "use the dev team"). This session orchestrates and cheaper models do the bulk work through three agent types: `loop-engineer-coder` (Sonnet, effort high, edits only inside ALLOWED-FILES), `loop-engineer-researcher` (Haiku, read-only), `loop-engineer-judge` (Opus, effort high, read-only). The playbook (when delegating pays, what is never delegated, brief template, parallel slices, verification, usage guard) is in the new `team.md`, loaded only when team mode is on and re-injected after compaction/resume.
- Enforced by hooks while `team: true`: each LOOP-ROLE must use its own agent type (which carries the model), research may not request opus/fable (`LOOP_ENGINEER_TEAM_ALLOW_EXPENSIVE=1` lifts it).
- Usage guard (any loop): new agents are refused when the plan's 5-hour or weekly usage is at or over 95% (`LOOP_ENGINEER_USAGE_STOP`, `0` disables), read from `~/.claude/usage-cache.json` (written by the Enso usage bar or its statusline script) when it is less than 30 minutes old. The refusal tells the orchestrator to checkpoint and stop until the reset time.

## 0.5.0
- HOOKS CHANGED — re-run the repo's `install.sh` (adds `loop-engineer-journal.sh` on PostToolUse Write|Edit|MultiEdit|NotebookEdit, `loop-engineer-cutoff.sh` on StopFailure, and the shared helper `loop-engineer-ctx.sh`; recover/nudge/precompact are updated). The SKILL.md part auto-updates.
- Slices: new "Big work" section. A big task (several separable deliverables; the user may call them sprints, phases, milestones, steps) is planned once into slices (memory `## Slice plan`, state `slices` / `current_slice` / `plan_source`), each slice runs as its own loop (3 iterations each, done only when its criteria + the full suite pass), independent slices may go to parallel executor agents under the Delegation rules, and an overall check closes the run. Recover/nudge/precompact now show which slice is current. "Slice" is used on purpose: sprint/phase/stage collide with domain words (billing periods, release names, staging) and with the state file's own `phase` field.
- Resuming a big task that has no slice plan on disk (begun before 0.5.0, driven in plain chat, or its loop already finished with slices remaining): rebuild the plan from an EXPLICIT source only (state, the run-log line, a path in Goal, a plan/roadmap/changelog file, project memory, last resort the plan text inside the session transcript). A bare "sprint"/"phase" word is not a plan. Slices are judged by evidence (commit/files + re-run checks), not by plan order; re-scopes are recorded. Nothing found -> say so and ask one question.
- Run log: a big task's line now carries `plan_source` + the slice list with statuses so the plan outlives the deleted state/memory files, a later invoke continues the remaining slices instead of treating it as a repeat, and the last line is rewritten if the outcome changes after it was written (e.g. a push done later).
- Usage/token limit protection: a journal hook records every file written during a loop; a StopFailure hook leaves `.loop-engineer-cutoff` when a turn dies from an API/usage error. The next SessionStart / prompt reports "files written after the last checkpoint" and the cutoff, so the in-flight step is treated as unfinished. `verify-diff.sh clean` removes both files.
- Rules text cap for stale-rules injection raised 24000 -> 32000 bytes.

## 0.4.1
- SKILL.md only (auto-updates; no hook change): new "When the task itself is ambiguous" rule. Before iteration 1, if the task supports materially different readings that nothing in the conversation/repo/run log settles and a wrong guess is costly, ask ONE question with a recommended answer; otherwise infer, record "assumed: X", and go. Headless runs take the most conservative reading; mid-loop forks are decided and recorded unless irreversible. Rules digest gets a matching line.

## 0.4.0
- HOOKS CHANGED — re-run the repo's `install.sh`: skill self-update moved out of the loop-engineer hooks into a generic, separate `claude-skills-sync` hook (updates every skill installed from this repo, not just loop-engineer). `loop-engineer-update.sh` is removed; the recover/nudge hooks now only handle loop recovery and stale-rules detection (via `skill_version`).

## 0.3.0
- HOOKS CHANGED — re-run `install.sh` (adds 4 hooks: PreToolUse/PostToolUse on `Agent`, `SubagentStop`, `Stop`): Delegation rules are now enforced mechanically while a loop is active. Spawns are denied unless the prompt has the LOOP-ROLE/ALLOWED-FILES/GUARDRAILS (executor) or CRITERIA/ARTIFACTS (judge) headers; judge/research must use a read-only agent type; no nested agents; cap 5 per iteration; executor needs a snapshot.
- After an executor agent returns, the hook runs `verify-diff.sh check` itself and reports; every spawn/result is logged to `.loop-engineer-agents.jsonl` (shown after recovery); the Stop hook blocks finishing while a VIOLATION marker exists (guarded by `stop_hook_active`).
- Stop hook re-runs the check live (a stale marker never blocks), blocks at most `LOOP_ENGINEER_MAX_STOP_BLOCKS` (default 3) times, then lets the turn end with a user-visible warning. `LOOP_ENGINEER_DEBUG_LOG=<file>` makes the Pre/Post/Stop hooks log their decisions.
- Kill switch: `LOOP_ENGINEER_ENFORCE=0`. Tunables: `LOOP_ENGINEER_MAX_AGENTS`, `LOOP_ENGINEER_READONLY_AGENTS`.
- verify-diff.sh writes/clears `.loop-engineer-violation`.

## 0.2.5
- SKILL.md: new "Delegation (subagents)" section — default is no subagents; when worth it, executor-side and judge-side rules, never trust agent reports, record pending/returned agents in state/memory so compaction cannot lose them. Rules digest gets a matching line.
- New `verify-diff.sh` (snapshot / check / clean): deterministic diff vs a snapshot, flags out-of-scope changes and deleted/modified tests. Works in git and non-git dirs. NOT auto-updated and not a hook change — re-run `install.sh` to get it; SKILL.md falls back to `git diff --stat` if it is missing.

## 0.2.4
- HOOKS CHANGED — re-run `install.sh`: when the skill was updated or a loop's `skill_version` is stale, hooks inject the full current rules text (SKILL.md minus frontmatter, ~14 KB) with a "replaces any earlier copy" header, instead of only asking the model to re-read the file. SessionStart does it every time it fires; the prompt hook does it once per installed version per project. Only while a loop is in progress (no loop = no extra tokens).

## 0.2.3
- HOOKS CHANGED — re-run `install.sh`: state file records `skill_version`; SessionStart/prompt hooks compare it with the installed version and, if the skill was updated mid-loop, tell the model to refresh the Rules digest in the memory file and continue (no restart).
- SKILL.md: documents `skill_version` and the `[loop-engineer rules changed]` handling.

## 0.2.2
- HOOKS CHANGED — re-run `install.sh`: updates and loop recoveries now show a one-line user-visible `systemMessage`; each applied update is appended to `~/.claude/skills/loop-engineer/update.log`.

## 0.2.1
- HOOKS CHANGED — re-run `install.sh` (hook scripts are never auto-updated): the UserPromptSubmit hook now also runs the self-update check (throttled to once per 6h), so long-lived sessions get updates without a restart.
- Update stamp is touched before fetching, so an offline check cannot slow every prompt; update notice only asks for a SKILL.md re-read when a loop is in progress.

## 0.2.0
- Memory on disk: new `.loop-engineer-memory.md` (rules digest, goal, done, decisions, failed attempts, next); state gains `phase`, `step`, `evaluator`, `updated_at`.
- Checkpoint after every meaningful step (not only at iteration end); re-anchor rule at each iteration and after compaction.
- Removed the wrong claim that long conversations "need nothing extra".
- Run-log check skipped when a state file for the same task exists (continuation is not a repeat).
- Hooks (installed via install.sh, NOT auto-updated): SessionStart recover + self-update, PreCompact instructions, UserPromptSubmit nudge.
- Self-update of skill text (SKILL.md, VERSION, CHANGELOG.md) from GitHub, sha256-verified, throttled to once per 6h, kill-switch `LOOP_ENGINEER_NO_UPDATE=1`.

## 0.1.0
- Baseline: do-check-redo loop, mixed evaluator, guardrails, state file, run log.
