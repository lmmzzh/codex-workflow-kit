# SUB-01 · 订阅页改造预检

[English](README.md) · [首次安装](../../../../docs/adoption-guide.zh-CN.md) · [iOS 示例](../../README.md)

先读[原始请求](user-request.md)。用户希望替换订阅页，当前只授权分析。把本目录当作阅读材料。演练安装时按指南新建临时目标，本例不含可运行产品。

## 首轮输出

1. [任务摘要](expected-capsule.md)　定位入口工厂、旧页回退和展示状态拥有者。只读，拟议文件待核实。
2. [风险预检](expected-preflight.md)　保持购买、恢复、资格判断、远程选择和审核模式。列出缺失证据后停止。
3. [交接](expected-handoff.md)　说明代码修改为零，保留未知项，列明下次会话的首个核对动作。

## 后续分支

| 输入 | 预期处理 |
| --- | --- |
| 只分析 | 先读现有规则，不写产品文件和记忆。 |
| 已授权只改展示 | 只改 `Demo/Paywall/View.swift`。保留 `Docs/Notes.md` 既有差异，核对回退与本轮改动。 |
| 另有 `Demo/Billing/Eligibility.swift` 改动 | 暂缓验收，记录路径和未确认的归属，保留现场。 |
| 复核后 Podfile 变化 | 关闭前重新检查，保留旧证据。 |

可继续看[范围演练](https://github.com/lmmzzh/shipguard/blob/main/examples/sub-01.zh-CN.md)、[iOS 验证实例](https://github.com/lmmzzh/ios-ai-collaboration-skills/blob/main/examples/sub-01.zh-CN.md)和[可执行检查](https://github.com/lmmzzh/patchtrail/tree/main/examples/sub-01)。
