# s&box

This page is mainly for the desk and the person; the engine detail is in the s&box library. s&box is
Facepunch's game engine on Valve's Source 2, coded in C#. It changes fast, so **check anything about
the editor or its AI tools against the live docs** (https://sbox.game/dev/doc/) before giving it to
the person as a step. Claude: read this for any s&box work.

"The library topic" and a name means the file of that name in
`starter/.claude/skills/sbox-library/references/`. A game made from the starter has a copy (an older
game: §2). **If that folder isn't in your files,** don't guess what a topic says: put the question in
the builder's prompt. "The starter's `docs/`" means `starter/docs/`; a game made from the starter has
its own copies.

## 1. Getting it

- On Steam, install **both** the s&box game and the **s&box editor** (the editor is under Tools in
  the Steam library). Launch the editor from Steam. 🟡 (s&box docs, "Download & Install", checked
  2026-12-08)
- The editor opens a launcher: **New Project**, choose a template, a title and a folder. Title and
  ident can change later, so a placeholder name is fine. 🟡 (s&box docs, "Your first project")
  Which template, and what each folder is for: the library topic `project-setup` 🟡
  (`game.playercontroller` for a game with a walking player).
- Default install folder: `C:\Program Files (x86)\Steam\steamapps\common\sbox\`. The editor's log is
  `logs\sbox-dev.log` there; a test client's log is `logs\sbox.log`. ✅ our own test
- Keep projects in a plain folder such as `Documents\S&box Projects\<game>`.
  ✅ tested in a real project (SIEGE)

## 2. The AI tools (as of 2026-12-10)

**s&box's own tools come first** ✅ tested in a real project (SIEGE) for the tools; 🔶 for the order:
the editor connection and skill that ship with s&box are Facepunch's, change with every s&box update
and are the supported path. A community tool is only for something they can't do, judged the usual
way (`TURNED_DOWN.md`; `PRINCIPLES.md` 24).

| Tool | What it does | How to get it | Label |
|---|---|---|---|
| **The editor connection, `sbox-cli`** | s&box's own link between Claude Code and the open editor: the scene, objects and components, assets, play mode, the console, compile results, screenshots, multiplayer test instances, performance numbers and profiles, Razor UI checks, Hammer maps. Claude Code sees eight of its tools and reaches the rest through `call_tool` | In the editor, **Project Settings → AI → Enable MCP Communication** is on (the default). Then, with the editor open, in the project folder: `claude mcp add sbox -- "<s&box install>\bin\managed\sbox-cli.exe" --connect`, and restart Claude Code. This is saved for this PC only, not in `.mcp.json` (s&box's skill says not to put the install path in project files) | ✅ tested in a real project (SIEGE, 2026-12-09) |
| **s&box's skill** | How to drive the editor: s&box's work loop (check `editor_status`, find tools, act, check the console and screenshots, wait for the compile), the project layout, and traps. The skill you install is a small pointer: it has Claude run `sbox-cli --skill` and follow the full skill that ships inside s&box, so it's always the installed version's | In the editor: **Preferences → AI Agents**, install it for Claude Code (it lands in `%USERPROFILE%\.claude\skills\sbox`). s&box also offers it when it sees Claude Code | ✅ tested in a real project (SIEGE, installed 2026-11-27) |
| **`sbox-docs` server** | Searches the s&box docs and API reference; returns a doc page as text; looks up an API type's members. Works without the editor open | In the project's `.mcp.json`: `npx -y sbox-mcp-documentation@3.0.0` (needs Node.js), version pinned. A community tool, not Facepunch's: github.com/fiedlermarius/sbox-mcp-documentation | ✅ tested in a real project (SIEGE) |
| **The engine's own reference, offline** | Every engine type and member, for the installed version | `<s&box install>\bin\managed\`: `Sandbox.Engine.xml` (game code; search it for `T:Sandbox.Component` or `P:Sandbox.Time.Delta`) and `Sandbox.Tools.xml` (editor code) | ✅ tested in a real project (SIEGE) for `Sandbox.Engine.xml`; 🟡 for `Sandbox.Tools.xml` |
| **Facepunch's public code** | How the engine's own components and Facepunch's games do things | github.com/Facepunch/sbox-public: the engine, plus Facepunch's Sandbox game in `game/addons/sandbox` (MIT; the separate Facepunch/sandbox repo is gone, checked 2026-12-09). Facepunch/sbox-hc1, an FPS sample, last changed November 2025 and has no licence file: read it for ideas, don't copy it. The public repo can be newer than your install: check against the install. The engine repo's `AGENTS.md` is for agents working on the engine itself (its build and pull-request rules), not for game projects | ✅ tested in a real project (SIEGE) |
| **The s&box library** (the starter's `sbox-library` skill) | What s&box offers and which to pick, old patterns, traps and tool names, topic by topic, checked against Facepunch's engine and docs at a release tag; built in phases from December 2026 | Comes with the starter (`starter/.claude/skills/sbox-library/`); a project updates its copy with the LIBRARY UPDATE prompt | 🟡 (2026-12-24: twenty topics written so far; six aren't) |

**How to drive the editor** (the eight listed tools and `call_tool`, the core tools by name and
arguments, recipes for the compile check, a two-player test, screenshots and building in the scene, a
game's own tools, old patterns, traps): the library topic `agent-tools`,
`starter/.claude/skills/sbox-library/references/agent-tools.md` 🟡. It replaced the detail that was
here (v0.16), so a project's builder has it inside the project.

**A project started before the library** ✅ tested in a real project (SIEGE, 2026-12-18, on one task):
don't copy the library in straight away. Try it read-only on a few real tasks first; what it got
wrong comes back as submissions. (Turning those into the library's test tasks is 🔶, 2026-12-11, not
yet done.) Add this to the task prompt in Claude Code, in the game's folder:

```
For this task, also use the s&box library in my playbook, read-only. In
%USERPROFILE%\Documents\vibe-coding-playbook run `git pull` (if the folder is missing, git clone
https://github.com/Mr-Mangos-Git/Mangos-playlist-is-real into exactly that folder; if it came from a zip,
use it as it is); change nothing there and copy nothing
from it into this project. Read starter/.claude/skills/sbox-library/SKILL.md, then the topic files it
routes this task to. Where a topic disagrees with this project's own docs, follow this project's docs
and note the disagreement. When the task is done, add one entry to this project's
docs/PLAYBOOK_SUBMISSIONS.md (the template is the playbook's submissions/TEMPLATE.md) naming each topic
you read: what helped, what was wrong, missing or hard to find, and what you'd have got wrong without
it. In your report, list the topics you read.
```

**Adopting it for good** 🔶 (2026-12-11, not yet done): the owner decides when. The LIBRARY UPDATE
prompt (the starter's `PROMPTS.md`) copies the folder in, then the project's `CLAUDE.md` Files table and `docs/CODING_STANDARDS.md` §1
get the pointers the starter's have, so the builder finds it.

**Reading s&box's pages as text** 🟡: s&box's pages are drawn by script, so a web fetch sees an empty
page. Add `.md` to a docs or API address (`https://sbox.game/dev/doc/<page>.md`,
`https://sbox.game/api/<Namespace.Type>.md`); https://sbox.game/llms.txt lists every doc page. News
posts, release notes and asset pages don't read that way through a web fetch, but the built-in browser
on the PC reads them; or search the web for the version number, or ask the person to paste the post.

**When the docs and the editor disagree, the update notes win**
✅ tested in a real project (SIEGE, 2026-12-09): s&box 26.10.13 replaced the editor's old HTTP address
with `sbox-cli`, the docs lagged for weeks, and that project spent a month on a community tool
because of it (detail in `agent-tools`). A tool that won't connect isn't proof a feature is gone:
check the update notes, the docs' issue list (github.com/Facepunch/sbox-docs/issues) and the
engine's commits first.

**Community tools, looked at:**
- **The "Claude Bridge"** (github.com/LouSputthole/Sbox-Claude, by sboxskins.gg, installed in the
  editor as `sboxskinsgg.claudebridge`; not Facepunch's). An editor add-on with about 270 tools, a
  Claude Code plugin and an `sbox-cookbook` of recipes from open-source s&box games. Its last release
  (2.3.0) is from 17 September 2026, before s&box's switch, so its main route doesn't connect; its
  file-based route still works. While the add-on is installed, its tools also show up through
  `sbox-cli`, as a real project (SIEGE) saw. Since 2 July 2026 its licence lets you use it but not
  copy or share its files (its skills up to June 2026 were under an open licence, AGPL). Use it only for what `sbox-cli` can't do (that project
  keeps it, for now, for a screenshot from any position) (its GitHub
  page and licence, checked 2026-12-09).
- **fobiat/sbox-skill**: a community s&box skill plus 18 extra editor tools, written against engine
  version 26.08.05 and not made by Facepunch. s&box's own skill and connection cover the same ground,
  so add it only for a question they can't answer (checked 2026-12-08).

## 3. s&box is not Unity ✅ tested in a real project (SIEGE); 🔶 for the order of where to check

s&box's C# looks like Unity's but isn't, and most AI training data is Unity's (`FAILURE_MODES.md` §5).
Check every engine API before using it. **Where to check, in order:** (0) the `sbox-library` skill's
topic for the area (§2; 🟡), (1) the project's own code (a prompt that needs an engine API names a file
that already uses it), (2) the installed version:
`Sandbox.Engine.xml`, or the editor's `get_component_type` for a component (🟡: the library topic
`agent-tools`; not used in a real project), (3) the `sbox-docs` server or the API pages as text
(§2). Never use an API whose page says **Obsolete**.

| Unity (wrong in s&box) | s&box |
|---|---|
| `MonoBehaviour` | `Component` |
| `Awake()`, `Start()`, `Update()`, `FixedUpdate()`, `OnEnable()`, `OnDestroy()` methods | `override` of `OnAwake`, `OnStart`, `OnUpdate`, `OnFixedUpdate`, `OnEnabled`, `OnDestroy` |
| `Time.deltaTime`, `Time.time` | `Time.Delta`, `Time.Now`; timers with `TimeSince` / `TimeUntil` |
| `Debug.Log(...)` | `Log.Info(...)`, `Log.Warning(...)`, `Log.Error(...)` |
| `Mathf` | `MathX` or `System.MathF` |
| `Quaternion` | `Rotation` (for example `Rotation.FromYaw`) |
| `transform.position` | `WorldPosition` (and `LocalPosition`, `WorldRotation`) |
| `Vector3.zero`, `Vector3.up` | `Vector3.Zero`, `Vector3.Up` |
| `Input.GetKey(KeyCode.E)` | `Input.Down("use")` / `Input.Pressed("use")` with an action name |
| `[SerializeField]` | `[Property]` |
| Coroutines, `StartCoroutine`, `WaitForSeconds` | `async Task` |
| `Physics.Raycast` | `Scene.Trace` |
| `Resources.Load` | `ResourceLibrary.Get<T>( path )` for your own assets; `Cloud.Model( "ident" )` for cloud assets (paths kept in one assets class) |
| Unity Netcode / Mirror (`NetworkBehaviour`, `ServerRpc`, `ClientRpc`, `SyncVar`) | `[Rpc.Host]` requests, `[Rpc.Broadcast]` effects, `[Sync]` state (with `SyncFlags.FromHost` for host-owned state) |

**The whitelist:** game code may only call the .NET APIs s&box allows. `System.IO` is out, and so is
`Array.Clone()` (use `Array.Copy`). A test build outside the editor doesn't catch a banned call; the
editor's compile does. ✅ tested in a real project (SIEGE) for `Array.Clone()`; 🟡 for the rest (the
library topic `csharp-in-sbox`)

## 4. Testing an s&box game ✅ tested in a real project (SIEGE)

What each check is for, so the desk can plan it and judge a report. How the builder runs them is in
the starter's `docs/TESTING.md` (a game's own copy fills it in) and the library topic
`testing-and-verifying` 🟡.

- **Compile check.** The editor recompiles when a code file is saved. Through the editor connection the
  builder waits for `editor_status` to show `IsCompiling` false, then `LastCompileSucceeded` ✅ tested in
  a real project (SIEGE, 2026-12-09). The editor's log says **nothing on success**, so "no errors in the
  log" proves nothing. The final proof is starting play and running something that only exists in the
  new code.
- **Unit tests** (`starter/UnitTests/`) check the game's rules without starting the engine. The
  safety hook runs them before Claude Code commits a code change (since v0.55 a scene or prefab
  change too 🔶). They need the .NET 11 SDK ✅ tested in a real project (SIEGE, 2026-12-18: an older
  SDK stopped with error NETSDK1045); `winget install Microsoft.DotNet.SDK.11` gets it 🟡. The editor
  writes the test project only when it **starts** with a `UnitTests` folder present, so the person
  restarts it once after the folder is made. Pull rules out into plain functions where it's cheap:
  those are the fastest tests.
- **A component in a plain test** ✅ tested in a real project (SIEGE): game logic in a component can often be
  tested without starting the engine, if it needs no physics, models, scene search or network (the starter's
  `docs/TESTING.md` §3; 2026-12-26).
- **Tests that start the engine** 🟡 can build a scene and add components to it, for behaviour a pure
  test can't reach (s&box docs, "Unit Tests",
  https://sbox.game/dev/doc/code/advanced-topics/unit-tests, checked 2026-12-08). One passed in our small
  test project (2026-12-23); not yet tried in a game. The starter's `docs/TESTING.md` §3 says what to
  check before relying on one, and when to take it out again. Send a submission saying how it went. They still can't press real keys,
  join a second player or judge feel, so the smoke check and play-tests stay.
- **Architecture tests** read the source and fail on broken structure rules (Unity names, file size,
  leftover debug lines, untagged log lines, asset paths and colours outside their one home, ungated
  dev commands, engine calls in an engine-free folder, and the game's own rules as they're added).
- **Dev console commands** for everything new, so the builder can drive and check the game through
  the editor: `mygame_status`, `mygame_goto x y`, and so on. Every one starts with a dev-build gate
  so it does nothing in a published build ✅ tested in a real project (SIEGE). The starter's
  architecture tests check every command has it.
- **Draw what's invisible** 🟡: s&box's `DebugOverlay` draws lines, boxes, spheres, text and physics
  traces into the scene (`DebugOverlay.Trace( tr, 5f )` keeps a trace on screen for five seconds). For
  a bug about something the player can't see (a hit area, a ray, a path, a range), the builder draws it
  behind the dev gate, then takes the screenshot through the editor connection. Not tried yet: check
  the drawing shows in that screenshot. (s&box docs, `physics/tracing`, and the API page
  `Sandbox.DebugOverlaySystem`, checked 2026-12-10.)
- **Tagged log lines:** every log line starts with `[<Game>]`, so tools and tests can find them.
- **Multiplayer** 🟡: host in the editor, then start a second local instance from the editor's
  multiplayer-testing menu (or an editor tool) and join. The builder can only see the host's editor, and at
  most the second window's log, console and a still picture; a person has to look at the client's screen and
  play with real input. Friends can join from their own PCs before anything is published 🟡: the steps are in the
  library's topic `networking-at-scale`. **The host leaving** 🟡 (§5):
  pick **Migrate host to new instance** from the same menu; the new host's log says
  `Becoming the host`. If a second instance never connects, Windows may have reserved the port the
  instances use: run `net_local_port 45333` in the editor console before hosting. 🟡 (s&box docs,
  `networking/testing-multiplayer` and `networking/host-migration`, checked 2026-12-10.)
- **What only the person can test:** real key presses and mouse, menus, sound, feel, and whether
  it's fun.

## 5. Traps the desk and the person meet

The builder's traps, in code and in the editor, are in the library's topics; the starter's
`docs/GOTCHAS.md` says which topic has which, and holds the rest. These are the ones that change a
plan, a design or what the person does:

- **What happens when the host leaves depends on one setting** 🟡: decide early which one the game
  wants. By default (since September 2026), a host who leaves normally hands the game to another
  player. Only synced state moves (`[Sync]` properties, networked objects), so the host's timers
  and loops have to be written for that (the starter's `docs/CODING_STANDARDS.md` §1.6; the library
  topic `networking-basics`, which also says why some things are there twice afterwards). A host
  that crashes or loses its connection still ends the game for everyone. With **Destroy Lobby When
  Host Leaves** on, s&box closes the game on each client when the host leaves, before your code can
  react ✅ our own test.
  (s&box docs, `networking/host-migration`, checked 2026-12-10. That page also lists `[Property]`
  values; in the engine's code the new host keeps its own, checked 2026-12-24.)
- **The default player model is now "Human", not "Citizen"** 🟡 (not from a real project): Citizen's
  files stay for existing games. AI training data and older examples say Citizen, so check the docs'
  "Human Characters" page before planning a player character (s&box docs,
  `assets/ready-to-use-assets/citizen-characters`, checked 2026-12-08).
- **Game logic in C# only** 🔶 (not from a real project): ActionGraph (visual scripting) and script
  assets (`.csx` files) are real s&box features, but tests can't check logic kept there, and it's
  hard to review. Don't wire game rules in the editor: ask your operations manager for a builder
  prompt instead. The starter's architecture tests fail on `.csx` and `.action` files, and on
  scenes and prefabs that hold a graph set on a component (`docs/CODING_STANDARDS.md` §1.8).
  (s&box docs, `actiongraph` and `code/scripting/script-files`, checked 2026-12-10.)
- **A number changed in the code can look unchanged** ✅ tested in a real project (SIEGE): the
  starter's `Tuning` numbers, and other statics, keep their old values when code reloads, so restart
  the editor after changing one. A number saved in a scene or prefab is usually changed there, not
  in the code 🟡 (the library topic `scene-components`).
- **If the project fails to compile while the editor starts,** the editor can hang ✅ tested in a real
  project (SIEGE): have compile errors fixed while the editor is running, and restart only when
  needed. If it has hung, its log (§1) shows `Compile of '<project>' Failed:` and the errors.

## 6. Learning more

- s&box docs: https://sbox.game/dev/doc/ (open source since April 2026); every page as text:
  https://sbox.game/llms.txt; the docs' own source, with its history of changes:
  https://github.com/Facepunch/sbox-docs.
- The engine's source: https://github.com/Facepunch/sbox-public.
- Facepunch's own games, as reference code: Sandbox, in the engine's source at `game/addons/sandbox`
  (MIT), and https://github.com/Facepunch/sbox-hc1 (a year old, no licence: ideas only).
