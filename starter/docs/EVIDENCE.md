# What has actually been checked

Keep this file with the starter. Record the exact playbook commit and installed versions in
`PROGRESS.md`. On change, keep the previous result with its old version. The revised
procedure starts unverified. A successful local example says nothing about every project.

| ID | Scope in the v0.68 review copy | Kind and limit | Where to check |
|---|---|---|---|
| COPY | First install, interrupted copy and conflicts | Local fixtures on a temporary project. No editor | `setup/test_copy.py` in the playbook |
| GUARD | Commit inputs, test discovery and hook failure | Local Git with simulated test reports. Live Claude and real VSTest still required | [Hook checks](../.claude/hooks/README.md) |
| LOG | Raw log view and independent cursors | Artificial files and unit tests. Live rotation still needs a trial | `tools/tests/test_log.py` |
| CODE | Architecture rules | Checks read text and can miss spellings. Run real game tests too | [Standards](CODING_STANDARDS.md) |
| DESK | Review the builder's report against intent | Draft. No independent beginner result | `guide/WORKFLOW.md` in the playbook |
| FIRST | Local setup, optional upload, restore and first playable feature | Draft. The earlier project used different prompts | `PROMPTS.md` and the playbook's `TRIAL.md` |
| NET | Ownership, migration and bandwidth | Reference material and simulations. Verify on the installed engine and real network | [Test plan](TESTING.md) |

**Evidence and requirements are separate.** A mandatory safety check can still be untested
in a particular environment. Mark it missing and stop the dependent step. A source citation,
a lab check, a real project and an independent beginner trial answer different questions.

## Runs in this game

| ID | Date and commit | Engine and tools | Test or source | Result, limitations and next check |
|---|---|---|---|---|

Use one row per claim. Include failed, skipped and incomplete runs. Cite a command, named
assertion or private evidence reference. Keep raw logs, paths and personal information out
of this table. Use the project play table for pending human decisions.
