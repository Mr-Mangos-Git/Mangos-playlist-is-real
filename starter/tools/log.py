#!/usr/bin/env python3
"""Read complete editor log lines added since the previous call for this project and log.

    python tools/log.py          # summary of new messages, most recent 70 on screen
    python tools/log.py all      # every complete new line, in order, unchanged
    python tools/log.py reset    # forget the position and remove the saved summary

Both views share a cursor. To replay the current file use reset first. Rotation or a damaged
cursor causes a marked replay. The summary is intentionally lossy. Use all for evidence.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

LOG = Path(os.environ.get("SBOX_LOG_PATH", r"C:\Program Files (x86)\Steam\steamapps\common\sbox\logs\sbox-dev.log"))
PROJECT = Path(__file__).resolve().parent.parent
TAG = "[Game]"  # the foundation session sets this to the game's own tag

# A second checkout may have the same name, and one checkout can use several editor logs.
key = "\0".join(os.path.normcase(str(p.resolve())) for p in (PROJECT, LOG))
STATE = Path(tempfile.gettempdir()) / ("sbox-log-" + hashlib.sha256(os.fsencode(key)).hexdigest()[:32])
OVERFLOW = STATE.with_suffix(".txt")
WINDOW = 256


def save(path, content):
    """Replace the old file only after a complete write, even on Windows."""
    temp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with temp:
            temp.write(content.encode("utf-8"))
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def boundary(f, place):
    """Check the beginning and the last complete line's neighbourhood without rereading a huge log."""
    n = min(WINDOW, place)
    f.seek(0)
    start = f.read(n)
    f.seek(place - n)
    end = f.read(n)
    if len(start) != n or len(end) != n or (place and not end.endswith(b"\n")):
        raise ValueError("log changed during reading")
    return hashlib.sha256(start + end).hexdigest()


def resume(f, identity):
    try:
        saved = json.loads(STATE.read_text(encoding="utf-8"))
        place = saved["place"]
        if type(place) is not int or not 0 <= place <= f.seek(0, os.SEEK_END):
            raise ValueError
        if saved["file"] != identity or saved["boundary"] != boundary(f, place):
            raise ValueError
        return place, False
    except FileNotFoundError:
        return 0, False
    except (OSError, ValueError, KeyError, TypeError):
        return 0, True


def read_new():
    with LOG.open("rb") as f:
        stat = os.fstat(f.fileno())
        identity = [stat.st_dev, stat.st_ino]
        place, replay = resume(f, identity)
        f.seek(place)
        data = f.read()
        # Even a UTF-8 character may be incomplete. Leave the whole unfinished line for later.
        data = data[:data.rfind(b"\n") + 1]
        place += len(data)
        note = {"file": identity, "place": place, "boundary": boundary(f, place)}
    return data, replay, note


def summary(data):
    lines = data.decode("utf-8", errors="replace").splitlines()
    failed = re.compile(r"Broken Reference: (\S+) \(the compiler failed\)")
    keep = re.compile(re.escape(TAG) + r"|Error|Exception|error CS|Compile of|   at |NullReference|Failed|Warning \|")
    skip = re.compile(r"Broken Reference|shaders\.cache|FindReferenceAsync|BuildReferencesAsync|Compiler\.BuildAsync")
    stamp = re.compile(r"^\d{4}/\d\d/\d\d (\d\d:\d\d:\d\d)\.\d+\s+\[Generic\] ")
    seen, first, bad = {}, {}, ""
    for line in lines:
        m = failed.search(line)
        if m:
            bad = f"{line[:19]} COMPILE FAILED: {m[1]}. Saved code since then? It may be fixed already (docs/TESTING.md, 2)."
            continue
        if skip.search(line) or not keep.search(line):
            continue
        line = line.replace(str(PROJECT) + os.sep, "")
        clock = stamp.match(line)
        # Only strip a recognized timestamp. Compare the entire message before shortening it.
        key = line[clock.end():] if clock else line
        seen[key] = seen.get(key, 0) + 1
        first.setdefault(key, (clock[1] + " " if clock else "") + key)
    result = [first[k][:380] + (f"   (x{n})" if n > 1 else "") for k, n in seen.items()]
    if bad:
        result.append(bad)
    more = ""
    if len(result) > 70:
        save(OVERFLOW, "\n".join(result) + "\n")
        more = f"; only the last 70 are here, all of them are in {OVERFLOW}"
    print(f"-- {len(lines)} new lines, {len(result)} to show{more}")
    for line in result[-70:]:
        print(line)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:] == ["reset"]:
        OVERFLOW.unlink(missing_ok=True)
        STATE.unlink(missing_ok=True)
        return
    if sys.argv[1:] not in ([], ["summary"], ["all"]):
        sys.exit("Usage: python tools/log.py [summary|all|reset]")
    raw = sys.argv[1:] == ["all"]
    try:
        data, replay, note = read_new()
    except FileNotFoundError:
        sys.exit(f"No log at {LOG}. Set SBOX_LOG_PATH to logs\\sbox-dev.log in s&box's own folder (editor_status: Paths, Logs).")
    if replay:
        print("-- A new log or invalid saved position. Replaying this file. Older logs may contain unseen lines.",
              file=sys.stderr if raw else sys.stdout)
    if raw:
        sys.stdout.buffer.write(data)
    else:
        summary(data)
    sys.stdout.flush()
    save(STATE, json.dumps(note))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Log read, output or state update failed. The cursor was not advanced. Retry: {error}")
