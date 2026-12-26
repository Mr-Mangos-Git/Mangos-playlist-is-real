# Catalogue: what s&box offers

Label: 🟡 sourced (🔶 where marked) | s&box 26.12.18 for paths and links (checked 2026-12-21, docs commit 9ac735b) | Descriptions last checked on each line's date (lines without a date: 2026-12-12 or later) | Sources: Facepunch's docs (lines written from commit 6f01c18 or later), the engine at the tag, Facepunch's news posts

One line per feature, grouped by topic. **Topic written** means `references/<topic>.md` exists: read it first. Otherwise open the doc page (add nothing: the links already end in `.md`, which gives the page as text). 🔶 marks an untested sketch or a claim from news alone. Test sketches and check news against the engine or API page.

## Contents
- agent-tools (topic written)
- project-setup (topic written)
- scene-components (topic written)
- networking-basics (topic written)
- csharp-in-sbox (topic written)
- testing-and-verifying (topic written)
- input-and-player (topic written)
- physics (topic written)
- ui-razor (topic written)
- assets-and-content (topic written)
- level-building (topic written)
- sound (topic written)
- game-loop-and-saving (topic written)
- platform-services (topic written)
- weapons-and-inventory (topic written)
- navigation-and-npcs (topic written)
- visuals-and-effects (topic written)
- publishing-and-workshop (topic written)
- networking-at-scale (topic written)
- dedicated-servers (not written yet)
- performance (topic written)
- animgraph (not written yet)
- shaders (not written yet)
- addons-and-mounts (not written yet)
- editor-extending (not written yet)
- extras (not written yet)

## agent-tools (topic written)
- **sbox-cli bridge and skill**: CLI that lets an agent drive a running editor or game; `--skill` prints the skill. `engine/Launcher/SboxCli`, `engine/Launcher/SboxCli/skills/sbox-cli/SKILL.md`
- **Skill install**: `--skill-install` puts a small bootstrap skill in Claude Code or Codex. `engine/Launcher/SboxCli/Skills.cs`
- **Editor MCP server page**: the pipe bridge and how to write your own tools. [doc](https://sbox.game/dev/doc/editor/mcp-server.md)
- **Tool discovery**: list_toolsets, describe_toolset, search_tools, call_tool, call_tools. `engine/Sandbox.Engine/Systems/Mcp/TopLevelTools.cs`
- **run_csharp and instance tools**: run C# in the live process; status, console, log reads. `engine/Sandbox.Engine/Systems/Mcp/ScriptTools.cs`, `engine/Sandbox.Engine/Systems/Mcp/InstanceTools.cs`
- **Scene, scene-tab and component tools (27)**: find, create, edit objects; screenshots, selection, undo, type docs. `game/addons/tools/Code/Mcp/Scene.cs`, `game/addons/tools/Code/Mcp/SceneFiles.cs`, `game/addons/tools/Code/Mcp/Components.cs`, `game/addons/tools/Code/Mcp/MeshExport.cs`
- **Asset and package tools (14)**: search, read, write, compile assets; find and install packages. `game/addons/tools/Code/Mcp/AssetSystem.cs`, `game/addons/tools/Code/Mcp/Packages.cs`
- **Play, editor and log tools (9)**: play mode, compile errors, console, log lines. `game/addons/tools/Code/Mcp/Play.cs`, `game/addons/tools/Code/Mcp/EditorTools.cs`, `game/addons/tools/Code/Mcp/Log.cs`
- **UI and network tools (16)**: inspect and probe live panels; host, join, migrate with a second instance. `game/addons/tools/Code/Mcp/Ui.cs`, `game/addons/tools/Code/Mcp/Network.cs`
- **Animgraph and mesh export tools**: edit animation graphs headless; export meshes. `game/editor/AnimGraph/Code/Mcp`, `game/addons/tools/Code/Mcp/MeshExport.cs`
- **Hammer toolset (41)**: open, edit, build, convert and inspect Hammer maps. `engine/Sandbox.Tools/MapEditor/Mcp`
- **Perf toolset (21)**: frame, CPU, GPU, memory, network numbers; profiler captures agents can read. `engine/Sandbox.Engine/Systems/DevTools`
- **Publishing preview and skill**: preview file rules, sizes and warnings; saves nothing. `engine/Sandbox.Tools/Mcp/PublishingTools.cs`, `engine/Launcher/SboxCli/skills/sbox-publishing/SKILL.md`
- **Your own agent tools**: mark a static method with the McpTool attribute. `engine/Sandbox.Engine/Systems/Mcp/McpAttributes.cs`
- **Docs and API as text; agent switch**: add `.md` to docs and API addresses (index: `https://sbox.game/llms.txt`); the project's Enable MCP Communication setting. `engine/Sandbox.Projects/ProjectAISettings.cs`

## project-setup (topic written)
- **Install, requirements, staging branch**: Steam install, hardware needs, experimental build. [doc](https://sbox.game/dev/doc/getting-started/installation.md), [system-requirements](https://sbox.game/dev/doc/getting-started/system-requirements.md), [staging-branch](https://sbox.game/dev/doc/getting-started/staging-branch.md)
- **First project walkthrough**: empty project, objects, components, input; tour of the engine. [doc](https://sbox.game/dev/doc/getting-started/first-project.md), [explore-engine](https://sbox.game/dev/doc/getting-started/explore-engine.md)
- **Project types and .sbproj**: choose game, addon or map project. [doc](https://sbox.game/dev/doc/getting-started/project-types.md), [game-project](https://sbox.game/dev/doc/getting-started/project-types/game-project.md), [addon-project](https://sbox.game/dev/doc/getting-started/project-types/addon-project.md)
- **Project templates**: game.minimal, game.playercontroller, addon.minimal, sandbox.addon, sandbox.map. `game/templates`
- **Sample game (sweeper)**: smallest working component with look and move input. `game/samples/sweeper`
- **Single-file starters**: component, razor, scss, shader, material, model, particle, localisation files. `game/templates`
- **Project settings and game metadata**: player counts, co-op or versus, map settings, networking, System Scene. `game/addons/tools/Code/Editor/ProjectSettings`, `engine/Sandbox.Projects/ProjectConfig.cs`
- **FAQ and start-up error fixes**: buying, Workshop, money; Steam, Vulkan, Proton fixes. [doc](https://sbox.game/dev/doc/getting-started/faq.md), [reporting-errors](https://sbox.game/dev/doc/getting-started/reporting-errors.md)
- **.NET 11 and C# 15**: game, editor and test projects target them from 26.12.08. `engine/Sandbox.SolutionGenerator/Templates/Project.cs`
- **Resource GUIDs**: the editor follows `.meta` files; outside the editor a saved path decides ([moving an asset](project-setup.md#traps)). `engine/Sandbox.Engine/Resources/ResourceLibrary.cs:794–795`, `engine/Sandbox.Graphics/Resources/ResourceId.cs`
- **Linux and macOS**: Linux client and editor shipped; macOS in progress. 🔶 news 1 Sep, 8 Dec
- **What Facepunch rewards**: Play Fund by application; clickers, idlers, low-effort games screened out. 🔶 news 13 Oct

## scene-components (topic written)
- [Changing one copy of a prefab](scene-components.md#changing-one-copy-of-a-prefab) explains the property menu and template link. 🟡 2026-12-13 · `game/addons/tools/Code/Editor/ControlSheet/ControlSheetRow.cs:255–288`, `GameObjectNode.cs:837`
- **Scenes and loading**: active scene, loading and switching scenes, custom maps. [doc](https://sbox.game/dev/doc/scene/scenes.md), [loading](https://sbox.game/dev/doc/scene/scenes/loading.md)
- **Scene metadata and startup callbacks**: data readable without loading ([level and prefab pickers](assets-and-content.md#listing-levels-and-prefabs)); host and client init hooks. [doc](https://sbox.game/dev/doc/scene/scenes/scene-metadata.md), [iscenestartup](https://sbox.game/dev/doc/scene/components/events/iscenestartup.md)
- **GameObjects**: hierarchy, transform, tags, parenting, cloning. [doc](https://sbox.game/dev/doc/scene/gameobject.md)
- **Components**: adding, finding, search modes; lifecycle; execution order. [doc](https://sbox.game/dev/doc/scene/components.md), [component-methods](https://sbox.game/dev/doc/scene/components/component-methods.md), [execution-order](https://sbox.game/dev/doc/scene/components/execution-order.md)
- **Async on the main thread**: await as a coroutine replacement. [doc](https://sbox.game/dev/doc/scene/components/async.md)
- **Component interfaces and scene events**: triggers, damage, temporary effects, event interfaces. [doc](https://sbox.game/dev/doc/scene/components/component-interfaces.md), [itemporaryeffect](https://sbox.game/dev/doc/scene/components/component-interfaces/itemporaryeffect.md), [events](https://sbox.game/dev/doc/scene/components/events.md)
- **Component versioning**: upgraders that migrate saved data after renames. [doc](https://sbox.game/dev/doc/scene/components/advanced-topics/component-versioning.md), [advanced-topics](https://sbox.game/dev/doc/scene/components/advanced-topics.md)
- **Scene systems (GameObjectSystem)**: scene-wide logic hooked into frame stages. [doc](https://sbox.game/dev/doc/scene/gameobjectsystem.md)
- **Prefabs**: spawning, instance overrides, create-menu templates. [doc](https://sbox.game/dev/doc/scene/prefabs.md), [instance-overrides](https://sbox.game/dev/doc/scene/prefabs/instance-overrides.md), [prefab-templates](https://sbox.game/dev/doc/scene/prefabs/prefab-templates.md)
- **Inspector attributes**: hide, group, title, order, show-if, ranges. [doc](https://sbox.game/dev/doc/editor/property-attributes.md)
- **Built-in component reference**: camera shake, temporary effects, built-in hub. [doc](https://sbox.game/dev/doc/scene/components/reference.md), [camera-effects](https://sbox.game/dev/doc/scene/components/reference/camera-effects.md), [temporaryeffect](https://sbox.game/dev/doc/scene/components/reference/temporaryeffect.md)
- **Gameplay and camera components**: Prop, SpawnPoint, chairs, damage volumes, hitboxes, camera. `engine/Sandbox.Engine/Scene/Components/Game`, `engine/Sandbox.Engine/Scene/Components/Camera`
- **Scene instances**: scenes placed inside other scenes. `engine/Sandbox.Engine/Scene/Scene/Scene.Instances.cs`

## networking-basics (topic written)
- [Reading client input on the host](networking-basics.md#reading-client-input-on-the-host) covers buttons, controller axes, aim, fixed steps and when to send an RPC. 🟡 2026-12-17 · `Connection.Input.cs`, `UserCommand.cs`, `Rpc.Attributes.cs`
- **Networking overview and helper**: one component for lobby creation and player spawning. [doc](https://sbox.game/dev/doc/networking.md), [network-helper](https://sbox.game/dev/doc/networking/network-helper.md)
- **Networked objects and ownership**: network modes, interpolation, transfer, orphans. [doc](https://sbox.game/dev/doc/networking/networked-objects.md), [ownership](https://sbox.game/dev/doc/networking/ownership.md)
- **Sync properties**: replicate values, lists, dictionaries (page may be stale: teaches SyncFlags.Query, obsolete in the engine). [doc](https://sbox.game/dev/doc/networking/sync-properties.md)
- **RPC messages**: broadcast, owner and host calls with flags. [doc](https://sbox.game/dev/doc/networking/rpc-messages.md)
- **Network events**: joins, leaves, host changes, spawning players, ownership events. [doc](https://sbox.game/dev/doc/networking/network-events.md), [igameobjectnetworkevents](https://sbox.game/dev/doc/scene/components/events/igameobjectnetworkevents.md)
- **Connection permissions**: what each connection may spawn or destroy. [doc](https://sbox.game/dev/doc/networking/connection-permissions.md)
- **Testing multiplayer locally**: extra instances join your own game. [doc](https://sbox.game/dev/doc/networking/testing-multiplayer.md)
- **Maps and networking**: map physics props networked on load. [doc](https://sbox.game/dev/doc/scene/maps/networking.md)
- **Lobbies, server list, passwords**: create, find, join lobbies, private or passworded. `engine/Sandbox.Engine/Game/Lobby/LobbyManager.cs`, `engine/Sandbox.Engine/Game/Services/ServerList/ServerList.cs`
- **Sandbox networking patterns**: host-only RPCs, ownership, bans, permissions. `game/addons/sandbox/Code/GameLoop/GameManager.cs`
- **Rejoining after a drop** keys the player by a trusted `SteamId`; the old connection's `OnDisconnected` runs before the new one arrives (a lobby keeps one connection per account; a dedicated server closes the older one; two test windows on one PC can get the same made-up `SteamId` and both stay connected). 🟡 2026-12-13 · `engine/Sandbox.Engine/Systems/Networking/System/Channel/Connection.cs`, `engine/Sandbox.Engine/Systems/Networking/Transports/SteamNetworkSockets/SteamConnections.cs`, `engine/Sandbox.Engine/Systems/Networking/Transports/SteamLobby/SteamLobbySocket.cs`, `engine/Sandbox.Engine/Utility/Steam.cs`, `engine/Sandbox.Engine/Systems/Networking/Networking.cs`
- [Culling](networking-basics.md#traps) covers who gets object updates (`AlwaysTransmit`, `INetworkVisible` and map visibility). 🟡 2026-12-13 · docs `networking/network-visibility`, `NetworkObject.cs`, `Scene.Network.cs`

## csharp-in-sbox (topic written)
- **Code hub and cheat sheet**: C# with fast hotload; one-liners. [doc](https://sbox.game/dev/doc/code.md), [cheat-sheet](https://sbox.game/dev/doc/code/code-basics/cheat-sheet.md)
- **Math types and time helpers**: vectors, angles, transforms; TimeSince, TimeUntil. [doc](https://sbox.game/dev/doc/code/code-basics/math-types.md), [time](https://sbox.game/dev/doc/code/code-basics/time.md)
- **Repeatable random choices** use a separate seeded `System.Random`, not the shared `Game.Random`. 🟡 2026-12-13 · `engine/Sandbox.Engine/Game/Game/Game.cs`, `engine/Sandbox.System/Rand.cs`
- **IsValid**: check destroyed objects with IsValid, not null. [doc](https://sbox.game/dev/doc/code/code-basics/is-valid.md)
- **Console variables and commands**: ConVar and ConCmd, flags, game settings. [doc](https://sbox.game/dev/doc/code/code-basics/console-variables.md)
- **API whitelist**: allowed APIs; a banned call is error SB500 "Prohibited API" (the docs say SB1000). [doc](https://sbox.game/dev/doc/code/code-basics/api-whitelist.md), `engine/Sandbox.Compiling/Compiler/Access/Rules/`
- **Hotloading and code generation**: what live reload keeps; attribute-wrapped methods behind RPCs. [doc](https://sbox.game/dev/doc/code/advanced-topics/hotloading.md), [code-generation](https://sbox.game/dev/doc/code/advanced-topics/code-generation.md), [advanced-topics](https://sbox.game/dev/doc/code/advanced-topics.md)
- **Built-in scripting and .csx files**: C#-like script source at runtime. Our projects keep game logic in C# in `Code/` (`docs/CODING_STANDARDS.md` §1.8). [doc](https://sbox.game/dev/doc/code/scripting.md), [script-files](https://sbox.game/dev/doc/code/scripting/script-files.md), `engine/Sandbox.Engine/Systems/Scripting`
- **Libraries**: removed at 26.12.11 (the docs page has since been removed); put shared code in `Code/`. See `csharp-in-sbox`.
- **File system**: sandboxed data and mounted files, JSON read and write. [doc](https://sbox.game/dev/doc/assets/file-system.md)
- **Type library, generators, code upgrader**: reflection by name and source generators. `engine/Sandbox.Reflection`, `engine/Sandbox.Generator`, `engine/Sandbox.CodeUpgrader`
- **Doo blocks**: older visual blocks; scripting replaced their editor. `engine/Sandbox.Engine/Systems/Doo`

## testing-and-verifying (topic written)
- **Unit tests**: generated test project and test components in a scene. [doc](https://sbox.game/dev/doc/code/advanced-topics/unit-tests.md)
- **Engine tests and fixtures**: unit, integration and net-sim tests as API examples. `engine/Tests`, `game/unittest/addons`
- **Script test example**: a script run through the CLI with the game loaded. `game/addons/sandbox/Tests/ControlRegistration.cs`
- **Components in a plain test**: no engine started; the way and its limits are in `testing-and-verifying.md`, "Unit tests: pure, or with the engine started".
- **Tests with the engine started**: `TestAppSystem` in the test project boots a headless engine once per run; needs `FACEPUNCH_ENGINE`. `engine/Sandbox.AppSystem/TestAppSystem.cs`
- **Debug overlay and gizmos**: draw lines, text, shapes while testing. `engine/Sandbox.Engine/Scene/GameObjectSystems/DebugOverlay`, `engine/Sandbox.Engine/Editor/Gizmos`
- **Tests for other ways of playing**: split screen, overhead selection, bots through the same controls, scripted presses and game speed. 🟡 2026-12-13 · `engine/Sandbox.Engine/Systems/Input/Input.Actions.cs`, `engine/Sandbox.Engine/Scene/Scene/Scene.Tick.cs`

## input-and-player (topic written)
- [Checking and correcting owner movement](input-and-player.md#checking-and-correcting-owner-movement) covers the host's role, a 🔶 correction sketch and whether movement prediction and replay are built in. 🟡 2026-12-17 · `NetworkObject.cs`, `Rpc.InstanceRpc.cs`, `GameTransform.cs`
- **Input actions**: actions, movement and look axes, escape handling. [doc](https://sbox.game/dev/doc/gameplay/input.md)
- **Gamepad input and glyphs**: sticks, haptics, device-correct button icons. [doc](https://sbox.game/dev/doc/gameplay/input/controller-input.md), [glyphs](https://sbox.game/dev/doc/gameplay/input/glyphs.md)
- **Raw input**: unbindable key reads; last resort. [doc](https://sbox.game/dev/doc/gameplay/input/raw-input.md)
- **Rebinding capture and Steam Input**: capture next key combination; Steam controller layer. `engine/Sandbox.Engine/Systems/Input/Input.Keyboard.cs`, `engine/Sandbox.Engine/Systems/Input/InputRouter.Input.cs`
- **PlayerController**: first and third person controller (page may be stale: shows an obsolete camera hook). [doc](https://sbox.game/dev/doc/scene/components/reference/player-controller.md), `engine/Sandbox.Engine/Scene/Components/Game/PlayerController`
- **Overhead views and world clicks** use camera rays and frustums for pointing and box selection. 🟡 2026-12-13 · `engine/Sandbox.Engine/Scene/Components/Camera/CameraComponent.cs`
- **Use prompts and holds** come from `Component.IPressable` and the player controller. 🟡 2026-12-13 · `engine/Sandbox.Engine/Scene/Components/Markers/IPressable.cs`
- **Custom movement and moving ground** use move modes and ground velocity. 🟡 2026-12-13 · `engine/Sandbox.Engine/Scene/Components/Game/PlayerController/Modes`
- **Local players** can read separate devices through `Input.PlayerScope`. 🟡 2026-12-13 · `engine/Sandbox.Engine/Systems/Input/Input.Scoping.cs`
- **Obstructions** can be traced and the model tint adjusted. 🟡 2026-12-13 · `engine/Sandbox.Engine/Scene/Scene/Scene.Trace.cs`, `engine/Sandbox.Engine/Scene/Components/Render/ModelRenderer.cs`
- **Player template and older controller**: example scenes; capsule CharacterController. `game/templates/game.playercontroller`, `engine/Sandbox.Engine/Scene/Components/CharacterController`
- **Human model and Dresser**: default character, bones, IK, LODs (file name says citizen); clothing. [doc](https://sbox.game/dev/doc/assets/ready-to-use-assets/citizen-characters.md), `engine/Sandbox.Engine/Scene/Components/Game/Dresser.cs`
- **Sandbox-only player**: camera, damage, fall damage, gibs, noclip around PlayerController. `game/addons/sandbox/Code/Player`

## physics (topic written)
- [Drivers and passengers](physics.md#drivers-and-passengers) covers seat entry, exits and who counts as the occupant (who steers is a 🔶 sketch). 🟡 2026-12-13 · `BaseChair.cs:67–141,192–219,235–256`
- **Physics overview**: rigidbodies, colliders, joints, traces, triggers. [doc](https://sbox.game/dev/doc/physics.md)
- **Traces, triggers, step events**: rays, shapes, enter and exit callbacks, hooks. [doc](https://sbox.game/dev/doc/physics/tracing.md), [triggers](https://sbox.game/dev/doc/physics/triggers.md), [physics-events](https://sbox.game/dev/doc/physics/physics-events.md)
- **Rigidbody, colliders, joints**: bodies, box, sphere, model colliders, hinge and spring. `engine/Sandbox.Engine/Scene/Components/Collider`, `engine/Sandbox.Engine/Scene/Components/Joint`
- **Physics world and settings**: bodies, shapes, collision rules. `engine/Sandbox.Engine/Systems/Physics`, `engine/Sandbox.Engine/Systems/Project/ProjectSettings/PhysicsSettings.cs`
- **Water**: `WaterBody` with waves, buoyancy, caustics, underwater effects (`WaterVolume` is obsolete). `engine/Sandbox.Engine/Scene/Components/Water`
- **2D physics**: 2D bodies, shapes, overlaps, buoyancy. `engine/Sandbox.Engine/Systems/Physics/2d`
- **Vehicles, physgun, ropes**: four-wheel vehicle, carrying, verlet rope as examples. `game/addons/sandbox/Code/Vehicles`, `game/addons/sandbox/Code/Weapons/PhysGun`, `engine/Sandbox.Engine/Scene/Components/Game/VerletRope.cs`

## ui-razor (topic written)
- [Navigating long item menus](ui-razor.md#navigating-long-item-menus) covers focus and disposable cells (D-pad navigation is a 🔶 sketch). 🟡 2026-12-13 · `Panel.Input.cs:140–213`, `BaseVirtualPanel.cs:251–254,304–318`
- **UI overview**: panels, stylesheets, flex layout, screen and world panels. [doc](https://sbox.game/dev/doc/ui.md)
- **Razor panels and components**: markup, build hash, binds, reusable fragments. [doc](https://sbox.game/dev/doc/ui/razor-panels.md), [razor-components](https://sbox.game/dev/doc/ui/razor-panels/razor-components.md)
- **Styling and style properties**: inline, blocks, stylesheets; property reference; border-shape. [doc](https://sbox.game/dev/doc/ui/styling-panels.md), [style-properties](https://sbox.game/dev/doc/ui/styling-panels/style-properties.md), [border-shape](https://sbox.game/dev/doc/ui/styling-panels/border-shape.md)
- **Pointer interactions and localisation**: click, hover, tooltips; `#` tokens. [doc](https://sbox.game/dev/doc/ui/interactions.md), [localization](https://sbox.game/dev/doc/ui/localization.md)
- **Painter**: GPU-batched 2D drawing: shapes, fill, text, state, layers, destinations. [doc](https://sbox.game/dev/doc/ui/painter.md), [shapes](https://sbox.game/dev/doc/ui/painter/shapes.md), [fill-and-stroke](https://sbox.game/dev/doc/ui/painter/fill-and-stroke.md), [text](https://sbox.game/dev/doc/ui/painter/text.md), [state](https://sbox.game/dev/doc/ui/painter/state.md), [layers](https://sbox.game/dev/doc/ui/painter/layers.md), [destinations](https://sbox.game/dev/doc/ui/painter/destinations.md)
- **HudPainter**: obsolete; Painter replaces it. [doc](https://sbox.game/dev/doc/ui/hudpainter.md) (page may be stale: obsolete API)
- **VirtualGrid**: virtualised grid for very large item lists. [doc](https://sbox.game/dev/doc/ui/virtualgrid.md)
- **ScreenPanel, WorldPanel, panel system**: bridge between scene and UI; styles, controls. `engine/Sandbox.UI`, `engine/Sandbox.Engine/Scene/Components/UI`, `engine/Sandbox.Engine/Systems/UI`
- **Split-screen HUDs and drag boxes** use `ScreenPanel.TargetCamera` and the camera's HUD painter. 🟡 2026-12-13 · `engine/Sandbox.Engine/Scene/Components/UI/ScreenPanel.cs`, `engine/Sandbox.Engine/Scene/Components/Camera/CameraComponent.Hud.cs`
- **Panel gallery**: sample pages for each UI control. `engine/Launcher/PanelGallery`
- **Sandbox-only HUD and spawn menu**, plus menu settings pages in Razor. `game/addons/sandbox/Code/UI`, `game/addons/menu/Code/MenuUI`
- **CSS grid and newer CSS**: grid, inline text, position fixed, tooltips, tree view. `engine/Sandbox.UI/Styles`
- **GPU text and Material Symbols**: GPU-drawn text (🔶 news 15 Sep); icons drawn with Material Symbols, old family names still map, some icon names changed (🔶 news 24 Nov). `engine/Sandbox.Graphics/FontManager.cs`

## assets-and-content (topic written)
- [Listing levels and prefabs](assets-and-content.md#listing-levels-and-prefabs) covers metadata and prefab thumbnails (scenes have none). 🟡 2026-12-13 · `SceneFile.cs:71–82`, `PrefabFile.cs:144–150`, `PrefabFile.Thumbnail.cs:6–51`
- **Assets hub and naming**: asset overview; texture suffixes that assign material slots. [doc](https://sbox.game/dev/doc/assets.md), [naming-conventions](https://sbox.game/dev/doc/assets/naming-conventions.md)
- **Custom assets (GameResource)**: your own data asset types; extensions; binary blobs. [doc](https://sbox.game/dev/doc/assets/resources.md), [custom-assets](https://sbox.game/dev/doc/assets/resources/custom-assets.md), [gameresource-extensions](https://sbox.game/dev/doc/assets/resources/gameresource-extensions.md), [binary-serialization](https://sbox.game/dev/doc/assets/resources/binary-serialization.md)
- **Cloud assets**: use sbox.game assets in scenes and code. [doc](https://sbox.game/dev/doc/assets/resources/cloud-assets.md)
- **Player-made content storage**: entries, files, Workshop queries and installs. [doc](https://sbox.game/dev/doc/assets/storage-ugc.md)
- **Ready-to-use assets**: Human model and first-person weapon graphs (weapons page has a todo placeholder). [doc](https://sbox.game/dev/doc/assets/ready-to-use-assets.md), [first-person-weapons](https://sbox.game/dev/doc/assets/ready-to-use-assets/first-person-weapons.md)
- **Clothing authoring**: layers, hats, Human morphs, quality bar, publishing. [doc](https://sbox.game/dev/doc/assets/clothing.md), [first-time-setup](https://sbox.game/dev/doc/assets/clothing/first-time-setup.md), [guidelines-quality-bar](https://sbox.game/dev/doc/assets/clothing/guidelines-quality-bar.md), [layering-clothing](https://sbox.game/dev/doc/assets/clothing/layering-clothing.md), [making-a-hat](https://sbox.game/dev/doc/assets/clothing/making-a-hat.md), [morphing-to-humans](https://sbox.game/dev/doc/assets/clothing/morphing-to-humans.md), [publishing-clothing](https://sbox.game/dev/doc/assets/clothing/publishing-clothing.md)
- **Model editor, previews, texture generators**: bones, morphs, thumbnails, procedural textures. [doc](https://sbox.game/dev/doc/editor/model-editor.md), [asset-previews](https://sbox.game/dev/doc/editor/asset-previews.md), [texture-generators](https://sbox.game/dev/doc/editor/texture-generators.md)
- **Asset Workshop**: publish a folder from the asset browser; the old library system is retired. `game/addons/tools/Code/Editor/AssetWorkshop`
- **Cloud browser**: browse and install packages in the editor. `game/addons/tools/Code/Editor/CloudBrowser`
- **Bundled content**: Sandbox, Flatgrass, models and sounds shipped with the game. `game/addons/content`, `game/addons/flatgrass`
- **Cloud texture streaming, smaller downloads**: package delivery changes. 🔶 news 13 Oct
- **glTF import**: planned. 🔶 roadmap 9 Dec

## level-building (topic written)
- [Building during play](level-building.md#building-during-play) covers grid snapping and finding occupied space (the host's checks are a 🔶 sketch). 🟡 2026-12-13 · `Vector3.cs:643–645`, `Scene.Trace.cs:157–158`, `GameObject.Network.cs:217–229`
- [Maps from code and terrain edits](level-building.md#maps-from-code-and-terrain-edits) covers generated geometry, collision and additive scene loads (several steps, including terrain edits for late joiners and the navmesh after a load, are 🔶 sketches). 🟡 2026-12-13 · `PolygonMesh.cs:4664`, `Terrain.Edit.cs:97–151`, `Scene.LoadSave.cs:117–135`
- **Mapping mode and shortcuts**: scene editor level tools, grid, mesh editing. [doc](https://sbox.game/dev/doc/editor/mapping.md), [shortcuts](https://sbox.game/dev/doc/editor/mapping/shortcuts.md)
- **Scene meshes and primitives**: editable polygon meshes, bevel, boolean, walls, doorways. `engine/Sandbox.Engine/Scene/Components/Mesh`
- **Hammer maps and entities**: loading, entities as GameObjects, legacy map instances. [doc](https://sbox.game/dev/doc/scene/maps.md), [map-entities](https://sbox.game/dev/doc/scene/maps/map-entities.md), [hammer-mesh](https://sbox.game/dev/doc/scene/components/reference/hammer-mesh.md)
- **Hammer to scene conversion**: turn a VMAP into a scene with editable meshes. `engine/Sandbox.Tools/MapEditor/Mcp/HammerTools.Scene.cs`
- **Map components**: mover, door, button, collider, skybox for map logic. `engine/Sandbox.Engine/Scene/Components/Map`
- **Scene compiler**: bakes collision, geometry, props from a scene. `engine/Sandbox.Tools/Scene/Compilation`
- **Lightmapper, probes, DDGI**: baked light, envmap probes, indirect volumes. `engine/Sandbox.Engine/Systems/Render/BakedLightmap.cs`, `engine/Sandbox.Engine/Scene/Components/IndirectLighting`
- **Terrain**: heightmap terrain (docs call it a work in progress); materials. [doc](https://sbox.game/dev/doc/gameplay/terrain.md), [creating-terrain](https://sbox.game/dev/doc/gameplay/terrain/creating-terrain.md), [terrain-materials](https://sbox.game/dev/doc/gameplay/terrain/terrain-materials.md)
- **Clutter**: scatter grass, rocks, debris with streaming. [doc](https://sbox.game/dev/doc/gameplay/clutter.md)
- **Selection sets and volumes**: named object groups; shaped volumes. `engine/Sandbox.Engine/Scene/GameObjectSystems/SelectionSetsSystem.cs`, `engine/Sandbox.Engine/Scene/Components/Utility/VolumeSystem`
- **Map project template and Flatgrass** provide a map addon and a ready map package. `game/templates/sandbox.map`
- **Auto DDGI, non-destructive terrain layers**: planned or in progress. 🔶 roadmap 9 Dec

## sound (topic written)
- [Lip sync for recorded speech](sound.md#lip-sync-for-recorded-speech) connects playback to mouth shapes (host-only multiplayer speech is a 🔶 sketch). 🟡 2026-12-13 · `LipSyncComponent.cs:10–46`, `SkinnedModelRenderer.Voice.cs:38–92`
- **Sound overview and playing sounds**: components; positional play, fades, handles. [doc](https://sbox.game/dev/doc/sound.md), [playing-sounds](https://sbox.game/dev/doc/sound/playing-sounds.md)
- **Sound components**: point, box, soundscape, listener. `engine/Sandbox.Engine/Scene/Components/Audio`
- **Mixers and DSP**: buses, reverb, limiter, processors. `engine/Sandbox.Engine/Systems/Audio`
- **Sound simulation** includes Doppler, wall transmission, diffraction and room reverb. `engine/Sandbox.Engine/Scene/GameObjectSystems/SoundSimulationSystem.cs`
- **Physical audio**: collision and scrape sounds. `engine/Sandbox.Engine/Scene/GameObjectSystems/CollisionSoundSystem.cs`
- **Music and media**: MusicPlayer, formats; codecs overview. [doc](https://sbox.game/dev/doc/media/audio.md), [media](https://sbox.game/dev/doc/media.md)

## game-loop-and-saving (topic written)
- [Saving placed objects and links](game-loop-and-saving.md#saving-placed-objects-and-links) covers what a save keeps (restoring a build is a 🔶 sketch). 🟡 2026-12-13 · `GameObject.Serialize.cs:176–205,322,341`, Sandbox-only `SaveSystem.cs:451–477`
- **Menu scene and platform features**: your own main menu; launch arguments; lobby handoff. [doc](https://sbox.game/dev/doc/platform/menu-scene.md), [platform](https://sbox.game/dev/doc/platform.md)
- **System scene**: scene loaded into every scene, for managers, camera, HUD. [doc](https://sbox.game/dev/doc/scene/scenes/system-scenes.md)
- **Game loop** uses a scene system or networked component. Sync the phase and deadline for rounds. [host migration](https://sbox.game/dev/doc/networking/host-migration.md) `game/addons/sandbox/Code/GameLoop`
- **Saving and cleanup**: save system with events; remove what a player spawned. `game/addons/sandbox/Code/Save`, `game/addons/sandbox/Code/Cleanup/CleanupSystem.cs`
- **Cookies** store local preferences and can expire. `engine/Sandbox.UI/Settings/CookieContainer.cs`
- **Local save files** use `FileSystem.Data` on the machine doing the write. [doc](https://sbox.game/dev/doc/assets/file-system.md)
- **Database service** stores player-owned records in a published game, private by default. `engine/Sandbox.Engine/Game/Services/Database/Database.cs`
- **Death, watching and respawn**, **timed abilities and effects over time**, and **shared supplies** are game code on the host. 🟡 2026-12-13 · `engine/Sandbox.Engine/Scene/Components/Markers/IDamageable.cs`, `engine/Sandbox.Engine/Utility/TimeSince.cs`, `engine/Sandbox.Engine/Scene/Networking/Containers/NetDictionary.cs`
- **Sandbox game as example**: biggest worked multiplayer game; no rounds or teams. `game/addons/sandbox`

## platform-services (topic written)
- **Services hub**: achievements, AI, leaderboards, stats, auth tokens. [doc](https://sbox.game/dev/doc/services.md)
- **Stats** record on the earning client. Map stats are obsolete. [doc](https://sbox.game/dev/doc/services/stats.md)
- **Leaderboards** default to Sum. Choose Max for high scores. [doc](https://sbox.game/dev/doc/services/leaderboards.md), [web-api](https://sbox.game/dev/doc/services/leaderboards/web-api.md)
- **Achievements** unlock through stats or code. Weekly rewards use selected achievements. [doc](https://sbox.game/dev/doc/services/achievements.md)
- **Auth tokens**: prove a request came from a real Steam session. [doc](https://sbox.game/dev/doc/services/auth-tokens.md)
- **AI service**: questions, structured output, images, chats, tools, credits. [doc](https://sbox.game/dev/doc/services/ai.md)
- **Text and voice chat**: built-in chat, team chat, voice, indicators. [doc](https://sbox.game/dev/doc/platform/text-chat.md), [voice-chat](https://sbox.game/dev/doc/platform/voice-chat.md)
- **HTTP and WebSockets**: async calls to outside servers. [doc](https://sbox.game/dev/doc/networking/http-requests.md), [websockets](https://sbox.game/dev/doc/networking/websockets.md)
- **Friends, parties, inventory service**: party rooms; player items and currencies. `engine/Sandbox.Engine/Game/PartyRoom`, `engine/Sandbox.Engine/Game/Services/Inventory`
- **Platform scoreboard**: in progress. 🔶 roadmap 9 Dec

## weapons-and-inventory (topic written)
- [Stacks and containers](weapons-and-inventory.md#stacks-and-containers) covers the item hook and the destination slot check (moving part of a stack into a full container is a 🔶 sketch). 🟡 2026-12-13 · `BaseInventoryComponent.Actions.cs:19–38,184–230`
- **Inventory and weapons overview**: the base components; slots, pickup, loadouts, ammo. [doc](https://sbox.game/dev/doc/gameplay/inventory-weapons.md), [inventory](https://sbox.game/dev/doc/gameplay/inventory-weapons/inventory.md)
- **Weapons and weapon models**: guns, melee, reload, view models, muzzle points. [doc](https://sbox.game/dev/doc/gameplay/inventory-weapons/weapons.md), [weapon-models](https://sbox.game/dev/doc/gameplay/inventory-weapons/weapon-models.md)
- **Engine base classes**: BaseInventoryComponent, BaseCombatWeapon, BaseWeaponModel. `engine/Sandbox.Engine/Scene/Components/Game/Inventory`, `engine/Sandbox.Engine/Scene/Components/Game/Weapon`
- **Tracers and hit detection**: beam tracers; hitboxes and damage. [doc](https://sbox.game/dev/doc/rendering/effects/beams/tracers.md), `engine/Sandbox.Engine/Scene/Components/Game/ModelHitboxes.cs` (page may be stale: predates the 8 Dec Borealis renderer)
- **Damage and surface effects** use client hit claims, host damage through `Component.IDamageable` and local impact prefabs. 🟡 2026-12-13 · `engine/Sandbox.Engine/Scene/Components/Game/Weapon/BaseCombatWeapon.HitClaims.cs`, `BaseCombatWeapon.Effects.cs`
- **[Swords, arrows and explosions](weapons-and-inventory.md#swords-arrows-and-explosions)** covers swings, projectiles and area damage, each target hit once. 🟡 2026-12-13 · `engine/Sandbox.Engine/Scene/Components/Game/RadiusDamage.cs`, `engine/Sandbox.Engine/Scene/Components/Game/FireDamage.cs`
- [Healing, armour and brief protection](weapons-and-inventory.md#healing-armour-and-brief-protection) uses `IDamageable`'s optional health and armour. 🟡 2026-12-13 · `engine/Sandbox.Engine/Scene/Components/Markers/IDamageable.cs`
- **Sandbox-only weapons and loadout**: pistol, SMG, shotgun, sniper, RPG, melee. `game/addons/sandbox/Code/Weapons`

## navigation-and-npcs (topic written)
- [Blocked and expensive routes](navigation-and-npcs.md#blocked-and-expensive-routes) covers blockers, costs and per-agent exclusions. 🟡 2026-12-13 · `NavMeshArea.cs:20–47`, `NavMesh.Areas.cs:138–152,209–222`
- [Allies, enemies and NPC equipment](navigation-and-npcs.md#allies-enemies-and-npc-equipment) covers who NPCs see and fight, things to investigate, and NPC weapons and ammo (skipping engagement with `SelectSchedule` when out of ammo is a 🔶 sketch). 🟡 2026-12-13 · `BaseNpc.Disposition.cs:108–135`, `SensesLayer.cs:290–335`, `BaseNpcInventory.cs:10–26`
- **Navmesh and agents**: Recast navmesh, settings, random points; NavMeshAgent. [doc](https://sbox.game/dev/doc/gameplay/navigation.md), [navmesh-agent](https://sbox.game/dev/doc/gameplay/navigation/navmesh-agent.md)
- **Navmesh areas**: shape, cost, filters, obstacles. [doc](https://sbox.game/dev/doc/gameplay/navigation/navmesh-areas.md), [costs-filters](https://sbox.game/dev/doc/gameplay/navigation/navmesh-areas/costs-filters.md), [obstacles](https://sbox.game/dev/doc/gameplay/navigation/navmesh-areas/obstacles.md)
- **Navmesh links**: default traversal, custom jumps, ladders, physics jumps. [doc](https://sbox.game/dev/doc/gameplay/navigation/navmesh-links.md)
- **Generated jump, drop and ladder links** use `GenerateLinks` and per-agent link filters. `engine/Sandbox.Engine/Game/Navigation/NavMesh.cs`, `engine/Sandbox.Engine/Scene/Components/Navigation/NavMeshAgent.cs`
- **Navigation library**: tiled mesh, queries, volumes, crowd. `engine/Sandbox.Navigation`
- **NPC base class**: layered NPC: renderer, animator, movement, senses. [doc](https://sbox.game/dev/doc/gameplay/npcs.md), `engine/Sandbox.Engine/Scene/Components/Game/Npc`
- **NPC behaviour and movement**: schedules, tasks, wander, follow; walking, flying. [doc](https://sbox.game/dev/doc/gameplay/npcs/behaviour.md), [movement](https://sbox.game/dev/doc/gameplay/npcs/movement.md)
- **NPC senses and combat**: sight, hearing, factions; weapons, damage, ragdolls. [doc](https://sbox.game/dev/doc/gameplay/npcs/senses.md), [combat](https://sbox.game/dev/doc/gameplay/npcs/combat.md)
- **NPC physics** lets a solid body push and be pushed or follow a fixed route. `engine/Sandbox.Engine/Scene/Components/Game/Npc/Layers/NavigationLayer.Physics.cs`
- **Mounted NPCs**: NPC prefabs loaded from mounted games. [doc](https://sbox.game/dev/doc/game-mounts/npcs-weapons.md)
- **Sandbox NPC example and speech layer**. ExampleNpc uses `TargetPosition` where the README says `Target`. `game/addons/sandbox/Code/Npcs`, `engine/Sandbox.Engine/Scene/Components/Game/Npc/NpcSystem.Speech.cs`

## visuals-and-effects (topic written)
- **Borealis views and effects** · 🟡 [visuals-and-effects](visuals-and-effects.md) covers minimaps, outlines, world text, menu previews, materials, screen shake and effects. [Rendering](https://sbox.game/dev/doc/rendering.md) · [Effects](https://sbox.game/dev/doc/rendering/effects.md) (the Effects page may be stale: it predates the 8 Dec Borealis renderer) · 26.12.17, docs 9ac735b, checked 2026-12-18.
- **Particles**: CPU particle effect, emitters, custom controllers. [doc](https://sbox.game/dev/doc/rendering/effects/particle-effect.md), [emitters](https://sbox.game/dev/doc/rendering/effects/particle-effect/emitters.md), [custom-particle-controller](https://sbox.game/dev/doc/rendering/effects/particle-effect/custom-particle-controller.md) (page may be stale: predates the 8 Dec Borealis renderer)
- **Beams**: laser and beam line effect. [doc](https://sbox.game/dev/doc/rendering/effects/beams.md), [beameffect](https://sbox.game/dev/doc/rendering/effects/beams/beameffect.md) (page may be stale: predates the 8 Dec Borealis renderer)
- **Decals**: component, definition, lifetime, animated properties. [doc](https://sbox.game/dev/doc/rendering/effects/decals.md), [decal-component](https://sbox.game/dev/doc/rendering/effects/decals/decal-component.md), [decaldefinition](https://sbox.game/dev/doc/rendering/effects/decals/decaldefinition.md), [lifetime](https://sbox.game/dev/doc/rendering/effects/decals/lifetime.md), [animated-effects](https://sbox.game/dev/doc/rendering/effects/decals/animated-effects.md) (page may be stale: predates the 8 Dec Borealis renderer)
- **Indirect light volumes**: preview feature with listed limits. [doc](https://sbox.game/dev/doc/rendering/effects/indirect-light-volumes.md) (page may be stale: predates the 8 Dec Borealis renderer)
- **Camera and volume effects** including tone mapping and film grain. [Post-processing](https://sbox.game/dev/doc/rendering/post-processing.md) · [Volumes](https://sbox.game/dev/doc/rendering/post-processing/postprocessvolume.md) · [Effects](https://sbox.game/dev/doc/rendering/post-processing/effects.md) · [Tonemapping](https://sbox.game/dev/doc/rendering/post-processing/effects/tonemapping.md) · [Film grain](https://sbox.game/dev/doc/rendering/post-processing/effects/filmgrain.md) (the Volumes and Effects pages may be stale: they predate the 8 Dec Borealis renderer)
- **Custom post process** with a Slang shader and a C# component. [Guide](https://sbox.game/dev/doc/rendering/post-processing/creating-postprocesses.md)
- **Command lists** schedule render commands. [Guide](https://sbox.game/dev/doc/rendering/shaders/command-lists.md)
- **Lights and probes**: point, spot, directional, ambient, temperature, modulators. `engine/Sandbox.Engine/Scene/Components/Light`
- **Fog** with distance and height controls, plus volumetric fog regions. `engine/Sandbox.Engine/Scene/Components/PostProcessing/Fog.cs`, `engine/Sandbox.Engine/Scene/Components/Render/VolumetricFogVolume.cs`
- **Render components and post effects**: model, line, trail, sprite, text renderers; bloom, depth of field, SSR. `engine/Sandbox.Engine/Scene/Components/Render`, `engine/Sandbox.Engine/Scene/Components/PostProcessing/Effects`
- **Render settings**: DLSS upscaler, anti-aliasing, water quality. `engine/Sandbox.Engine/Systems/Render/Settings`
- **Borealis renderer**: new renderer, 8 Dec. `engine/Borealis`
- **Addon-only examples** of freeze, outline and shake. For standalone games see the topic above. `game/addons/sandbox/Code/Utility/Effects`, `game/addons/sandbox/docs/postprocess.md`

## publishing-and-workshop (topic written)
- [Export-only code](publishing-and-workshop.md#export-only-code) covers conditional compilation and keeping a project publishable on s&box. 🟡 2026-12-13 · `StandaloneExporter.Compile.cs:7–16`, `ProjectPublisher.cs:145–146`
- **Publishing basics**: publish only referenced files; resource rules. [doc](https://sbox.game/dev/doc/getting-started/publishing.md)
- **Monetisation**: Play Fund applications, approval and payouts. [doc](https://sbox.game/dev/doc/getting-started/monetization.md)
- **Standalone export**: preview needing approval; export wizard; STANDALONE switch. [doc](https://sbox.game/dev/doc/exporting.md), [standalone-code](https://sbox.game/dev/doc/exporting/standalone-code.md), `engine/Launcher/SboxStandalone`
- **Workshop publisher and browser**: publish and install games, maps, addons, assets. `game/addons/tools/Code/Editor/WorkshopPublisher`, `game/addons/tools/Code/Editor/WorkshopBrowser`, `game/addons/tools/Code/Editor/BatchPublisher`
- **Project publisher**: file rules, review, upload steps. `engine/Sandbox.Tools/Utility/ProjectPublisher`
- **Workshop items in the engine**: install and track Workshop content. `engine/Sandbox.Engine/Services/Workshop/WorkshopItems.cs`
- **Publishing skill and preview tool**: see agent-tools. `engine/Launcher/SboxCli/skills/sbox-publishing/SKILL.md`
- **Upload size and missing files** can be checked before saving with `publishing_preview`. Compare dependencies, code warnings and required files between previews. `engine/Sandbox.Tools/Mcp/PublishingTools.cs`
- **Play Fund, discovery, player insights**: apply and be accepted; popularity and streamers; metrics page. 🔶 news 13 Oct, 29 Sep
- **Free to play on Steam**. 🟡 [FAQ](https://sbox.game/dev/doc/getting-started/faq.md) · news 13 Oct

## networking-at-scale (topic written)
- **Host migration**: keep state and timers safe when the host leaves. [doc](https://sbox.game/dev/doc/networking/host-migration.md)
- **Network visibility and custom snapshot data**: choose who receives an object; extra join data. [doc](https://sbox.game/dev/doc/networking/network-visibility.md), [custom-snapshot-data](https://sbox.game/dev/doc/networking/custom-snapshot-data.md)
- **Delta snapshots and quantised sync**: send changes only; shrink values. `engine/Sandbox.Engine/Scene/Networking/DeltaSnapshots`, `engine/Sandbox.Engine/Scene/Networking/QuantizedSyncAttribute.cs`
- **Dormancy and debug commands**: idle objects stop sending; inspect them. `engine/Sandbox.Engine/Scene/GameObjectSystems/NetworkDebugSystem.Dormancy.cs`
- **Net simulation tests and network profiling**: desync, ordering tests; message records. `engine/Tests/Sandbox.Test.NetSim`, `engine/Sandbox.Engine/Core/Diagnostics/Profiler.Network.cs`
- **Relay fallback for peer connections**: better links on hard networks. 🔶 news 10 Nov

## dedicated-servers (not written yet)
- **Dedicated server setup**: install with SteamCMD, run local projects, connect. [doc](https://sbox.game/dev/doc/networking/dedicated-servers.md), [running-local-projects](https://sbox.game/dev/doc/networking/dedicated-servers/running-local-projects.md)
- **Server Workshop, mounts, server-only code**: load items; set up mounts; server-side code. [doc](https://sbox.game/dev/doc/networking/dedicated-servers/server-workshop.md), [server-mounts](https://sbox.game/dev/doc/networking/dedicated-servers/server-mounts.md), [serverside-code](https://sbox.game/dev/doc/networking/dedicated-servers/serverside-code.md)
- **User permissions**: admin and per-user claims through the users file. [doc](https://sbox.game/dev/doc/networking/dedicated-servers/user-permissions.md), `engine/Launcher/SboxServer`

## performance (topic written)
- [Big maps](level-building.md#big-maps) covers terrain resolution, memory and clutter streaming.
- **Profiler and ProfileScope**: mark scopes; capture and compare. `engine/Sandbox.System/Diagnostics/ProfileScope.cs`
- **Dev tools (F11)**: numbers, rendering timeline, VRAM, network in one dock. `engine/Sandbox.Engine/Systems/DevTools`
- **Benchmark game and engine benchmarks**: stress scenes for terrain, UI, video, clutter. `game/addons/benchmark`, `engine/Benchmark`
- **GPU instancing**: automatic and procedural instancing. [doc](https://sbox.game/dev/doc/rendering/shaders/gpu-instancing.md)
- **Auto LODs and meshlets**: Borealis level of detail and cluster rendering. `engine/Borealis.Backend/Lods`, `engine/Borealis.Backend/Meshlets`
- **Shader variants**. The bindless API and specialisation constants pages were removed. For compiled variants see [graphics pass features](https://sbox.game/dev/doc/rendering/shaders/graphics-passes.md).
- **Component tick profiling**: per-component update cost. `engine/Sandbox.Engine/Scene/Components/Component.Profiling.cs`
- **Dev console overlay**: in-game console and exception toasts, built for the menu. `game/addons/menu/Code/DevUI`. For a game's own console see `testing-and-verifying` (`Component.ILogListener`)

## animgraph (not written yet)
- **AnimGraph 2 overview**: how graphs work; animation hub. [doc](https://sbox.game/dev/doc/animation/animgraph.md), [animation](https://sbox.game/dev/doc/animation.md)
- **First graph and movement blends**: idle loop; blend idle, walk, run. [doc](https://sbox.game/dev/doc/animation/animgraph/getting-started.md), [blending-movement](https://sbox.game/dev/doc/animation/animgraph/blending-movement.md)
- **States, layers, masks**: state machine tutorial; bone-masked layers. [doc](https://sbox.game/dev/doc/animation/animgraph/states-and-transitions.md), [layers-and-masks](https://sbox.game/dev/doc/animation/animgraph/layers-and-masks.md)
- **Node reference**: editor nodes grouped by purpose. [doc](https://sbox.game/dev/doc/animation/animgraph/node-reference.md)
- **Parameters, code and typed events**: drive graphs from C#; events to code. [doc](https://sbox.game/dev/doc/animation/animgraph/parameters-and-code.md), [events](https://sbox.game/dev/doc/animation/animgraph/events.md)
- **Skeletons, clips, variations, reversing**: asset split; variants; backwards play. [doc](https://sbox.game/dev/doc/animation/animgraph/skeletons-and-clips.md), [variations](https://sbox.game/dev/doc/animation/animgraph/variations.md), [reversing-clips](https://sbox.game/dev/doc/animation/animgraph/reversing-clips.md)
- **Internal and external graphs**: child graphs; swappable slots such as hold poses. [doc](https://sbox.game/dev/doc/animation/animgraph/internal-graphs.md), [external-graphs](https://sbox.game/dev/doc/animation/animgraph/external-graphs.md)
- **Runtime graph builder**: build graphs in C#: clips, values, layers, states, events, IK. [doc](https://sbox.game/dev/doc/animation/animgraph/runtime-graph-builder.md), [clips-and-blends](https://sbox.game/dev/doc/animation/animgraph/runtime-graph-builder/clips-and-blends.md), [values-and-parameters](https://sbox.game/dev/doc/animation/animgraph/runtime-graph-builder/values-and-parameters.md), [layers-and-masks](https://sbox.game/dev/doc/animation/animgraph/runtime-graph-builder/layers-and-masks.md), [state-machines](https://sbox.game/dev/doc/animation/animgraph/runtime-graph-builder/state-machines.md), [events-and-timing](https://sbox.game/dev/doc/animation/animgraph/runtime-graph-builder/events-and-timing.md), [procedural-animation](https://sbox.game/dev/doc/animation/animgraph/runtime-graph-builder/procedural-animation.md)
- **Moving from AG1**: migrate from the legacy graph system. [doc](https://sbox.game/dev/doc/animation/animgraph/moving-from-ag1.md)

## shaders (not written yet)
- **Shader basics**: kinds of shaders, creating them, hot reload. [doc](https://sbox.game/dev/doc/rendering/shaders.md), [getting-started](https://sbox.game/dev/doc/rendering/shaders/getting-started.md)
- **Slang compiler**: Slang shader compiler under Borealis. `engine/Borealis.Slang`
- **Slang surface shaders**: shaders are Slang from 26.12.08; old `.shader` files import Slang modules. `game/core/shaders/sbox/surface.slang`
- **Runtime shader compilation**: compile shaders while running. `engine/Sandbox.Graphics/Shaders/Shader.Compile.cs`
- **Material and shading model**: PBR surface properties; custom shading, render states; samplers. [doc](https://sbox.game/dev/doc/rendering/shaders/material.md), [shading-model](https://sbox.game/dev/doc/rendering/shaders/shading-model.md), [graphics passes](https://sbox.game/dev/doc/rendering/shaders/graphics-passes.md), [render-states](https://sbox.game/dev/doc/rendering/shaders/render-states.md), [sampler-states](https://sbox.game/dev/doc/rendering/shaders/sampler-states.md) The old modes page was removed.
- **Attributes and variables**: pass data to the GPU; material editor UI. [doc](https://sbox.game/dev/doc/rendering/shaders/attributes-and-variables.md)
- **Slang shader reference**. Start with [shader types](https://sbox.game/dev/doc/rendering/shaders.md), [surface inputs](https://sbox.game/dev/doc/rendering/shaders/material.md), [pass inputs and globals](https://sbox.game/dev/doc/rendering/shaders/graphics-passes.md), [vertex hooks and semantics](https://sbox.game/dev/doc/rendering/shaders/vertex-hooks.md) and [upgrading a shader](https://sbox.game/dev/doc/rendering/shaders/getting-started.md). The old global function and variable lists and screen-space reflection reference were removed. The material page covers the reflection switch.
- **Shading helpers**. See [custom shading](https://sbox.game/dev/doc/rendering/shaders/shading-model.md) for light, fog and decal examples and [depth state](https://sbox.game/dev/doc/rendering/shaders/render-states.md) for depth testing. The helper class reference was removed, including envmap, ambient light, G-buffer, SSAO, screen-space tracing, dynamic reflections, motion, texture sheets and procedural effects.
- **Terrain shader backend**: grid displacement and painted layers. [doc](https://sbox.game/dev/doc/rendering/shaders/terrain.md)
- **Shader Graph**: visual node editor; properties, variables, custom C# nodes, subgraphs. [doc](https://sbox.game/dev/doc/rendering/shader-graph.md), [getting-started](https://sbox.game/dev/doc/rendering/shader-graph/getting-started.md), [properties](https://sbox.game/dev/doc/rendering/shader-graph/properties.md), [variables](https://sbox.game/dev/doc/rendering/shader-graph/variables.md), [custom-nodes](https://sbox.game/dev/doc/rendering/shader-graph/custom-nodes.md), [c-shader-nodes](https://sbox.game/dev/doc/rendering/shader-graph/custom-nodes/c-shader-nodes.md), [creating-a-subgraph](https://sbox.game/dev/doc/rendering/shader-graph/custom-nodes/creating-a-subgraph.md) [Editor automation](https://sbox.game/dev/doc/rendering/shader-graph/automation.md) covers the `shadergraph_` tools in `game/editor/ShaderGraph/Code/Mcp`.

## addons-and-mounts (not written yet)
- **Game mounts**: use another installed game's assets at runtime only. [doc](https://sbox.game/dev/doc/game-mounts.md), [creating-mounts](https://sbox.game/dev/doc/game-mounts/creating-mounts.md), `engine/Sandbox.Mounting`
- **Sandbox addon template**: addon for Sandbox: entities, spawnlists, NPCs, effects. `game/templates/sandbox.addon`
- **Addon projects**: extend another game; see project-setup. [doc](https://sbox.game/dev/doc/getting-started/project-types/addon-project.md)
- **Workshop addons before start, Source 1 mounts**: addons load before the game; Source 1 content. 🔶 news 24 Nov, 27 Oct

## editor-extending (not written yet)
- **Editor hub and editor project**: tools overview; project that touches tool and game code. [doc](https://sbox.game/dev/doc/editor.md), [editor-project](https://sbox.game/dev/doc/editor/editor-project.md)
- **Editor tools**: write your own tool; component-bound tools. [doc](https://sbox.game/dev/doc/editor/editor-tools.md), [component-editor-tools](https://sbox.game/dev/doc/editor/editor-tools/component-editor-tools.md)
- **Widgets, custom inspectors, apps**: editor UI, custom editors, standalone windows. [doc](https://sbox.game/dev/doc/editor/editor-widgets.md), [custom-editors](https://sbox.game/dev/doc/editor/custom-editors.md), [editor-apps](https://sbox.game/dev/doc/editor/editor-apps.md)
- **Editor events, shortcuts, undo**: global events; rebindable keys; scoped undo. [doc](https://sbox.game/dev/doc/editor/editor-events.md), [editor-shortcuts](https://sbox.game/dev/doc/editor/editor-shortcuts.md), [undo-system](https://sbox.game/dev/doc/editor/undo-system.md)
- **ActionGraph**: visual scripting; current at the tag (docs updated 2026-04-19). Our projects keep game logic in C# (`docs/CODING_STANDARDS.md` §1.8). [doc](https://sbox.game/dev/doc/actiongraph.md), [getting-started](https://sbox.game/dev/doc/actiongraph/getting-started.md), [variables](https://sbox.game/dev/doc/actiongraph/variables.md)
- **ActionGraph in scenes and code**: component actions, C# use, examples. [doc](https://sbox.game/dev/doc/actiongraph/component-actions.md), [using-with-c](https://sbox.game/dev/doc/actiongraph/using-with-c.md), [examples](https://sbox.game/dev/doc/actiongraph/examples.md)
- **ActionGraph custom nodes**: C# method nodes and resource nodes. [doc](https://sbox.game/dev/doc/actiongraph/custom-nodes.md), [c-method-nodes](https://sbox.game/dev/doc/actiongraph/custom-nodes/c-method-nodes.md), [action-resources](https://sbox.game/dev/doc/actiongraph/custom-nodes/action-resources.md)
- **Sandbox context menus and pips**: right-click options; signal wiring. `game/addons/sandbox/docs/context-menus.md`, `game/addons/sandbox/docs/pips.md`
- **Editor source in the tools addon**: all built-in editor windows as code. `game/addons/tools/Code`
- **Editor UI replacement**: in progress for Q1 2027. 🔶 roadmap 9 Dec

## extras (not written yet)
- **Movie Maker**: timeline editor: tracks, keyframes, motion editing, sequences. [doc](https://sbox.game/dev/doc/movie-maker.md), [getting-started](https://sbox.game/dev/doc/movie-maker/getting-started.md), [editor-map](https://sbox.game/dev/doc/movie-maker/editor-map.md), [keyframe-editing](https://sbox.game/dev/doc/movie-maker/keyframe-editing.md), [motion-editing](https://sbox.game/dev/doc/movie-maker/motion-editing.md), [sequences](https://sbox.game/dev/doc/movie-maker/sequences.md)
- **Recording and playback**: record gameplay; play movies from C#; skeletal animation. [doc](https://sbox.game/dev/doc/movie-maker/recording.md), [recording-api](https://sbox.game/dev/doc/movie-maker/recording-api.md), [playback-api](https://sbox.game/dev/doc/movie-maker/playback-api.md), [skeletal-animation](https://sbox.game/dev/doc/movie-maker/skeletal-animation.md)
- **Video export and playback**: render movies to video; play video into a texture. [doc](https://sbox.game/dev/doc/movie-maker/exporting-video.md), [video](https://sbox.game/dev/doc/media/video.md)
- **Demo recording**: record and replay a session. `game/addons/sandbox/Code/Utility/DemoRecording.cs`
- **VR**: anchor, camera, tracking, controllers, haptics. [doc](https://sbox.game/dev/doc/gameplay/vr.md)
- **Sprites and 2D**: sprite renderer, spritesheet importer, 2D physics. `engine/Sandbox.Engine/Scene/Components/Render/SpriteRenderer.cs`
- **Localisation**: language files and phrases. `engine/Sandbox.Engine/Systems/Localization`
- **Tilesets, autotiling**: on hold. 🔶 roadmap 9 Dec
