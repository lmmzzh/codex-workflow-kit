# 第一次接入

[English](adoption-guide.md) · [首页](../README.zh-CN.md) · [恢复](upgrade-and-removal.zh-CN.md)

在 Kit 根目录执行，目标为 Kit 之外已存在的目录，也可先用下面的临时项目。需要 Bash、Python 3.9 以上版本，以及 macOS 或 Linux 本地文件系统。

```bash
project="$(mktemp -d)/Demo Project"
mkdir "$project"
./scripts/init.sh --target "$project" --runtime both --dry-run
bash scripts/init.sh --target "$project" --runtime both
./scripts/init.sh --target "$project" --check
cat "$project/NEXT-PROMPT.md"
```

1. 检查预览。用于真实项目时把 `project` 设为项目根目录，保留双引号，选择 `codex`、`claude` 或 `both`。从压缩包解压后也能使用 Bash 形式。
2. 保留项目规则。`user` 表示原有文件，`conflict` 表示文件已修改或同名技能目录已被占用。在本地比较差异并手动合并，使用前核对实际安装项。
3. 生成了 `INIT-SUMMARY.md` 就先读摘要。首次安装加 `--no-summary` 可跳过，`NEXT-PROMPT.md` 仍是首轮入口。列出 Xcode 工程只说明发现容器，方案名称、候选命令与构建成功需要各自的依据。
4. 在目标项目开新会话，读取已有规则，要求一份简短只读报告，写明依据、推测路径、受保护行为和下一项检查。业务代码和记忆文件都保持不动。
5. 对照 [SUB-01](../examples/ios-app-sample/tasks/01-high-risk-subscription-change/README.zh-CN.md)。后续单独授权实施，先做边界明确的任务并核对差异。

`--preset auto` 根据根目录文件推断环境，`ios`、`flutter` 选择平台示例，`frontend` 提供 Node 类命令。所有预设使用相同的三项默认技能。实际命令以项目要求为准。

安装器自检运行 `bash tests/init-smoke.sh` 和 `bash tests/upgrade-preservation.sh`，都使用临时目录。[发现与提示词验证](skill-auto-trigger-validation-checklist.zh-CN.md)单独检查。

## 手工接入

如果打算自行维护，参考 [iOS 目录](../examples/ios-app-sample/README.md)或 [Flutter 目录](../examples/flutter-app-sample/README.md)。逐项对照自己的 `AGENTS.md` 或 `CLAUDE.md`，只合并确有需要的指令。把每份[记忆模板](../memory)的一个语言版本放入 `memory/`，按入口引用改为对应的 `.md` 文件名。将 [START-HERE](../memory/START-HERE.template.zh-CN.md) 放在阅读顺序第一位。

只将三个默认[技能目录](../skills)复制到 Codex 的 `.agents/skills/` 或 Claude Code 的 `.claude/skills/`。自行记录手工添加的文件，这些文件没有安装清单。调整项目记忆前可阅读[设计缘由](why-this-kit-exists.zh-CN.md)和[脱敏指南](privacy-and-redaction-guide.zh-CN.md)。
