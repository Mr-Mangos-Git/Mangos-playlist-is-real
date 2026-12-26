# <GAME>: how to run and test

Kept by the builder. The playbook's `guide/SBOX.md` §4 says what each check is for; this file holds
how this game runs them.

## 1. What you need

- The s&box editor with the project open, and the editor connection (the `sbox` tool server, s&box's
  own `sbox-cli`) working: `editor_status` answers.
- The `sbox-docs` tool server (pinned in `.mcp.json`).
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

Without the editor connection: the editor logs **nothing on success**, so wait a few seconds and run
`python tools/log.py`. When the game's code doesn't compile it shows one line, once, `COMPILE FAILED`, without the
errors (the log line behind it: ✅ lab run on 26.12.18). A good compile after it leaves no line, so one older than your
last save may be fixed already.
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

Success ends with `Passed!  - Failed: 0`. The safety hook runs them before every commit that changes
`Code/`, `UnitTests/`, or a scene, prefab or script asset (`.claude/hooks/README.md`, 4). On a fresh
clone, open the project in the editor once first (it writes the test project file when it starts
with the `UnitTests` folder present). New pure rules get a test in the matching file; the code's
structure rules are in `ArchitectureTests.cs`. The tools have their own tests, which the hook runs before a commit
that changes `tools/`; from the project folder: `python -m unittest discover -s tools/tests`.

**A component without the engine:** game logic that lives in a component can often run in a plain test
too, as long as it asks for no physics, models, scene search or network ✅ tested in a real project (SIEGE,
2026-12-26); the `sbox-library` skill, `testing-and-verifying`, has the code.

**Tests that start the engine** (one passed in our small test project, with the editor open; not yet in a game; the
`sbox-library` skill, topic `testing-and-verifying`, has the start-up file and the `FACEPUNCH_ENGINE` variable it needs): for
behaviour a pure test can't reach, s&box's "Unit Tests" doc page shows how the test project starts
the engine so a test can build a scene and add components. Its start-up file runs before every test
in the project, so time the whole run before and after adding it. Before relying on one, check that
it runs with the editor open, keeps the test run quick and gives the same result every run: the
safety hook runs every test before each code or scene commit, so a slow or flaky one slows or blocks
them all. If one is, take out the test and the start-up file, and say so in your report: removing an
unreliable test isn't weakening one. Write here how it went, and send a playbook submission.

## 4. Through the editor connection

s&box's skill (`sbox-cli --skill`) has the general way of working; the `sbox-library` skill's
`agent-tools` topic has the tools by name and the traps. In brief: find tools with `search_tools` and use the arguments their schema
gives; change scenes and prefabs through the editor's tools, not by editing their files; read new log
lines with `read_console` and its `since` cursor; take screenshots for anything visual, and for
something the player can't see (a hit area, a ray, a path), draw it first with debug drawing behind the
dev gate (the playbook's `guide/SBOX.md` §4).

<How to load the right scene, start play, run dev commands and read their results, as this game
does it. Fill in during M1.>

## 5. The smoke check

A short, fixed run through the core loop, done through the editor connection at the end of every
milestone, fix or refactor (`CLAUDE.md`, definition of done). It catches breaks in older features that
unit tests can't reach. Each line: the dev command, then the log line that proves it worked. Add a line
for each new feature, and for a break found in play that no unit test can reach 🔶 (the check that showed
it: a dev command and its log line); keep the whole run to a few minutes. **Give exact spots:** a command
that places or points something takes the place as a value, so nothing depends on where the mouse points ✅
tested in a real project (SIEGE, 2026-12-24). **Then read the console for the whole run** 🔶: `read_console` with `minimumLevel` Warn, from
the cursor taken before the first command. A new error or exception fails the check, even if every line
above passed; explain each new warning in the report. Some real failures only log a warning, such as a
client spawning an object it isn't allowed to (s&box engine `GameObject.Network.cs`, 26.12.08a;
`read_console` filters by level; checked 2026-12-10).

| # | Do (dev command) | Expect (log line) |
|---|---|---|
| 1 | <`mygame_host`, then `mygame_start`> | <`[Tag] match started`> |

## 5b. Dev console commands

| Command | Does |
|---|---|
| `<prefix>_status` | <prints the game's state: the first command to write> |
| `<prefix>_mark` | 🔶 Writes a numbered `[<Tag>] [MARK n]` line with the game's state (what `_status` prints, plus the match's random seed if it has one), so <OWNER> can flag a moment in a play-test and keep playing. A spare key such as Insert can do the same, checked in dev builds only |
| `<prefix>_tune <name> <value>` | 🔶 Changes one feel number while <OWNER> plays; alone, it lists the numbers it can change with their values and sensible ranges. One command for all of them. A changed value lasts until the editor restarts. Once <OWNER> picks a value, it becomes the tuning class's default and a line in `docs/DECISIONS.md`, and leaves the list |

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
| What the player sees or hears (HUD, effects, sounds) | A screenshot through the editor connection, plus the state behind it from a dev command or the log; draw what's invisible first (§4) |
| Keys, menus or the camera | Through the editor connection: the menu closes and the game still takes input. Real keys and mouse are <OWNER>'s to try (the PT prompt): list it under "What to try by hand" in the report and carry on |
| Networking | A second instance (§6): what the client sees, the host leaving (**Migrate host to new instance**), and the same event arriving twice |
| Saved data | Load a kept old save and check its values; also a first start with no save (the playbook's `guide/NOT_YET_COVERED.md`, saved data) |
| Shared code | One other place that uses it, including scenes and prefabs, which a code search misses |
| Performance | Measure before and after, with the PC, the settings and how much was on screen (the `sbox-library` skill's topic `performance`) |
| What an upload includes | `publishing_preview` and the wizard's warnings (the playbook's `guide/NOT_YET_COVERED.md`, publishing) |
| Whether a new player gets it | A fresh-player test (the playbook's `guide/WORKFLOW.md` §10) |

## 6. Multiplayer

<How to host and join a second local instance, and what can be checked from the host. Fill in when
multiplayer arrives.>

Friends on their own PCs can join before the game is published: the `sbox-library` skill's topic
`networking-at-scale` has the steps, and what the owner must not do while they play.

s&box's host-migration warnings `SB3002` to `SB3006` (`docs/CODING_STANDARDS.md` §1.6) come from `dotnet test` and
`dotnet build`, never from `compile_status` (✅ lab run on 26.12.18, `SB3003`): read them there after a change to
multiplayer code. A second run with nothing changed prints none; `dotnet build --no-incremental` prints them again.

## 7. The safety hook

`python .claude/hooks/guard.py --selftest` must print `selftest: OK` after any change to the hook.
What it blocks: `.claude/hooks/README.md`.

## 8. Generated files

<Files a script writes (if any), which the builder changes through the script, never by hand, and
which the review leaves out of its diff.>
