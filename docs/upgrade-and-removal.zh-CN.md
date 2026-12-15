# 安全升级、恢复与卸载

[English](upgrade-and-removal.md) · [接入指南](adoption-guide.zh-CN.md)

将 `project` 设为已存在的目标根目录，在可信的 Kit 检出目录中操作。保留旧版 Kit 和独立项目备份。本地差异预览可能展示自己的文件片段，终端输出请勿公开。

## 阅读计划

```bash
bash scripts/init.sh --target "$project" --check
bash scripts/init.sh --target "$project" --update --dry-run
bash scripts/init.sh --target "$project" --backup
bash scripts/init.sh --target "$project" --update
```

逐行执行并阅读结果。`--check` 不写入，返回 0 表示无待处理差异，返回 1 时查看差异或错误信息。`--dry-run` 只计算指定操作。

- `create` 新建此前未受管的缺失目标，`managed` 表示内容与清单一致，`outdated` 表示上游已有变化。`--update` 更新安全文件，并补充新增模板。
- `user` 和 `conflict` 保留原内容。同名技能目录非空且没有受管条目时，跳过整个技能。`missing` 尊重原先的删除。检查本地差异节选，单独改过权限也视为本地修改。
- 旧参数 `--overwrite` 与安全更新走同一路径，不整目录替换。切换运行环境时保留之前安装的其他环境文件。卸载覆盖所有受管环境。
- 没有历史清单时，先按实际环境运行 `--runtime both --dry-run`。已有文件即使与模板一致也归用户所有。在空目录另装一份进行比较并手动合并。避免用旧版脚本覆盖现有项目。

## 恢复

`.codex-workflow-kit/manifest.json` 逐项记录路径、来源、版本、权限和 SHA-256。每次写入先把受影响文件的原件保存在 `.codex-workflow-kit/backups/`。输出的编号对应**该次操作之前**的状态。单独运行 `--backup` 可保存全部受管文件，供随后提取。两者都不覆盖无关文件。备份内容可以还原且未经加密，忽略目录应保密。

把 `backup_id` 设为待撤销操作输出的 32 位编号。

```bash
bash scripts/init.sh --target "$project" --restore "$backup_id" --dry-run
bash scripts/init.sh --target "$project" --restore "$backup_id" --into "$(mktemp -d)/recovered"
```

第二条把原件提取到新目录供比对。确认后用 `bash scripts/init.sh --target "$project" --restore "$backup_id"` 原地撤销。若存在后来的修改，原地恢复会停止，手工备份和冲突可用提取方式。操作中断时会尝试回滚本次写入。进程意外退出时按先前输出的编号恢复并核对差异。同一时间只有一个安装器可持有项目锁。

## 卸载

```bash
bash scripts/init.sh --target "$project" --uninstall --dry-run
bash scripts/init.sh --target "$project" --uninstall
```

仅移除未改动的受管文件。保留个人修改、新增资源、自有文件、空目录和私有恢复记录。需要撤销卸载时使用卸载操作对应的编号。核对完成前保留恢复目录，对外分享前另查完整 Git 差异。
