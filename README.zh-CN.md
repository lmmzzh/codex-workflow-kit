# Codex Workflow Kit

[English](README.md) · [v0.2.0](https://github.com/lmmzzh/codex-workflow-kit/releases/tag/v0.2.0) · [接入指南](docs/adoption-guide.zh-CN.md) · [升级与恢复](docs/upgrade-and-removal.zh-CN.md) · [变更记录](CHANGELOG.md)

**接入 AI，规矩照旧。** 为 Codex 或 Claude Code 接入项目指令、记忆模板与三项技能。先预览每个文件，保留已有规则，首轮只读分析。

[![接入预览保留原有的 AGENTS.md，并列出待创建的 CLAUDE.md 和 NEXT-PROMPT.md。](assets/codex-workflow-kit-zh.gif)](docs/adoption-guide.zh-CN.md)

[演练一次虚构的订阅页替换](examples/ios-app-sample/tasks/01-high-risk-subscription-change/README.zh-CN.md) · [Flutter 示例目录](examples/flutter-app-sample/README.md)

## 在空目录试用

在本仓库根目录执行。需要 macOS 或 Linux、Bash 和 Python 3.9 以上版本。无需安装额外包或调用模型。

```bash
project="$(mktemp -d)/Demo Project"
mkdir "$project"
./scripts/init.sh --target "$project" --runtime both --dry-run
bash scripts/init.sh --target "$project" --runtime both
./scripts/init.sh --target "$project" --check
cat "$project/NEXT-PROMPT.md"
```

预览不写入目标。两种调用方式使用同一安装器。压缩包丢失可执行位时全程用 `bash scripts/init.sh`。实际安装选择 `--runtime both` 时，每套环境各放三项技能。`--check` 无差异时返回 0。把首轮提示词交给代理之前先读一遍。

| 运行环境 | 入口 | 技能目录 |
| --- | --- | --- |
| `codex` | `AGENTS.md` | `.agents/skills/` |
| `claude` | `CLAUDE.md` | `.claude/skills/` |
| `both` | 两个入口 | 两份技能，共用 `memory/` |

默认从文件判断技术栈，也可指定 `--preset ios`、`--preset flutter` 或 `--preset frontend`。`--no-summary` 跳过可选摘要。模板里的命令均为候选，安装器不会构建产品。

## 三项默认技能

- [current-task-capsule](skills/current-task-capsule/SKILL.md) 提炼较长任务的目标、约束和依据。
- [high-risk-preflight](skills/high-risk-preflight/SKILL.md) 明确受保护流程和必要回归。
- [handoff-retrospective](skills/handoff-retrospective/SKILL.md) 区分已观察结果与未完成内容。

简单请求可直接答复。[页面规划](skills/figma-page-family-planner/SKILL.md)和[多语言](skills/i18n-baseline-rollout/SKILL.md)按需选装。已有同名技能时先选定来源，详见[触发检查清单](docs/skill-auto-trigger-validation-checklist.zh-CN.md)。

## 保留自己的文件

只有新建文件才会被纳入管理。已有入口和非空同名技能目录由用户保留。`--update` 与 `--uninstall` 可先加 `--dry-run` 预览。[恢复指南](docs/upgrade-and-removal.zh-CN.md)解释了冲突差异、本地清单和备份编号。共享前检查 Git 差异，备份和项目记忆默认留在本地。

[模板入口](memory/START-HERE.template.md) · [维护](docs/skill-maintenance-rules.zh-CN.md) · [隐私](docs/privacy-and-redaction-guide.zh-CN.md) · [设计](docs/philosophy.zh-CN.md) · [MIT 许可](LICENSE)

需要日常分工时可选 [ShipGuard](https://github.com/lmmzzh/shipguard)，平台专项可用 [iOS Skills](https://github.com/lmmzzh/ios-ai-collaboration-skills)，文件检查可用 [PatchTrail](https://github.com/lmmzzh/patchtrail)。三者均可独立使用。
