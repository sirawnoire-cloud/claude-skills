# Team mode: this session orchestrates, other models do the bulk work

Read this when team mode is on (state `team: true`, set automatically for a plan of 3+ slices or on request). It is re-injected after compaction and on resume.

## The team

| Role | Who | Model | Does | Can't |
|---|---|---|---|---|
| Orchestrator | **this session** | whatever the user picked (ideally the strongest, e.g. Opus, high effort) | plans, slices, writes briefs, integrates, verifies, owns memory/state, makes every design decision | — |
| Coder | agent type `loop-engineer-coder` | Sonnet, effort high | one bounded implementation job inside ALLOWED-FILES | files outside the list, git history, spawning agents |
| Researcher | agent type `loop-engineer-researcher` | Haiku | read-only: find code, read docs, gather facts | edit, run commands |
| Judge | agent type `loop-engineer-judge` | Opus, effort high | read-only independent review against fixed criteria | run code, add criteria |

The model and effort live in the agent definitions (installed in `~/.claude/agents/` by the repo's `install.sh`). To change a role's model, edit that file. For a single call you may pass `model` (alias) / `effort` on the Agent tool, but hooks refuse an expensive model (`opus`, `fable`) for research unless `LOOP_ENGINEER_TEAM_ALLOW_EXPENSIVE=1`.

If an agent type is "not found", the agents are not installed: tell the user to re-run `install.sh`, then do the work inline for now.

## Turning it on

Decided right after the slice plan is written, and again at a **slice boundary** (between two slices) for a loop whose state has no `team` key yet: a loop that started before team mode existed, was resumed, or was migrated from plain chat. Never mid-slice: the slice in flight finishes the way it started. An explicit `"team": false` is the user's decision and is never overridden. Team mode is ON when either holds:

1. **The user asked for it**: `/loop-engineer team <task>`, "use the dev team", "let Sonnet write it".
2. **Automatically**: **3 or more slices are still to do** (done slices do not count), and all of these are true:
   - the agent files are installed: `test -f ~/.claude/agents/loop-engineer-coder.md` (if not, stay solo and say once: "team agents are not installed; re-run install.sh");
   - plan usage is not tight: skip auto-on when `~/.claude/usage-cache.json` is fresh (under 30 minutes old) and `five_hour.used` is 85 or more (no file = fine);
   - the user has not opted out: "solo", "no team", "without agents", "ทำเอง", "ไม่ต้องใช้ทีม" anywhere in the request or later.

A single-deliverable task, or 1-2 slices still to do, stays solo (the user can still ask for the team explicitly).

When it turns on: set `"team": true` in the state file, add the digest line to memory, and announce it in one line with the plan, e.g. "Team mode ON (automatic, 5 slices): me (Opus) orchestrating, coder=Sonnet, researcher=Haiku, judge=Opus on demand. Say 'solo' to switch it off." If the session model is not the strongest one, add that once and carry on.

When the user says "solo" (or equivalent) at any time: set `"team": false`, note it in `Decisions`, finish the loop yourself. The hooks then stop enforcing the roles.

Turning it on does not mean every slice goes to an agent: each slice is still triaged ("When delegating pays"). A trivial or design-heavy slice is done by you.

## When delegating pays, and when it does not

Pays: independent slices, bulk or repetitive edits, reading many files or docs, anything where only a summary should come back, an independent review of qualitative criteria.
Does not pay: a change touching fewer than ~3 files, tightly coupled edits that must be designed together, anything needing your judgment about design or trade-offs, work you could finish in 2-3 tool calls. Then do it yourself and say so in one line. Team mode is a tool, not a ritual.

## What you never delegate

Design decisions, the slice plan, the final verification (full test suite, `verify-diff.sh check`), writing memory/state, and the decision to stop or continue.

## Briefing (the brief is the only thing the agent sees)

Header lines first (hooks check them; see Delegation in SKILL.md), then:

```
LOOP-ROLE: executor
ALLOWED-FILES: src/api/*.py, tests/api/*
GUARDRAILS: no-delete-tests, no-hardcode, no-mock-target, no-narrow-criteria

GOAL: <one sentence, what exists when this is done>
CONTEXT: <paths to read first; relevant decisions already made; constraints; what NOT to touch>
STEPS: <the approach you chose, if it matters; otherwise "your call inside the files above">
DONE WHEN: <checkable: commands to run and the result that means pass>
RETURN: files changed; command output tails; what you did not verify; assumptions
```

Give the work and the criteria, never your conclusion. Include the failure details when re-briefing after a miss, not just "try again".

## Running the team

- Plan first (slices, see "Big work"). One coder per slice. Slices with no dependency and disjoint ALLOWED-FILES go in the same message, in parallel, at most 5 agents per iteration.
- Take `verify-diff.sh snapshot` before the first executor agent.
- Research before coding when the coder would otherwise guess: send the researcher first, put its findings in the coder's CONTEXT.
- An agent's report is a claim. When it returns: write the result into memory first, run `verify-diff.sh check`, read the diff, run the checks yourself. A wrong or partial result: re-brief once with specifics; if it misses again, do it yourself.
- Use the judge only for qualitative criteria. Rule-based checks always run in this session.

## Usage guard

Agents burn the same plan usage as you. If `~/.claude/usage-cache.json` exists (written by the Enso usage bar or the statusline script) and is fresh:
- 5-hour window at 85% or more: no new fan-out; go serial or finish the slice yourself.
- A hook refuses new agent spawns at 95% (`LOOP_ENGINEER_USAGE_STOP`, `0` disables). When refused: checkpoint memory + state, tell the user the window resets at the time shown, and stop cleanly. The loop resumes from disk afterwards.

## Record keeping

Per agent: what it was asked, model/role, what it returned, what you verified, in memory (`Done` / `Decisions`) as the result arrives. The hooks also keep the ledger `.loop-engineer-agents.jsonl`.
