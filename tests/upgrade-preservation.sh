#!/usr/bin/env bash
set -euo pipefail
kit="$(cd "$(dirname "$0")/.." && pwd)"
scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT
# A fixture copy lets the test advance the upstream version without editing the checkout.
mkdir "$scratch/source"
cp -R "$kit/scripts" "$kit/skills" "$kit/memory" "$scratch/source/"
target="$scratch/project"
skill='.agents/skills/current-task-capsule'
mkdir -p "$target/$skill"
echo local > "$target/AGENTS.md"
echo personal > "$target/$skill/custom.md"
install_kit() {
  "$scratch/source/scripts/init.sh" --target "$target" "$@"
}
install_kit --runtime codex >/dev/null
install_kit --overwrite >/dev/null
grep -qx local "$target/AGENTS.md"
grep -qx personal "$target/$skill/custom.md"
test ! -f "$target/$skill/SKILL.md"
if install_kit --check >/dev/null; then exit 1; fi
echo user-edit >> "$target/NEXT-PROMPT.md"
echo new-upstream >> "$scratch/source/memory/START-HERE.template.md"
install_kit --update --dry-run > "$scratch/dry"
grep -q '^update .*START-HERE' "$scratch/dry"
if grep -q 'new-upstream' "$target/memory/START-HERE.md"; then exit 1; fi
install_kit --update > "$scratch/result"
id="$(awk '/^Backup ID:/ { print $3 }' "$scratch/result")"
grep -q new-upstream "$target/memory/START-HERE.md"
grep -q user-edit "$target/NEXT-PROMPT.md"
install_kit --restore "$id" >/dev/null
if grep -q new-upstream "$target/memory/START-HERE.md"; then exit 1; fi
install_kit --update > "$scratch/result"
id="$(awk '/^Backup ID:/ { print $3 }' "$scratch/result")"
echo newer >> "$target/memory/START-HERE.md"
if install_kit --restore "$id" >/dev/null 2>&1; then exit 1; fi
grep -q newer "$target/memory/START-HERE.md"
install_kit --backup >/dev/null
install_kit --uninstall > "$scratch/uninstall"
grep -q '^preserve AGENTS.md (unmanaged)' "$scratch/uninstall"
grep -q '^preserve .*custom.md (unmanaged)' "$scratch/uninstall"
test ! -f "$target/.codex-workflow-kit/manifest.json"
test ! -f "$target/.agents/skills/high-risk-preflight/SKILL.md"
grep -q newer "$target/memory/START-HERE.md"
grep -qx personal "$target/$skill/custom.md"
grep -q user-edit "$target/NEXT-PROMPT.md"
grep -qx local "$target/AGENTS.md"
install_kit --restore "$(awk '/^Backup ID:/ { print $3 }' "$scratch/uninstall")" >/dev/null
test -f "$target/.agents/skills/high-risk-preflight/SKILL.md"

mkdir "$scratch/outside" "$scratch/symlink"
ln -s "$scratch/outside" "$scratch/symlink/memory"
if "$kit/scripts/init.sh" --target "$scratch/symlink" --runtime codex >/dev/null 2>&1; then exit 1; fi
test -z "$(ls -A "$scratch/outside")"
python3 -B - "$kit/scripts" "$target" <<'PY'
import sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, sys.argv[1])
import installer
target = Path(sys.argv[2])
plan = {"AGENTS.md": (b"local\n", b"new\n"), "CLAUDE.md": (None, b"new\n")}
save = installer.replace
def interrupt(file, data):
    if file.name == "CLAUDE.md" and data:
        raise KeyboardInterrupt()
    save(file, data)
with patch.object(installer, "replace", interrupt):
    try:
        installer.apply(target, plan)
    except KeyboardInterrupt:
        pass
    else:
        raise AssertionError("interruption not exercised")
assert (target / "AGENTS.md").read_bytes() == b"local\n"
assert not (target / "CLAUDE.md").exists()
PY
echo "KT-03 and KT-05 passed"

# A manual snapshot can be extracted even after the live file is edited.
install_kit --backup > "$scratch/snapshot"
id="$(awk '/^Backup ID:/ { print $3 }' "$scratch/snapshot")"
echo 'after-snapshot' >> "$target/NEXT-PROMPT.md"
install_kit --restore "$id" --into "$scratch/look" --dry-run >/dev/null
test ! -e "$scratch/look"
install_kit --restore "$id" --into "$scratch/look" >/dev/null
grep -q 'user-edit' "$scratch/look/NEXT-PROMPT.md"
if grep -q 'after-snapshot' "$scratch/look/NEXT-PROMPT.md"; then exit 1; fi
grep -q 'after-snapshot' "$target/NEXT-PROMPT.md"
if install_kit --restore "$id" --into "$scratch/look" >/dev/null 2>&1; then exit 1; fi

# Treat a mode-only change as a local edit and retain custom resources.
chmod 644 "$target/.agents/skills/high-risk-preflight/SKILL.md"
echo added > "$target/.agents/skills/high-risk-preflight/custom.md"
install_kit --uninstall > "$scratch/preserve"
grep -q '^preserve .*.agents/skills/high-risk-preflight/SKILL.md' "$scratch/preserve"
grep -qx added "$target/.agents/skills/high-risk-preflight/custom.md"

# No receipt means the previous installation is user-owned.
legacy="$scratch/legacy"
mkdir -p "$legacy/.agents/skills/current-task-capsule"
cp "$kit/skills/current-task-capsule/SKILL.md" "$legacy/.agents/skills/current-task-capsule/"
echo original > "$legacy/AGENTS.md"
bash "$kit/scripts/init.sh" --target "$legacy" --runtime codex --update >/dev/null
bash "$kit/scripts/init.sh" --target "$legacy" --uninstall >/dev/null
cmp "$kit/skills/current-task-capsule/SKILL.md" "$legacy/.agents/skills/current-task-capsule/SKILL.md"
grep -qx original "$legacy/AGENTS.md"
echo "Extraction, local permissions and unowned older files preserved"

# An in-place restore must leave permissions changed by the developer alone.
mode_target="$scratch/mode-only"
mkdir "$mode_target"
bash "$kit/scripts/init.sh" --target "$mode_target" --runtime codex > "$scratch/fresh"
fresh_id="$(awk '/^Backup ID:/ { print $3 }' "$scratch/fresh")"
chmod 640 "$mode_target/AGENTS.md"
if bash "$kit/scripts/init.sh" --target "$mode_target" --restore "$fresh_id" >/dev/null 2>&1; then exit 1; fi
test -e "$mode_target/AGENTS.md"
python3 -B - "$mode_target" <<'PY'
import sys
from pathlib import Path
assert (Path(sys.argv[1]) / "AGENTS.md").stat().st_mode & 0o777 == 0o640
PY
echo "Restore retained a newer mode-only edit"
