"""Exercise the setup copy in disposable game folders, including an interrupted first run."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import copy_starter as starter


class StarterCopy(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name).resolve()
        (self.project / "test.sbproj").write_text("{}", encoding="utf-8")
        self.version = json.loads(starter.MANIFEST.read_text(encoding="utf-8"))["version"]

    def plan(self):
        return starter.plan(self.project, self.version, "A Door", "Director", "Door.Game", "Door")

    def test_preview_and_copy(self):
        tasks = self.plan()
        self.assertEqual([p.name for p in self.project.iterdir()], ["test.sbproj"])
        self.assertEqual(list(tasks)[-1], ".claude/settings.json")
        starter.copy(self.project, tasks)
        self.assertTrue(all(state == "keep" for state, _ in self.plan().values()))
        self.assertFalse((self.project / ".mcp.json").exists())
        for name in ("UnitTests/ArchitectureTests.cs", "tools/log.py"):
            self.assertIn(b'"[Door]"', (self.project / name).read_bytes())
        rules = (self.project / "CLAUDE.md").read_text(encoding="utf-8")
        for term in ("A Door", "Director", "Door.Game", "[Door]", self.version):
            self.assertIn(term, rules)
        self.assertNotIn("<PLAYBOOK VERSION AND DATE>", rules)
        self.assertIn("<GAME>", (self.project / "GAME_DESIGN.md").read_text(encoding="utf-8"))

    def test_interruption_and_local_changes(self):
        tasks = self.plan()
        first = next(iter(tasks))
        starter.copy(self.project, {first: tasks[first]})
        self.assertEqual(self.plan()[first][0], "keep")
        (self.project / first).write_bytes(b"personal")
        with self.assertRaisesRegex(ValueError, "conflict"):
            starter.copy(self.project, self.plan())
        self.assertEqual((self.project / first).read_bytes(), b"personal")
        self.assertFalse((self.project / ".claude").exists())

    def test_late_edit_is_preserved(self):
        tasks = self.plan()
        path = self.project / next(iter(tasks))
        path.write_bytes(b"late edit")
        with self.assertRaises(FileExistsError):
            starter.copy(self.project, tasks)
        self.assertEqual(path.read_bytes(), b"late edit")

    def test_wrong_version_and_unknown_project(self):
        old = self.version
        self.version = "wrong"
        with self.assertRaisesRegex(ValueError, "version"):
            self.plan()
        self.version = old
        (self.project / "another.sbproj").touch()
        with self.assertRaisesRegex(ValueError, "exactly one"):
            self.plan()

    def test_changed_manifest_and_parent_paths(self):
        for name in ["../escaped", "/absolute", "docs/../../out", "C:/outside"]:
            with self.assertRaises(ValueError):
                starter.checked_path(self.project, name)
        path = self.project / "bad-manifest.json"
        manifest = {"version": self.version, "date": "today", "files": {"CLAUDE.md": "wrong"}}
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with patch.object(starter, "MANIFEST", path), self.assertRaisesRegex(ValueError, "Changed starter"):
            self.plan()

    def test_rejects_mixed_planning_and_starter_copies(self):
        manifest = json.loads(starter.MANIFEST.read_text(encoding="utf-8"))
        manifest["planning"]["START_HERE.md"] = "old-version"
        path = self.project / "mixed.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with patch.object(starter, "MANIFEST", path), self.assertRaisesRegex(ValueError, "planning file"):
            self.plan()
        self.assertFalse((self.project / ".claude").exists())

    def test_cli_binds_preview_to_project_and_merged_rules(self):
        def run(*args, success=True):
            result = subprocess.run(
                [sys.executable, "-B", str(starter.ROOT / "setup/copy_starter.py"), str(self.project),
                 "--version", self.version, "--game", "A Door", "--owner", "Director",
                 "--namespace", "Door.Game", "--tag", "Door", *args],
                capture_output=True, text=True)
            self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
            if not success:
                self.assertIn("Preview changed", result.stderr)
            return result.stdout.split()[-1]

        custom = self.project / ".gitignore"
        rules = starter.read(starter.STARTER / ".gitignore")
        custom.write_bytes(rules)
        token = run()
        self.assertEqual(token, run())
        marker = self.project / "test.sbproj"
        marker.write_bytes(b'{"Title":"another game"}')
        run("--apply", token, success=False)
        token = run()
        marker.rename(self.project / "other.sbproj")
        run("--apply", token, success=False)
        token = run()
        custom.write_bytes(b"private-file\n" + rules)
        run("--apply", token, success=False)
        self.assertFalse((self.project / ".claude").exists())
        run("--apply", run())
        self.assertTrue((self.project / ".claude/settings.json").is_file())

    def test_late_overrides_and_inactive_server(self):
        for name, override in [(".gitignore", b"!.env"), (".gitattributes", b"*.py -text")]:
            rules = starter.read(starter.STARTER / name)
            for changed in (rules + b"\n" + override, b"prefix" + rules):
                (self.project / name).write_bytes(changed)
                self.assertEqual(self.plan()[name][0], "conflict")
        (self.project / ".mcp.json").write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "server settings"):
            self.plan()

    def test_private_paths_ignored_after_merge(self):
        custom = self.project / ".gitignore"
        custom.write_bytes(b"my-local-file\n" + starter.read(starter.STARTER / ".gitignore"))
        tasks = self.plan()
        self.assertEqual(tasks[".gitignore"][0], "keep")
        starter.copy(self.project, tasks)
        subprocess.run(["git", "init", "-q"], cwd=self.project, check=True)
        for name in ("my-local-file", ".env", ".env.local", ".claude/settings.local.json",
                     "logs/test.log", ".mcp.json", ".playbook-local/setup.md", "docs/NOTES_LOG.md",
                     "docs/PLAYBOOK_SUBMISSIONS.md", "docs/RETROS.md", "keys.local"):
            subprocess.run(["git", "check-ignore", "-q", name], cwd=self.project, check=True)
        for name in ("CLAUDE.md", "Code/Rules/Door.cs", ".mcp.example.json", "docs/EVIDENCE.md"):
            r = subprocess.run(["git", "check-ignore", "-q", name], cwd=self.project)
            self.assertEqual(r.returncode, 1, name)


if __name__ == "__main__":
    unittest.main()
