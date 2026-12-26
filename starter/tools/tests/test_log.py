"""Tests for tools/log.py: `python -m unittest discover -s tools/tests` from the project folder.
The safety hook runs them before a commit that changes tools/."""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "log.py"
TAG = re.search(r'^TAG = "(.+?)"', TOOL.read_text(encoding="utf-8"), re.M).group(1)  # the game's own tag


def line(text, time="10:00:00", source="Generic"):
    return f"2026/12/24 {time}.1234\t[{source}] {text}\t\n"


def failure(time):
    text = "Broken Reference: package.local.mygame (the compiler failed)"
    return f"2026/12/24 {time}.0357\t[Compiler/local.mygame.editor] {text}\tSystem.Exception: {text}\n"


class LogTool(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.log = Path(folder.name) / "sbox-dev.log"
        # Its note of what it has shown goes to the temp folder: give it one of its own.
        # The code page is a Windows PC's.
        self.env = {**os.environ, "SBOX_LOG_PATH": str(self.log), "PYTHONIOENCODING": "cp1252",
                    "TMPDIR": folder.name, "TEMP": folder.name, "TMP": folder.name}

    def write(self, text, mode="ab"):
        with open(self.log, mode) as f:
            f.write(text.encode())

    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(TOOL), *args], env=self.env, capture_output=True,
                              text=True, encoding="utf-8")

    def shown(self, *args):
        r = self.run_tool(*args)
        self.assertEqual("", r.stderr)
        return r.stdout

    def test_each_line_is_shown_once(self):
        self.write(line(f"{TAG} one") + line("boring") + line("Error: two"))
        first = self.shown()
        self.assertIn("-- 3 new lines, 2 to show", first)
        self.assertIn(f"10:00:00 {TAG} one", first)
        self.assertIn("Error: two", first)
        self.assertNotIn("boring", first)
        self.assertIn("-- 0 new lines, 0 to show", self.shown())
        self.write(line(f"{TAG} three"))
        again = self.shown()
        self.assertIn("three", again)
        self.assertNotIn(f"{TAG} one", again)

    def test_what_is_left_out_is_counted_and_kept_in_a_file(self):
        self.write(line("Error: the first of many") + "".join(line(f"{TAG} {n}") for n in range(200)))
        out = self.shown()
        self.assertIn("-- 201 new lines, 201 to show; only the last 70", out)
        self.assertEqual(71, len(out.splitlines()))
        self.assertIn(f"{TAG} 199", out.splitlines()[-1])
        self.assertNotIn("the first of many", out)
        rest = Path(re.search(r"all of them are in (.+)$", out.splitlines()[0])[1]).read_text(encoding="utf-8")
        self.assertIn("the first of many", rest)
        self.assertEqual(201, len(rest.splitlines()))

    def test_a_character_the_code_page_lacks_does_not_stop_it(self):
        self.write(line(f"{TAG} north \u2192 south"))
        self.assertIn(f"{TAG} north \u2192 south", self.shown())

    def test_all_shows_every_line_and_reset_starts_again(self):
        self.write(line("boring"))
        self.assertIn("boring", self.shown("all"))
        self.assertNotIn("boring", self.shown("all"))
        self.assertEqual("", self.shown("reset"))
        self.assertIn("boring", self.shown("all"))

    def test_a_line_caught_half_written_is_shown_whole_the_next_time(self):
        whole = line(f"{TAG} the score is 123")
        self.write(line(f"{TAG} before") + whole[:-9])
        first = self.shown()
        self.assertIn("before", first)
        self.assertNotIn("the score", first)
        self.write(whole[-9:])
        self.assertIn(f"{TAG} the score is 123", self.shown())

    def test_a_new_log_is_read_from_its_start_however_long_it_is(self):
        # The editor starts a new log file each time it starts, and each day.
        self.write(line(f"{TAG} old") * 3)
        self.shown()
        for count in (1, 3, 200):
            with self.subTest(lines=count):
                self.write(line(f"{TAG} first of {count}", "11:00:00") + line("boring", "11:00:01") * (count - 1), "wb")
                out = self.shown()
                self.assertIn(f"first of {count}", out)
                self.assertIn("A new log", out)  # the old one's unread end is in another file
                self.assertNotIn("A new log", self.shown())

    def test_a_failed_compile_is_the_last_line_with_its_date_and_a_warning(self):
        self.write(failure("09:00:00") + failure("09:41:59") + line(f"{TAG} hours later", "19:40:32"))
        out = self.shown()
        last = out.splitlines()[-1]
        self.assertIn("2026/12/24 09:41:59 COMPILE FAILED: package.local.mygame", last)
        self.assertIn("fixed", last)
        self.assertEqual(1, out.count("COMPILE FAILED"))
        self.assertNotIn("COMPILE FAILED", self.shown())

    def test_no_log_file_gives_a_plain_message(self):
        r = self.run_tool()
        self.assertNotEqual(0, r.returncode)
        self.assertIn("SBOX_LOG_PATH", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_a_damaged_or_older_note_of_the_place_starts_again(self):
        self.write(line(f"{TAG} one"))
        self.shown()
        notes = [p for p in self.log.parent.iterdir() if p != self.log]
        self.assertEqual(1, len(notes))
        for text in ("1", "", "[]", "[5]", '["x", 3]', "\x00"):
            with self.subTest(text=text):
                notes[0].write_text(text, encoding="utf-8")
                self.assertIn(f"{TAG} one", self.shown())


if __name__ == "__main__":
    unittest.main()
