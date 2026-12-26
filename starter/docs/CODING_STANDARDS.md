# <GAME> coding standards

Kept by the builder. Before writing code, read the sections for the area you're changing.
`game-review` checks milestones, refactors and big fixes against all of it. Rules marked **[test]**
have automated checks in `UnitTests/ArchitectureTests.cs`. Failures stop the configured Claude Code
commit hook. Check which rules actually ran (§7). Review the rest by hand. A different design
requires a decision record (`docs/adr/`) and matching changes to the standards and tests.

Adapted from a real project's (SIEGE) standards (Mango's vibe-coding playbook, starter/).

## 1. Architecture invariants (must)

A part marked 🔶 is a draft (`CLAUDE.md`, "Lessons for the playbook", says what that allows); a part
marked **[test]** has a check. When inactive, report why and review any applicable code.

1. **s&box is not Unity [test: Unity-only names].** Start from the `sbox-library` skill's topic for
   the area (`.claude/skills/sbox-library/`: what s&box already offers, which to pick, old patterns,
   traps). Check every engine API against code in this project that already uses it,
   `Sandbox.Engine.xml` (the installed version), the editor's `get_component_type`, the `sbox-docs`
   server or the API pages as text; never use one marked Obsolete. The playbook's `guide/SBOX.md` §3
   has the translation table.
2. **One owner per value.** Keep shared gameplay defaults in `<Namespace>.Tuning`. Give a feature's
   own settings to a small typed settings class or custom resource when useful. Name that owner in
   `docs/SYSTEMS.md` and record units, allowed range and default at the definition. Gameplay reads
   that value and UI reads the result. For example, changing a door delay in its settings should
   change the countdown and opening time together. Test their agreement and the designed boundary.
   Adding a weapon should require no change to the door settings.
   Keep code literals for asset paths and colours in `<Namespace>.GameAssets`, using partial files
   by feature as needed **[test]**. Once this class exists, checks flag common literals in other
   types, even in the same file. Local prefab and scene paths there must exist under `Assets/`
   **[test]**. Check the upload for code-only dependencies (`docs/GOTCHAS.md`, Publishing). Record
   every external or AI-assisted asset in `docs/ASSETS.md` in the change adding it.
   **Many of one kind** 🔶: when the design has many of one kind of thing (items, abilities,
   levels), the plan decides in `docs/adr/` where they live: rows in one code table or one
   s&box custom asset each (a `GameResource`: a small JSON
   file edited in the editor and reloaded while the game runs; s&box docs,
   `assets/resources/custom-assets`, checked 2026-12-10). Either way, code reads a thing's data and
   never branches on its name or id.
3. **Looks only read state.** Visual and UI code reads the game's state and never decides game rules.
   Rules step in `OnFixedUpdate`, a fixed step that runs the same at any frame rate; visuals and UI
   update in `OnUpdate` (s&box docs,
   `scene/components/component-methods`, "OnFixedUpdate", checked 2026-12-10).
4. **Dev commands are gated [test].** Every dev console command starts with
   `if ( !DevMode.Allow() ) return;`, so it does nothing in a published build. `DevMode` is the game's
   one dev gate: open in the editor and in local builds (a package ident starting `local.`), closed in a
   published one, as in a real project (SIEGE).
   Debug drawing and live tuning sit behind it too (`docs/TESTING.md` §5b).
5. **Reuse before you build** 🔶 (a draft: the playbook's principle 6 and `guide/FAILURE_MODES.md`
   §3). A new system or helper only when `docs/SYSTEMS.md` and a search for the word (and its
   synonyms in `docs/TERMS.md`) show nothing that already does the job, or the plan or the report
   says why something new is needed: a new one with its reason given isn't a breach. A task that
   changes something the game already has finds it the same way and changes it; it doesn't build a
   second one beside it, unless a reason is given the same way. Every first-level folder under
   `Code/` that holds a file is named in `docs/SYSTEMS.md`, and every first-level `Code/<Folder>`
   the map names exists and holds a file **[test]** (those two parts are checked, so they are never
   skipped; the first is ✅ tested in a real project (SIEGE)). Change a row in the same commit as its folder.
6. **Host work survives the host leaving** 🟡 (a multiplayer game that keeps s&box's default, host
   migration). Plan for a graceful transfer using synced state. Work waiting on the old host is lost.
   Check the installed build for changed inspector properties, hidden objects and host loss (`docs/TESTING.md` §6). So a deadline is a `[Sync]` `TimeUntil` the host checks each tick, not an
   `Invoke`, an `await` or a plain timer; a loop the host runs is driven each tick from synced state,
   and any loop the old host was running is started again in `OnBecameHost`; anything the host must
   remember is `[Sync]` (a `GameObjectSystem` can hold it too). The engine's warnings `SB3002` to
   `SB3006` flag breaches in what `dotnet test` and `dotnet build` print, and in Visual Studio and Rider
   (`docs/TESTING.md` §6). A game that sets **Destroy Lobby When Host Leaves** instead records that
   in `docs/adr/`. (s&box docs, `networking/host-migration`, checked 2026-12-10.)
7. **The host decides** 🟡 (a multiplayer game). Values that decide the game (health, score, round
   state) belong to the host: `[Sync( SyncFlags.FromHost )]`, or a host-owned object. A client asks with
   an `[Rpc.Host]` call; the host checks who asked (`Rpc.Caller`) and that the request makes sense
   before changing anything. Client spawning and destroying are off (Project Settings > Multiplayer;
   both are on by default) unless a decision record says the game needs them; Facepunch's own Sandbox
   game turns client spawning off. Each networked thing gets a row in `docs/SYSTEMS.md`, "Who owns
   what", in the commit that adds it. (s&box docs,
   `networking/sync-properties`, `rpc-messages` "Caller Information", `connection-permissions`;
   engine `NetworkingSettings.cs` and `game/addons/sandbox/Code/GameLoop/GameManager.cs` at
   26.12.08a; checked 2026-12-10.)
8. **Game logic lives in `Code/`** 🔶 **[test]**. Rules, behaviour and UI logic are C# in `Code/`, where
   the tests and the review can see them. No script assets (`.csx` files) and no visual scripting
   (ActionGraph: `.action` files, or a graph set on a component in the inspector) unless
   `docs/DECISIONS.md` says why. The test fails on a `.csx` or `.action` file and on any `.scene` or
   `.prefab` under `Assets/` that holds a graph, and names the file; it allows only the files listed
   in `AllowedLogicFiles`. **What the test can't see** (so the reviewer looks for it): a graph saved
   anywhere else, and a script typed into a component's event row in the inspector (the built-in
   `Button` and `Door` have such rows; s&box calls it a `Doo`). That script is saved in the scene or
   prefab too, as text or blocks, and game logic in one breaks this rule. **If you find one your
   task didn't make:** don't rewrite or remove it inside another task. Tell <OWNER>, and ask whether
   it moves to C#, as its own task, or stays, with the reason in `docs/DECISIONS.md` and, where the
   test names the file, the file in `AllowedLogicFiles`. If the test is failing and the answer, or
   the move, has to wait, list the file for now, with a line in `docs/DECISIONS.md` saying what it
   waits for, and write it under next steps in `PROGRESS.md`. Take it off the list when its logic
   has moved. (s&box docs, `code/scripting/script-files` and `actiongraph`, checked 2026-12-10: both
   are real s&box features, aimed at quick or no-code work. Engine at 26.12.18, checked 2026-12-22:
   `game/addons/benchmark/Assets/scenes/actiongraph.scene` and
   `game/addons/benchmark/Assets/prefabs/snapshotbox.prefab` for how a graph on a component is
   saved; `engine/Sandbox.Engine/Systems/Doo/` and
   `engine/Sandbox.Engine/Scene/Components/Map/Button.cs` for the event script.)
9. <The game's own rules, added as the design decides them, such as saved-data formats. Each short,
   with the reason.>

## 2. Shape of the code

- **Files stay focused.** At most 500 lines per `.cs` or `.razor` file under `Code/` **[test]**.
  Separate responsibilities for a design reason. Avoid splitting one routine into arbitrary chunks.
  For an existing larger file, record why in `docs/DECISIONS.md`. Its test allowance may only shrink.
- **Deep modules:** a lot of behaviour behind a small interface. Before adding a class, ask whether
  deleting it would make the complexity vanish (it was a pass-through) or spread to its callers (it
  earns its place).
- **A seam only where something varies.** One implementation is a guess; add the interface when the
  second one arrives.
- **Accept dependencies, return results.** A rule that tests need is a pure static (or a plain class)
  next to the component that uses it, fed its inputs, returning its answer. A whole area of such code
  with its own folder (a rules engine, a simulation, a bot's brain) is listed in `EngineFreeFolders`
  in `UnitTests/ArchitectureTests.cs` **[test]**: nothing there reaches for input, the clock, the
  scene, the network or live components, so tests, bots and balance runs can use it.
- **Names follow `docs/TERMS.md`.** New game words go there in the same commit.
- Don't add a dependency, library or package without telling <OWNER> why.

## 3. Tests

- Every new pure rule gets a test; pull the rule out of its component into a pure static if needed
  (those tests are the fastest). Logic in a component: a plain test can often run it. If it needs the
  engine, a test that starts the engine may reach it (`docs/TESTING.md` §3 has both). Otherwise check it
  through the editor.
- **A bug fix starts with a test that fails on that bug,** where a seam can reach it (`game-bug`).
- Test behaviour through public interfaces, not internals: a test that breaks on a refactor that
  didn't change behaviour is testing the wrong thing.
- **Expected values come from an independent source** (a worked example, a number the design states,
  a hand-checked case), never recomputed the way the code does it. Reading inputs from `Tuning` is
  fine.
- **Never weaken a test to get a pass.** Don't change what an existing test expects, loosen it, skip it
  or delete it to make the code pass; rewriting a test that still checks the same thing is fine (an
  unreliable test: `docs/TESTING.md` §3). If a test looks wrong, say so in your report with the
  reason. Change what it expects only when the design says the behaviour changed (name the line in
  your report) or <OWNER> confirms what's right, asked in the game's words (record that in
  `docs/DECISIONS.md`). If <OWNER> is unavailable, pause the affected task and record the question,
  failing case and working location under next steps in `PROGRESS.md`. Preserve other changes and
  work on independent tasks separately. A local stash is neither a backup nor part of a fresh clone.
  Follow `docs/TESTING.md` §3 for intermittent failures, substitute evidence and review dates.
- **Red before green,** one slice at a time: write one test, watch it fail, then write the least code
  that passes it, then the next. A test never seen failing may not test anything.
- **When the work is done, break each new rule on purpose,** at every place that uses it, and see a test
  fail each time ✅ tested in a real project (SIEGE, 2026-12-24: one rule could be taken out in six places
  with every test still passing). Use a fresh disposable copy. Follow the isolation check in
  `PROMPTS.md` RESTORE before opening or running it. Stop if live saves or services could
  be affected. Use stand-ins for calls to real files, editors or networks. Generate missing
  test projects only in isolation. Builds can share output under s&box 🟡 (26.12.18,
  `Templates/Project.cs:32`). Never run the copies' builds, tests or commit checks together.
  Keep the failure evidence. Close the copy, confirm the original project path, rebuild the
  unchanged original and rerun its tests before play. Keep the copy until cleanup is approved.
- **A rule that remembers something** (a state, a timer, a target) **gets a table before its code** 🔶:
  what it remembers down the side, what can happen along the top, the right result in every box. Keep it
  in the plan, or in a comment above its tests. One test for each box, and one that sends events in a
  random order (with a seed). Found faulty twice: build it again from the table instead of patching it.
  (In one milestone of a real project (SIEGE) most faults were in such rules, and more than half of those
  came from the fix before. The table is untried: say in your report whether it helped. Last checked
  2026-12-26.)
- Tests are fast and give the same result every run (seed any randomness).

## 4. Comments and logs

- Comments say **why**, in a line or two, and cite the design section a rule comes from (`§4.2`).
  No notes to yourself, no session history. A longer reason belongs in a decision record.
- Log lines start with `[<Tag>]` **[test]**. Temporary probes start `[<Tag>] [DEBUG-xxxx]` (a unique
  tag, so `tools/log.py` shows them and they're easy to find) and are removed before the commit
  **[test]**.

## 5. Code smells (judgement calls for the reviewer)

Each is a hint, not a hard breach; the rules above win where they disagree.

- **Mysterious name:** the name doesn't say what it does or holds → rename it.
- **Duplicated code:** the same logic in two places → one shared helper.
- **Feature envy:** a method that mostly uses another class's data → move it there.
- **Data clumps:** the same few values always travel together → give them a type.
- **Primitive obsession:** a bare int, float or string standing in for a game concept → a small type
  or enum.
- **Repeated switches:** the same `switch` on the same enum in several places → one table.
- **Flag soup:** several true/false flags for one thing's mode (`isJumping`, `isDashing`) that can
  contradict each other → one state (an enum) with clear changes between states. Things that really are
  independent (what it's doing, what it's carrying) get a state each.
- **Shotgun surgery:** one change forces edits in many files → gather what changes together.
- **Divergent change:** one file edited for several unrelated reasons → split it.
- **Speculative generality:** hooks or parameters for needs nothing has yet → remove until needed.
- **Message chains:** long `a.B.C.D` reaches → one method on the first object.
- **Middle man:** a class that only passes calls on → call the real target.
- **Refused bequest:** a subclass that ignores most of what it inherits → composition instead.
- **Left behind:** code a change made obsolete → delete it in the same change (a component may still be
  on a scene or prefab: `docs/GOTCHAS.md`).

## 6. Scope

- Change what the task needs and nothing else (`CLAUDE.md`, the target and the fence). Don't
  reformat or rename code you aren't otherwise changing.
- Tidy what you touched 🔶 (a draft: the playbook's principle 7), or say in the report why not (a skip
  with its reason given isn't a breach); bigger restructuring waits for a TIDY session after a survey.
- Don't redo finished milestones: a change to a finished system goes in the `PROGRESS.md` backlog
  unless the build plan schedules it.
- Nothing from an UPCOMING section is built until `GAME_DESIGN.md` §0.1 schedules it.

## 7. What the architecture tests can't see

Run `dotnet test --logger "console;verbosity=detailed"` from `UnitTests/` and read `Architecture scan`.
Record the source count, GameAssets owners, dev command count and configured engine-free folders.
**Inactive means no coverage.** Before relying on a rule, add the missing owner or configuration
and show a real violation fails in a copy. Look at `Review` lines for ambiguous names like `gameObject`.

The scanner reads C# and explicit Razor code blocks, including uppercase file extensions. It skips
`obj/`, `bin/` and `Properties/` under `Code/`. Check the reported file list against the change. It cannot
resolve symbols. Review inline Razor, nested interpolation and raw string expressions, aliases across
files, generated code, values built from pieces, helpers and indirect calls. Check type names and
namespaces when a project type resembles an engine type. Review every exception and reproduce
suspect results with a small fixture before changing a rule.

The smell list and parts of §2 and §3 are adapted from Matt Pocock's skills (MIT licence; see
`.claude/skills/CREDITS.md`). Flag soup comes from Robert Nystrom, *Game Programming Patterns*, "State".
