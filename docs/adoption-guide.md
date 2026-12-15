# First session

[简体中文](adoption-guide.zh-CN.md) · [Home](../README.md) · [Recovery](upgrade-and-removal.md)

From the kit checkout, use an existing project outside the kit or make the temporary directory below. Requirements are Bash, Python 3.9+ and a local macOS or Linux filesystem.

```bash
project="$(mktemp -d)/Demo Project"
mkdir "$project"
./scripts/init.sh --target "$project" --runtime both --dry-run
bash scripts/init.sh --target "$project" --runtime both
./scripts/init.sh --target "$project" --check
cat "$project/NEXT-PROMPT.md"
```

1. Inspect the dry run. For a real project, set `project` to its root, quote it throughout and select `codex`, `claude` or `both`. The Bash form also works for an extracted archive.
2. Keep your own rules. `user` denotes an existing file, `conflict` an edited file or occupied skill directory. Compare locally and resolve differences manually. Confirm which skills are actually installed before using them.
3. Read `INIT-SUMMARY.md` if generated. Use `--no-summary` on first install to omit it. `NEXT-PROMPT.md` remains the first-session entry. An Xcode project name shows a container was found. Schemes, build commands and successful build results require separate evidence.
4. Open the target project in a fresh session. Read existing rules and ask for a short, read-only report. The agent should name evidence, inferred paths, protected behavior and one next check. Product code and memory remain unchanged.
5. Compare the result with [SUB-01](../examples/ios-app-sample/tasks/01-high-risk-subscription-change/README.md). Authorize edits separately. Start with a bounded task and review the resulting diff.

`--preset auto` looks for root-level markers. `ios` and `flutter` select platform examples. `frontend` supplies Node-oriented commands. All presets use the same three default skills. Review any candidate command against the project's instructions.

To test the installer itself use `bash tests/init-smoke.sh` and `bash tests/upgrade-preservation.sh`. These run in scratch directories. [Skill discovery and prompt tests](skill-auto-trigger-validation-checklist.md) are a separate check.

## Manual setup

If you want to manage files yourself, use [the iOS shell](../examples/ios-app-sample/README.md) or [the Flutter shell](../examples/flutter-app-sample/README.md) as a layout reference. Compare your existing `AGENTS.md` or `CLAUDE.md` with the sample. Add only the instructions you need. Copy the English [memory templates](../memory) into `memory/` and remove `.template` from their names. Keep [START-HERE](../memory/START-HERE.template.md) first in the read order.

Copy only the three default [skill folders](../skills) into `.agents/skills/` for Codex or `.claude/skills/` for Claude Code. Keep a list of files you added manually. They have no installer receipt. Review the [design rationale](why-this-kit-exists.md) and [redaction guide](privacy-and-redaction-guide.md) before adapting project memory.
