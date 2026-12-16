# Codex Workflow Kit

[简体中文](README.zh-CN.md) · [v0.2.0](https://github.com/lmmzzh/codex-workflow-kit/releases/tag/v0.2.0) · [Adoption guide](docs/adoption-guide.md) · [Update or undo](docs/upgrade-and-removal.md) · [Changelog](CHANGELOG.md)

**Bring AI in. Keep your rules.** Set up project instructions, memory templates and three skills for Codex or Claude Code. Preview every file, preserve existing project rules and begin with a read-only assessment.

[![The setup preview keeps AGENTS.md and proposes adding CLAUDE.md and NEXT-PROMPT.md.](assets/codex-workflow-kit.gif)](docs/adoption-guide.md)

[Walk through a fictional subscription screen change](examples/ios-app-sample/tasks/01-high-risk-subscription-change/README.md) · [Flutter project shell](examples/flutter-app-sample/README.md)

## Try it in an empty directory

Run from the kit checkout on macOS or Linux with Bash and Python 3.9+. No package installation or model call is required.

```bash
project="$(mktemp -d)/Demo Project"
mkdir "$project"
./scripts/init.sh --target "$project" --runtime both --dry-run
bash scripts/init.sh --target "$project" --runtime both
./scripts/init.sh --target "$project" --check
cat "$project/NEXT-PROMPT.md"
```

The preview leaves the target untouched. Both script forms call the same installer. If an archive lost its executable bit, use `bash scripts/init.sh` throughout. The second command with `--runtime both` installs three skill directories per runtime. A clean `--check` exits with zero. Read the generated prompt before sending it to an agent.

| Runtime | Entry | Skill location |
| --- | --- | --- |
| `codex` | `AGENTS.md` | `.agents/skills/` |
| `claude` | `CLAUDE.md` | `.claude/skills/` |
| `both` | Both entries | Both directories with shared `memory/` |

Use `--preset ios`, `--preset flutter` or `--preset frontend` to guide templates. File detection is the default. `--no-summary` omits the optional setup summary. Commands shown in the templates are suggestions. The installer runs no product build.

## What should the agent do?

- [current-task-capsule](skills/current-task-capsule/SKILL.md) condenses a longer task into one objective, its limits and supporting evidence.
- [high-risk-preflight](skills/high-risk-preflight/SKILL.md) identifies protected flows and necessary regression checks.
- [handoff-retrospective](skills/handoff-retrospective/SKILL.md) separates observed results from remaining work.

Small requests can be answered directly. [Page planning](skills/figma-page-family-planner/SKILL.md) and [localization](skills/i18n-baseline-rollout/SKILL.md) are optional. Choose one source if a skill already exists. See the [trigger checklist](docs/skill-auto-trigger-validation-checklist.md).

## Keep control of the files

Only newly created files become managed. A pre-existing entry or populated skill directory stays yours. Preview `--update` and `--uninstall` with `--dry-run` first. The [recovery guide](docs/upgrade-and-removal.md) explains conflict diffs, the local receipt and backup IDs. Inspect your Git diff before sharing. Treat backups and project memory as private.

[Template entry](memory/START-HERE.template.md) · [Maintenance](docs/skill-maintenance-rules.md) · [Privacy](docs/privacy-and-redaction-guide.md) · [Design](docs/philosophy.md) · [MIT](LICENSE)

For everyday routing see [ShipGuard](https://github.com/lmmzzh/shipguard). For platform checks use [iOS Skills](https://github.com/lmmzzh/ios-ai-collaboration-skills). [PatchTrail](https://github.com/lmmzzh/patchtrail) records diff evidence. All three are optional.
