"""Exercise commit and failure handling. No editor, .NET project, remote repo or live hook needed."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import guard

HOOK = Path(guard.__file__).resolve()
TRX = """<TestRun xmlns="http://microsoft.com/schemas/VisualStudio/TeamTest/2010">
<Results><UnitTestResult testId="abc" outcome="Passed"/></Results>
<TestDefinitions><UnitTest id="abc">
<TestMethod className="ArchitectureTests" name="SystemsMapNamesEveryCodeFolder"/>
</UnitTest></TestDefinitions>
<ResultSummary outcome="Completed"><Counters executed="1" failed="0" passed="1"/></ResultSummary>
</TestRun>"""


def event(command="git commit --dry-run"):
    return {"tool_name": "Bash", "tool_input": {"command": command}}


class CommitChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env["CLAUDE_PROJECT_DIR"] = str(self.root)
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        changed = patch.dict(os.environ, env, clear=True)
        changed.start()
        self.addCleanup(changed.stop)
        self.git("init", "-q")
        (self.root / "UnitTests").mkdir()
        (self.root / "tools/tests").mkdir(parents=True)
        self.reports = []
        self.report = TRX
        self.actual = subprocess.run

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True, check=True).stdout

    def stage(self, name, text="first"):
        f = self.root / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        self.git("add", "--", name)
        return f

    def simulated(self, args, **kw):
        if args[0] != "dotnet":
            return self.actual(args, **kw)
        self.assertEqual(Path(args[args.index("--settings") + 1]), HOOK.with_name("guard.runsettings"))
        self.assertIn("trx;LogFileName=guard.trx", args)
        report = Path(args[args.index("--results-directory") + 1]) / "guard.trx"
        self.assertFalse(report.exists())
        self.reports.append(report)
        if self.report is not None:
            report.write_text(self.report, encoding="utf-8")
        return subprocess.CompletedProcess(args, 0, "", "")

    def test_first_commit_requires_its_own_positive_receipt(self):
        self.stage("Code/Game.cs")
        self.assertIn(b"Code/Game.cs", self.git("commit", "--dry-run", "--porcelain"))
        # A report left by another invocation must never count.
        self.stage("UnitTests/guard.trx", TRX)
        with patch.object(subprocess, "run", self.simulated):
            self.assertEqual((0, ""), guard.decide(event()))
            for report in (None, "broken", TRX.replace('executed="1"', 'executed="0"'),
                           TRX.replace('failed="0"', 'failed="1"'), TRX.replace("Passed", "NotExecuted"),
                           TRX.replace("ArchitectureTests", "Other"), TRX.replace('testId="abc"', 'testId="x"')):
                self.report = report
                with self.subTest(report=report):
                    self.assertEqual(2, guard.decide(event())[0])
        self.assertEqual(8, len(set(self.reports)))
        self.assertFalse(any(f.exists() for f in self.reports))

    def test_partial_staging_and_untracked_inputs_are_not_tested_as_the_commit(self):
        with patch.object(subprocess, "run", self.simulated):
            for staged, disk in (("wrong", "right"), ("right", "wrong")):
                self.stage("Code/Thing.cs", staged).write_text(disk)
                code, message = guard.decide(event())
                self.assertEqual(2, code)
                self.assertIn("Code/Thing.cs", message)
            self.stage("Code/Thing.cs")
            (self.root / "UnitTests/New.cs").write_text("unstaged")
            self.assertIn("New.cs", guard.decide(event())[1])
        self.assertEqual([], self.reports)

    def test_an_index_change_during_the_run_invalidates_results(self):
        self.stage("Code/A.cs")

        def restage(args, **kw):
            if args[0] == "dotnet":
                self.stage("Code/A.cs", "second")
            return self.simulated(args, **kw)

        with patch.object(subprocess, "run", restage):
            self.assertIn("changed during", guard.decide(event())[1])

    def test_map_edits_renames_and_deletions_trigger_even_without_code(self):
        # Exercise Git for the added file and its unstaged rename, then the possible staged XY records.
        self.stage("docs/SYSTEMS.md")
        self.assertTrue(guard.code_changed())
        for code in ("M ", "D ", "A "):
            with self.subTest(code=code), patch.object(guard, "git_output", return_value=code + " docs/SYSTEMS.md\0"):
                tools, game, _ = guard.staged_inputs(float("inf"))
                self.assertFalse(tools)
                self.assertTrue(game)
        (self.root / "docs/SYSTEMS.md").rename(self.root / "docs/Gone.md")
        self.assertIn("docs/SYSTEMS.md", guard.decide(event())[1])

    def test_commit_shape(self):
        for cmd in ("git add . && git commit -m x", "git commit -am x", "git commit --only Code/a.cs",
                    "git commit -m x Code/a.cs", "git commit --patch", "git -C ../other commit",
                    "GIT_INDEX_FILE=other git commit -m x"):
            with self.subTest(cmd=cmd):
                self.assertEqual(2, guard.decide(event(cmd), tests=lambda: None)[0])
        for cmd in ("git commit --dry-run", 'git commit -m "fix input" -m "two paragraphs"', "git commit -F msg"):
            with self.subTest(cmd=cmd):
                self.assertEqual(0, guard.decide(event(cmd), tests=lambda: None)[0])

    def test_commit_requires_the_session_root_when_cwd_is_known(self):
        for tool in ("Bash", "PowerShell"):
            for path, expected in [(self.root, 0), (self.root / "UnitTests", 2)]:
                request = dict(event('git commit -m "one task"'), tool_name=tool, cwd=str(path))
                with self.subTest(tool=tool, path=path):
                    self.assertEqual(expected, guard.decide(request, tests=lambda: None)[0])

    def test_git_errors_fail_closed(self):
        with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", "oops")):
            self.assertIn("git rev-parse failed", guard.decide(event())[1])
        with patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 20)):
            self.assertIn("Timed out during git", guard.decide(event())[1])

    def test_one_budget_for_both_suites(self):
        self.stage("tools/scratch.py")
        self.stage("Code/A.cs")
        now = [0]

        def slow(args, **kw):
            if args[0] == sys.executable:
                self.assertEqual(300, kw["timeout"])
                now[0] += 290
                return subprocess.CompletedProcess(args, 0, "", "Ran 1 test in 290 seconds\nOK")
            if args[0] == "dotnet":
                self.assertEqual(guard.CHECK_SECONDS - 290, kw["timeout"])
                raise subprocess.TimeoutExpired("dotnet", kw["timeout"])
            self.assertLessEqual(kw["timeout"], 20)
            return self.actual(args, **kw)

        # Patch only the guard clock. The real Git subprocess also needs a running monotonic clock.
        with patch.object(guard, "time") as clock, patch.object(subprocess, "run", slow):
            clock.monotonic.side_effect = lambda: now[0]
            self.assertIn("Timed out during game tests", guard.decide(event())[1])

    def test_python_tools_need_nonempty_discovery(self):
        for stderr in ("", "Ran 0 tests in 1 second"):
            with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "", stderr)):
                with self.assertRaises(guard.CheckFailed):
                    guard.run_tool_tests(float("inf"))

    def test_mixed_first_commit_runs_the_real_python_suite(self):
        self.stage("tools/tests/test_example.py", "import unittest\nclass Example(unittest.TestCase):\n"
                                             "    def test_add(self): self.assertEqual(4, 2 + 2)\n")
        self.stage("docs/SYSTEMS.md")
        with patch.object(subprocess, "run", self.simulated):
            self.assertEqual((0, ""), guard.decide(event()))
        self.assertEqual(1, len(self.reports))

    def test_worktree_message_preserves_work(self):
        for present in (False, True):
            if present:
                self.stage("tools/workbench.py")
            code, msg = guard.decide(event("git worktree remove ../other"))
            self.assertEqual(2, code)
            self.assertIn("Keep the folder", msg)
            self.assertNotIn("workbench.py", msg)
            self.assertNotIn("run it themselves", msg)

    def test_hook_runner_and_settings(self):
        config = json.loads((HOOK.parent.parent / "settings.json").read_text(encoding="utf-8"))
        hooks = config["hooks"]["PreToolUse"]
        for group in hooks:
            entry = next(x for x in group["hooks"] if "guard.py" in str(x.get("args", [])))
            self.assertEqual("block", entry["onFailure"])
            if "Bash" in group["matcher"]:
                self.assertGreater(entry["timeout"], guard.CHECK_SECONDS)
        self.assertFalse(any(s.endswith("__*") for s in config["permissions"]["allow"] if s.startswith("mcp__")))
        settings = guard.ET.parse(HOOK.with_name("guard.runsettings"))
        self.assertEqual("true", settings.findtext("RunConfiguration/TreatNoTestsAsError"))
        for payload, outcome in [(b"{", 2), (b"{}", 2), (b'{"tool_name":"Write","tool_input":1}', 2),
                                 (b'{"tool_name":"Edit","tool_input":{}}', 2),
                                 (b'{"tool_name":"Write","tool_input":{"file_path":"ROADMAP.md"}}', 2),
                                 (b'{"tool_name":"Write","tool_input":{"file_path":"PROGRESS.md"}}', 0),
                                 (json.dumps(event("git status")).encode(), 0)]:
            result = self.actual([sys.executable, "-B", str(HOOK)], input=payload, capture_output=True, cwd=self.root)
            self.assertEqual(outcome, result.returncode, result.stderr)
