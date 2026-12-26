#!/usr/bin/env python3
"""
Print the s&box editor log's lines added since the last call: errors, exceptions, compile failures and
our own "[<TAG>]" lines (set TAG below to the game's log tag, for example "[MyGame]"). Handy while
iterating with the editor open. A new log (the editor starts one each time it starts, and each day) is
read from its first line.

    python tools/log.py          # filtered new lines
    python tools/log.py all      # every new line
    python tools/log.py reset    # forget the place (the next call prints from the start)
"""
import json
import os
import re
import sys
import tempfile

LOG = os.environ.get("SBOX_LOG_PATH", r"C:\Program Files (x86)\Steam\steamapps\common\sbox\logs\sbox-dev.log")
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + os.sep
TAG = "[Game]"  # the foundation session sets this to the game's own tag
STATE = os.path.join(tempfile.gettempdir(), os.path.basename(PROJECT.rstrip(os.sep)) + "_log_offset")

for stream in (sys.stdout, sys.stderr):  # Windows' own code page can't print every character
    stream.reconfigure(encoding="utf-8", errors="replace")

mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode == "reset":
    if os.path.exists(STATE):
        os.remove(STATE)
    sys.exit()

# The place read up to, and how the log began then: a log that begins another way is a new one.
try:
    with open(STATE, encoding="utf-8") as f:
        place, begins = json.load(f)
    place, begins = int(place), bytes.fromhex(begins)
except (OSError, ValueError, TypeError):
    place, begins = 0, b""
try:
    with open(LOG, "rb") as f:
        head = f.read(200)
        is_new = not begins or not head.startswith(begins) or place > f.seek(0, os.SEEK_END)
        if is_new and begins:
            print("-- A new log. Lines you haven't seen may be in the older ones beside it (sbox-dev-*.log, newest first).")
        place = 0 if is_new else place
        f.seek(place)
        new = f.read()
except FileNotFoundError:
    sys.exit(f"No log at {LOG}. Set SBOX_LOG_PATH to logs\\sbox-dev.log in s&box's own folder (editor_status: Paths, Logs).")
new = new[:new.rfind(b"\n") + 1]  # a last line still being written waits for the next call
place += len(new)
with open(STATE, "w", encoding="utf-8") as f:
    json.dump([place, head[:place].hex()], f)
new = new.decode("utf-8", errors="replace").splitlines()

# When a recompile fails in a running editor, this is the only line the log gets: no errors, no "Compile of" (s&box 26.12.18).
failed = re.compile(r"Broken Reference: (\S+) \(the compiler failed\)")
pat = re.compile(re.escape(TAG) + r"|Error|Exception|error CS|Compile of|   at |NullReference|Failed|Warning \|")
skip = re.compile(r"Broken Reference|shaders\.cache|FindReferenceAsync|BuildReferencesAsync|Compiler\.BuildAsync")
out = []
bad = ""
for l in new:
    m = failed.search(l)
    if m:  # only the last one counts; a good compile leaves no line, so this can't tell if it's fixed
        bad = f"{l[:19]} COMPILE FAILED: {m[1]}. Saved code since then? It may be fixed already (docs/TESTING.md, 2)."
        continue
    if skip.search(l):
        continue
    if mode == "all" or pat.search(l):
        l = l.replace(PROJECT, "")
        l = re.sub(r"^\d{4}/\d\d/\d\d (\d\d:\d\d:\d\d)\.\d+\s+\[Generic\] ", r"\1 ", l)
        out.append(l[:380])

seen = {}
res = []
for l in out:
    k = l[9:]
    if k in seen:
        seen[k] += 1
        continue
    seen[k] = 1
    res.append(l)
res = [l + (f"   (x{seen[l[9:]]})" if seen[l[9:]] > 1 else "") for l in res] + [bad] * bool(bad)
more = ""
if len(res) > 70:
    with open(STATE + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(res) + "\n")
    more = f"; only the last 70 are here, all of them are in {STATE}.txt"
print(f"-- {len(new)} new lines, {len(res)} to show{more}")
for l in res[-70:]:
    print(l)
