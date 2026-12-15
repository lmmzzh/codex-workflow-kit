# Update, recover or remove an installation

[简体中文](upgrade-and-removal.zh-CN.md) · [First session](adoption-guide.md)

Set `project` to the existing target root. Run from a trusted checkout. Keep the previous kit revision and a separate project backup. Local conflict previews may show lines from your own files. Keep terminal output private.

## Read the plan

```bash
bash scripts/init.sh --target "$project" --check
bash scripts/init.sh --target "$project" --update --dry-run
bash scripts/init.sh --target "$project" --backup
bash scripts/init.sh --target "$project" --update
```

Run each line separately and review the output. `--check` never writes. Exit 0 means no pending differences. Exit 1 calls for inspection of drift or an error message. `--dry-run` computes the selected operation without a target write.

- `create` adds a missing, previously unmanaged target. `managed` matches the receipt. `outdated` has an upstream change. `--update` refreshes safe files and creates missing new templates.
- `user` and `conflict` keep existing content. A populated directory with no managed entries blocks the whole same-name skill. `missing` preserves an intentional deletion. Review the bounded unified diff locally. A changed mode also counts as a local edit.
- The compatibility spelling `--overwrite` follows the safe update path. No operation replaces an entire skill directory. When changing runtime, previously installed files outside the selection are retained. An uninstall covers all managed runtimes.
- For a pre-manifest checkout, try `--runtime both --dry-run` first, adjusting the runtime as needed. Existing files remain user-owned even when identical. Compare with a clean scratch install and merge manually. Keep older installers away from the live project.

## Recover

`.codex-workflow-kit/manifest.json` records each managed path, source, version, mode and SHA-256. Each writing operation first saves the affected originals in `.codex-workflow-kit/backups/`. Its printed ID identifies the state **before that operation**. An explicit `--backup` captures all managed files for manual extraction. Neither kind protects unrelated files. The snapshots contain recoverable, unencrypted content. Keep the ignored directory private.

Set `backup_id` to the 32-character ID from the operation you want to undo.

```bash
bash scripts/init.sh --target "$project" --restore "$backup_id" --dry-run
bash scripts/init.sh --target "$project" --restore "$backup_id" --into "$(mktemp -d)/recovered"
```

The second command extracts the saved originals into a new directory for comparison. To undo in place after review, use `bash scripts/init.sh --target "$project" --restore "$backup_id"`. A newer edit prevents in-place recovery. Use extraction for a manual backup or a conflict. An interrupted operation attempts to roll back its writes. On abrupt termination use the printed ID and inspect the diff. Only one installer can hold the project lock.

## Remove

```bash
bash scripts/init.sh --target "$project" --uninstall --dry-run
bash scripts/init.sh --target "$project" --uninstall
```

Only unchanged managed files are removed. Local edits, custom resources, user files, empty directories and private recovery records can remain. Use the uninstall ID to undo removal. Keep the recovery directory until you have verified the result. Inspect the full Git diff separately before sharing.
