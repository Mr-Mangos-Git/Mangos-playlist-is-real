"""Check the public copy before release. Run in a Git checkout, with Python 3.12+ and PyYAML."""
import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote

import yaml

from copy_starter import ROOT, STARTER, MANIFEST, read, digest


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(path):
    return path.read_text(encoding="utf-8")


def planning_files(files):
    page = text(ROOT / "setup/PLANNING_PACK.md")
    count = re.search(r"\*\*(\d+) Markdown files\*\*", page)
    paths = []
    for prefix, names in re.findall(r"^\| (Top level|`[^`]+/`) \| (.+?) \|$", page, re.M):
        base = ROOT if prefix == "Top level" else ROOT / prefix.strip("`")
        paths.extend(base / name for name in re.findall(r"`([^`]+\.md)`", names))
    require(count and paths and len(paths) == int(count[1]), "Check the planning pack table and count")
    require(len({p.name.casefold() for p in paths}) == len(paths), "Duplicate planning attachment name")
    require(set(paths) <= files, "Planning pack refers to a missing file")
    return {p.relative_to(ROOT).as_posix(): digest(read(p)) for p in paths}


def snapshot(files):
    status = re.search(r"^\*\*Status:\*\* (v[\d.]+), (\d{4}-\d\d-\d\d)", text(ROOT / "README.md"), re.M)
    require(status, "Missing README release version or date")
    date.fromisoformat(status[2])
    header = text(STARTER / ".claude/skills/sbox-library/SKILL.md")
    engine = re.search(r"^\*\*s&box ([\d.]+) · .*playbook (v[\d.]+)\.\*\*", header, re.M)
    require(engine and engine[2] == status[1], "Library and README release versions disagree")
    return {"version": status[1], "date": status[2], "engine": engine[1],
            "planning": planning_files(files),
            "requirements": {"python": "3.12+", "git": "required", "editor_tests": "matching .NET SDK"},
            "files": {p.relative_to(STARTER).as_posix(): digest(read(p))
                      for p in sorted(files) if p.is_relative_to(STARTER)}}


def check_links(files):
    # Check simple inline links and headings, excluding fenced examples. External URLs
    # and complex Markdown (e.g. reference definitions) need a separate source pass.
    anchors, links = set(), []
    directories = {folder for p in files for folder in p.parents}
    for p in files:
        if p.suffix != ".md":
            continue
        fence = None
        for n, line in enumerate(text(p).splitlines(), 1):
            mark = re.match(r"^\s*(`{3,}|~{3,})", line)
            if mark:
                if not fence:
                    fence = mark[1]
                elif mark[1].startswith(fence):
                    fence = None
                continue
            if fence:
                continue
            if line.startswith("#"):
                title = re.sub(r"[^\w -]", "", line.lstrip("# ").strip().lower())
                anchors.add((p, title.replace(" ", "-")))
            for href in re.findall(r"\[[^\]\n]*\]\(([^)\s]+)\)", line):
                if re.match(r"^[a-z]+:|^//", href, re.I):
                    continue
                name, _, anchor = unquote(href).partition("#")
                dest = (p.parent / name).resolve() if name else p
                links.append((p.relative_to(ROOT), n, dest, anchor))
        require(not fence, f"{p.name} has an unclosed example")
    missing = [f"{p}:{n} -> {dest.name}#{a}" for p, n, dest, a in links
               if dest not in files | directories or (a and (dest, a) not in anchors)]
    require(not missing, "Missing internal links\n" + "\n".join(missing))
    print(f"{len(links)} relative links checked")


def check_config(files):
    skills = {p.parent.name: p for p in files if p.name == "SKILL.md"}
    require(set(skills) == {"game-bug", "game-plan", "game-handoff", "game-retro",
                            "game-review", "plain-words", "sbox-library"}, "Check starter skill inventory")
    for name, path in sorted(skills.items()):
        match = re.match(r"\A---\n(.*?)\n---\n", text(path), re.S)
        require(match, f"{path} has no skill header")
        header = yaml.safe_load(match[1])
        description = header.get("description")
        require(header.get("name") == name and isinstance(description, str) and description.strip(),
                f"Invalid name or description in {path}")
    for p in files:
        if p.suffix == ".json":
            json.loads(text(p))
    settings = json.loads(text(STARTER / ".claude/settings.json"))
    require(not any(tool.startswith("mcp__") for tool in settings["permissions"]["allow"]),
            "Review automatic MCP permissions")
    require(not (STARTER / ".mcp.json").exists(), "Keep the optional server inactive")
    entries = settings["hooks"]["PreToolUse"]
    require(len(entries) >= 2 and all(h["hooks"][0].get("onFailure") == "block" for h in entries),
            "Expected both hook failures to block")
    print(f"{len(skills)} skill headers and JSON configuration checked")


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="update the starter manifest before checks")
    args = parser.parse_args()
    names = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8")
    files = {ROOT / n for n in names.split("\0") if n}
    require(ROOT / "README.md" in files, "Run from a complete playbook checkout")
    missing = [str(p) for p in files if not p.is_file() or p.is_symlink()]
    require(not missing, f"Stage intended removals and check linked files: {missing}")
    dirty = subprocess.check_output(["git", "diff", "--name-only", "--"], cwd=ROOT)
    require(not dirty, "Review and stage intended changes before checking the release. Unstaged paths:\n"
            + dirty.decode("utf-8", errors="replace"))
    expected = snapshot(files)
    if args.refresh:
        MANIFEST.write_text(json.dumps(expected, indent=2, sort_keys=True) + "\n",
                            encoding="utf-8", newline="\n")
    require(MANIFEST.exists() and json.loads(text(MANIFEST)) == expected,
            "Starter manifest differs. Review changes, stage intended paths and run with --refresh")
    print(f"{expected['version']} on s&box {expected['engine']}, {len(expected['files'])} starter files")
    check_config(files)
    check_links(files)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    for cwd, command in [(ROOT, ["setup/test_copy.py"]),
                         (STARTER, [".claude/hooks/guard.py", "--selftest"]),
                         (STARTER, ["-m", "unittest", "discover", "-s", "tools/tests"])]:
        print("Running", *command, flush=True)
        result = subprocess.run([sys.executable, "-B", *command], cwd=cwd, env=env, check=False,
                                encoding="utf-8", stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        print(result.stdout, end="")
        evidence = re.search(r"^Ran [1-9]\d* tests?\b", result.stdout, re.M)
        if "--selftest" in command:
            require("selftest: OK" in result.stdout, "Guard self-test did not pass")
        require(result.returncode == 0 and evidence, f"Failed or empty check: {command}")
    print("Portable checks passed. Editor, live permissions, multiplayer and user trial remain separate.")


if __name__ == "__main__":
    try:
        run()
    except (ValueError, OSError, yaml.YAMLError, subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc)) from exc
