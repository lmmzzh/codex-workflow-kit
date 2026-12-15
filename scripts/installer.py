"""Plan a small per-file install. User files never become managed by coincidence."""
import argparse
import base64
import difflib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parent.parent
STATE = ".codex-workflow-kit"
MANIFEST = STATE + "/manifest.json"
VERSION = "0.2.0"
SKILLS = ("current-task-capsule", "high-risk-preflight", "handoff-retrospective")
RUNTIMES = {"codex": ".agents", "claude": ".claude"}


def options():
    parser = argparse.ArgumentParser(description="Safely install or maintain Codex and Claude workflows.")
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--runtime", choices=["codex", "claude", "both"])
    parser.add_argument("--preset", choices=["auto", "ios", "flutter", "frontend"])
    parser.add_argument("--dry-run", action="store_true", help="Print the plan without changing the target")
    parser.add_argument("--no-summary", action="store_true", help="Skip INIT-SUMMARY.md")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--check", action="store_true", help="Read-only; exit 1 if drift is found")
    actions.add_argument("--update", "--overwrite", action="store_true",
                         help="Refresh only previously managed, unchanged files")
    actions.add_argument("--backup", action="store_true", help="Save a separate snapshot of managed files")
    actions.add_argument("--uninstall", action="store_true", help="Remove only matching managed files")
    actions.add_argument("--restore", metavar="ID", help="Restore the state before a specific operation")
    parser.add_argument("--into", type=Path, metavar="NEW_DIR",
                        help="Extract a backup for manual recovery without replacing live files")
    args = parser.parse_args()
    if args.into is not None and not args.restore:
        parser.error("--into requires --restore ID")
    return args


def sha(data):
    return hashlib.sha256(data).hexdigest() if data is not None else None


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def resolve(target, relative):
    parts = relative.split("/")
    if any(p in ("", ".", "..") for p in parts):
        raise ValueError("Invalid relative path")
    child = target
    for part in parts:
        child = child / part
        if child.is_symlink():
            raise ValueError("Refusing symlink: " + relative)
    return child


def read(file):
    if not file.exists():
        return None
    if not file.is_file():
        raise ValueError("Expected an ordinary file: " + file.name)
    return file.read_bytes()


def replace(file, data):
    if data is None:
        file.unlink(missing_ok=True)
        return
    file.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=file.parent, delete=False) as tmp:
        staging = Path(tmp.name)
        try:
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
            tmp.close()
            os.replace(staging, file)
        finally:
            staging.unlink(missing_ok=True)


def render(target, runtime, preset, summary):
    values = subprocess.check_output(["bash", str(ROOT / "scripts/render.sh"), str(target), runtime, preset])
    agents, claude, project, prompt, report, end = values.split(b"\0")
    if end:
        raise ValueError("Invalid renderer output")
    files = {"memory/project-specific-collaboration-memory.md": project, "NEXT-PROMPT.md": prompt}
    if summary:
        files["INIT-SUMMARY.md"] = report
    for name in ("START-HERE", "developer-collaboration-memory", "skill-maintenance-memory"):
        template = ROOT / "memory" / (name + ".template.md")
        content = template.read_bytes()
        if name == "START-HERE":
            content = re.sub(rb"## Template Repo Note.*?(?=## Read Order)", b"", content, flags=re.S)
        files["memory/" + name + ".md"] = content
    for agent, prefix in RUNTIMES.items():
        if runtime not in ("both", agent):
            continue
        if agent == "codex":
            files["AGENTS.md"] = agents
        else:
            files["CLAUDE.md"] = claude
        for skill in SKILLS:
            source = ROOT / "skills" / skill
            if not (source / "SKILL.md").is_file():
                raise ValueError("Missing skill " + skill)
            for path in sorted(source.rglob("*")):
                if path.is_symlink():
                    raise ValueError("Unexpected source symlink")
                if path.is_file() and path.suffix in (".md", ".yaml"):
                    files[prefix + "/skills/" + skill + "/" + path.relative_to(source).as_posix()] = path.read_bytes()
    return files


def source_for(name):
    if "/skills/" in name:
        return "skills/" + name.split("/skills/", 1)[1]
    if name.startswith("memory/") and not name.endswith("project-specific-collaboration-memory.md"):
        return name[:-3] + ".template.md"
    return "scripts/render.sh#" + name


def valid_name(name):
    if name in ("AGENTS.md", "CLAUDE.md", "NEXT-PROMPT.md", "INIT-SUMMARY.md", MANIFEST):
        return True
    if name in ("memory/" + n + ".md" for n in ("START-HERE", "developer-collaboration-memory",
                "skill-maintenance-memory", "project-specific-collaboration-memory")):
        return True
    return name.endswith((".md", ".yaml")) and any(
        name.startswith(prefix + "/skills/" + skill + "/")
        for skill in SKILLS for prefix in RUNTIMES.values())


def read_manifest(target):
    data = read(resolve(target, MANIFEST))
    if data is None:
        return {"files": {}}
    meta = json.loads(data)
    if not isinstance(meta, dict) or meta.get("schema") != 1 or not isinstance(meta.get("files"), dict):
        raise ValueError("Unknown installation record. Inspect it manually.")
    for name, record in meta["files"].items():
        if (name == MANIFEST or not valid_name(name) or not isinstance(record, dict) or
                not re.fullmatch("[a-f0-9]{64}", record.get("sha256", ""))):
            raise ValueError("Unsafe installation record")
        resolve(target, name)
    return meta


def show_diff(name, existing, proposed):
    if existing is None or proposed is None:
        return
    lines = difflib.unified_diff(existing.decode(errors="replace").splitlines(),
                                 proposed.decode(errors="replace").splitlines(),
                                 fromfile="local/" + name, tofile="kit/" + name, lineterm="", n=1)
    for i, line in enumerate(lines):
        if i == 24:
            print("  … diff truncated")
            break
        print("  " + line)


def restore_plan(target, identifier, into=None):
    if not re.fullmatch("[a-f0-9]{32}", identifier):
        raise ValueError("Use the backup ID printed by the installer")
    snapshot = json.loads(resolve(target, STATE + "/backups/" + identifier + ".json").read_bytes())
    if not isinstance(snapshot, dict) or snapshot.get("schema") != 1 or not isinstance(snapshot.get("entries"), dict):
        raise ValueError("Unknown backup format")
    changes = {}
    if into is not None and (into.exists() or into.is_symlink()):
        raise ValueError("--into needs a new directory")
    for name, item in snapshot["entries"].items():
        if not valid_name(name):
            raise ValueError("Unrecognized backup path")
        old = base64.b64decode(item["before"], validate=True) if item["before"] is not None else None
        if sha(old) != item["sha256"]:
            raise ValueError("Backup failed integrity check")
        if into is not None:
            resolve(into, name)
            if old is not None:
                print("extract  " + name)
                changes[name] = None, old
            continue
        current = read(resolve(target, name))
        if current == old:
            continue
        if current is not None and resolve(target, name).stat().st_mode & 0o7777 != 0o600:
            raise ValueError("Restore would replace a permission change: " + name + ". Use --into instead.")
        if sha(current) != item["after"]:
            raise ValueError("Restore would replace a newer edit: " + name)
        print("restore  " + name)
        changes[name] = current, old
    return changes


def save_backup(target, plan):
    entries = {name: {"before": base64.b64encode(old).decode() if old is not None else None,
                      "sha256": sha(old), "after": sha(new)} for name, (old, new) in plan.items()}
    identifier = uuid.uuid4().hex
    ignore = resolve(target, STATE + "/.gitignore")
    if ignore.exists() and read(ignore) != b"*\n":
        raise ValueError("Existing private state has an unexpected ignore file")
    if not ignore.exists():
        replace(ignore, b"*\n")
    backup = resolve(target, STATE + "/backups/" + identifier + ".json")
    data = encode({"schema": 1, "entries": entries})
    replace(backup, data)
    if read(backup) != data:
        raise OSError("Cannot verify backup")
    print("Backup ID: " + identifier, flush=True)


def apply(target, changes):
    done = []
    try:
        for name, (before, after) in changes.items():
            file = resolve(target, name)
            if read(file) != before:
                raise ValueError("File changed during install: " + name)
            done.append(name)
            replace(file, after)
            if read(file) != after:
                raise OSError("Write verification failed: " + name)
    except BaseException:
        for name in reversed(done):
            try:
                file = resolve(target, name)
                before, after = changes[name]
                if read(file) == after:
                    replace(file, before)
                elif read(file) != before:
                    print("Preserved concurrent edit: " + name, file=sys.stderr)
            except (OSError, ValueError):
                print("Recovery required for " + name + ". Use the backup ID.", file=sys.stderr)
        raise


def unchanged(path, data, record):
    return sha(data) == record["sha256"] and (path.stat().st_mode & 0o7777) == record.get("mode", 0o600)


def preserved_files(target, records):
    # Inventory only known entry files and the three skill folders per runtime.
    for name in ("AGENTS.md", "CLAUDE.md", "NEXT-PROMPT.md", "INIT-SUMMARY.md"):
        file = target / name
        if name not in records and (file.is_symlink() or file.exists()):
            yield name
    for prefix in RUNTIMES.values():
        for skill in SKILLS:
            name = prefix + "/skills/" + skill
            try:
                folder = resolve(target, name)
            except ValueError:
                # Do not traverse an unmanaged link.
                yield name + " (linked path)"
                continue
            if not folder.is_dir():
                continue
            for file in sorted(folder.rglob("*")):
                relative = file.relative_to(target).as_posix()
                if relative not in records and (file.is_symlink() or file.is_file()):
                    yield relative


def installation_plan(target, args, meta):
    records = dict(meta["files"])
    changes = {}
    issues = 0
    runtime = args.runtime or meta.get("runtime")
    if args.uninstall:
        for name in preserved_files(target, records):
            print("preserve " + name + " (unmanaged)")
        for name, item in list(records.items()):
            actual = read(resolve(target, name))
            if actual is None:
                print("absent   " + name)
            elif unchanged(resolve(target, name), actual, item):
                print("remove   " + name)
                changes[name] = actual, None
            else:
                print("preserve " + name + " (edited locally)")
        if meta.get("schema"):
            changes[MANIFEST] = read(resolve(target, MANIFEST)), None
        return changes, 0
    if not runtime:
        if sys.stdin.isatty():
            print("1) Codex  2) Claude Code  3) Both > ", end="", flush=True)
        runtime = {"1": "codex", "2": "claude", "3": "both"}.get(sys.stdin.readline().strip())
    preset = args.preset or meta.get("preset", "auto")
    if runtime not in ("codex", "claude", "both") or preset not in ("auto", "ios", "flutter", "frontend"):
        raise ValueError("Invalid runtime or preset")
    summary = not args.no_summary and meta.get("summary", True)
    expected = render(target, runtime, preset, summary)
    installed = meta["files"]
    blocked = set()
    for key in expected:
        if "/skills/" in key:
            prefix = "/".join(key.split("/")[:3])
            folder = resolve(target, prefix)
            if not any(n.startswith(prefix + "/") for n in installed) and folder.exists() and any(folder.iterdir()):
                blocked.add(prefix)
    for name, data in expected.items():
        previous = installed.get(name)
        current = read(resolve(target, name))
        if any(name.startswith(d + "/") for d in blocked):
            state = "conflict"
        elif previous is None:
            state = "create" if current is None else "user"
        elif current is None:
            state = "missing"
        elif not unchanged(resolve(target, name), current, previous):
            state = "conflict"
        elif data == current:
            state = "managed"
        else:
            state = "update" if args.update else "outdated"
        print(state.ljust(9) + name)
        if state in ("user", "conflict", "missing", "outdated"):
            issues += 1
            if args.dry_run or args.check or args.update:
                show_diff(name, current, data)
        if state in ("create", "update"):
            changes[name] = current, data
            records[name] = {"sha256": sha(data), "source": source_for(name), "mode": 0o600,
                             "version": VERSION}
        elif state == "managed" and args.update:
            records[name] = dict(previous, source=source_for(name), version=VERSION)
    for name in sorted(installed.keys() - expected.keys()):
        if name != "INIT-SUMMARY.md":
            print("retained " + name + " (outside selected runtime)")
    if not changes and not installed and not meta.get("schema"):
        return changes, max(1, issues)
    new = {"schema": 1, "version": VERSION, "runtime": runtime, "preset": preset,
           "summary": summary, "files": records}
    old = read(resolve(target, MANIFEST))
    if encode(new) != old:
        changes[MANIFEST] = old, encode(new)
    return changes, issues


def execute(args, target):
    issues = 0
    if args.restore:
        changes = restore_plan(target, args.restore, args.into)
        if args.into is not None:
            if not args.dry_run:
                args.into.mkdir(mode=0o700)
                # Keep an extracted copy local even under a Git project.
                replace(args.into / ".gitignore", b"*\n")
                apply(args.into, changes)
            return 0
    elif args.backup:
        meta = read_manifest(target)
        if not meta.get("schema"):
            raise ValueError("No managed installation to back up")
        changes = {}
        for name in [*meta["files"], MANIFEST]:
            data = read(resolve(target, name))
            changes[name] = data, data
            print("backup   " + name)
    else:
        changes, issues = installation_plan(target, args, read_manifest(target))
    print("Planned entries: %d, preserved or pending: %d" % (len(changes), issues))
    if args.dry_run or args.check:
        return int(args.check and bool(issues or changes))
    if changes:
        save_backup(target, changes)
        if not args.backup:
            # Only publish the receipt once every target file is in place.
            if MANIFEST in changes:
                changes[MANIFEST] = changes.pop(MANIFEST)
            apply(target, changes)
    if not (args.restore or args.uninstall or args.backup):
        if (not args.no_summary and "INIT-SUMMARY.md" in read_manifest(target)["files"] and
                (target / "INIT-SUMMARY.md").is_file()):
            print("Review INIT-SUMMARY.md and the preserved paths above.")
        if (target / "NEXT-PROMPT.md").is_file():
            print("Review NEXT-PROMPT.md before the first read-only session.")
        else:
            print("Review the preserved paths before the first read-only session.")
    return 0


def main():
    args = options()
    target = args.target.resolve(strict=True)
    if not target.is_dir() or target == ROOT or ROOT in target.parents:
        raise ValueError("Choose an existing project directory outside the kit itself")
    os.umask(0o077)
    lock = os.open(target, os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return execute(args, target)
    finally:
        os.close(lock)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, UnicodeError, subprocess.CalledProcessError,
            KeyboardInterrupt) as error:
        sys.exit("Workflow Kit stopped: " + (str(error) or "interrupted"))
