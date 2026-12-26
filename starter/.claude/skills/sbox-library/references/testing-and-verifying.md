# Testing and verifying: proving a change works

Label: 🟡 (✅ where marked) | s&box 26.12.18 | Last checked: 2026-12-21 (our own tests: 2026-12-26) | Sources: the engine at the tag
(the editor's tools in `game/addons/tools/Code/Mcp` and `engine/Sandbox.Engine/Systems/Mcp`,
`Sandbox.AppSystem/TestAppSystem.cs`, `Sandbox.SolutionGenerator`, `Sandbox.Compiling`, the engine's own
tests), the live tool list of a 26.12.08a editor, docs `code/advanced-topics/unit-tests` and
`networking/testing-multiplayer` (commit 9ac735b), our own tests
API types: Sandbox.TestAppSystem, Sandbox.Application, Sandbox.ConVarAttribute, Sandbox.ConCmdAttribute, Sandbox.ConVarFlags, Editor.Mcp.McpToolAttribute, Sandbox.Input, Sandbox.CameraComponent, Sandbox.Rpc, Sandbox.PlayerController, Sandbox.Scene, Sandbox.TimeUntil, Sandbox.RealTimeUntil, Sandbox.GameObjectSystem, Sandbox.NetworkOrphaned, Sandbox.Component.ILogListener

This topic adds to two others and doesn't repeat them: topic `agent-tools` (tool names, the eight listed
tools, the two-player recipe) and `docs/TESTING.md` (this project's checks: compile, smoke check, dev
commands, which check for which change).

## Contents
- Which check, for what
- The compile check, exactly
- Unit tests: pure, or with the engine started
- Checking in play mode through the tools
- Dev commands for tests
- A second instance and the host leaving
- Test the view, controls and host decision
- Bots that use the same controls
- Does a scripted action count as a press?
- Slow motion, hit-stop and faster tests
- A quick performance check
- Old patterns: don't use
- Traps
- Small examples
- Read more

## Which check, for what

| What you're proving | Check | Not |
|---|---|---|
| It compiles | `editor_status`, then `compile_status` | `dotnet build`, an empty console |
| A pure rule (a number, a cost, who wins) | A unit test, no engine | Play-testing by hand |
| Game logic in a component that needs no physics, models or scene search | A plain unit test that makes the component itself ("Components in a plain test", below) | Starting the engine for it |
| Behaviour that needs a real scene | A test with the engine started (`TestAppSystem`), if it runs reliably; otherwise the editor | |
| What the player sees | `camera_screenshot` in play mode, plus the state behind it from a dev command | `editor_camera_screenshot` (that's the scene view) |
| A HUD or menu | The `ui_*` tools in play mode (`ui_panel_dump`, `ui_pixels`, `ui_hit_test`) | Judging colours from a screenshot |
| Multiplayer | A second instance, as host and client | One editor in play mode (it's host and client at once, so ownership bugs don't show) |
| Keys, mouse, feel | The owner, with real keys: **no tool presses keys or clicks** (a gated dev system can script a press: below) | |
| Nothing else broke | The smoke check (`docs/TESTING.md` §5), with the console read at `Warn` | |

All 🟡 unless marked.

## The compile check, exactly

✅ tested in a real project (SIEGE) for the loop; the detail is from the tool code. 🟡
- Only a saved `.cs` or `.razor` file starts a compile; a scene, prefab or asset edit compiles nothing.
- **`editor_status`:** wait until `IsCompiling` is false (it's also true while a compile is queued),
  then read `LastCompileSucceeded` (true, false, or null before the first build) and `LastCompileErrors`.
- **Is that your last edit's compile?** The editor starts one once no file has changed for a tenth of a second
  (`FileWatch.cs:163`): save everything, wait a second or two, then ask. To be sure (a change seems to do nothing, a
  milestone's last check): once `IsCompiling` is false, read the build number; save one of the changed files again (`touch`
  does); wait a second or two and until `IsCompiling` is false again; read the number again. If it went up, that build has
  your edit; if not, save it once more. (Don't skip the first wait: an earlier save's build may still be running, and it
  puts the number up without your last edit.) The number goes up with every build, good or bad. `run_csharp` with:
  `var c = Editor.ProjectExtensions.get_Compiler( Project.Current ).Output; return $"build {c.Version.Build}, compiled {c.Successful}";`
  Higher is the check, not one higher: one save can count twice. ✅ tested in a real project (SIEGE) on 26.12.18, in a running
  editor (a file saved again: 434, then 436). Not tried there: a build that fails, and `get_EditorCompiler`, for the
  `Editor/` folder's code. 🟡 (Tried on s&box's own compiler outside the editor.)
- **Compiled isn't loaded.** New code goes in only when every compiler's build was good (`LastCompileSucceeded`). So an
  error in the `Editor/` folder keeps the game's new code out as well, and putting right only that folder doesn't bring it
  in: save a game file again after that. 🟡 (`CompileGroup.cs:345`; the same trial)
- **The running code's id isn't proof** (`typeof( X ).Assembly.ManifestModule.ModuleVersionId`): after an edit inside
  methods only, s&box swaps those into the running code, and the id stays the same although the compile went in.
  A new id does prove a new compile. 🟡 (`PackageLoader.cs:494–499`)
- **`compile_status`:** one entry per compiler (game code and editor code are separate), each with
  `Success`, **`Errors` and `Warnings` (true counts)** and a `Diagnostics` list with file, line and id.
  The list is cut at **50 per compiler, errors first**, so with 61 errors you see 50: fix, recompile,
  read again. Decide "seen everything" from the counts, not the list.
  **Its line numbers are too high,** in a long file by a hundred lines or more: they count the code s&box generates from
  your file (`game/addons/tools/Code/Mcp/EditorTools.cs:56`). For a `.razor` file it even names a generated file,
  `_gen_<name>.razor_….cs`. Go by the message and the name in it, or take the line from
  `dotnet test`. 🟡 (Errors in a file of one line said line 3: ✅ lab run on 26.12.18.)
- **The warnings count** that `docs/TESTING.md` §2 keeps is the sum of `Warnings` across compilers.
  Warnings never fail a compile. An obsolete API shows as `CS0618`. Right after the editor starts the count can be 0,
  because it uses the last compile again: take it after a compile. 🟡 (`Compiler.Build.cs:105`)
- **After a failed compile the editor keeps running the last good code,** so a play test tests old code.
- **`dotnet build` isn't the check:** only the editor's compile runs s&box's allow-list (`SB500`
  "Prohibited API", topic `csharp-in-sbox`), so a `dotnet build` can pass on code the editor refuses.
- **`compile_status` never shows the warnings of s&box's analyzer** (`SBOX00x`, `SB3000`; `SB3002` to `SB3007`, about
  host migration and `[Sync]`): the editor's compile leaves it out (`Compiler.Build.cs:379–381`). `dotnet build`
  and `dotnet test` run it, as Visual Studio and Rider do: for multiplayer code, read their warnings too.
  ✅ lab run on 26.12.18 (`SB3003`). A second run with nothing changed prints none (`dotnet build --no-incremental`
  prints them again). `SB3002` to `SB3006` are off in a game set to **Destroy Lobby When Host Leaves**. 🟡

## Unit tests: pure, or with the engine started

- **The test project is made by the editor:** a `UnitTests/` folder present when the editor **starts**
  gets a generated MSTest project (`[TestClass]`, `[TestMethod]`; not NUnit or xUnit) for .NET 11 that
  references the game's code. Run `dotnet test` in `UnitTests/`. The folder and restart step is
  ✅ tested in a real project (SIEGE).
- **Pure tests** can exercise rules without starting the engine. Building the generated project
  still needs the matching SDK, game project, engine assemblies and analyzers from the installation
  (engine `Sandbox.SolutionGenerator/Templates/Project.cs`). An environment with only `dotnet`
  and this starter cannot prove that suite passes. 🟡
- **Components in a plain test,** without starting the engine: ✅ tested in a real project (SIEGE) on 26.12.18 (28 tests, one of
  75,000 steps, in about a second). The code is in Small examples. It works while the component asks for no physics, models
  or scene search. Nothing is sent there: `[Sync]` is a plain property, an `[Rpc]` method's body just runs, whoever it's
  for, and `OnAwake` doesn't run. So networking still needs the editor. Best use: before a rewrite, pin how the old code
  behaves, then run the same tests on the new code. It reaches s&box's own internals, so an update can break it. 🟡 Mark the
  main thread in every test (`[TestInitialize]`): the mark belongs to one thread (`ThreadSafe.cs:9–10,31–34`).
- **Tests with the engine started:** the start-up file in Small examples. Then a test makes a `Scene`,
  `using` `scene.Push()`, creates components, and after `Destroy()` calls `scene.ProcessDeletes()`
  before asserting. `Application.IsUnitTest` tells game code it's under test. 🟡
  - `Init()` starts a whole headless engine once per run: time runs with and without it (`docs/TESTING.md` §3).
  - **It finds s&box through the `FACEPUNCH_ENGINE` environment variable,** which the s&box launcher
    sets for the Windows user. Without it (a new PC before s&box has run, a cloud machine) it throws
    "FACEPUNCH_ENGINE not found". The docs page doesn't say so. 🟡
  - One such test passed with the editor open on the same project, in 23 seconds. ✅ lab run on 26.12.18.
    Whether it passes every time isn't known: follow `docs/TESTING.md` §3 before relying on one. 🔶

## Checking in play mode through the tools

Review each request and target as in [agent-tools](agent-tools.md). Prefer a dedicated tool.
Use `run_csharp` only with explicit approval when no dedicated tool exposes the operation. 🟡
- **`play_start` doesn't fail loudly:** if play can't start it returns the state anyway. Read
  `IsPlaying` in its reply, and the console, before testing. It refuses if already playing.
- **A tool that refuses:** `open_scene` while playing ("play_stop first"); `close_scene` with unsaved
  changes ("save_scene first, or pass discardChanges"); `play_stop` and `play_pause` when not playing. Read the
  message and fix the state; don't retry blindly. A modal dialog blocks every call for 30 seconds, then
  is reported as blocked; `play_start` closes open dialogs.
- **During play, the scene tools see the running scene** (spawned objects too); changes vanish at `play_stop`.
- **`camera_screenshot`** renders a game camera (empty for the main one; `includeUi` on by default), in
  edit or play mode. `editor_camera_screenshot` is the scene view.
- **The `ui_*` tools work only in play mode.** `ui_panel_dump` gives each panel a path the others take.
  `ui_pixels` reads exact colour values. `ui_hit_test` answers "what's eating my clicks". `ui_set_style`
  tries a value until the panel rebuilds and can't be taken back off: put the real change in the
  `.razor` or `.scss`. `ui_probe` tries CSS on a scratch panel and cleans up.
- **`read_console`:** `limit` 1 to 500 (default 50) newest matching lines; past `limit`, the oldest drop
  silently. The editor keeps the last 2,000. `minimumLevel`: `Trace`, `Info`, `Warn` or `Error`. The
  `Cursor:` is the newest entry overall. Take a baseline with `limit: 1` before the run. After
  every step read Error and Warn separately at limit 500 from that **same** baseline. Preserve
  both replies and advance only after checking them. A capped result, restart, cursor reset or
  possible buffer loss (2,000 new entries) means incomplete coverage. Repeat a shorter step or
  use an independent full capture. See `docs/TESTING.md` §5.
- **`run_csharp`** (`code`, a method body that may `await` and `return`; or `path`): runs on the main
  thread with the game's public types; compile errors and thrown exceptions come back as tool errors
  (compile warnings are dropped); no undo; a loop that
  never ends freezes the editor. It ignores the game's dev gate, so test helpers that must stay gated
  are `[ConCmd]`s. After a hot reload, look objects up again: an old reference can be stale.

## Dev commands for tests

- **Two console tools:** `console_command` runs a command as game code would, so a **protected** one
  (`sv_cheats`, `net_local_port`, `net_fakelag`) throws "Can't run …", despite its own `sv_cheats 1`
  example. `instance_console_command` allows protected ones. Either runs the game's own `[ConCmd]`. 🟡
- Both return at once; the command's output is in the console (`read_console` with `since`). **Give every
  test command a log line** (`[Tag] …`), or there's nothing to read. 🟡
- `ConVarFlags.Cheat` needs `sv_cheats`, and with cheats off the command logs "Cheats are not enabled on
  the server." at Info and does nothing: no exception. Gate test helpers with the game's dev gate
  (`docs/CODING_STANDARDS.md` §1.4), not `Cheat`. 🟡
- A `[ConCmd( "x", ConVarFlags.Server )]` runs on the host, with `Connection caller` as its first
  parameter: how a client's test command reaches the host. 🟡
- A game's own `[McpTool]` named like an existing tool is skipped: prefix it with the game's name. 🟡

## A second instance and the host leaving

The recipe is in `agent-tools`. What it lacks: 🟡
- **The second window can't be driven by the tools by default.** 🟡 You see only its log: the newest sbox
  log, not the editor's, in the folder `network_spawn_instance` returns. To read its console or run code
  in it, before you open it run `Editor.EditorPreferences.NewInstanceCommandLineArgs = "-mcp";` (on screen: Editor
  Preferences > Networking > **Game Instance** > **Command Line Args**, read in the engine). The editor keeps that
  setting: read the old value first and put it back afterwards. Then `sbox-cli --list` shows it as a `game`, and
  with `sbox-cli --connect <pid>` the tools `instance_status`,
  `read_console` and `run_csharp` work in it. ✅ lab run on 26.12.18. For a picture of it, `run_csharp`:
  `var picture = new Bitmap( 1280, 720 ); Game.ActiveScene.Camera.RenderToBitmap( picture, true ); return picture;` (the HUD is in it
  ✅ our own test on 26.12.18; `McpResult.cs:155`)
- **Two windows that agree can both be wrong.** What an object's owner sends is the same in every window, right or
  wrong: compare each with where things should be (the map, the design), not with the other window. And when a spawned
  object needs data synced on another one (a colour, a size), test "object first, data later" on purpose: change the data
  and spawn in the same frame, and join late. ✅ our own test on 26.12.18.
- **Close it** with the command `quit`, sent to that window through `instance_console_command`. ✅ our own test
  on 26.12.18.
- **Ask the owner to look at the client window** (the player's view, the HUD, other players moving),
  saying exactly what to look for. 🟡 Real friends on their own PCs:
  [networking-at-scale](networking-at-scale.md#a-play-test-with-friends-before-you-publish).
- **Code changes reach the joined window too.** Keep coding with it joined: the docs say changes are mirrored
  to every client, so there's no need to close and reopen it (docs `networking/testing-multiplayer`,
  "Iterating", checked 2026-12-22). 🟡
- **Host leaving:** `network_migrate_to_new_instance` spawns an instance, waits (up to two minutes)
  until it has joined, then disconnects the editor so the new instance becomes host. Its log shows
  `Becoming the host`. Afterwards the editor isn't hosting, so host tools refuse until you host again.
  With a second window already joined, `network_disconnect` in the editor is enough (✅ lab run on 26.12.18).
  Errors: "Not hosting - network_start_hosting first", "Already connected - network_disconnect first"
  (when the editor already hosts: the two-player recipe in `agent-tools`). 🟡
- **Bad connections:** the editor's network menu has Simulate Lag and Packet Loss 🟡; from the tools,
  `net_fakelag <ms>` through `instance_console_command`, and 0 to stop. ✅ lab run on 26.12.18: 150 on the host took the
  client's `Ping` (`network_status`) from 6 to 162. **`Ping` is half the round trip** (`Connection.cs:562–569`), so
  that is about 300 ms there and back. For a round trip of about 170, 75: it took `Ping` from 6 to 84 ✅ our own test on 26.12.18. If it logs "Cheats are not enabled on the server.", run `sv_cheats 1` first (the editor has them on). 🟡
- If the instance never connects, Windows may have reserved the port: `net_local_port 45333` through
  `instance_console_command` before hosting (docs `networking/testing-multiplayer`). 🟡

## Test the view, controls and host decision

🟡 Last checked 2026-12-21 · `Input.Scoping.cs` 9–40, `CameraComponent.cs` 149, 373, 882–892.
Default input combines keyboard and first pad. `Input.PlayerScope` selects a device.
Each camera has a `Viewport` and can build a selection volume with `GetFrustum`.

🔶 Test the [controls](input-and-player.md) you ship. Record the screen and host log from the same run.
- **Split screen.** Move and turn with each pad alone, then both. Check which body, view and
  HUD respond. Repeat after swapping pads. A second network instance can't prove isolation.
- **Overhead.** Pan the camera away from the player. Drag in both directions across known
  units, then resize and repeat near the view edge. Compare the selected IDs before and after.
- **Online.** Issue an order for a unit you control, then one you don't. Log the caller and
  accepted IDs on the host. Check both windows for the result. A highlight proves only selection.

## Bots that use the same controls

🟡 Last checked 2026-12-21 · `PlayerController.DefaultControls.cs` 50–75, 85–106, `.Camera.cs` 54–67, 81–90,
`PlayerController.cs` 88, 253, `.Input.cs` 126–151, 186, 237, `MoveMode.cs` 155–163,
`GameObject.Network.cs` 86, 155, `Rpc.InstanceRpc.cs` 37. Turning off `UseInputControls` skips stock
movement, duck, jump, automatic look and Use. A move mode of your own can still adjust the camera with `UseCameraControls` off. For bots and humans alike,
`Jump( velocity )` skips ground and coyote-time checks, animation and the jump event.
The body's owner calls `OnJumped()` afterwards and posts `IEvents.OnJumped` if game code listens
(`Scene.Event.cs:127`). For an unowned bot the host does both. `UpdateDucking( bool )` changes
posture at once (the stock timed duck is internal).
`Mode.UpdateMove` reads the local run key: a bot mustn't call it. `NetworkSpawn()` makes the spawner
(the host) the owner, and by default (`NetworkOrphaned.Destroy`) an object goes when its owner leaves.

🔶 Give each body one command per fixed step (movement, aim, buttons), filled from scoped human input or
a bot decision. Build the buttons from `Input.Down` each fixed step and find the press yourself against
that body's previous buttons: a pad's `Input.Pressed` is per frame (next section). Disable
`UseInputControls` on both bodies; on the bot, `UseLookControls` and `UseCameraControls` too. Feed
`WishVelocity` and `EyeAngles` through the human's movement code, and run the same host checks for both.
Spawn a bot unowned, `NetworkSpawn( true, null )`, so the host simulates it and it survives the host
leaving ([networking-basics](networking-basics.md#when-the-host-leaves)). Replay a turn, hold and
release with each source. Check the bot never moves the local camera or eats the player's input, and
that bots survive the host leaving.

## Does a scripted action count as a press?

🟡 Last checked 2026-12-21 · `Input.Actions.cs` 13–33, 93–240, `Input.Context.cs` 202–223, `Input.cs`
124–133, `Scene.Tick.cs` 252–269, 381, 403–436, `GameInstanceDll.cs` 525–591, `ToolRegistry.cs` 506. A
*sample* is one input update: a frame, or a fixed step in `OnFixedUpdate`.
- **The public calls:** `Input.SetAction( string, bool )` sets an action in the current input context
  (other overloads are internal), `SetLastAction( string, bool )` its last-sample state.
  `SetAction( x, true )` also queues a network press. `Clear( x )`, `ClearActions()` and
  `ReleaseAction( x )` release immediately and drop the queued press. In the current context,
  `Clear` releases one and `ClearActions` releases all. `ReleaseAction` releases one in every
  context until pressed again. It and `ClearActions` clear the last sample too, so no `Released` in that sample.
  `SetAction( x, false )` leaves the queued press.
- **`Pressed` needs up last sample and down now; `Released` the reverse.** `Down`, `Pressed` and
  `Released` return false headless or with input suppressed.
- **A scripted down lasts one sample:** the context's next flip replaces it with the real buttons,
  and "last sample" comes from the real buttons only. So setting it every sample reads as a new
  `Pressed` every sample (a jump or shot each time) unless the real key is held. To hold without new
  presses, also call `SetLastAction( x, true )`, or track the edge yourself.
- **Fixed update has its own input context** (`Scene.Tick.cs` 411–412): keyboard and mouse presses per
  fixed step, **a pad's per frame** (`Input.cs` 130–133). A set in `OnUpdate` isn't seen by `OnFixedUpdate`
  readers (the controller's jump and duck), nor a fixed-step set by `OnUpdate` ones (use, camera toggle).
- **In a pad's `PlayerScope`**, reads come from the pad. `SetAction` writes only the current
  context, replacing its other actions with the pad's buttons. Outside any scope it adds the first
  pad's buttons to the context's own. Use `Input.PlayerScope( Input.PlayerIndex.KeyboardAndMouse )`
  to write that context alone.
  A scripted press can't reach a pad-scoped body, though `ReleaseAction` can release its actions.
  Test it through [the body's own command](#bots-that-use-the-same-controls).
- **Setting an action directly in a tool call can't make a local press.** ✅ lab run on 26.12.18. Even `run_csharp`
  runs outside scene updates, before the input flip or after updates. A flip replaces the press
  before an update can read it. Only the queued network press survives. 🟡 (`EngineLoop.cs` 276–291)

✅ lab run on 26.12.18, once: in `run_csharp`, `await TaskSource.Create().Frame();` before `SetAction` gave
`OnUpdate` readers one `Pressed` and no `Released`, and `OnFixedUpdate` readers nothing. So it can't
test the stock controller's jump.
🔶 (read in `Scene.Tick.cs` 381, `TaskSource.cs` 155, 589–591, `ScenePanel.cs` 116, `EngineLoop.cs`
283, 324, not run) Any scene can resume the wait, so a `ScenePanel` can do so after
the game frame, too late for the press to be seen.

To test a press, add a scene system (`GameObjectSystem`) behind the dev-command gate
(`docs/CODING_STANDARDS.md` §1.4) that sets the action where the reader reads: on
`Stage.StartFixedUpdate` (after the fixed input flip, before components' `OnFixedUpdate`) for
`OnFixedUpdate` readers, on `Stage.StartUpdate` (after the frame's fixed steps, before `OnUpdate`) for
`OnUpdate` readers. For a hold, also call `SetLastAction( x, true )` each later sample and on the one
you let go (without `SetAction`), so `Released` fires. ✅ lab run on 26.12.18: one press, a hold and one release
in both loops. 🔶 Log `Down`, `Pressed` and `Released` where the
game reads them (idle, down, hold, up); compare with a real button. A successful tool call or a queued
network action proves nothing. If the system counts steps, keep the count in a field of its own,
not in a static: each scene has its own system
([scene-components](scene-components.md#what-sbox-offers-and-which-to-pick)), and they would share a static.

## Slow motion, hit-stop and faster tests

🟡 Last checked 2026-12-21 · `Scene.Tick.cs` 21, 214–223, 325–359, 376, `FixedUpdate.cs` 20–39,
`SceneNetworkSystem.cs` 1846–1848, `TimeSince.cs` 73, `RealTimeSince.cs` 67–71.
- **`Scene.TimeScale` scales scene time:** each frame's `Time.Delta` shrinks; fixed steps keep their
  size but run less often, and none run at 0 (with Project Settings > Physics `UseFixedUpdate` on, the
  default). At 0, `Time.Delta` in `OnUpdate` is 0: guard divisions by it, as the engine's own code does.
  The editor range is 0 to 1; code can set more (no clamp). Fixed steps per update are capped (`MaxFixedUpdates`, 5 by default):
  steps past the cap are dropped, not run later, so at a high time scale fewer fixed steps can run than
  the clock suggests (`FixedUpdate.cs:26,39`, `PhysicsSettings.cs:31`; checked 2026-12-22).
- **It's local to each machine and never sent.** A client's scene clock is pulled toward the host's
  (eased, or snapped when over 0.25 s off), so a client-only slow motion is undone or stutters, and a
  host-only one drags clients' clocks after it.

🔶 Try slow motion offline first. Online, set the same scale on every machine (sent by the host), or keep
hit-stop cosmetic (animation or camera). For a brief freeze, save the scale, set 0 and restore it in
`OnUpdate` (not `OnFixedUpdate`, which by default doesn't run at 0) with a `RealTimeUntil`: a scene
`TimeUntil` waits on the frozen clock. Check the restore runs even if the effect ends early. For faster
bot tests, try a scale above one in code and compare steps and results with normal speed over the same
game time, measuring real time: don't assume a proportional speedup.

## A quick performance check

`perf_overview` first (the last ~2 seconds: what limits the frame, hitches, top costs; each issue names
the next tool), with the game running. `profiler_capture` records 0.05 to 10 seconds; take a second one,
since the first also registers scopes. Editor numbers include the editor: compare before and after on
the same setup. Reading a capture, and what to check first: topic `performance`. 🟡

## Old patterns: don't use

- **`dotnet build` as the compile check** (above), and the build tools writing beside the project: the
  generated `.csproj` is the editor's, never edited by hand. 🟡
- **Tool names from old guides:** `get_compile_errors`, `trigger_hotload`, `take_screenshot`,
  `execute_csharp`, `console_run`, `read_log` don't exist (topic `agent-tools`). 🟡
- **The console as proof of a compile:** a successful compile logs nothing. 🟡
- Facepunch's shipped skill says `compile_status` lists every error (it lists at most 50 per
  compiler) and puts `save_scene` under `scenefile` (it's in `scene`). 🟡

## Traps

- **An empty console after a save proves nothing:** use `editor_status`. When a recompile fails in a running
  editor, neither `read_console` nor the log file gets its errors. The one trace is the warning `Broken Reference:
  package.<org>.<ident> (the compiler failed)`, from the project's `Editor/` code, which can't find the
  game's. ✅ lab run on 26.12.18. No trace at all: any failure in a project without an `Editor/` folder, and an error in
  that folder's own code. 🟡 (`CompileGroup.cs:326–335`, `Project.Compiling.cs:212`)
- **A single editor in play mode is host and client,** so a networking change isn't tested until a
  second instance has run it. ✅ our own test
- **`compile_status` hides warnings behind errors:** with 50 errors in one compiler, its list shows no
  warnings. Fix the errors, then read the warnings. 🟡
- **The test project appears only after an editor restart** with `UnitTests/` present: in a fresh clone
  (the RESTORE check), open the copy in the editor once before `dotnet test`. With two editors open, run
  the checks from the copy's folder and check that `editor_status`'s `Paths.ProjectRoot` is the copy's
  path before trusting a green result. 🟡
- **`Component.ILogListener` isn't an archive:** active components that implement it in the active
  scene get the scene's log messages in `OnLog` (for a bug report or an on-screen console), but only the newest
  512 waiting messages are delivered, without the exception object. Keep the lines you need yourself.
  🟡 `ILogListener.cs`; `Scene.Logs.cs`, lines 11–84
- **`run_csharp` and console commands have no undo** and don't mark the scene unsaved; `set_component` does.
  So `save_scene` skips a scene that only a script changed, and still answers `Saved`. With play stopped, run
  `Editor.SceneEditorSession.Active.HasUnsavedChanges = true;` before it (✅ lab run on 26.12.18: then it
  saves). 🟡 `SceneEditorSession.cs`, lines 281 and 410–414
- **Stop play before you save the scene.** While playing, the active scene is the running game. After an
  edit there (by `set_component`, for example), `save_scene` or the person's `Ctrl+S` can write the running
  game over the scene's file: objects where they are now, spawned ones too. 🟡 `SceneEditorSession.Game.cs`,
  lines 16–22; `SceneEditorSession.Undo.cs`, lines 830–835; `EditorScene.cs`, lines 113–117; `Mcp/Scene.cs`,
  lines 527–529 and 585–599

## Small examples

One approved batch for compile status and console checks. Replace **1234** in both calls
with the saved start cursor for this step. Check compile counts separately and apply the
limits above. The two console replies may share errors. 🟡

```json
{ "calls": [ { "name": "editor_status", "arguments": {} }, { "name": "compile_status", "arguments": {} },
  { "name": "read_console", "arguments": { "minimumLevel": "Error", "since": 1234, "limit": 500 } },
  { "name": "read_console", "arguments": { "minimumLevel": "Warn", "since": 1234, "limit": 500 } } ] }
```

🟡 Last checked 2026-12-21 · Engine start-up for tests (docs `code/advanced-topics/unit-tests` 38–58,
shortened, plus `global using Sandbox;`). The generated project adds two static imports and no
namespace `using` directives. Copy the start-up code from the live page if you can: it has changed
before. Keep both `global using` lines below, once per project (`Project.Solution.cs` 276–277,
`Sandbox.SolutionGenerator/Templates/Project.cs` 73).

```csharp
global using Microsoft.VisualStudio.TestTools.UnitTesting;
global using Sandbox;
[TestClass]
public class TestInit
{
	public static TestAppSystem TestAppSystem;
	[AssemblyInitialize]
	public static void ClassInitialize( TestContext context ) { TestAppSystem = new(); TestAppSystem.Init(); }
	[AssemblyCleanup]
	public static void AssemblyCleanup() => TestAppSystem.Shutdown();
}
```

✅ Last checked 2026-12-26 · A component in a plain test, without the start-up file above (run in a small program against 26.12.18's
own files). `Countdown` stands in for a component of your own game: put yours in its place and change the test's numbers.

```csharp
using System.Reflection;
using System.Runtime.CompilerServices;
public class Countdown : Component
{
	public float Value = 100;
	TimeUntil next;
	public void Step() { if ( IsValid && next <= 0 ) { Value -= 5; next = 1f; } }
}
[TestClass]
public class CountdownTests
{
	const BindingFlags Any = BindingFlags.Static | BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
	[TestInitialize]
	public void MainThread() => typeof( ThreadSafe ).GetMethod( "MarkMainThread", Any ).Invoke( null, null );
	[TestMethod]
	public void CountsOnceASecond()
	{
		var go = new GameObject();
		var countdown = go.Components.Create<Countdown>();
		// An empty shell of a scene, after the components are made: without one IsValid() is false.
		var scene = RuntimeHelpers.GetUninitializedObject( typeof( Scene ) );
		System.GC.SuppressFinalize( scene );
		typeof( GameObject ).GetProperty( "Scene", Any ).GetSetMethod( true ).Invoke( go, new[] { scene } );
		for ( var i = 0; i < 500; i++ )
			using ( Time.Scope( 100 + i * 0.02, 0.02 ) ) countdown.Step(); // ten seconds of 0.02
		Assert.AreEqual( 50f, countdown.Value );
	}
}
```

A component test with the engine started: docs lines 66 to 90 (`new Scene()`, `scene.Push()`, `Components.Create<…>()`,
`scene.ProcessDeletes()`). A state read in play mode with `run_csharp`: return a small object,
`return new { Game.IsPlaying, Scene = Game.ActiveScene?.Name };` (the shipped skill's `run-csharp.md`).

## Read more

- Unit tests (read all of it; it's short): https://sbox.game/dev/doc/code/advanced-topics/unit-tests.md
- Testing multiplayer: https://sbox.game/dev/doc/networking/testing-multiplayer.md
- Host migration, its testing part: https://sbox.game/dev/doc/networking/host-migration.md
- Console commands: https://sbox.game/dev/doc/code/code-basics/console-variables.md
- Facepunch's skill: `sbox-cli --skill` (and its `run-csharp.md`, `tools.md`)
- The tool code: https://github.com/Facepunch/sbox-public/tree/26.12.18/game/addons/tools/Code/Mcp
- Engine-started tests: https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Tests/Sandbox.Test.Integration
- This project: `docs/TESTING.md`
