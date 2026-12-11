# Team mode: this session orchestrates, other models do the bulk work

Read this when team mode is on (state `team: true`). It is re-injected after compaction and on resume.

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

Opt-in per run, because every agent spends plan usage on top of yours. On when the user asks (e.g. `/loop-engineer team <task>`, "use the dev team", "let Sonnet write it"). Then set `"team": true` in `.loop-engineer-state.json`, add the digest line to memory, and state the team in one line, e.g. "Team: me (Opus) orchestrating, coder=Sonnet, researcher=Haiku, judge=Opus on demand."

If the session model is not the strongest one, say so once and carry on.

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
