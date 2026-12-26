# Check a playbook release

## Run the local checks

On Windows use a clean Git checkout with Python 3.12, Git and PowerShell 7.6 or later.
Install PyYAML 6.0.3 in a disposable Python environment. From the repository root run

```powershell
python -B setup/check_release.py
pwsh -NoProfile -File setup/check_architecture.ps1
```

The first command checks the starter manifest, JSON, seven skill headers, simple internal
Markdown links and headings, conflict and restart cases for the copier, the hook self-test,
Git fixtures and the log tests. It must see actual tests. A simulated VSTest response checks
how the hook reads a report. Claude skill selection and live permissions need a separate run.
The second command compiles the starter checks with stand-ins for the test framework and a
blank engine namespace. It runs them on text and verifies that an untagged log line fails.
It does not compile the sample game or prove that MSTest discovered it.

For a deliberate change, review the diff, stage the intended changes, including new files and removals, then run
`python -B setup/check_release.py --refresh`. Check and stage `setup/starter.json`. It records
the engine tag, version, date, prerequisites and SHA-256 of the planning pack and tracked
starter files with LF endings. Planning filenames must remain unique when uploaded. This is a
drift check. Obtain the commit ID separately when [selecting a version](PLANNING_PACK.md).
Run both commands again on the committed tree. CI uses the same two checks on Windows.

## Verify a game separately

Use a disposable Windows profile and clean copies of **Empty** and **Player Controller**.
Pin and record the actual editor version (library reference 26.12.18), installed .NET SDK
(check for the required .NET 11 SDK), Python, Git, Claude client, template and playbook commit.
If a prerequisite is missing, report the lane unavailable. Never run a game in public CI with
personal credentials, saves or a live editor.

1. Run [FOUNDATION](../starter/PROMPTS.md) on each fresh project. Keep uploads off. Interrupt
   after copy, restart from the journal, and verify that a second preview preserves changes.
2. Confirm editor root, generated test project path and SDK. Follow [testing §3](../starter/docs/TESTING.md).
   Record the discovered and passing counts and the named architecture control. Try a
   deliberately failing rule, zero tests, an unstaged change and an early error followed by
   50 warnings. Require failure or explicitly incomplete evidence for each.
3. Use the [hook checks](../starter/.claude/hooks/README.md) in a real session. Check all seven skills
   are discoverable. Reopen the editor, reconnect in the correct folder and repeat the passing
   run. Repeat on the second template, keeping all failed observations.
4. Record evidence by ID in [the game](../starter/docs/EVIDENCE.md). Separately run the
   [beginner trial](../TRIAL.md) before making a claim about onboarding.
5. Check external engine reference links against [the documentation index](https://sbox.game/llms.txt)
   and the pinned engine source. Treat redirects, missing pages and temporary failures separately.
   A path match does not establish that a sample works. Publish only a reviewed summary.
