# Scenes and components: GameObjects, lifecycle, prefabs, systems

Label: 🟡 (✅ where marked, 🔶 draft) | s&box 26.12.18 | Last checked: 2026-12-21 (undated sections: 2026-12-21) | Sources: the engine at the tag
(`engine/Sandbox.Engine/Scene`, `Sandbox.Generator`, the engine's own tests in `engine/Tests`), Facepunch's
Sandbox game and templates, docs `scene/` (commit 9ac735b), tests in a real project (SIEGE)
API types: Sandbox.Component, Sandbox.GameObject, Sandbox.ComponentList, Sandbox.FindMode, Sandbox.GameObjectSystem, Sandbox.Scene, Sandbox.SceneLoadOptions, Sandbox.GameTags, Sandbox.ISceneStartup, Sandbox.Game, Sandbox.PrefabFile, Sandbox.Component.ITriggerListener, Sandbox.Component.ExecuteInEditor, TemporaryEffect

## Contents
- What s&box offers, and which to pick
- The lifecycle, in the order it really runs
- Finding things
- Making and removing things
- Changing one copy of a prefab
- What gets saved, and links between objects
- Scenes: loading, the System Scene, startup
- Old patterns: don't use
- Traps
- Small examples
- Read more

## What s&box offers, and which to pick

Without this library, Claude already writes components well (`OnUpdate`, `[Property]`, `Time.Delta`, no Unity habits). The
gaps are below: timing, what's saved, and what the engine already has. 🟡

| You need | Pick | Not |
|---|---|---|
| Something repeated (an enemy, a coin, a player) | A **prefab** (`PrefabFile`): change it once and every copy in every scene updates; copies keep the link, with per-copy overrides | Building it in code, or copy-pasted objects |
| Game-wide parts built in the editor (HUD, camera, a manager object, the network set-up) | A **System Scene** (Project Settings > Game Setup): its objects are loaded additively into every scene the game loads | Copying them into each scene |
| Game-wide logic with no object (a round manager, a registry, ordering between objects) | A **`GameObjectSystem`** (`GameObjectSystem<T>` gives `T.Current`): one per scene, made for you, also in editor and menu scenes | A static class (statics keep stale values: topic `csharp-in-sbox`) |
| Code that must run in a set order across objects | `GameObjectSystem` with `Listen( Stage.X, order, method, "name" )` | Relying on update order between objects: the docs call it unpredictable |
| An object that removes itself after a time | The built-in **`TemporaryEffect`** component (`DestroyAfterSeconds`, default 1; waits for child particles and sounds) | `TimedDestroy` (doesn't exist) or a hand-written timer |
| One component that needs another | `[RequireComponent]` on a property of that type: found on the same object, or added | A null check in `OnStart` |
| Events between components in one scene | An interface, run with `Scene.RunEvent<T>( x => … )`, or `ISceneEvent<T>.Post(…)`; not networked | Static C# events |
| A rule that steps at a fixed rate | `OnFixedUpdate` (50 Hz by default, project physics settings); looks and UI in `OnUpdate` (`docs/CODING_STANDARDS.md` §1.3) | Game rules in `OnPreRender` |

## The lifecycle, in the order it really runs

- **Callbacks** (all `protected override`): `OnAwake`, `OnStart`, `OnEnabled`, `OnUpdate`,
  `OnFixedUpdate`, `OnPreRender`, `OnDisabled`, `OnDestroy`; also `OnLoad` (async), `OnValidate`,
  `OnTagsChanged`, `OnParentChanged`. 🟡
- **Spawning is batched by phase.** For a prefab clone or scene load, queued `OnAwake` callbacks
  run before `OnEnabled`. A disabled component can awake when its GameObject becomes active. 🟡
- **`OnStart` comes later:** at the start of the next fixed update or frame, whichever is first. 🟡
- **Each frame:** all fixed updates (`OnFixedUpdate` on every component, then the physics step), then
  `OnUpdate` on every component, then `OnPreRender`. The engine's tests pin this order. 🟡
- `OnAwake` runs only once the GameObject is active: a component on a disabled object gets none until
  the object is enabled. `OnDestroy` runs even if it was never enabled. 🟡
- `OnLoad` holds the loading screen until its task finishes: one that never finishes hangs the load.
  Throw `SceneLoadException( "why" )` from it to fail the load (from 26.12.11); other exceptions are
  only logged. 🟡
- `OnPreRender` doesn't run on dedicated servers or headless: no game logic there. 🟡
- While `Game.IsPaused`, no `OnUpdate` or `OnFixedUpdate` runs. 🟡

## Finding things

| From | Call | Notes |
|---|---|---|
| This object | `GetComponent<T>()` | **Enabled only**: a disabled one returns null; `GetComponent<T>( true )` includes it |
| This object or above (a player's child collider hit your trigger) | `GetComponentInParent<T>()` | Self and ancestors; `Components.GetInAncestors<T>()` skips self |
| This object or below | `GetComponentInChildren<T>()` | Self and descendants, enabled only |
| Anything with full control | `Components.Get<T>( FindMode.EnabledInSelf \| FindMode.InAncestors … )` | |
| Get it or make it | `GetOrAddComponent<T>()` | Counts a **disabled** one as found |
| The whole scene | `Scene.GetAll<T>()`, `Scene.Get<T>()` | Enabled, active components (and systems, interfaces) only; lazy: `.ToList()` before destroying while looping |
| By tag | `Scene.FindAllWithTag( "x" )`; traces: `WithTag`, `WithAnyTags`, `WithoutTags` | Repeated `WithTag` calls mean "all of them" |

All 🟡. **Tags are inherited** from parents and case-insensitive; a child can't drop a tag its parent
has. `Tags.Has( "x" )` checks ancestors; `Tags.Has( "x", false )` this object only. 🟡

`Enabled` is the flag you set; `Active` is whether it really runs (enabled, in a scene, every ancestor
enabled). 🟡

## Making and removing things

- **Spawn a prefab:** a `[Property] GameObject` set to the prefab in the inspector, then
  `prefab.Clone( position )`. Also `GameObject.Clone( "prefabs/x.prefab", … )`. For multiplayer, then
  `NetworkSpawn` (topic `networking-basics`). 🟡
- **Changing a prefab with the tools:** `open_scene` opens scenes only 🟡. Use `asset_read` on the
  `.prefab`, change its JSON, and `asset_write` the whole document back (it replaces the file); or
  `create_asset` with type `prefab` for a new one, `{"RootObject": …}` holding the object as the saved scene's
  file has it. Keep every `__guid` as it is (links), and set the root's `"Position"` to `"0,0,0"` ([Traps](#traps)).
  ✅ lab run on 26.12.18
- **Set properties needed in `OnAwake` on an inactive GameObject.** For example, use
  `Clone( transform, startEnabled: false )`, set the properties, then enable the object.
  On an active object, `AddComponent<T>( false )` delays `OnEnabled` but can still run
  `OnAwake` before you set the properties (`ComponentList.cs:154–166`,
  `Component.cs:66–81,315–329`). 🟡
- **Destroying:** `GameObject.Destroy()` is deferred (the object goes at the end of the fixed step or
  frame), and **`IsValid` stays true until then**: check `IsDestroyed` to avoid acting on it twice in the
  same frame. `Component.Destroy()` takes effect at once. `DestroyImmediate()` only when nothing else is
  mid-way through using the object. 🟡
- After an `await`, check `this.IsValid()` before touching the component. `Task.DelaySeconds` inside a
  component (its own task source) is cancelled when the object is disabled or destroyed; a plain .NET
  `Task.Delay` is not. Detail: topic `csharp-in-sbox`. 🟡

## Changing one copy of a prefab

🟡 Last checked 2026-12-21 · [Instance overrides](https://sbox.game/dev/doc/scene/prefabs/instance-overrides.md),
`game/addons/tools/Code/Editor/ControlSheet/ControlSheetRow.cs:255–288`, `GameObjectNode.cs:698–700,837`,
`Utility.Prefabs.cs:135–175,415–435`, `PrefabFile.cs:114–133`, `GameObject.PrefabInstanceData.cs:552–553`.
Edit the linked copy in the scene. The inspector marks its overrides. No script is needed.
To undo one value, right-click that property and choose **Revert Change** (the docs call it
**Revert Override**). Other edits stay. **Reset to Default** in the same menu sets the code's
default, not the prefab's value, so it can add an override. To undo every change on an object,
right-click it in the scene tree and choose **Prefab '…' → Revert Changes**. This also removes
components and children added as overrides on just that copy.
**Apply to Prefab** writes the change to the file at once. Every copy without its own override
for that value gets it. Scene undo can't take it back. For a nested copy, the outermost instance keeps the override,
and Apply writes to the outermost prefab's file.

Adding a prefab to the Create menu with `ShowInMenu` is separate. To keep the link when
creating a copy there, set `DontBreakAsTemplate`. Otherwise the menu breaks the link.

## What gets saved, and links between objects

- **Only `[Property]` members are saved** in scenes and prefabs and copied by `Clone`. A plain field
  resets to its code default in every clone and every load. A new `[Property]` shows its default on
  old scenes. 🟡
- **Renaming a `[Property]` loses its saved values** (the saved key is the member name). To rename
  safely: raise `ComponentVersion` and add a `[JsonUpgrader( typeof( MyComponent ), 1 )]` method (docs
  `scene/components/advanced-topics/component-versioning`). 🟡
- **Links between objects are GUIDs.** Deleting an object and making a new one with the same name
  empties every link to the old one: change the object instead (the tool side: topic `agent-tools`).
  Inside a clone, links between its own objects point at the new copies; links to outside objects still
  point at the originals. 🟡
- **A component no code uses can still be in use:** scenes and prefabs store each component by type
  name. Delete the class and the engine keeps its data in a hidden `MissingComponent`, but the scene is
  broken. Search `.scene` and `.prefab` files before deleting one. 🟡
- **A property's starting value must be a constant** for `int`, `float`, `bool` and enum
  auto-properties (a `string` is copied when the text of its starting value begins and ends with a quote mark, as a plain literal does): the code generator copies it into a `[DefaultValue]` attribute (`= 60` fine,
  `= Tuning.Speed` not, unless it's a `const`). Other types can start with anything. ✅ tested in a real project (SIEGE), and the
  engine's generator (`Sandbox.Generator/Units/DefaultValue.cs`)

## Scenes: loading, the System Scene, startup

- **Changing level** (from 26.12.11): on the host, `await Game.ChangeSceneAsync( "scenes/level2.scene" )`;
  every client loads it too. True if the whole load worked; false on a client or when a newer load took
  over. `Game.ChangeScene( … )` is the blocking, legacy form. 🟡
- **This machine only:** `Scene.Load( path )` (blocks until built), `Scene.BeginLoad( options )` (doesn't
  wait), `await Scene.LoadAsync( … )` (an older one throws `OperationCanceledException` when a newer
  load takes over). 🟡
  - `SceneLoadOptions`: `SetScene( … )` (a `.scene`, a `.vpk` or `"workshop://id"`), `IsAdditive` (load
    on top: objects stay, but [the file's settings still apply](level-building.md#maps-from-code-and-terrain-edits)), `DeleteEverything`, `ShowLoadingScreen`, `Target` (what's loading).
  - A normal load deletes everything except objects flagged `GameObjectFlags.DontDestroyOnLoad`.
- **The System Scene** loads into every scene unless that scene unticks Wants System Scene. Its
  objects and scene settings load (the docs say only its objects do; the engine applies both). It
  loads after the level, so its scene settings (such as `TimeScale`) replace the level's own, except
  `PhysicsMode`, which can't change once physics exists (a log warning). Its navmesh, lightmaps and
  system settings stay out.
  🟡 Last checked 2026-12-21 · `Scene.cs:625–632`, `Scene.LoadSave.cs:374–376,406–410,641–676`,
  `Scene.Tick.cs:21`, `Scene.cs:108–123`.
- **`ISceneStartup`** (`OnHostPreInitialize`, `OnHostInitialize`, `OnClientInitialize`) runs on the host
  on every scene change (from 26.12.11), so the menu, the game and each level change all run it: check
  `Game.IsOnMenu` (and whether a lobby is already up) before hosting one.
  Components don't exist yet in `OnHostPreInitialize`; only a `GameObjectSystem` sees it. Mark
  client-only objects you spawn there as not networked. 🟡
- `MapStartupScene` (a game picking a map): the docs say it will be removed; use a System Scene. 🟡

## Old patterns: don't use

| Old | Now |
|---|---|
| Unity's `void Update()`, `Start()`, `Awake()`, `[SerializeField]`, `Destroy( gameObject )`, `transform.position` | `protected override void OnUpdate()` etc., `[Property]`, `GameObject.Destroy()`, `WorldPosition`. A plain `void Update()` compiles and **never runs** |
| `Transform.Position`, `.Rotation`, `.Scale`, `.LocalPosition`… | `WorldPosition`, `WorldRotation`, `WorldScale`, `LocalPosition` on the GameObject or component |
| `SceneUtility.Instantiate(…)` | `GameObject.Clone(…)` |
| `OnDirty`, `OnPropertyDirty`, `[MakeDirty]` | `OnValidate` (runs after loading and when a property changes in the editor) |
| `EditLog(…)` | `Scene.Editor.UndoScope`, `Scene.Editor.AddUndo` |
| `SetPrefabSource(…)` | clone the `PrefabFile` |
| `Scene.LoadFromFile( path )`, `SceneLoadOptions.GetSceneFile()`, `.Offset` | `Scene.Load( path )`, `options.Target`; `Offset` does nothing (from 26.12.11) |
| `GameTags.Flush()` | nothing: tags apply at once |
| `Scene.FixedUpdateFrequency`, `UseFixedUpdate`, … | Project Settings > Physics |
| `Scene.Title`, `Scene.Description` | the `SceneInformation` component |
| `GameObject.Networked`, `Network.Spawn` | topic `networking-basics` |

All 🟡 (`[Obsolete]` in the engine at the tag). Docs page `code/code-basics/is-valid` shows a Unity-style
`void Update()` in its example: its advice (use `IsValid()`) is right, the method name isn't.

## Traps

- **A trigger gives you a collider, not the player.** The player has two child colliders (body and
  feet), so a pickup gets two enters and `other.GameObject` is a child: find the player with
  `other.GameObject.GetComponentInParent<Player>()`, and keep a "collected" guard, because the deferred
  `Destroy()` doesn't stop the second enter. The listener must be on the trigger's object or a
  child. In multiplayer, triggers fire on every machine: topic `networking-basics`. 🟡
- **Damage lookups on the hit object only** miss child colliders: the docs' example
  `trace.GameObject.Components.Get<IDamageable>()` returns null for a hit on a child. Use
  `GetComponentInParent<IDamageable>()`. 🟡
- **A copy of a prefab lands beside the place you asked for** when the prefab's root was saved away from 0,0,0:
  that position is added to yours, with a parent or without. ✅ lab run on 26.12.18, with the editor's
  `create_game_object`; `prefab.Clone( position )` in game code goes the same way, and a saved rotation and
  scale count too 🟡 (`GameObject.Clone.cs:50–56`). Save the root at 0,0,0; the editor's own menu does.
- **`ExecuteInEditor`** is an interface (`Component.ExecuteInEditor`), not an attribute. Its `OnUpdate`
  runs while the scene is being edited: guard spawning or saved changes with `Game.IsPlaying`. 🟡
- **A property named `Id` hides `Component.Id`** (the GUID): use `ItemId`, `PlayerId`. ✅ tested in a real project (SIEGE)
- `GameObjectSystem<T>.Current` reads the active scene's system: don't keep it across a scene change. 🟡
- **A scene change that fails leaves the game** (from 26.12.11). A missing path just returns false,
  but once the load starts, a failure (a map that can't be fetched, a `SceneLoadException`) makes the
  host leave the session and disconnects a client that can't load. 🟡
- **Docs behind the engine:** the execution-order chart puts the physics step before `OnFixedUpdate`
  (the engine runs it after); `ExecuteInEditor` also runs `OnStart` and `OnPreRender`; tasks cancel on
  disable too, not only when invalid; the keep-on-load flag is `DontDestroyOnLoad`, not `DontDelete`.
  The engine wins. 🟡

## Small examples

Set a component up before its callbacks run (engine `GameObject.GetComponent.cs`, the
`startEnabled` argument). 🟡

```csharp
var enemy = EnemyPrefab.Clone( new Transform( spawnPoint.WorldPosition ), startEnabled: false );
enemy.GetComponent<Enemy>( true ).Wave = wave;   // true: it's disabled, so include disabled
enemy.Enabled = true;                            // now OnAwake, OnEnabled; OnStart next tick
```

A pickup, single player (shape from docs `physics/triggers`, lines 31 to 43). 🟡

```csharp
public sealed class Coin : Component, Component.ITriggerListener
{
	[Property] public float SpinSpeed { get; set; } = 90f;
	bool _collected;

	protected override void OnUpdate() => LocalRotation *= Rotation.FromYaw( SpinSpeed * Time.Delta );

	public void OnTriggerEnter( Collider other )
	{
		if ( _collected ) return;
		var player = other.GameObject.GetComponentInParent<Player>();   // your own player component
		if ( !player.IsValid() ) return;
		_collected = true;
		// award, sound, then GameObject.Destroy(): on the host in multiplayer (networking-basics)
	}
}
```

The `Collider` overload used here can run once for each collider of one body; the `_collected` guard
covers that. `OnTriggerEnter( GameObject other )` runs once per body
([Triggers and collisions](physics.md#triggers-and-collisions)).

More from Facepunch: a system with a stage hook (docs `scene/gameobjectsystem`, lines 19 to 34); a
prefab spawned from a component (docs `scene/prefabs/index`, lines 36 to 58); `[RequireComponent]` with
fixed-update input (template `game.playercontroller/Code/CustomTopDownController.cs`); a component
upgrader (docs `component-versioning`, lines 14 to 35); a host-start hook on a system (Sandbox
`GameLoop/GameManager.cs`, lines 4 to 16).

## Read more

- Lifecycle: https://sbox.game/dev/doc/scene/components/component-methods.md
- GameObjects (enable, destroy, tags): https://sbox.game/dev/doc/scene/gameobject.md
- Finding components: https://sbox.game/dev/doc/scene/components/index.md
- Prefabs: https://sbox.game/dev/doc/scene/prefabs/index.md; System Scene:
  https://sbox.game/dev/doc/scene/scenes/system-scenes.md; systems:
  https://sbox.game/dev/doc/scene/gameobjectsystem.md
- Events and startup: https://sbox.game/dev/doc/scene/components/events/index.md; loading (matches
  the engine from 26.12.11): https://sbox.game/dev/doc/scene/scenes/loading.md
- API: https://sbox.game/api/Sandbox.Component.md, https://sbox.game/api/Sandbox.GameObject.md
- The engine's own tests show the timing:
  https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Tests/Sandbox.Test.Engine/Scene/GameObjects
- Building scenes with the editor's tools: topic `agent-tools`
