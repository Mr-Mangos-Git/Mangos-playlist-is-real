# Agent tools: driving the s&box editor from Claude Code

Label: 🟡 (✅ where marked) | s&box 26.12.18 | Last checked: 2026-12-21 | Sources: the live tool list
of an s&box 26.12.08a editor (144 tools, collected 2026-12-09; the same names in the engine code at
26.12.11), Facepunch's `sbox-cli` skill and engine code at the tag (`engine/Sandbox.Engine/Systems/Mcp`,
`engine/Launcher/SboxCli`), docs `editor/mcp-server` (9ac735b), tests in a real project (SIEGE)
API types: Editor.Mcp.McpToolAttribute, Editor.Mcp.McpToolsetAttribute, Editor.Mcp.McpResult, Sandbox.DataModel.ProjectAISettings, Sandbox.Bitmap

## Contents
- First: Facepunch's own skill
- How Claude Code reaches the editor
- Only eight tools are listed: the rule that matters most
- Which toolset does what
- The core tools
- Recipes: compile check, two players, look at the game, build in the scene, slow frames, the upload
- A game's own tools
- Old patterns: don't use
- Traps
- Reading Facepunch's docs and API as text
- Read more

## First: Facepunch's own skill

- **Run `sbox-cli --skill` and follow it** before driving the editor in a session. It ships inside s&box,
  so it always matches the installed version: finding the CLI, connecting, the work loop (orient with
  `editor_status`, find tools, act, check the console, wait for the compile, save), conventions, things
  that bite, and reference files (`sbox-cli --skill sbox-cli/references/tools.md`, `run-csharp.md`,
  `project.md`, `authoring-tools.md`, `protocol.md`). This topic adds only what it lacks. 🟡
- The skill installed in `~/.claude/skills/sbox/` (name `sbox`; the editor offers it, or Preferences >
  AI Agents) is a small pointer that runs `sbox-cli --skill`. A second skill, `sbox-publishing`, checks
  an upload: `sbox-cli --skill sbox-publishing`. 🟡
- Two places the shipped skill is off: it lists `save_scene` under the `scenefile` toolset
  (it's in `scene`), and says `compile_status` lists every error (it lists at most 50 per compiler,
  errors first). 🟡

## How Claude Code reaches the editor

- **A local pipe, not a web address.** `sbox-cli --connect` links Claude Code to the editor that has
  this project open, over a named pipe for the current Windows user. There is no HTTP port. 🟡
- **Set up once for each project folder and user.** With the editor open, review the executable
  path and run `claude mcp add --scope local sbox -- "<s&box install>\bin\managed\sbox-cli.exe" --connect`
  from the project. Restart Claude Code. Keep machine paths out of shared settings.
  [Claude Code local scope](https://code.claude.com/docs/en/mcp#local-scope) follows this user and project.
  After a move, clone or restore, check `claude mcp list` from that exact folder and add the
  local entry there if missing. Check the configured executable again if the installation moved.
- **It must be on:** Project Settings > AI > **Enable MCP Communication** (on by default; saved in the
  `.sbproj`, so it's shared). Off means no connection. 🟡
- **Start the editor first, then Claude Code, from the project folder.** With no editor on this
  project the server fails to start ("No running editor has … open"). Reconnect after each editor
  restart (`/mcp` or a new session). ✅ tested in a real project (SIEGE)
  Compare `editor_status` → `Paths.ProjectRoot` with the intended folder **before acting**.
  Reject a different project even if compilation is green. Check this with projects A, B and a moved copy.
- `sbox-cli` needs the **.NET 11 runtime** (s&box 26.12.08 and later); on a PC with only .NET 10 it
  won't start. The .NET 11 SDK includes it; s&box also ships the runtime installer in
  `<s&box install>\_redist`. ✅ (seen 2026-12-09)
- **Without the connection,** a shell still works: `sbox-cli --call <tool> '<json>'` runs one tool and
  prints the result (exit 0 ok, 2 tool error, 1 can't connect). `sbox-cli --list` shows running
  editors and games. 🟡

## Only eight tools are listed: the rule that matters most

The editor lists eight tools as `mcp__sbox__<name>`. Other registered tools (136 more in the older lab run)
are called through `call_tool`, by the exact name and arguments `search_tools` returns. 🟡
(`ToolRegistry.cs:65–75`). Source now declares 222 names, including 78 Shader Graph tools. Check the live list before use.

| Listed tool | Use it to |
|---|---|
| `editor_status` | start every session; the compile gate (`IsCompiling`, `LastCompileSucceeded`), `EngineVersion`, `ActiveScene`, `SceneHasUnsavedChanges`, `IsPlaying`, `Paths.ProjectRoot` (the open project's folder) |
| `instance_status` | the same for a running game started with `-mcp` (not the editor) |
| `search_tools` | find a tool: every keyword must match; two or three specific words work best |
| `list_toolsets`, `describe_toolset` | see a toolset's tools and their full argument schemas |
| `call_tool` | call any other tool: `{ "name": "compile_status", "arguments": {} }` |
| `call_tools` | several in order, one round trip: `{ "calls": [ { "name": …, "arguments": … }, … ] }`; stops at the first failure and says how many were skipped |
| `read_console` | recent log lines. For smoke checks use the same `since` for both Error and Warn, check caps, then advance the cursor (`docs/TESTING.md` §5) |

- The listed set never changes during a connection: a tool added by hotload (the game's own) only
  shows in `search_tools`. A wrong name comes back with "Did you mean …?". 🟡
- **Review each request.** Both `call_tool` and `call_tools` can reach tools that write files or
  run code. Keep per-request approval, including reads through these dispatchers. Inspect the
  target, exact arguments and every batch entry. Require explicit approval before edits,
  `run_csharp`, console commands, installs or sharing. The same review applies to CLI calls.
  If a batch fails, check which earlier operations took effect before retrying.

## Which toolset does what

The counts below come from the lab run. On newer builds also search for `shadergraph_` and
start with `shadergraph_inspect` ([Shader Graph tools](https://sbox.game/dev/doc/rendering/shader-graph/automation.md)). 🟡

| Toolset (tools) | For |
|---|---|
| `instance` (9) | the entry points above, `run_csharp`, `instance_console_command`; also works in a game |
| `editor` (3) | `editor_status`, `compile_status`, `console_command` |
| `scene` (23) | the object tree; create, change and delete objects and components; `spawn_model(s)`; `scene_trace`; selection; `undo`/`redo`; `save_scene`; the editor camera and both screenshots |
| `scenefile` (3) | scene tabs: `open_scene`, `switch_scene`, `close_scene` |
| `component` (1) | `get_component_type`: every inspector property of a component type |
| `asset` (11) | find, read, write, create and compile assets; dependencies; thumbnails |
| `play` (3) | `play_start`, `play_stop`, `play_pause` |
| `network` (5) | local multiplayer tests: host, spawn a client, status, disconnect, migrate the host |
| `package` (3) | sbox.game packages: `find_packages`, `get_package`, `install_package` |
| `ui` (11) | live Razor UI: panel dumps, matched CSS rules, hit tests, UI screenshots, try a style |
| `perf` (21) | frame, CPU, GPU, memory and network numbers, and profiler captures (topic `performance`) |
| `publishing` (1) | `publishing_preview` |
| `hammer` (41) | Hammer maps (`.vmap`, not scenes) and converting one to a scene (topic `level-building`) |
| `animgraph` (6) | AnimGraph 2 assets (topic `animgraph`) |
| `log` (3) | write a line to the editor console |

## The core tools

All through `call_tool` except the listed ones. Arguments come from the live schemas; check with
`describe_toolset` if a call is refused. 🟡

| Task | Tool | Key arguments and notes |
|---|---|---|
| Errors after a code change | `compile_status` | none; one entry per compiler, up to 50 errors and warnings each, with the file and a line number that is too high ([why](testing-and-verifying.md#the-compile-check-exactly)); current state only |
| Screenshot of the scene view | `editor_camera_screenshot` | `width`, `height` (1280×720); shows the editor's scene view as it is; to aim it, call `set_editor_camera` (`position` "x,y,z", `angles` "pitch,yaw,roll") first |
| Screenshot of the game's camera | `camera_screenshot` | `camera` (empty = main camera), `includeUi` (true); works in edit and play mode |
| What's in the scene | `scene_tree`, `find_game_objects`, `get_game_object` | `maxDepth`; `name`/`component`/`tag`; `id` (GUIDs come from these) |
| Add an object | `create_game_object` | `name`, `parent`, `prefab`, `position`, `angles`, `scale` ("x,y,z" or one number), `components` (comma-separated); undoable. `position` is world, also under a `parent`, but a position saved in the prefab itself is added to it ([why](scene-components.md#traps)) |
| Remove an object | `delete_game_object` | `id`; its children go too; undoable |
| Add or change a component | `add_component`, `set_component` | `id` and `type`; `properties` object (all checked before any is applied). Not for a link to a component, and send a group of settings whole ([Traps](#traps)) |
| A component's properties | `get_component_type` | `name` |
| Place a model | `spawn_model` | `model` (path from `asset_search`), `position`; adds **no collider** |
| Find an asset | `asset_search` | `query`, `type` (e.g. `vmdl`) |
| Open a scene | `open_scene` | `path` (e.g. "scenes/minimal.scene"; `asset_search` finds them); stop play first |
| Save | `save_scene` | none; stop play first; saves the **active** scene only (`switch_scene` with `scene` first for another), and skips one that only `run_csharp` changed (how and why: topic `testing-and-verifying`, "Traps"). From 26.12.11 it refuses a cloud or parent-game scene with changes: the person saves a copy into the project in the editor |
| Undo | `undo` | none; like ctrl+z in the active scene |
| Play | `play_start`, `play_stop` | none; changes made while playing vanish on stop |
| Run code once, live | `run_csharp` | `code` (a method body) or `path`; no undo; it can use the game's own public types; editor types fully qualified. The scene is `Game.ActiveScene` in play and `Editor.SceneEditorSession.Active.Scene` with play stopped |
| A console or dev command | `console_command` | `command`; the output is read with `read_console` |
| Packages from sbox.game | `find_packages`, `install_package` | `query` (filters inside it: `type:model`); `ident` from the search |
| Slow frames | `perf_overview` | none; says what limits the frame and which tool next |
| What an upload holds | `publishing_preview` | `resources`, `publishUsedAssetsOnly`; doesn't upload |

## Recipes

- **Compile check** ✅ tested in a real project (SIEGE): after saving code, `editor_status` until `IsCompiling` is false, then
  `LastCompileSucceeded`; if false, `compile_status` for the errors. The editor logs nothing on success.
  Right after a save the compile may not have started yet, so a first "not compiling" can be the old
  result: wait a second or two before the first check, and after a multi-file edit check again once the
  last file is saved. 🔶 To be sure, read the build number ✅ tested in a real project (SIEGE):
  [how](testing-and-verifying.md#the-compile-check-exactly).
- **Two players on one PC** 🟡: `network_start_hosting` (no arguments; enters play mode), then
  `network_spawn_instance` (`windowed`, default true; a second s&box window joins; it boots slowly; its
  result names the log folder), then `network_status` (no arguments) until the client shows. You only see the host's editor.
  To read the client's console, run code there or take its picture, start that window with `-mcp` (topic
  `testing-and-verifying`); a person checks how it plays. The editor menu route: network icon > "Join via new instance".
  If play already made a lobby (a `NetworkHelper` with `StartServer` on does), `network_start_hosting`
  fails with "Already connected": when `network_status` shows `IsHost`, skip it and go on to
  `network_spawn_instance` (`Mcp/Network.cs:18,43–44,91`, `NetworkHelper.cs:40–44`; read 2026-12-22, not run).
- **Look at the game** 🟡: `camera_screenshot` (with `includeUi`), or `editor_camera_screenshot` for the
  scene view; images come back in the reply.
- **Build in the scene, not in code** 🟡: `asset_search` or `find_packages` + `install_package`, then
  `spawn_model` or `create_game_object`, add a collider with `add_component`, check with a screenshot,
  then `save_scene`.
- **Slow frames** 🟡: `perf_overview` first, then `profiler_capture`, read with `profiler_frames`,
  `profiler_call_tree`, `profiler_scopes` and `profiler_compare` (find their arguments with `search_tools`);
  numbers come from `perf_` tools, not from screenshots of the dev tools. Detail: topic `performance`.
- **The upload** 🟡: `publishing_preview` and the `sbox-publishing` skill; show the owner the result and
  wait. Never publish for them.

## A game's own tools

- A public static method with `[McpTool]` (or `[McpTool.ReadOnly]`) in a class with `[McpToolset]`
  becomes a tool as soon as it compiles; its `<summary>` is the description the agent reads, a thrown
  exception's message is the error it gets. Docs page `editor/mcp-server` has the full how-to. 🟡
- `Editor/` for editor-only tools; `Code/` for tools that must also work in a running game. Either way
  it won't appear in Claude Code's list: find it with `search_tools`, call it with `call_tool`. 🟡
- A `Code/` tool can be called in the editor with play stopped too. ✅ lab run on 26.12.18. Anything in `Code/`
  keeps the dev-build gate (`docs/CODING_STANDARDS.md` §1).

## Old patterns: don't use

- **The HTTP address** `http://127.0.0.1:7269/mcp` (and `claude mcp add --transport http …`): the July
  editor connection, replaced by `sbox-cli` on 26.10.13. Nothing listens there now. ✅ tested in a real project (SIEGE)
- **Tool names from the community "Claude Bridge" or old guides** don't exist in s&box: `get_compile_errors`,
  `trigger_hotload`, `get_bridge_status`, `take_screenshot`, `capture_view`, `screenshot_from`,
  `execute_csharp`, `console_run`, `read_log`, `describe_type`, `search_types`,
  `inspect_networked_object`, `validate_project`. Use the tools above. 🟡
- **No tool looks up an engine type by name.** For a component use `get_component_type`; for any type,
  its API page (below) or `Sandbox.Engine.xml` beside `sbox-cli.exe`. 🟡

## Traps

- **A tool that won't connect isn't proof a feature is gone** ✅ tested in a real project (SIEGE): s&box's docs described the old
  address for weeks after it was replaced, and a real project (SIEGE) ran a month on the bridge because of it. Check the
  update notes (`references/whats-new.md`) and the engine's commits first.
- **Scene edits stay in the editor until `save_scene`** ✅ tested in a real project (SIEGE): check `SceneHasUnsavedChanges`. Don't
  edit a `.scene` or `.prefab` file by hand while the editor has it open.
- **With play stopped, `set_component` can't set a link to a component** (a controller's `Renderer`, say). It
  answers `Applied`, but the link is empty, and the console warns "Tried to read component - but active scene was
  null!". ✅ lab run on 26.12.18. Set it with `run_csharp`, taking the component from the right object:
  `var player = Editor.SceneEditorSession.Active.Scene.Get<PlayerController>(); player.Renderer = player.GetComponentInChildren<SkinnedModelRenderer>();`
  Then save as [testing-and-verifying](testing-and-verifying.md#traps) says, and read the link back. 🔶 (not run)
  A `PlayerController` with no `Renderer` takes the first body on it or below when play starts; most links stay empty. 🟡
- **`set_component` replaces a group of settings whole.** Send only the `Damage` of a weapon's `Ballistics`, and
  every other field goes back to the engine's default, not to what it was. Send them all. ✅ lab run on 26.12.18
- **Don't delete and re-make an object to fix it** 🟡: scenes and prefabs link objects by their GUID,
  and a new object gets a new one, so every link to the old one silently goes empty. Change it with
  `set_component`, or `undo`. (engine
  `engine/Sandbox.Engine/Scene/GameObject/GameObject.Reference.cs` lines 47 to 60 and
  `GameObject.cs` line 131; docs `scene/gameobject`, `Id`)
- **After an editor restart the startup scene may be open,** not the one you were in ✅ tested in a real project (SIEGE): check
  `ActiveScene` before `play_start`; `open_scene` if needed.
- **Stop play before editing code** ✅ tested in a real project (SIEGE); a project that fails to compile while the editor starts can
  hang it: fix errors with the editor running.
- **Timeouts:** a call that times out may still have finished: check the state before retrying. A
  modal dialog in the editor blocks calls: after 30 seconds the call fails with "The main thread didn't
  pick this call up within 30 seconds. The queued call was cancelled." 🟡
- **`install_package` on a library** returned an error yet still downloaded files into the ignored
  `.sbox/cloud` folder; for an asset it also leaves the `.sbproj` unchanged. ✅ (lab, 2026-12-09, on
  26.12.08a; libraries were removed at 26.12.11 and the library half hasn't been tried since)
- **Files a tool writes** (screenshots, dumps, `run_csharp` files) go to a temporary exchange folder
  (`instance_status` shows it), not the project: copy what's worth keeping. 🟡

## Reading Facepunch's docs and API as text

s&box's pages are drawn by script, so a plain web fetch sees an empty page. Add `.md`: 🟡
- **Docs:** `https://sbox.game/dev/doc/<page>.md`; `https://sbox.game/llms.txt` lists every page.
- **API:** `https://sbox.game/api/<Namespace.Type>.md` (members; **Obsolete** types name the
  replacement); `/api/<Namespace.Type>/<Member>.md` for one member. The API pages show the newest s&box.
- **Offline, for the installed version:** `Sandbox.Engine.xml` and `Sandbox.Tools.xml` in
  `<s&box install>\bin\managed\`.
- News posts and release notes don't read this way: search the web for the version number, or ask the
  owner to paste the post.

## Read more

- Facepunch's skill: `sbox-cli --skill` (source: https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Launcher/SboxCli/skills)
- Docs, connecting and writing tools: https://sbox.game/dev/doc/editor/mcp-server.md
- The tool code: https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Engine/Systems/Mcp
  and https://github.com/Facepunch/sbox-public/tree/26.12.18/game/addons/tools/Code/Mcp
- Testing with the tools in this project: `docs/TESTING.md`
