"""Preview a pinned starter. Apply only new files, with no network or editor calls."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "starter"
MANIFEST = ROOT / "setup/starter.json"
DESK = {"GAME_DESIGN.md", "ROADMAP.md", "PROMPTS.md", "docs/NOTES_LOG.md"}
MERGE = {".gitignore", ".gitattributes"}


def read(path):
    # Git may check text out as CRLF. Hash the same UTF-8 content on either platform.
    return path.read_bytes().replace(b"\r\n", b"\n")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked_path(root, name):
    path = root
    for part in name.split("/"):
        if part in ("", ".", "..") or re.search(r"[:\\]", part):
            raise ValueError(f"Invalid relative path {name}")
        path = path / part
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError(f"Refusing a linked path at {path}")
        if path.exists() and path != root / name and not path.is_dir():
            raise ValueError(f"Folder required at {path}")
    return path


def project_file(project):
    markers = list(project.glob("*.sbproj"))
    if len(markers) != 1 or not checked_path(project, markers[0].name).is_file():
        raise ValueError("Choose a game folder containing exactly one .sbproj file")
    if checked_path(project, ".mcp.json").exists():
        raise ValueError("Project already has .mcp.json. Stop and review the server settings manually")
    return markers[0]


def plan(project, version, game, owner, namespace, tag):
    project_file(project)
    if project.is_relative_to(ROOT) or ROOT.is_relative_to(project):
        raise ValueError("Use a game folder separate from the playbook")
    if not re.fullmatch(r"[A-Za-z_]\w*(\.[A-Za-z_]\w*)*", namespace):
        raise ValueError("Use the project's C# namespace")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", tag):
        raise ValueError("Use a short log tag with letters, digits, hyphens or underscores")
    if any(not v.strip() or re.search(r"[\x00-\x1f<>`|]", v) for v in [game, owner]):
        raise ValueError("Give a single-line game title and owner alias")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest["version"] != version:
        raise ValueError("The planning pack and the starter have different versions")
    for name, expected in manifest.get("planning", {}).items():
        if digest(read(checked_path(ROOT, name))) != expected:
            raise ValueError(f"Changed planning file {name}. Use the same clean copy as the desk")
    fields = {"<GAME>": game, "<OWNER>": owner, "<Namespace>": namespace, "<Tag>": tag,
              "<PLAYBOOK VERSION AND DATE>": version + ", " + manifest["date"]}
    tasks = {}
    # Install the settings that enable the hook last.
    for name in sorted(manifest["files"], key=lambda p: (p == ".claude/settings.json", p.startswith(".claude/"), p)):
        data = read(checked_path(STARTER, name))
        if digest(data) != manifest["files"][name]:
            raise ValueError(f"Changed starter file {name}. Use a clean copy")
        if name == "README.md":
            continue
        if name.endswith(".md") and name not in DESK and not name.startswith(".claude/skills/sbox-library/"):
            for key, value in fields.items():
                data = data.replace(key.encode(), value.encode())
        if name in ("UnitTests/ArchitectureTests.cs", "tools/log.py"):
            data = data.replace(b'"[Game]"', f'"[{tag}]"'.encode(), 1)
        dest = checked_path(project, name)
        state = "add"
        if dest.exists():
            old = read(dest)
            # A rule below this block could override the exclusions the user reviewed.
            merged = name in MERGE and (b"\n" + old).rstrip(b"\n").endswith(b"\n" + data.rstrip(b"\n"))
            state = "keep" if old == data or merged else "conflict"
        tasks[name] = (state, data)
    return tasks


def copy(project, tasks):
    if any(state == "conflict" for state, _ in tasks.values()):
        raise ValueError("Resolve conflicts before copying. No files copied")
    for name, (state, data) in tasks.items():
        if state == "add":
            dest = checked_path(project, name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            # Exclusive create protects an edit that arrives after the preview.
            with dest.open("xb") as f:
                f.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    for key in ("version", "game", "owner", "namespace", "tag"):
        parser.add_argument("--" + key, required=True)
    parser.add_argument("--apply", metavar="PREVIEW_ID")
    args = parser.parse_args()
    project = args.project.resolve()
    print("Game folder", project)
    tasks = plan(project, args.version, args.game, args.owner, args.namespace, args.tag)
    for name, (state, _) in tasks.items():
        print(state.ljust(9), name)
    if any(state == "conflict" for state, _ in tasks.values()):
        raise ValueError("Files differ. Preserve both versions. See starter/README.md for merge instructions")
    marker = project_file(project)
    summary = [(name, state, digest(data), digest(read(checked_path(project, name))) if state == "keep" else None)
               for name, (state, data) in tasks.items()]
    token = digest(json.dumps([str(project), marker.name, digest(read(marker)), summary]).encode())[:16]
    if args.apply is None:
        print("Preview only. After review repeat with --apply", token)
    elif args.apply != token:
        raise ValueError("Preview changed. Inspect the new plan first")
    else:
        copy(project, tasks)
        print("Copy complete. Continue FOUNDATION at the hook checks.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f"Stopped. {exc}. Preview again before resuming.") from exc
