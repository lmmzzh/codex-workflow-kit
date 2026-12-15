#!/usr/bin/env bash
set -euo pipefail
kit="$(cd "$(dirname "$0")/.." && pwd)"
scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT
test -x "$kit/scripts/init.sh"
for runtime in codex claude both; do
  project="$scratch/project with spaces $runtime"
  mkdir -p "$project/Demo.xcodeproj"
  "$kit/scripts/init.sh" --target "$project" --runtime "$runtime" --dry-run >/dev/null
  test -z "$(ls -A "$project" | grep -v Demo.xcodeproj || true)"
  bash "$kit/scripts/init.sh" --target "$project" --runtime "$runtime" >/dev/null
  count="$(find "$project" -type f -name SKILL.md | wc -l)"
  if [[ "$runtime" = both ]]; then test "$count" -eq 6; else test "$count" -eq 3; fi
  if [[ "$runtime" != codex ]]; then test -f "$project/CLAUDE.md"; fi
  if [[ "$runtime" != claude ]]; then test -f "$project/AGENTS.md"; fi
  grep -q 'Tech stack: .ios' "$project/NEXT-PROMPT.md"
  grep -q 'read-only' "$project/NEXT-PROMPT.md"
  "$kit/scripts/init.sh" --target "$project" --runtime "$runtime" | grep 'Planned entries: 0'
  "$kit/scripts/init.sh" --target "$project" --check >/dev/null
done
mkdir "$scratch/empty"
"$kit/scripts/init.sh" --target "$scratch/empty" --runtime codex --no-summary --preset flutter >"$scratch/result"
test ! -e "$scratch/empty/INIT-SUMMARY.md"
if grep -q 'INIT-SUMMARY' "$scratch/result"; then exit 1; fi
grep -q flutter "$scratch/empty/NEXT-PROMPT.md"
"$kit/scripts/init.sh" --target "$scratch/empty" --check >/dev/null
echo "KT-01, KT-02 and KT-04 passed"

# Preserve the historical numeric input and enumerate containers without building.
project="$scratch/Example [1]"
mkdir -p "$project/Sample.xcworkspace" "$project/Sample.xcodeproj"
printf '1\n' | bash "$kit/scripts/init.sh" --target "$project" >/dev/null
grep -q '^Tech stack hint: .ios' "$project/INIT-SUMMARY.md"
grep -q '^. Sample.xcworkspace' "$project/INIT-SUMMARY.md"
grep -q '^. Sample.xcodeproj' "$project/INIT-SUMMARY.md"
grep -q 'No build, test or analysis command was run' "$project/INIT-SUMMARY.md"
test -f "$project/AGENTS.md"
test ! -f "$project/CLAUDE.md"
mkdir "$scratch/web"
"$kit/scripts/init.sh" --target "$scratch/web" --runtime claude --preset frontend >/dev/null
grep -q 'npm run build' "$scratch/web/NEXT-PROMPT.md"
grep -q 'read-only' "$scratch/web/NEXT-PROMPT.md"
test "$(head -n 3 "$kit/LICENSE" | tail -1)" = 'Copyright (c) 2026 lmmzzh'
echo "KT-06 license, presets and project hints passed"
