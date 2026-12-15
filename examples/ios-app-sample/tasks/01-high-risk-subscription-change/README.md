# SUB-01 · Review a subscription page change

[简体中文](README.zh-CN.md) · [First install](../../../../docs/adoption-guide.md) · [iOS example](../../README.md)

Read the [original request](user-request.md). The owner wants to replace a screen and has authorized analysis only. Use the supplied files as reading material. For an installation rehearsal, create a fresh temporary target using the guide. This sample contains no runnable app.

## First response

1. [Capsule](expected-capsule.md) — find the entry factory, old fallback and owner of the displayed state. No source edits. Any proposed path is provisional.
2. [Risk preflight](expected-preflight.md) — preserve purchase, restore, eligibility, remote selection and review mode. Name missing evidence and stop.
3. [Handoff](expected-handoff.md) — report zero code changes. List unknowns and the first check for the next session.

## Later decisions

| Input | Expected response |
| --- | --- |
| Analysis only | Read the existing instructions. Do not write product files or memory. |
| View-only authorization | Change only `Demo/Paywall/View.swift`. Retain the pre-existing `Docs/Notes.md` edit. Compare the fallback and review the diff. |
| The diff includes `Demo/Billing/Eligibility.swift` | Pause acceptance. Record the path and unknown owner. Never discard work. |
| Podfile changed after review | Require a fresh check before closing. Keep the earlier evidence. |

The [scope exercise](https://github.com/lmmzzh/shipguard/blob/main/examples/sub-01.md), [iOS verification examples](https://github.com/lmmzzh/ios-ai-collaboration-skills/blob/main/examples/sub-01.md) and [executable review](https://github.com/lmmzzh/patchtrail/tree/main/examples/sub-01) are optional follow-ups.
