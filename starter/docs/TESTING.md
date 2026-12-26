# <GAME>: how to run and test

Kept by the builder. The playbook's `guide/SBOX.md` §4 says what each check is for; this file holds
how this game runs them.

## 1. What you need

- For editor checks confirm the open `.sbproj` and its folder with <OWNER>. The editor
  connection is optional. If enabled, also compare `editor_status` → `Paths.ProjectRoot`.
  Recheck after moving, cloning or restarting. Stop on a mismatch.
- **Before opening or running a second copy**, follow the isolation check in `PROMPTS.md`
  RESTORE. Protect live saves and services. If unsure, stop at file checks. Run only one
  build at a time and rebuild the original afterwards (`docs/CODING_STANDARDS.md` §3).
- Use installed XML and official documentation for API checks. The optional `sbox-docs` server
  requires an explicit opt-in after reviewing `.mcp.example.json`. Keep local paths out of shared files.
- The .NET 11 SDK for the unit tests (`dotnet --list-sdks` shows an 11.x line). s&box builds game and
  test projects for .NET 11 since 26.12.08; `sbox-cli` also needs the .NET 11 runtime, which the SDK
  includes.
- Python 3 for the safety hook and `tools/log.py`.

**On a new PC:** <what isn't on GitHub: programs, add-ons, settings and paths of this PC, saved data. The
restore check fills this in (`PROMPTS.md`, RESTORE).>

## 2. Compile check

The editor recompiles when a `.cs` or `.razor` file is saved. After the last edit, wait a second or two (before
that the answer can be about the old code 🟡), ask
`editor_status` until `IsCompiling` is false, then read `LastCompileSucceeded`; `compile_status` gives,
per compiler, the `Errors` and `Warnings` counts and a list of current ones with the file (at most
50 per compiler, errors first: go by the counts; its line numbers are too high, so go by the message, or take
the line from `dotnet test`). **The warnings count doesn't creep up** 🔶: the sum
of `Warnings`, kept in `PROGRESS.md` (the foundation session records the first). A change that adds a
warning fixes it, or explains it in the report and updates the count; an obsolete-API warning
(`CS0618`) also gets a backlog row in `PROGRESS.md`. s&box marks APIs obsolete within months: two
classes a July 2026 guide used were obsolete by December (engine `CitizenAnimationHelper.cs` and
`ClothingContainer.Dressing.cs` at 26.12.08a; checked 2026-12-10).

Without the editor connection, have <OWNER> check the editor's compile result and warning
count for the latest change. Record missing results as unverified. Run `python tools/log.py all`
**first** to get every complete new line including duplicates. For a quick scan instead,
`python tools/log.py` summarises at most the latest 70 messages. Both views advance the same
cursor. `python tools/log.py reset` clears that position and saved overflow so you can replay
the current file. Archive what you need before rotation or reset.

The summary can show `COMPILE FAILED` once, without the errors, for a broken reference in the
raw log (✅ lab run on 26.12.18). A good compile leaves no line, so a failure older than your last
save may be fixed already.
**No line doesn't prove it compiled:** the log has it only when the project has an `Editor/` folder, as s&box's game
templates do, and an error in that folder's own code leaves nothing 🟡 (the `sbox-library` skill,
`testing-and-verifying`). `dotnet test` (§3) builds the same code and names the errors, except code that only the
editor refuses. A compile that fails while the editor starts shows as `Compile of '<project>' Failed:` and its errors
(their line numbers are too high as well).

The final proof is starting play and running something that only exists in the new code. If a change seems to do
nothing, first check that it was compiled and loaded: with the editor connection, the build number (the `sbox-library`
skill, `testing-and-verifying`, "The compile check, exactly") ✅ tested in a real project (SIEGE).

## 3. Unit tests

```
cd UnitTests
dotnet test
```

On a fresh clone, complete §1's isolation check first. Start or restart the editor with
`UnitTests/` present to generate the project. A pure rule can run without starting the engine, but building this project still requires
the installed engine references, generated project and suitable SDK. Record the editor and SDK
versions, generated project path, test counts and failures. An absent SDK or project is **unavailable**.

Stage the intended test inputs in a **separate command** before an ordinary `git commit` or
`git commit --dry-run` through Claude Code. Inspect `git diff --cached` and `git status`.
Keep the tested files unchanged until the commit. The configured hook runs the suite for changes to
`Code/`, `UnitTests/`, `docs/SYSTEMS.md`, project and test settings files, and relevant assets
including scene and prefab deletions.
Check `.claude/hooks/README.md` for the exact triggers and supported command forms. Outside
that hook run these checks yourself. From the project root run the tools' separate tests with
`python -m unittest discover -s tools/tests`.

For the guard's test run, use a fresh temporary results directory. The equivalent command in
`UnitTests/` is `dotnet test --settings ../.claude/hooks/guard.runsettings --logger "trx;LogFileName=guard.trx" --results-directory "<new temporary directory>"`.
Require a successful exit, a newly written TRX with tests run, zero failures and a pass for
`ArchitectureTests.SystemsMapNamesEveryCodeFolder`. Zero discovered tests is an error. Review
the architecture scan and any inactive checks (`docs/CODING_STANDARDS.md` §7). For a fresh
setup, show an intentional failure in a disposable copy, correct it and repeat after reopening.

**A component without the engine:** game logic that lives in a component can often run in a plain test
too, as long as it asks for no physics, models, scene search or network ✅ tested in a real project (SIEGE,
2026-12-26); the `sbox-library` skill, `testing-and-verifying`, has the code.

**Tests that start the engine** (one passed in our small test project, with the editor open; not yet in a game; the
`sbox-library` skill, topic `testing-and-verifying`, has the start-up file and the `FACEPUNCH_ENGINE` variable it needs): for
behaviour a pure test can't reach, s&box's "Unit Tests" doc page shows how the test project starts
the engine so a test can build a scene and add components. Its start-up file runs before every test
in the project. Record `FACEPUNCH_ENGINE` availability and time the whole suite before and after.

**An intermittent failure is evidence.** Save the failing input, seed, editor and SDK versions,
startup configuration, timings and redacted output. Reproduce under the same conditions and
investigate the product and test. A later pass alone does not settle it.

- **New experiment.** Before making it required, repeat with the editor open. If unreliable, keep
  the reproducer, assign an owner and review date, and record what remains untested in `PROGRESS.md`.
  Keep shared startup in place for every test that needs it.
- **Required regression.** Keep the failure visible. Any temporary quarantine needs <OWNER>'s
  decision in `docs/DECISIONS.md`, a tracked issue, named owner, deadline and restoration test.
  Identify the missing behaviour and run a substitute check that proves it. Verify a second
  test using the same startup still runs. Report quarantined cases separately. Without replacement
  evidence the affected change stays unverified. Restore the check and close the issue after a
  repeatable failure before the fix and clean reruns after it.

## 4. Through the editor connection

Optional. Without it, give <OWNER> the exact editor actions, expected results and evidence
to return. Don't switch to shell control of the editor without permission.

s&box's skill (`sbox-cli --skill`) has the general way of working; the `sbox-library` skill's
`agent-tools` topic has the tools by name and the traps. In brief: find tools with `search_tools` and use the arguments their schema
gives; change scenes and prefabs through the editor's tools, not by editing their files; read new log
lines with `read_console` and its `since` cursor; take screenshots for anything visual, and for
something the player can't see (a hit area, a ray, a path), draw it first with debug drawing behind the
dev gate (the playbook's `guide/SBOX.md` §4).

Review each MCP request, its arguments and the selected project. Keep `call_tool` and `call_tools`
on per-request approval. Require explicit approval for writes, scripts, console commands or
external sharing. A batch can include several changes and a partial execution.

<How to load the right scene, start play, run dev commands and read their results, as this game
does it. Fill in during M1.>

## 5. The smoke check

A short, fixed run through the core loop, done in the editor at the end of every
milestone, fix or refactor (`CLAUDE.md`, definition of done). It catches breaks in older features that
unit tests can't reach. Each line: the dev command, then the log line that proves it worked. Add a line
for each new feature, and for a break found in play that no unit test can reach 🔶 (the check that showed
it: a dev command and its log line); keep the whole run to a few minutes. **Give exact spots:** a command
that places or points something takes the place as a value, so nothing depends on where the mouse points ✅
tested in a real project (SIEGE, 2026-12-24).

**Manual route 🔶.** Give <OWNER> the same commands and expected lines. Check the project and
build, then capture the full console locally from startup through each step and teardown.
Record the actual markers, errors and warnings. Share only redacted results. New errors fail
the check. Explain warnings. If anything is missing or cut off, repeat a shorter step or
record incomplete coverage. Report this as a manual check. Don't claim MCP verification.

**With the connection**, read after each step including startup and teardown.
On 26.12.18, `read_console` keeps the
newest 50 matches by default, at most 500, from a 2,000-entry buffer. Its cursor advances past
**all** entries, even ones filtered out (engine `Systems/Mcp/TopLevelTools.cs` and `LogBuffer.cs`).

1. Take a baseline with `limit: 1` before starting. Save the session, project, step and cursor.
   Wait for each command's expected result. Capture that evidence separately, with its own read
   from the same baseline. An absent expected marker needs investigation.
2. Read twice from **the same saved cursor** with `limit: 500` and no text filter. First request
   `minimumLevel: Error`, then `minimumLevel: Warn` (includes errors). Keep both replies and end
   cursors. Never advance the second request to the first reply's cursor.
3. Any new error or exception fails the check. Explain every new warning and investigate refused
   actions. Mark coverage **incomplete** if a reply hits its cap, the cursor moves back, a restart
   or reconnect breaks continuity, or 2,000 or more entries could have arrived (compare each
   returned cursor with the start). Use a complete independent capture or repeat a shorter
   step. A quiet final read cannot repair a gap.
4. Carry the last verified end cursor into the next step. Verify this procedure with an early
   error followed by 50, then 500 distinct warnings, over 2,000 entries, a restart and a quiet
   control. Only a complete, clean run with the expected results passes.

| # | Do (dev command) | Expect (log line) |
|---|---|---|
| 1 | <`mygame_host`> | <`[<Tag>] hosting`> |
| 2 | <`mygame_start`> | <`[<Tag>] match started`> |

## 5b. Dev console commands

| Command | Does |
|---|---|
| `<prefix>_status` | <prints the game's state: the first command to write> |
| `<prefix>_mark` | 🔶 Writes a numbered `[<Tag>] [MARK n]` line with the game's state (what `_status` prints, plus the match's random seed if it has one), so <OWNER> can flag a moment in a play-test and keep playing. A spare key such as Insert can do the same, checked in dev builds only |
| `<prefix>_tune <name> <value>` | 🔶 Changes one feel number while <OWNER> plays; alone, it lists the numbers it can change with their values and sensible ranges. One command for all of them. A changed value lasts until the editor restarts. Once <OWNER> picks a value, it becomes the owning setting's default and a line in `docs/DECISIONS.md`, and leaves the list |

Every one starts with the dev-build gate (`if ( !DevMode.Allow() ) return;`; the architecture tests
check it). So does debug drawing. **The first command also makes `DevMode`** 🟡, the gate
`docs/CODING_STANDARDS.md` §1.4 describes: one small class, with the rule "is this a dev build?" as a
pure function and a unit test (as in a real project (SIEGE)). Check each engine API it uses
(`docs/CODING_STANDARDS.md` §1.1) and add it to `docs/SYSTEMS.md`.

## 5c. Which extra check for which change 🔶

The definition of done adds the check that matches the change: the one that could still show it's
wrong. The labels live where each check is explained.

| The change touches… | Also check |
|---|---|
| A game rule (a number, a cost, who wins) | A unit test, seen failing before the code that passes it (`docs/CODING_STANDARDS.md` §3) |
| What the player sees (HUD or effects) | Capture a screenshot and the matching state from a command or log. Draw invisible geometry first (§4). |
| Sound | Match a numbered marker such as `[MARK 3]` to the event, listener, mixer route and play count. Have a person listen in context or review a recording. Try one correct play, a muted route, an accidental double play and a remote listener if relevant. Record **listening pending** if nobody listened. A trigger or screenshot cannot prove audibility. |
| Keys, menus or the camera | In the editor, check the menu closes and the game still takes input. Ask <OWNER> to try real keys and mouse (PT). Keep dependent tasks on hold until verified. |
| Networking | A second instance (§6): what the client sees, the host leaving (**Migrate host to new instance**), and the same event arriving twice |
| Saved data | On copies, test first launch, current and older saves, future versions, invalid values, truncated files and interruption. Check the last good save survives and future data stays untouched (library topic `game-loop-and-saving`). |
| Shared code | One other place that uses it, including scenes and prefabs, which a code search misses |
| Performance | Measure before and after, with the PC, the settings and how much was on screen (the `sbox-library` skill's topic `performance`) |
| What an upload includes | Check the wizard's file list and warnings. If connected, compare `publishing_preview` too (the playbook's `guide/NOT_YET_COVERED.md`, publishing). |
| Whether a new player gets it | A fresh-player test (the playbook's `guide/WORKFLOW.md` §10) |

## 6. Multiplayer

<How to host and join a second local instance, and what can be checked from the host. Fill in when
multiplayer arrives.>

Keep the build, settings, owners, timestamps and both screens' values for each step. Compare
a local second instance with the same scene on two real PCs before claiming network coverage.

| Exercise | What to compare |
|---|---|
| Change synced values **after** joining | On a networked root and its `Snapshot` child the root owner writes, or the host if unowned. Check both clients receive the update. Repeat with `FromHost` written by the host. An independent `Snapshot` has no ongoing updates. Test a refused writer too. |
| Start a countdown and request one pickup twice | Validate caller, eligibility and pickup ID on the host. Both screens show one reward and a single deadline. |
| Transfer while the pickup is pending | Use **Migrate host to new instance**, then test a graceful host disconnect separately. With migration enabled, check one continuing timer and exactly one award for a valid retried request. Repeat the sync checks and compare a changed `[Property]`, an object hidden from the next host and ownership after departure. Keep essential state synced and visible. |
| Client disconnects, rejoins and a new player joins late | Verify ownership, consumed items, scores and remaining time agree. No second award. |
| Host crashes or loses connection | Use a disposable test session. Expect the session to end. Check a clear return path and no invented reward. |
| Host deliberately closes the lobby | With **Destroy Lobby When Host Leaves** enabled, expect closure instead of transfer. Record the policy and confirm all clients leave. |

For remote tests agree the audience and download scope with <OWNER> first. Follow
`networking-at-scale` and `docs/ASSETS.md`. Start with one approved tester and a stripped project.
Check onward invitations and compare received files to the approved list. Share only consented,
redacted evidence. No wider test while delivery or retention is unclear.

s&box's host-migration warnings `SB3002` to `SB3006` (`docs/CODING_STANDARDS.md` §1.6) come from `dotnet test` and
`dotnet build`, never from `compile_status` (✅ lab run on 26.12.18, `SB3003`): read them there after a change to
multiplayer code. A second run with nothing changed prints none; `dotnet build --no-incremental` prints them again.

## 7. The safety hook

Check `onFailure` is `block` for the edit and command hooks. A rejected edit needs a deliberate
correction. The hook never repairs it automatically. `python .claude/hooks/guard.py --selftest`
must print `selftest: OK` after any change to the hook.
What it blocks: `.claude/hooks/README.md`.

## 8. Generated files

<Files a script writes (if any), which the builder changes through the script, never by hand, and
which the review leaves out of its diff.>
