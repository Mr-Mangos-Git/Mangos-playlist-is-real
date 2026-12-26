# What's new in s&box, by release

Label: 🟡 sourced (✅ where marked; 🔶 = only a news post says it) | s&box 26.12.18 | Last checked: 2026-12-21 | Sources: Facepunch's news posts (sbox.game/news), the engine at each release tag

Read this when your project's s&box version changed since the last session, or when older code, a guide or your own memory disagrees with the editor. Newest first; entries older than about three months drop off, and what still matters lives in the topic files. Then check the topic named on each line that touches your game.

Engine paths are relative to Facepunch's engine repo (`sbox-public`) at the tag. 🔶 means only the news says it: it wasn't found in the engine at the tag, so treat it as unconfirmed until your editor shows it.

## Contents

- 26.12.18 (18 Dec 2026)
- 26.12.17 (17 Dec 2026)
- 26.12.11 (11 Dec 2026)
- 26.12.08 and 26.12.08a (8 Dec 2026)
- 26.12.01 (1 Dec 2026)
- 26.11.24 (24 Nov 2026) and the 10 Nov post
- 26.10.27 (27 Oct 2026)
- 26.10.13 (13 Oct 2026)
- 26.09.29 and 26.10.02 (29 Sep, 2 Oct 2026)
- 26.09.22 (22 Sep 2026)
- 26.09.15 (15 Sep 2026)
- Direction (13 Oct 2026)
- News and the engine disagree

## 26.12.18 (18 Dec 2026)

🟡 Read in the engine at 3a6f0cfc against 26.12.17. Checked 2026-12-21.

- **Dropping items.** The host checks `CanBeDropped` before the inventory’s drop hooks.
  It defaults to true and syncs from the host. Combat NPCs also check it before dropping a weapon.
  → `weapons-and-inventory`, `navigation-and-npcs` · `engine/Sandbox.Engine/Scene/Components/Game/Inventory/BaseInventoryItem.cs:47`,
  `engine/Sandbox.Engine/Scene/Components/Game/Inventory/BaseInventoryComponent.Actions.cs:141–165`,
  `engine/Sandbox.Engine/Scene/Components/Game/Npc/Combat/BaseCombatNpc.cs:675–688`
- **UI focus.** A pointer press over empty space now asks the owning UI system to clear focus.
  Leaving UI mouse mode cancels the pointer interaction on the target UI system.
  → `ui-razor` · `engine/Sandbox.UI/Input/PanelInput.cs:583–595`,
  `engine/Sandbox.Engine/Core/Context/InputContext.cs:485–486`
- **Button labels.** For a keyboard binding with the first slot blank, the engine checks the
  second slot and localises the keys in a combination.
  → `input-and-player` · `engine/Sandbox.Engine/Systems/Input/Input.cs:165–181`
- **Sandbox-only melee.** With a third-person player controller and a valid camera, the swing
  uses the camera to aim but measures reach from the eyes.
  → `weapons-and-inventory` · `game/addons/sandbox/Code/Game/Weapon/MeleeWeapon/MeleeWeapon.cs:54–56,80–104`
- **Joining a server.** A failed mount of a required remote package can stop installation.
  Look for `Failed to install required server package` and the package name in the log.
  → `networking-basics` · `engine/Sandbox.Engine/Systems/Networking/Tables/ServerPackages.cs:246–263,277–295`

## 26.12.17 (17 Dec 2026)

🟡 Read in the engine at 78d700ed against 26.12.11, so it covers 26.12.14 and 26.12.15 too, which have
no entries of their own. Checked 2026-12-18.

- **Shader Graph migration.** Built-in nodes convert in memory. Update custom C# nodes
  before saving. Check generated C# surface and field names after saving or renaming a graph.
  → `visuals-and-effects`, `assets-and-content` · `game/editor/ShaderGraph/README.md:11-13`,
  `game/templates/default.shdrgrph:2`, `game/templates/subgraph.shdrfunc:2,7-18`
- **Shader Graph tools.** Through `call_tool`, use `shadergraph_create_from_template` for a
  starting graph, `shadergraph_validate` to check generation and image references, and
  `shadergraph_compile` to compile without saving. Check diagnostics even on success.
  → `agent-tools`, `visuals-and-effects` · `game/editor/ShaderGraph/Code/Mcp/GraphTools.Editing.cs:11-19`,
  `game/editor/ShaderGraph/Code/Mcp/GraphTools.Compile.cs:9-11,26-36`
- **Reflections.** `EnvmapProbe.ContactHardening` sharpens reflections near the reflecting surface.
  → `visuals-and-effects` · `engine/Sandbox.Engine/Scene/Components/Light/EnvmapProbe.cs:121-125,399`
- **Mounts.** `Source2Mount` is inactive. Derive from `BaseGameMount`. The mount defines
  animation events now and the old `Sandbox.Mounting.ClipEvent` no longer fires. Already in 26.12.15.
  → `addons-and-mounts` · `engine/Sandbox.Engine/Game/Mount/Obsolete.cs:7-8,28-29`
- **Editor position picking.** Use `ScenePositionPicker.Start` for positions. The old
  `ColorSampler.ShowPositionPicker` invokes the cancellation callback. Already in 26.12.15.
  → `editor-extending` · `engine/Sandbox.Tools/Utility/ColorSampler.cs:11-21`,
  `game/addons/tools/Code/Scene/SceneView/ScenePositionPicker.cs:23-27`
- **Asset references go by path outside the editor.** A game run outside the editor now loads a
  saved reference by its path, whatever its GUID says. Only the editor still follows a moved or
  renamed asset by GUID; up to 26.12.15 the GUID was tried first everywhere. So a moved asset can
  work in the editor and be missing in the published game. Checked 2026-12-21.
  → `project-setup` ("Traps") · `engine/Sandbox.Graphics/Resources/ResourceId.cs:22-26,41-52`,
  `engine/Sandbox.Engine/Resources/EngineResourceServices.cs:39`

## 26.12.11 (11 Dec 2026)
No news post found for this tag. Every line below was read in the engine at the tag and compared with
26.12.08a; topics 1 to 14 were re-checked against it on 2026-12-12. 🟡 unless marked.
- **Libraries removed.** The editor no longer makes or loads `Libraries/`, the Library Manager dock and
  `LibrarySystem` are gone, and "library" is no longer a project type (`Project.IsSourcePublish` is
  obsolete). Move code you still need into `Code/`. → `project-setup`, `csharp-in-sbox`,
  `assets-and-content` · `engine/Sandbox.Engine/Systems/Project/Project/Project.cs:508`
- **Game Settings page.** The options players pick when they start a game now live in
  `ProjectSettings/GameSettings.config`, edited under Project Settings > Game Settings. A convar flagged
  `ConVarFlags.GameSetting` alone no longer appears there. → `project-setup`, `game-loop-and-saving` ·
  `engine/Sandbox.Engine/Game/GameSettings/GameSettingsConfig.cs`
- **Network update rate.** The project's update-rate setting does nothing; the host's `net_update_rate`
  console variable sets it (30 a second by default). `Scene.NetworkFrequency` stays obsolete. →
  `networking-basics`, `project-setup` · `engine/Sandbox.Engine/Systems/Networking/Networking.cs:219`
- **Scene loading.** `Game.ChangeSceneAsync` (the host takes clients along), `Scene.LoadAsync` and
  `Scene.BeginLoad` (this machine only), `SceneLoadOptions.Target` and `Component.SceneLoadException`
  are in the engine. `Scene.LoadFromFile`, `SceneLoadOptions.Offset` and `GetSceneFile()` are
  obsolete. A failed scene change makes the host leave and disconnects a client.
  `ISceneStartup.OnHostInitialize` runs on the host after every scene change. → `scene-components`,
  `game-loop-and-saving`, [level-building · additive loads](level-building.md#maps-from-code-and-terrain-edits) ·
  `engine/Sandbox.Engine/Game/Game/Game.Scene.cs:156`
- **C# rules.** Game code may derive only from an allowed list of .NET base classes (error `SB500`
  "can't be used as a base class"); `.csx` scripts meet the same refusals; zip and gzip streams are
  swapped for safe copies. → `csharp-in-sbox` ·
  `engine/Sandbox.Compiling/Compiler/Access/Rules/Rules.cs:55`
- **Main thread.** Creating physics bodies, adding shapes, moving a body, removing a joint, stepping a
  world, compute dispatch and video playback now throw off the main thread. Forces and `Velocity`
  aren't checked. → `physics`, `csharp-in-sbox` · `engine/Sandbox.Engine/Systems/Physics/PhysicsWorldInternal.cs:34`
- **World panels.** `WorldPanel.LookAtCamera` is obsolete: use `Billboard` (`Always`, `YOnly` or
  `None`). A missing `.razor.scss` no longer warns. → `ui-razor` ·
  `engine/Sandbox.Engine/Scene/Components/UI/WorldPanel.cs:19`
- **Editor tools.** `save_scene` refuses a cloud or parent-game scene with unsaved changes;
  `create_game_object` keeps `position` in world space under a `parent`. Tool names are unchanged
  (144). → `agent-tools` · `game/addons/tools/Code/Mcp/Scene.cs:284`
- **Player.** On a scaled player the eye height, third-person camera and reach grow with the scale (the
  scaled reach also ends a held Use once the target is out of reach of the eye, whichever moved: see
  [Using things in the world](input-and-player.md#using-things-in-the-world)); `Dresser` accepts Workshop
  item ids. → `input-and-player` ·
  `engine/Sandbox.Engine/Scene/Components/Game/PlayerController/PlayerController.Camera.cs:94`,
  `engine/Sandbox.Engine/Scene/Components/Game/PlayerController/PlayerController.Pressing.cs:85` (checked 2026-12-13).
- **Voice.** The built-in speaker list now shows in games with their own `Voice` components (turn off
  Show Speaker List if you draw your own); in Manual mode `IsListening = false` blocks push-to-talk
  too. Facepunch's Sandbox dropped its own `Voices.razor`. → `platform-services` ·
  `engine/Sandbox.Engine/Systems/Project/ProjectSettings/PlatformSettings.cs:62`
- **Smaller changes.** The network profiler gains compressed "Wire" rows (Received and Sent were already
  split); a client's `Network.Refresh()` reaches only its own networked object; terrain can reuse a
  baked heightfield for collision and gives up to 32 materials their own surface; a prop set alight by
  a hit also takes the damage; broken pieces get the `debris` tag. → `networking-at-scale`, `level-building`, `physics`
- **NPC seats.** The host can call `BaseNpc.EnterSeat`. The chair counts the NPC as an occupant.
  → [NPC seats](navigation-and-npcs.md#build-a-character-with-basenpc), [drivers and passengers](physics.md#drivers-and-passengers) ·
  🟡 `engine/Sandbox.Engine/Scene/Components/Game/Npc/BaseNpc.Seat.cs:19–30`,
  `engine/Sandbox.Engine/Scene/Components/Game/BaseChair.cs:235`
- **Upload size.** The publisher can skip a project file identical to a shipped file at the same
  path. It checks length and SHA-256. → `publishing-and-workshop` · 🟡
  `engine/Sandbox.Tools/Utility/ProjectPublisher/PackageManifest.cs:473–490,518–521`
- **Scrape sounds** have no speed cutoff (impacts do, at 100 units a second); friction and sliding
  decide. This was true at 26.12.08a too: an earlier note here was wrong. → `sound`, `physics`

## 26.12.08 and 26.12.08a (8 Dec 2026)
- **Borealis renderer.** A new renderer replaces the old one; it is also Facepunch's step toward standalone export. Check lighting, fog and post effects after you update; the docs still describe the old renderer. → `visuals-and-effects` · 🟡 `engine/Borealis`, `engine/Sandbox.Engine/Systems/Render/Gpu/BorealisVulkanRenderBackend.GameDraws.cs`
- **Slang shaders.** Shaders are Slang now; the old `.shader` files still exist but import Slang modules. Write new shaders in Slang and don't copy old shader guides. → `shaders` · 🟡 `game/core/shaders/sbox/surface.slang`, `game/core/shaders/blendable.shader`
- **.NET 11 and C# 15.** New projects target `net11.0` with language version 15; anything saying .NET 10 is stale. Unit tests need the .NET 11 SDK (✅ tested in a real project (SIEGE)). → `project-setup` · 🟡 `engine/Sandbox.SolutionGenerator/Templates/Project.cs`
- **Asset Workshop.** Publishing a folder of assets goes through a new Asset Workshop menu, over Steam Workshop. The Library Manager dock was still present at this tag; 26.12.11 removed it (above). → `assets-and-content`, `publishing-and-workshop` · 🟡 `game/addons/tools/Code/Editor/AssetWorkshop/AssetWorkshop.cs`; Library Manager at `game/addons/tools/Code/LibraryManager/LibraryManagerDock.cs`
- **New profiler with `ProfileScope`.** Wrap code you want to see in a named scope; keep a `static readonly` scope for repeated work. → `performance` · 🟡 `engine/Sandbox.System/Diagnostics/ProfileScope.cs` (up to 26.12.15: `engine/Sandbox.Engine/Core/Diagnostics/ProfileScope.cs`)
- **Agents can read profiler captures.** The editor's `perf` toolset records and reads them (`profiler_capture`, `profiler_call_tree`, `profiler_scopes`, `profiler_compare`), so a builder measures instead of guessing. → `agent-tools`, `performance` · 🟡 `engine/Sandbox.Engine/Systems/DevTools` (the `perf` tools)
- **Network quantization.** Some synced vectors (rigidbody velocities) go out as half floats, in one test 420 to 175 KB/s. The attribute is internal to the engine, so it is not a choice you make in game code. → `networking-at-scale` · 🟡 `engine/Sandbox.Engine/Scene/Networking/QuantizedSyncAttribute.cs`, used in `Scene/Components/Collider/Rigidbody.cs:225`. The bandwidth figure is 🔶
- **Built-in scripting replaced the Doo editor.** At the tag the Doo editor and `RunDoo` still ship, and scripting lives in the engine. Don't start new work on Doo. → `csharp-in-sbox`, `editor-extending` · 🟡 `engine/Sandbox.Engine/Systems/Scripting/`, `game/addons/tools/Code/CodeEditors/DooEditor/`
- **Workshop for assets.** The last step of the Workshop move (maps, games, addons, assets). → `publishing-and-workshop` · 🟡 `engine/Sandbox.Tools/Utility/ProjectPublisher/AssetPackPublisher.cs`
- **NPC physics.** NPCs can be knocked down and go airborne. → `navigation-and-npcs` · 🟡 `engine/Sandbox.Engine/Scene/Components/Game/Npc/BaseNpc.Knockdown.cs`, `BaseNpc.Airborne.cs`
- **GPU lightmapper.** Confirmed at 26.12.11 in [level building](level-building.md). 🟡
- **Improved Sandbox-only weapons, macOS in progress.** → `weapons-and-inventory`, `project-setup` · 🔶 news only

## 26.12.01 (1 Dec 2026)
- No news post for this tag. If your project went from 26.11.24 to 26.12.08, read the entries on either side and trust the editor for the rest.

## 26.11.24 (24 Nov 2026) and the 10 Nov post
The 10 Nov post has no tag of its own: its items are in 26.11.24 at the latest.

- **Water: use `WaterBody`.** It draws the water and gives buoyancy, drag, swimming and waves. `WaterVolume` still loads old scenes but is hidden and obsolete; don't build on it. → `physics` · 🟡 `engine/Sandbox.Engine/Scene/Components/Water/WaterBody.cs`; obsolete `Scene/Components/Game/WaterVolume.cs`
- **Engine NPCs.** A base NPC class with schedules, senses, factions and speech replaces hand-rolled chasers for most games. → `navigation-and-npcs` · 🟡 `engine/Sandbox.Engine/Scene/Components/Game/Npc/BaseNpc.cs`
- **Navmesh links.** Jump, drop and ladder links are generated, with agent settings for max jump and drop. → `navigation-and-npcs` · 🟡 `engine/Sandbox.Engine/Game/Navigation/NavMesh.cs`
- **Navmesh generation about 4x faster; NPC mounting.** → `navigation-and-npcs` · 🔶 news only
- **Hammer maps to scenes.** Old Hammer maps can become scene content and sit as linked instances. → `level-building` · 🟡 `engine/Sandbox.Engine/Scene/Components/Map`
- **Volumetric fog.** A controller and volumes exist beside `GradientFog`; pick one fog approach per scene. → `visuals-and-effects` · 🟡 `engine/Sandbox.Engine/Scene/Components/Render/VolumetricFogController.cs`
- **IK swivel modes.** → `animgraph` · 🟡 `engine/Sandbox.Engine/Resources/Animation/Builder/GraphBuilder.Effects.cs`
- **Mounts on dedicated servers.** → `dedicated-servers`, `addons-and-mounts` · 🟡 `engine/Sandbox.Engine/Game/Mount/Directory.cs:35`
- **Material Symbols replace Material Icons.** Some icon names changed, so a Razor icon that worked before may show as text. → `ui-razor` · 🟡 the old family names map to Material Symbols (`engine/Sandbox.Graphics/FontManager.cs:21`; up to 26.12.15: `engine/Sandbox.Engine/Systems/Render/TextRendering/FontManager.cs`); which icon names changed is 🔶 (no list in the engine)
- **Scene compiler for DDGI and envmaps.** Confirmed at 26.12.11 in [level building](level-building.md). 🟡
- **Workshop addons install before the game starts; mounts can bring NPCs, weapons and components; VRAM tab; performance pass on popular games.** → `addons-and-mounts`, `performance` · 🔶 news only
- **PlayerController changes (10 Nov).** Air strafing, duck timing, jump boost and a first-person body copy were reworked; re-test movement feel. `AirFriction` defaults to 0, which keeps strafing momentum. → `input-and-player` · 🟡 `engine/Sandbox.Engine/Scene/Components/Game/PlayerController/PlayerController.cs:42`, `PlayerController.Animation.cs`
- **`Input.Keyboard.Capture` (10 Nov).** Grabs the next key combination for a rebinding screen. → `input-and-player` · 🟡 `engine/Sandbox.Engine/Systems/Input/Input.Keyboard.cs:89`
- **Sound simulation (10 Nov).** Doppler is in. Wall muffling and sound around corners are confirmed above at 26.12.11. → `sound` · 🟡 `engine/Sandbox.Engine/Systems/Audio/Doppler.cs`
- **Built-in voice chat (10 Nov).** Every multiplayer game gets it; you don't write a voice system. → `platform-services` · 🟡 `engine/Sandbox.Engine/Systems/Chat/VoiceChat.cs`
- **Wall and doorway primitives (10 Nov).** → `level-building` · 🟡 `game/addons/tools/Code/MeshEditor/Primitives/Doorway.cs`
- **Peer connections with relay fallback, typed animation events, rendering timeline profiler, less garbage (10 Nov).** → `networking-at-scale`, `animgraph`, `performance` · 🔶 news only

## 26.10.27 (27 Oct 2026)
- **Steam Workshop for games.** Games publish to Workshop. With "Only publish referenced
  assets" on, only what the game uses goes in: check whether an older game has it on.
  Still so at 26.12.11. → `publishing-and-workshop` · 🟡
  `engine/Sandbox.Tools/Utility/ProjectPublisher/ProjectPublisher.Workshop.cs:11–14,321–333`,
  `engine/Sandbox.Tools/Utility/ProjectPublisher/PackageManifest.Reachability.cs:15–16`
- **`Shader.CompileAsync`.** Game code can compile a shader at run time. → `shaders` · 🟡 `engine/Sandbox.Engine/Systems/Render/ShaderCompile/GameShaders.cs`
- **Network object dormancy.** Idle networked objects stop sending; nothing to switch on, but know it when an object seems quiet. → `networking-at-scale` · 🟡 `engine/Sandbox.Engine/Scene/Networking/NetworkObject.cs:80`
- **Fog component, light modulators, light temperature.** → `visuals-and-effects` · 🟡 `engine/Sandbox.Engine/Scene/Components/PostProcessing/Fog.cs`, `Scene/Components/Light/LightModulator.cs`
- **Weekly rewards use achievements.** Confirmed at 26.12.11 in [platform services](platform-services.md). 🟡
- **Source 1 mounts; F11 dev tools in one dock; allocation-free networking paths; refraction, SSR, CMAA2, occlusion culling, softer shadow cascades.** → `addons-and-mounts`, `performance`, `visuals-and-effects` · 🔶 news only

## 26.10.13 (13 Oct 2026)
- **`sbox-cli` replaces the editor's HTTP address.** Claude Code now connects through `sbox-cli --connect` over a local pipe; the July address `http://127.0.0.1:7269/mcp` no longer answers. The tools themselves carried on (they're in `game/addons/tools/Code/Mcp/` and the engine). Follow `sbox-cli --skill`. → `agent-tools` · 🟡 `engine/Launcher/SboxCli/`, `engine/Sandbox.Engine/Systems/Mcp/McpPipeServer.cs`
- **Citizen is no longer the default body.** Human is. Citizen assets still ship and `CitizenAnimationHelper` is obsolete (it needs the old AnimGraph); don't build new characters on it. → `input-and-player`, `animgraph` · 🟡 `engine/Sandbox.Engine/Scene/Components/Animation/CitizenAnimationHelper.cs:21`; body `models/citizen_human/human.vmdl`
- **Workshop for maps.** → `publishing-and-workshop` · 🟡 `engine/Sandbox.Engine/Game/Game/Game.Overlay.cs:41`
- **Physics scrape sounds.** Confirmed at 26.12.11 in [sound](sound.md#physical-audio). 🟡
- **Better interpolation, cloud texture streaming.** → `networking-at-scale`, `assets-and-content` · 🔶 news only

## 26.09.29 and 26.10.02 (29 Sep, 2 Oct 2026)
- **Database service.** Per-package data on Facepunch's backend, public or private. It has no docs page, and the game must be published to Workshop first. → `game-loop-and-saving` · 🟡 `engine/Sandbox.Engine/Game/Services/Database/Database.cs`
- **Game metadata in project settings** (player counts, co-op or versus, map settings): on the Multiplayer and Game Setup pages. Check the settings window, not old guides. → `project-setup` · 🟡 `game/addons/tools/Code/Editor/ProjectSettings/PlayerSettings.cs`
- **Player insights page; depth of field.** → `publishing-and-workshop`, `visuals-and-effects` · 🔶 news only
- No news item is tied to the 2 Oct tag.

## 26.09.22 (22 Sep 2026)
- **Resource GUIDs.** Resources carry stable ids, kept in `.meta` files: keep each `.meta` with its asset. From 26.12.17 only the editor finds a moved asset by its id (see 26.12.17, above). → `project-setup` · 🟡 `engine/Sandbox.Graphics/Resources/ResourceId.cs` (up to 26.12.15: `engine/Sandbox.Engine/Resources/ResourceId.cs`)
- **Built-in scripting, plain C#.** Still young. → `csharp-in-sbox` · 🟡 `engine/Sandbox.Engine/Systems/Scripting/`
- **Editor window handling and docking in C#.** → `editor-extending` · 🔶 news only. Facepunch plans an editor UI replacement for Q1 2027; hold off.

## 26.09.15 (15 Sep 2026)
- **Host migration, on by default.** When the host leaves, another player takes over, unless the project turns on Destroy Lobby When Host Leaves. Decide which you want and test a host quitting. → `networking-basics`, `networking-at-scale` · 🟡 `engine/Sandbox.Engine/Systems/Networking/System/NetworkSystem.HostMigration.cs`, `Systems/Project/ProjectSettings/NetworkingSettings.cs:15`
- **`Painter`, a new drawing API.** `HudPainter` is obsolete: use `Painter.Begin(commandList)` or `CameraComponent.BeginHud()` and dispose to submit. → `ui-razor` · 🟡 `engine/Sandbox.UI/Painting/Painter.cs`, `HudPainter.cs:9` (up to 26.12.15: `engine/Sandbox.Engine/Systems/Render/Painting/`)
- **GPU text.** → `ui-razor` · 🔶 news only (only `Painter.Textures.cs` nearby)

## Direction (13 Oct 2026)
- Facepunch's focus moved to what players get: the Sandbox game first, with parity with Garry's Mod as the aim. → `project-setup` · 🔶 news only
- Players find games by popularity, recommendations, active multiplayer and streamers, not a long menu. A game needs a reason to be played with others. → `publishing-and-workshop` · 🔶
- Play Fund is by application. Clickers, idlers, UI-only and low-effort games are screened out; some entries were removed. Don't plan on it as income. → `publishing-and-workshop` · 🔶
- Steam Workshop is the home for content: maps (13 Oct), games (27 Oct), addons (24 Nov), assets (8 Dec). → `publishing-and-workshop` · 🟡 see the entries above
- Free to play on Steam on 15 Dec 2026 (moved from 10 Dec); expect more new players. → `publishing-and-workshop` · 🔶

## News and the engine disagree
The engine wins (checked at 26.12.11).
- **Citizen "removed"**: only no longer the default. Files and `CitizenNpcAnimator` remain.
- **Doo editor "replaced"**: it is still in the tools addon at the tag; build on scripting instead.
- **"Every shader Slang"**: about 153 `.shader` files remain, written against Slang modules; the files didn't go away.
- **`SyncFlags.Query`** is `[Obsolete]` (`engine/Sandbox.Engine/Scene/Networking/SyncFlags.cs:18`); the docs (`networking/sync-properties.md`) still teach Query Mode. Assign through property setters.
- **`Stats.Map`** is `[Obsolete]` (`Game/Services/Stats/Stats.Map.cs:8`); `services/stats.md` still describes it.
- **`WaterVolume`** is obsolete; use `WaterBody`.
- **Database service** has no docs page.
- **Docs say "Project Settings > Networking"**; the page is now "Multiplayer".
- **Sandbox NPC README** uses `investigate.Target`; the property is `TargetPosition`.
- **Older guides say .NET 10**; generated projects target `net11.0`.
- **The docs' [is-valid page](https://sbox.game/dev/doc/code/code-basics/is-valid.md)** shows a Unity-style `void Update()`; s&box uses `OnUpdate`.
- **Scene-loading docs (9 Dec).** `Game.ChangeSceneAsync`, `Scene.LoadAsync`, `Scene.BeginLoad`, `SceneLoadOptions.Target` and `SceneLoadException` aren't in 26.12.08a; they are present at 26.12.11. Its `DontDelete` flag is `GameObjectFlags.DontDestroyOnLoad`. → `scene-components`
- **The whitelist error is `SB500` "Prohibited API"**, not the docs' `SB1000`. → `csharp-in-sbox`
- **The docs' console-variables page** shows `[Range( min, max, step )]`, now `[Obsolete]` (use `[Step]`). → `csharp-in-sbox`
- **The docs' `ISceneStartup` page** calls the obsolete `Networking.CreateLobby()`; pass a `LobbyConfig`. → `networking-basics`
- **The docs' player-controller page** names no setting and shows the obsolete `PostCameraSetup`; `ThirdPerson` defaults to true and crouch is `DuckButton` (there's no `EnableCrouching`). → `input-and-player`
- **The docs' CSS property table** says `display` is only flex, none or contents; CSS grid works. → `ui-razor`
- **The docs' physics-events page** lacks `OnOutOfBounds` and `OnFellAsleep`; the trigger page's `FindMode.InAncestors` also matches disabled components. → `physics`
- **The docs' cloud-assets page** never says `Cloud.Model` needs a string literal (a variable is a compile error). → `assets-and-content`
