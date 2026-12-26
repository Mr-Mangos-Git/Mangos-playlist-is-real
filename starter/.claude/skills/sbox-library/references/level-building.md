# Level building

Label: 🟡 sourced (🔶 where marked) | s&box 26.12.18 | Last checked: 2026-12-21 (undated sections: 2026-12-21) | Sources: Facepunch docs on mapping, maps, terrain and clutter (9ac735b), engine and editor tools at the tag, game.minimal
API types: Sandbox.MeshComponent, Sandbox.ModelRenderer, Sandbox.BoxCollider, Sandbox.ModelCollider, Sandbox.DirectionalLight, Sandbox.SkyBox2D, Sandbox.EnvmapProbe, Sandbox.IndirectLightVolume, Sandbox.MapInstance, Sandbox.HammerMesh, Sandbox.SceneLoadOptions, Sandbox.Terrain, Sandbox.TerrainStorage, Sandbox.TerrainMaterial, Sandbox.Clutter.ClutterComponent, Sandbox.Clutter.ClutterDefinition, Sandbox.CameraComponent, Sandbox.Scene, Sandbox.SceneTrace, Sandbox.SceneTraceResult, Sandbox.GameObject, Sandbox.Rpc, Vector3, BBox, Sandbox.PolygonMesh, Sandbox.RectInt

## Contents
- What s&box offers, and which to pick
- A small arena with the editor tools
- Mapping by hand and converting Hammer maps
- Compiling the scene and baking light
- Terrain and clutter
- Building during play
- Maps from code and terrain edits
- Big maps
- Old patterns: don't use
- Traps
- Small examples
- Read more

## What s&box offers, and which to pick

| Task | Pick |
|---|---|
| Block out a playable room with the agent | Scene objects with dev models and fitted colliders |
| Shape walls, steps and openings by hand | Mapping mode in the scene editor. The editable mesh has its own collision |
| Keep editing a `.vmap` | Hammer and its `hammer_*` tools |
| Edit that map in the scene editor | Convert a copy with `hammer_convert_to_scene` |
| Play a compiled Hammer map | Load a `.vpk` target or embed a `MapInstance` |
| Sculpt hills, paint paths, scatter grass | Terrain with terrain materials and clutter |

## A small arena with the editor tools

Build fixed scenery in the saved scene. Follow [agent-tools](agent-tools.md) for connection and
tool discovery. Use the returned schemas and pass these tool names through `call_tool`. 🟡
Facepunch's `game/addons/tools/Code/Mcp/Scene.cs`, `Packages.cs` and minimal scene. The order of
steps is ours and not yet run end to end.

1. Check `scene_tree` for an existing floor, sun and sky. Positions are strings like
   `"0,0,50"` in inches. +X is forward, +Y left and +Z up.
2. Use `create_game_object` with `components` set to `"ModelRenderer,BoxCollider"`. Inspect
   fields with `get_component_type` and assign with `set_component`. Build the floor as below.
   Use four stretched `models/dev/box.vmdl` objects for walls, one box collider each.
   Alternatively `spawn_models` batches placements in one undo step. Add the colliders yourself.
3. For cover run `find_packages` with `type:model` and wooden crate search terms. Pass an actual
   result's ident to `install_package`, then its `AssetPath` to `spawn_model`. Use
   `add_component` on the returned object to add a `BoxCollider`. It starts as a 50-unit box:
   set its `Scale` and `Center` to fit, or ask the person to press **Set to GameObject Bounds**
   (`BoxCollider.cs:14,69–90`, `Mcp/Scene.cs:481`, checked 2026-12-22). A `ModelCollider`
   works if the model has physics parts. Add a `Rigidbody` only for movable crates.
4. Start with the scene's `DirectionalLight` and `SkyBox2D` (sky material `materials/skybox/skybox_day_01.vmat`), and add
   the one that's missing. Add no `EnvmapProbe` unless you bake it ([why](visuals-and-effects.md#light-sky-fog-and-weather)).
5. Use `scene_trace` (`from` and `to`, each 'x,y,z') from above the floor down through it, then across each wall and crate.
   Check `Hit`, the object and the component. If `StartedSolid`, start farther out.
   Frame the room with `set_editor_camera`, inspect `editor_camera_screenshot`, then `save_scene`.

## Mapping by hand and converting Hammer maps

- 🟡 In the scene view press **M** for Mapping and **Shift+B** for primitives. **G** toggles
  snapping. **1–4** select vertices, edges, faces and objects. Use a thin Box for a wall,
  Hollow for a shell and Doorway for a wall with an opening. See the mapping docs and
  `game/addons/tools/Code/MeshEditor/Primitives`.
- 🟡 For a Hammer document start with `hammer_status`. After `hammer_open_map`, wait until
  `MapOpen` is true **and** `Map` matches. Use `hammer_list_primitives` for options and
  `hammer_create_primitive` with opposite corners `mins` and `maxs`. See `HammerTools.Geometry.cs`.
- 🟡 For conversion pass an unused output `path` ending in `.scene` to `hammer_convert_to_scene`.
  Supply a VMAP `source` or use the active map. The original stays intact. Local instances stay
  linked and external VMAP prefabs become adjacent `.prefab` assets. Check `Scene`, `Prefabs`
  and especially `Warnings`. Unsupported nodes can come through as hierarchy alone.
  See `HammerTools.Scene.cs` and the importer.
- 🟡 To play a compiled Hammer map, load its `.vpk` as the scene target: s&box wraps it in a
  `MapInstance`. To place one yourself, add a `MapInstance` and set `MapName`.
  Entities become children, for example `info_player_start` becomes a `SpawnPoint`.
  Override `MapInstance.OnCreateObject` for a custom entity. World geometry loads locally.
  A non-static `prop_physics` with physics parts can be network-spawned. See
  `Scene/Components/Map` and [game-loop-and-saving](game-loop-and-saving.md) for legacy startup.

## Compiling the scene and baking light

1. Stop play, open the scene itself, save a local copy and choose **Scene > Scene Compiler**.
   **Compile geometry and collision** works on a copy for runtime. Review skipped items. Only
   objects with **Static** ticked beside their name (or on a parent) merge: meshes and eligible
   props. A `Prop` with physics needs its own **Is Static** too. Compile again after any later
   change to the scene's file, by hand or by a tool: a compile made from an older file isn't used. The console
   doesn't say so; the Scene Compiler button in the scene view is green only while the compile fits the scene's file.
   Compile again after a change to a prefab or a model in the scene too: the button doesn't show that.
   A mesh on a Rigidbody or a skinned renderer stays out of that merge. 🟡
   `Sandbox.Tools/Scene/Compilation/SceneCompiler*.cs`, `SceneResourceCompiler.cs`.
2. Start with the default image-based lighting (IBL), using lights, sky and environment
   probes. For baked indirect light on a grid use `IndirectLightVolume` (DDGI). The compiler
   runs Indirect Lighting before Envmaps. Use Baked mode on the probes you want it to bake.
   🟡 `IndirectLightVolume.cs` and `EnvmapProbe.Baking.cs`.
3. For lightmaps select Lightmap mode in Lighting, choose atlas resolution and quality, save
   and use **Bake lightmap**. The GPU bake also runs as a compiler job. Check visible meshes,
   static model objects and materials that read lightmaps if nothing bakes. Switching away
   clears the bake. Recompile geometry and collision if the compiler warns that a separate
   bake changed references. 🟡 Lighting dock and `Systems/Render/BakedLightmap.Baking.cs`. The
   order of these three steps is ours and not yet run end to end.

## Terrain and clutter

- **Hierarchy > 3D Object > Terrain** starts with embedded storage and includes collision.
  With collision enabled, 3D terrain can use a baked heightfield or build one live
  (`Terrain.Collider.cs`, lines 90–122). For shared data assign a saved `.terrain` to Storage.
  The docs mark terrain work in progress.
- Create Terrain Material assets (`.tmat`) for textures, physics surfaces and detail meshes.
  The first covers the terrain. Use Paint Texture for others. The control map has room for
  32 material indices with a base and overlay per sample.
- For grass or debris assign a Clutter Definition to a Clutter Renderer. Weight static models
  for decoration and prefabs for behaviour. Choose Simple, Slope or Terrain Material placement.
  For a fixed box use Volume and **Generate**. It saves the instances. Hand painting persists
  separately. For a moving view see Infinite below.

## Building during play

🟡 Last checked 2026-12-21 · `CameraComponent.cs:831–834`, `Scene.Trace.cs:157–158,818–836`,
`Vector3.cs:643–645`, `ModelRenderer.cs:45–55`, `standard.shader:160–165`, `PhysicsWorld3d.Trace.cs:118–122,194–208`,
`NavMesh.Geometry.cs:44`, `MeshRenderFeature.Lists.cs:52,115`, `surface_passes.slangh:539–540`.
Start with the [cursor trace](input-and-player.md#a-fixed-or-overhead-camera-and-clicks-in-the-world).
On a hit, `hit.EndPosition.SnapToGrid(gridSize, sz: false)` snaps X and Y, keeping height.
A `ModelRenderer.Tint` alpha below 1 gives standard opaque materials a speckled (dithered) fade.
Translucent materials fade smoothly.
`Scene.FindInPhysics(box)` takes a `BBox` (a box that can't rotate). In 3D it finds objects with
component-owned physics bodies in the box, including static ground. Whether it finds triggers is unchecked.

🔶 Move a local preview without colliders. Tint alpha alone works. Use a translucent
`MaterialOverride` only for a smooth fade. Check the preview in play.
Recheck ground at the snapped point. Lift the box just above the ground, or skip the object your
trace hit, then use it to find candidates. Check the rotated footprint and any occupied cells your game tracks.
Send the proposed placement to the host via `[Rpc.Host]`. Check `Rpc.Caller`, permission and
reach. Repeat the snap, support and occupancy checks. Reserve the space before cloning and
calling `NetworkSpawn` once. On failure remove the clone and free the space. Test two claims at once.
Sources for the calls (🟡): `Rpc.cs:107`, `GameObject.Clone.cs:326`, `GameObject.Network.cs:217–229`.
NPC routes don't change by themselves: give a placed wall a [navmesh blocker](navigation-and-npcs.md#blocked-and-expensive-routes).
To keep what players built, see [saving placed objects](game-loop-and-saving.md#saving-placed-objects-and-links).

## Maps from code and terrain edits

🟡 Last checked 2026-12-21 · `GameObject.Clone.cs:304`, `GameObject.Network.cs:221`, `PolygonMesh.cs:370,400,4662–4666`,
`MeshComponent.cs:23–35,47–49,188–195,226–236,366–391`, `GameObject.GetComponent.cs:8`,
engine tests `MeshComponentBuildTests.cs:35–54`
and `GameObjects/Network.cs:1314–1355`. Supply the layout and clone prefabs at the chosen transforms; in
multiplayer the host clones and calls `NetworkSpawn` ([networking-basics](networking-basics.md)).
For custom ground, `PolygonMesh.AddVertex` returns handles for `AddFace`. List each face's corners
counter-clockwise as seen from outside, as in Facepunch's test box. `Rebuild` makes a model
and defaults to **no collision**. A `MeshComponent` builds its model and collision (default
**Mesh**) when it is enabled. In play, setting `Mesh` on an enabled one does nothing:
`RebuildMesh()` returns outside the editor. An engine test checks that a network-spawned
`MeshComponent`'s mesh data reaches a late-joining client.
🔶 Call `AddComponent<MeshComponent>( false )`, set `Mesh`, then enable the component.
Check with a trace in play, on a client too.
A model from `mesh.Rebuild(MeshComponent.CollisionType.Mesh)` on `ModelRenderer.Model` and
`ModelCollider.Model` is made at run time and likely isn't sent to clients: build it on every
machine from the same layout ([repeatable random](csharp-in-sbox.md#repeatable-random-choices)), with each object
flagged `NotNetworked` ([why](networking-basics.md#traps)), or a player who joins later also gets the host's pieces.
Watch for a client seeing nothing (`Model.cs:132`, `EngineResourceServices.cs:295–322`, `ModelCollider.cs:15–22`).

🟡 `TerrainStorage.cs:167–175`, `Terrain.Edit.cs:5–20,95–151`, `Terrain.Collider.cs:68–77`.
With collision enabled, edit `Storage.HeightMap` or `Storage.ControlMap` on the terrain.
Call `terrain.ApplyStorageChanges(flags, region)` with the changed sample rectangle (`RectInt`).
Use `Terrain.SyncFlags.Height` for heights, `Terrain.SyncFlags.Control` for materials and holes,
or both. This updates collision and notifies listeners.
`SyncGPUTexture()` alone can show a hill while the collider still describes flat ground.
`Terrain` has no network sync of its own, so an edit changes only the machine that makes it.
🔶 Have the host send edits to every client to apply. A player joining later likely gets the
original `.terrain` file, so replay the edits for them
([how](networking-at-scale.md#joining-a-game-in-progress)). Embedded terrain may arrive edited with
the scene (`EngineResourceServices.cs:295–322`, `TerrainStorage.cs:148–179`, 2026-12-21). Test a late joiner.
Watch for walking through hills or changing every terrain that uses the file.

🟡 Last checked 2026-12-21 · `SceneLoadOptions.cs:14–33`,
`Scene.LoadSave.cs:75,99,117–148,273–315,364–376,546–568,601–604,641–676`,
`Scene.System.Overrides.cs:69–76`, `BakedLightmap.cs:19–22`,
`NavMesh.Baking.cs:414,467–473`, `NavMesh.cs:72–82`, `GameObjectDirectory.cs:65–71`.
For a load on this machine only, see [scene loading](scene-components.md#scenes-loading-the-system-scene-startup).
`IsAdditive = true` keeps current objects. A regular saved scene always replaces scene and navmesh settings,
including the baked navmesh path and whether navigation is on (off by default). System settings and
baked lighting change only where the file has them.
`ShowLoadingScreen` defaults on: in play, set it to false, or the loading screen shows and all sound
stops. `Offset` is obsolete and unused. This path shows no automatic loading or unloading as players move.
Loads return no object list, so keep your own record of what each load added. Loading the same file
twice gives the second copy's objects new IDs (a log warning). 🔶 Check whether links in the second
copy point to the first. Save pieces with the main scene's navmesh settings, or set
`Scene.NavMesh.IsEnabled` and the other navmesh settings you need again after loading, with
`Scene.NavMesh.SetDirty()` if navigation was off before the load (code can't
set the baked-data path, `NavMesh.Baking.cs:398`). Check that the main bake still loads and agents
still move.

🟡 After changing ground, `Scene.NavMesh.SetDirty()` rebuilds the whole mesh. For just the changed
area use `await Scene.NavMesh.GenerateTiles( Scene.PhysicsWorld, bounds )` (navigation must be on).
See [navigation traps](navigation-and-npcs.md#traps). Last checked 2026-12-21 · `NavMesh.cs:211–218`,
`Scene.NavMesh.cs:20,47–49`, `NavMesh.Generation.cs:156–164`.

## Big maps

🟡 The terrain inspector, `TerrainStorage.cs`, `Terrain.Rendering.cs` and `ClutterDefinition.cs`
distinguish three budgets.

- **World size.** `TerrainSize` sets width and length in inches (default 20,000).
  `TerrainHeight` sets the vertical range (10,000). At 512 samples across, that's about
  39 inches per texel. Double the width at the same resolution and each texel covers twice
  the distance. Nothing in the engine sets a hard limit on how big a world can be.
- **Resolution.** Editor presets run from 256² to 8192² in powers of two. The 16-bit height
  and 32-bit control textures alone cost 24 MiB at 2048², 96 MiB at 4096² and 384 MiB at
  8192². Allow more for CPU arrays and materials. Clipmap levels (1–8) and subdivision change
  drawing detail while those textures stay full size.
- **Streaming.** Infinite clutter streams tiles around the camera. Start with Tile Size 512
  (range 256–4096) and Tile Radius 4 (1–10). Larger tiles update in bigger steps and a larger
  radius costs memory. For scene loads see [Maps from code and terrain edits](#maps-from-code-and-terrain-edits).

## Old patterns: don't use

- `HammerMesh` for new scene geometry: it's what Hammer conversion makes. Build with
  `MeshComponent` (Mapping mode).
- `SceneLoadOptions.Offset` (unused) and `GetSceneFile()`: obsolete from 26.12.11. Use
  `Target`, or keep your own `SceneFile`.

## Traps

- 🟡 **Scene tools can't see inside a `.vmap`.** A Hammer map is edited only with the
  `hammer_*` tools, or converted to a scene first.
- 🟡 **Visible but not solid.** `spawn_model` adds only a renderer (`Mcp/Scene.cs`, lines
  992–1032). A Mapping mesh already defaults to mesh collision (`MeshComponent.cs`).
- 🟡 **A package ident isn't an asset path.** Use the install result above. In code
  `Cloud.Model` requires a string literal. See [assets-and-content](assets-and-content.md).
- 🟡 **Changing terrain resolution from code can erase work.** The inspector resamples.
  `TerrainStorage.SetResolution` allocates fresh arrays (`TerrainStorage.cs`, lines 280–286).
- 🔶 **Several terrains.** Edit the second terrain and check that nearby clutter regenerates.
  `ClutterGridSystem.cs`, line 297, takes bounds from the first subscribed terrain.

## Small examples

🟡 From Facepunch's [minimal scene](https://github.com/Facepunch/sbox-public/blob/26.12.18/game/templates/game.minimal/Assets/scenes/minimal.scene#L60-L106).
Collider values are local. The object scale applies to them too.

| Object | Model | BoxCollider |
|---|---|---|
| Floor at origin, object scale `5,5,5` | `models/dev/plane.vmdl` | Center `0,0,-5`, Scale `100,100,10`. Top at Z = 0 |
| Box to stretch into a wall (or a floor: a flat box works as well as the plane) | `models/dev/box.vmdl` | Scale `50,50,50`. Stretch the object once |

## Read more

- [Mapping](https://sbox.game/dev/doc/editor/mapping.md) and [loading maps](https://sbox.game/dev/doc/scene/scenes/loading.md)
- [Creating terrain](https://sbox.game/dev/doc/gameplay/terrain/creating-terrain.md), [materials](https://sbox.game/dev/doc/gameplay/terrain/terrain-materials.md) and [clutter](https://sbox.game/dev/doc/gameplay/clutter.md)
- [MapInstance API](https://sbox.game/api/Sandbox.MapInstance.md) and [Terrain API](https://sbox.game/api/Sandbox.Terrain.md)
- [Hammer conversion](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Tools/MapEditor/Mcp/HammerTools.Scene.cs) and [scene compiler](https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Tools/Scene/Compilation)
