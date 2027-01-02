# claude-skills

Personal Claude Code skills, versioned here and kept up to date on every machine by a small sync hook.

| Skill | What it does |
| --- | --- |
| [loop-engineer](loop-engineer/) | Do-check-redo loop until a task passes. Survives compaction/idle via on-disk memory + hooks; enforces its delegation rules mechanically. Optional **team mode**: your session orchestrates, a Sonnet coder / Haiku researcher / Opus judge do the bulk work. |
| [ui-craft](ui-craft/) | Builds web UI that is distinctive, fluidly responsive and alive by default, then verifies it in a real browser (`scripts/preflight.sh`). |
| [blender-craft](blender-craft/) | Makes 3D for games in Blender (characters, monsters, items, props, maps), moves it and gives it effects, rung by rung with a gate at each; turns plain words into technical fixes and measures a model from 8 sides (`scripts/check.sh`) and effects from the game's own pictures (`scripts/fx.sh`) and whole maps (`scripts/scene.sh`), writes effects for Effekseer (`scripts/efk.sh`), before the user sees it. |
| [skill-smith](skill-smith/) | Design, write, test and install a Claude Code skill from a plain-language idea (+ validation hook). |
| [ea-builder](ea-builder/) | Build a MetaTrader 5 Expert Advisor for XAUUSD from a plain-language idea. |
| [claude-handoff](claude-handoff/) | Hand the current conversation off to a fresh background agent. |
| [wayfinder](wayfinder/) | Plan a huge chunk of work as a shared map of investigation tickets. |

## Extras (not skills, not auto-updated)

| Extra | What it is |
| --- | --- |
| [plan-thai-gate](extras/plan-thai-gate/) | `ExitPlanMode` hook for the pordee plugin: blocks plans that aren't terse Thai. Executable code, so it is installed manually and never touched by the sync hook. |

## Install

```
git clone https://github.com/sirawnoire-cloud/claude-skills && cd claude-skills
./install.sh --dry-run     # shows exactly what would change
./install.sh               # all skills; or: ./install.sh ui-craft loop-engineer
```

Needs `jq` and `rsync`. Symlinked skills and skills that carry their own `.git` are skipped; an existing,
different copy is backed up to `~/.claude/.skills-install-backup/` first; `settings.json` is backed up and
only this repo's hook entries are replaced. Re-running is idempotent. Open a new session afterwards so the
hooks load.

## Self-update (what the sync hook does)

`claude-skills-sync` runs on SessionStart and on every prompt, with a 5-minute cooldown between real checks
(`raw.githubusercontent.com` caches for about 5 minutes anyway, so a push shows up within ~5-10 minutes of
your next prompt):

1. fetches `manifest.json` with a conditional request (ETag): if it has not changed GitHub answers
   `304 Not Modified` with no body and the cached copy is used;
2. for each skill that is a real directory in `~/.claude/skills`, has a `VERSION` file (the opt-in) and is
   behind the manifest, downloads the files marked `auto`, checks their sha256, and replaces them
   atomically (backup in `<skill>/.bak-<oldversion>/`);
3. shows a one-line message (`claude-skills updated: ui-craft v2.0.0 -> v2.0.1`) and tells the model to
   re-read the skill if it is in use; every update is logged to `~/.claude/.claude-skills-sync/update.log`.
   When a real check finds everything current it shows `claude-skills: already latest (loop-engineer v0.6.0, ...)
   - skipped update` to you only (the model's context is untouched). Inside the cooldown, offline, or on any
   failure it prints nothing.

**Only text is auto-updated** (`*.md`, `VERSION`). Scripts, hooks and data files are never replaced
automatically (that would be remote code execution from this repo); when they changed, the notice tells you
to `git pull && ./install.sh`. Never touched: symlinked skills, skills without `VERSION`, anything not in the
manifest. Never downgrades. Kill switch: `CLAUDE_SKILLS_NO_UPDATE=1`; hide the "already latest" line with `CLAUDE_SKILLS_QUIET=1`;
cooldown in seconds: `CLAUDE_SKILLS_UPDATE_INTERVAL` (default 300).

Trust model: integrity is checked against a manifest from the same repo, so anyone who can push here can
change what the skills tell your model to do. Protect the account (2FA), and consider the repo's contents
as instructions you have reviewed.

## Tests

`bash tests/updater-test.sh` (ETag/cooldown/verification, against a throwaway local server) and
`bash tests/loop-engineer-test.sh` (hooks, slice context, cutoff recovery, team mode, usage guard, install into a temp `CLAUDE_HOME`).
Neither touches your real `~/.claude`. `bash tests/blender-craft-test.sh` builds small models with planted
faults and proves the model check finds each one (needs Blender, skips without it); `bash tests/fx-test.sh` does the same for the effects check,
and `bash tests/scene-test.sh` for the map check.

## loop-engineer team mode

Turns on automatically when `/loop-engineer` plans a big task into 3 or more slices (and the agents are installed and plan
usage is under 85%); say "solo" to switch it off, or ask for it explicitly with `/loop-engineer team <task>`. The session you are talking to (e.g. Opus, high effort) plans and
orchestrates; `install.sh` adds three agent definitions to `~/.claude/agents/`: `loop-engineer-coder` (Sonnet, effort
high, edits only the files it is allowed), `loop-engineer-researcher` (Haiku, read-only), `loop-engineer-judge` (Opus,
read-only review). Models and effort are set in those files; edit them to change a role. Hooks keep each role on its own
agent type, and refuse new agents once the plan's 5-hour or weekly usage reaches 95% (reads `~/.claude/usage-cache.json`,
written by the Enso usage bar). Agent files are install-only: the self-updater never replaces them, because they set tool
permissions. Playbook: `loop-engineer/team.md`.

## Maintaining

- Skills you edit locally in `~/.claude/skills/<name>`: `tools/publish.sh <name> --bump patch -m "what changed"`
  copies it here, sanitizes, scans for secrets/emails (refuses on a hit), bumps `VERSION`, regenerates
  `manifest.json`. Then review, commit, push.
- `loop-engineer` is mastered in this repo: edit it here, bump its `VERSION`, run `tools/release.sh`.
- Always run `tools/release.sh` (publish.sh does) before pushing; the manifest must match the files.
