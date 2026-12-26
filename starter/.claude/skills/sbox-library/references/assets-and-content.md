# Assets and content: models, materials, your own data assets, cloud packages

Label: 🟡 (✅ where marked, 🔶 draft) | s&box 26.12.18 | Last checked: 2026-12-21 (undated sections: 2026-12-21) | Sources: the engine at the tag
(`engine/Sandbox.Engine/Resources`, `Services/Packages/Cloud`, `Sandbox.Generator/Units/CloudAssetProvider.cs`,
the editor tools in `game/addons/tools/Code/Mcp`), the lab's package-tool run on s&box 26.12.08a
(2026-12-09), docs `assets/` (commit 9ac735b)
API types: Sandbox.Cloud, Sandbox.GameResource, Sandbox.AssetTypeAttribute, Sandbox.AssetTypeFlags, Sandbox.ResourceLibrary, Sandbox.ResourceExtension, Sandbox.BlobData, Sandbox.Package, Sandbox.Model, Sandbox.Material, Sandbox.FileSystem, Sandbox.BaseFileSystem, Sandbox.Storage, Sandbox.ISceneMetadata, Sandbox.SceneInformation, Sandbox.SceneFile, Sandbox.PrefabFile, Sandbox.ThumbnailCamera

## Contents
- What s&box offers, and which to pick
- Using sbox.game packages
- Your own data assets
- Listing levels and prefabs
- Files from code
- Models and materials, briefly
- The Asset Workshop and the old libraries
- Old patterns: don't use
- Traps
- Small examples
- With the editor's tools
- Read more

## What s&box offers, and which to pick

Without this library, Claude wrote `Cloud.Model( CrateIdent )` with a variable, which doesn't compile, and built an
arena in code at runtime instead of in the scene with the editor's tools. 🟡

| You need | Pick | Not |
|---|---|---|
| A model or material from sbox.game in a scene | `find_packages`, then `install_package`, then use the returned asset path (`spawn_model`, or a `[Property] Model` in the inspector) | Loading it in code at runtime |
| A cloud asset that code names, known when you write the code | `Cloud.Model( "facepunch.wooden_crate" )` with the ident **typed in place** | A variable, property or `const` |
| A cloud asset chosen at runtime (a spawn menu) | `await Cloud.Load<Model>( ident )` (downloads and mounts) | `Cloud.Model` |
| A block-out shape | `models/dev/box.vmdl`: a **50-unit cube centred on its origin, with no physics shape**, so add a `BoxCollider` (its default size, 50, fits) and scale the object; also `plane.vmdl`, `plane_large.vmdl` and `sphere.vmdl` (radius 32, centred on its origin; a `SphereCollider`'s default radius, 32, fits) | `ModelCollider` on a dev model: it has no physics to give |
| Data you tune in the editor (weapon stats, waves, items) | Your own **`GameResource`** type with `[AssetType]`, loaded with `ResourceLibrary.Get<T>( path )` | Hard-coded values; JSON read by hand |
| Extra data on someone else's asset (a model) | `ResourceExtension<T, TSelf>` | Editing their asset |
| A settings or save file | `FileSystem.Data` (`WriteJson`, `ReadJsonOrDefault`) | `System.IO.File` (not allowed) |
| Saves players browse or share | `Storage.CreateEntry( "save" )` (can go to the Workshop) | `FileSystem.Data` |
| A sound | A `.sound` asset: topic `sound` | — |

## Using sbox.game packages

- **`Cloud.Model` needs the ident written as a string literal.** At compile time a code generator
  finds each call, downloads the asset and records it in your assembly; at runtime the call only
  looks the ident up. Anything else is a compile error, "Must use a string literal for a
  CloudAssetProvider"; a `try/catch` can't help. An ident that doesn't resolve also fails to compile
  ("Could not resolve package asset"). The same goes for `Cloud.Material`, `Cloud.SoundEvent`,
  `Cloud.Shader`, `Cloud.Asset`. This is for the project's C# code, not built-in scripting. 🟡
- A literal cloud asset is a snapshot. Rebuild and republish to ship later changes. 🟡
- **What `install_package` does** (run on the PC, 9 Dec): the package's compiled files go into
  `.sbox/cloud/` inside the project; `git status` shows nothing and the `.sbproj` doesn't change. It
  returns `{ Ident, AssetPath, AssetType }`; for `facepunch.wooden_crate` the path is
  `models/sbox_props/wooden_crate/wooden_crate.vmdl`. `asset_info` then shows it as a cloud asset with
  no source (`CanRecompile: false`): you can use it, not edit it. ✅ lab run on 26.12.08a
- **Opening the project removes every installed package that no saved asset uses.** So save the scene that uses it.
  By the code, a `Cloud.Model( "…" )` keeps its package only on a start that compiles the code again, so use the
  model in a saved asset too. 🟡 (`StartupLoadProject.cs:373–409`, `Compiler.Build.cs:105,133–183`; not run in the editor)
- Dropping a package's address on a `Model` property in the inspector installs it too. 🟡

## Your own data assets

- A class deriving `GameResource` with `[AssetType( Name = "Weapon Stats", Extension = "wstats",
  Category = "Game" )]`. The extension: lowercase letters only, at most 8. The file is JSON of the
  public properties. 🟡
- Look up a cached asset by path with `ResourceLibrary.Get<T>( "path/file.ext" )`
  (null if missing) or `TryGet`. List cached assets with `ResourceLibrary.GetAll<T>()`. In a
  component, a `[Property] WeaponStats Stats` gives an asset picker. 🟡
- `AssetTypeFlags`: `NoEmbedding` (only as a file, not inside another asset), `IncludeThumbnails`,
  `Uncompiled` (the file is used as it is, no `_c`). Facepunch's Sandbox game uses the first two. 🟡
- Large data: a property of a type deriving `BlobData` is stored as a binary blob beside the JSON. 🟡
- With the tools: `create_asset` (the extension, a path under the assets folder, optional starting
  JSON; fails if the file exists), then `asset_read` and `asset_write` to change it. 🟡

## Listing levels and prefabs

🟡 Last checked 2026-12-21 · [Scene metadata](https://sbox.game/dev/doc/scene/scenes/scene-metadata.md),
`SceneInformation.cs:8–27`, `Scene.LoadSave.cs:620–628`, `ResourceLibrary.cs:585–589,989–992,1000`,
`SceneFile.cs:71–82`, `PrefabFile.cs:144–150`, `Resource.cs:78–80,103`, `StringExtensions.cs:85,122`.
Add **Scene Information** for a title and group. For custom fields implement `ISceneMetadata`
and return string pairs from `GetMetadata()`. If two components return the same key, one
overwrites the other. Empty Scene Information fields are left out, so you get the fallback.
Save the scene or prefab after editing.
To list only your files, pass a folder only your game uses, such as
`ResourceLibrary.GetAll<SceneFile>("scenes")`. The engine's own prefabs sit under `prefabs/`, so for
`PrefabFile` use a subfolder of your own (such as `prefabs/levels`) or the metadata filter below.
The folder must match the start of the stored path, subfolders included. Stored paths are lower case
with no leading slash; the folder you pass isn't lower-cased or trimmed, so write it that way.
Or call `ResourceLibrary.GetAll<SceneFile>()` or `ResourceLibrary.GetAll<PrefabFile>()`.
These list all loaded files of that type, including the engine's (`prefabs/engine/ignite.prefab`).
Filter by a metadata key such as `Group`. Read `file.GetMetadata("Title", fallback)`
without opening a level or spawning a copy. `SceneFile.Title` and `.Description` are obsolete.
A level found only this way can be left out of an upload: see
[code-only loads](publishing-and-workshop.md#what-goes-in-a-game-upload).

🟡 Scenes have no thumbnail call; prefabs do. Await `prefabFile.LoadThumbnailAsync()`.
Blocking can stall the frame needed to render it, and it can return null. Without a
`ThumbnailCamera` in the prefab, the whole prefab is framed automatically; add one to choose
the angle (`FitToBounds` keeps its angle and fits the models). For a prefab whose model is set
by code at spawn, pass a model path: `LoadThumbnailAsync( modelPath )`
(`ThumbnailCamera.cs:4–6,25–30`, `PrefabFile.Thumbnail.cs:6–51`).

## Files from code

`System.IO` isn't allowed (topic `csharp-in-sbox`). `FileSystem.Data` is this game's own folder (read
and write), `FileSystem.OrganizationData` is shared by your organisation's games, `FileSystem.Mounted`
is all content (read). `WriteJson` and `ReadJson` save **properties only, not fields**;
`ReadJsonOrDefault` survives a missing or broken file. Asset paths are project-relative
(`models/dev/box.vmdl`). To move or rename an asset, see `project-setup`, "Traps". For compiled assets,
use the source path even though the compiled file ends in `_c`. 🟡 To add lines to a log file:
[game-loop-and-saving](game-loop-and-saving.md#settings-save-files-and-cloud-records).

## Models and materials, briefly

- Models (`.vmdl`) are made in the Model Editor (ModelDoc, in the Tools menu), node-based, the
  successor of Source 1's QC files. A compiled model can't be turned back into a clean source. 🟡
- A material from textures: name them with suffixes (`_color`, `_normal`, `_rough`, `_metal`, `_ao`,
  …), right-click one in the Asset Browser, **Create Material**, and the rest fill in. 🟡
- The Human player model and clothing: topic `input-and-player`. Making clothing for the store: the
  docs' `assets/clothing` pages. 🟡
- Content that ships with the game: Facepunch's Sandbox game and the Flatgrass map are installed with
  s&box (the PC's install has both, 9 Dec); the news says many models ship too. 🟡 (the model list
  wasn't checked)

## The Asset Workshop and the old libraries

Sharing a folder of assets goes through the **Asset Workshop** (Steam Workshop asset packs, opened from
the Asset Browser's menu; an installer window reviews a pack before copying it into the project). 🟡

**Libraries are gone from 26.12.11:** the Library Manager dock and the editor's library system are
deleted, and a game no longer loads the projects in its `Libraries` folder; its code is compiled from
`Code` only. A project that used a library's classes stops compiling: copy the code it needs into
`Code` (keep its licence). `Project.IsSourcePublish()` and `PackageType.Library` are obsolete. On
26.12.08a the dock was still there. `install_package` is for asset packages: on a library ident it
refused (yet still downloaded the files; lab run on 26.12.08a). Publishing: topic
`publishing-and-workshop`. 🟡 (the copy-into-`Code` fix is read from the code, not built)

## Old patterns: don't use

| Old | Now | Engine message |
|---|---|---|
| `[GameResource( "Title", "ext", "description" )]` | `[AssetType( Name =, Extension =, Category = )]` | "Use AssetType instead" |
| `ResourceLibrary.Get<T>( int id )`, `Resource.ResourceId` | `ResourceLibrary.Get<T>( path )` | "Identifier based access will be removed in a future update." |
| `Cloud.Load<T>( ident, withCode )` | `Cloud.Load<T>( ident )`: packages bring content, never code | "Use Load<T>( ident ). Mounting a package only loads its content." |
| `Cloud.ParticleSystem` | — | `[Obsolete]` |
| A library in `Libraries/`, the Library Manager | Asset Workshop for assets; library code copied into `Code` | "Library projects are no longer supported." (from 26.12.11) |
| Unity's `Resources.Load` | `ResourceLibrary`, `Model.Load( path )` | — |

## Traps

- **An unknown ident fails quietly at runtime:** `Cloud.Model` logs "CloudAsset: Unknown package" and
  gives the error model (`models/dev/error.vmdl`), no exception. 🟡
- **`spawn_model` adds no collider,** so spawned floors and walls aren't solid: add `BoxCollider` or
  `ModelCollider`, or use `create_game_object` with `components: "ModelRenderer,BoxCollider"`. It also
  fails ("Couldn't load model") on a cloud model that isn't installed yet. 🟡
- **Take the ident from `find_packages`,** never guess it; its search is loose (words anywhere), so check
  each result's `Type` and `Title`. 🟡
- **Installed packages aren't in git.** In a fresh clone, opening the project in the editor fetches the ones its
  saved assets use, before you open a scene. ✅ lab run on 26.12.18
- **A path in code alone won’t include an asset** under referenced-only publishing.
  Review the wizard’s suggestions and add a rule or use `Assets/Resources/` (top level only).
  The generator records `Cloud.Model( "literal" )`. See [publishing](publishing-and-workshop.md). 🟡
- `asset_search` with `unreferencedOnly` can list assets that maps or code do use: the asset system
  can't see those references. 🟡

## Small examples

Your own data asset (docs `assets/resources/custom-assets`, lines 17 to 61, with our names). 🟡

```csharp
[AssetType( Name = "Weapon Stats", Extension = "wstats", Category = "Game" )]
public class WeaponStats : GameResource
{
	public string Title { get; set; }
	public int Damage { get; set; } = 10;
}

// elsewhere
var stats = ResourceLibrary.Get<WeaponStats>( "config/pistol.wstats" );   // null if missing
```

Cloud assets in code (docs `assets/resources/cloud-assets`, lines 26–46 and engine `Cloud.cs`, line 93). 🟡

```csharp
Model crate = Cloud.Model( "facepunch.wooden_crate" );     // the literal, typed in place
// Cloud.Model( CrateIdent );                              // compile error
var picked = await Cloud.Load<Model>( identFromTheMenu );  // check for null before use
```

A test arena with the tools, in order (tool names from the engine's tool code; the package steps
were run on the PC):
1. `find_packages` "wooden crate type:model"; pick the `Ident`.
2. `install_package` with it; keep the `AssetPath`.
3. `spawn_models` (one argument, `items`, a list) the floor and walls from `models/dev/box.vmdl` (`model`, `position`, `angles` and `scale` per
   item: three numbers, or one; the box is 50 units, so a 2000 × 2000 floor 10 thick is `40,40,0.2`),
   then the crates from the `AssetPath`.
4. `add_component` a `BoxCollider` on each floor and wall (the dev box has no physics of its own); on a
   crate, `ModelCollider` if a try in play shows the model has physics (`asset_info` doesn't say), else a
   `BoxCollider` fitted by its `Scale` and `Center` (or a person presses **Set to GameObject Bounds** in the
   inspector).
5. Lighting: look for the scene's own `DirectionalLight`, `SkyBox2D` and `EnvmapProbe` first (topic
   [visuals-and-effects](visuals-and-effects.md)) and make only what is missing, with `create_game_object`. A scene with a
   `SkyBox2D` needs no probe: a new one that isn't baked makes shiny things dark (same topic).
6. `editor_camera_screenshot` to check, then `save_scene`.
🟡 (steps 1 and 2 ✅ on the PC; the order of steps 3 to 6 is ours and not yet run)

## With the editor's tools

Packages: `find_packages` (filters `type:model`, `tag:`, `sort:popular`; returns `Ident`, `Title`,
`Type`), `get_package`, `install_package`. Assets: `asset_search` (by keyword and type; `projectOnly`,
`compileFailedOnly`), `asset_info`, `asset_types` (every type and its extension: use it before
`create_asset`), `asset_read`, `asset_write`, `create_asset`, `asset_compile`, `asset_dependencies`,
`asset_thumbnail`. Placing: `spawn_model`, `spawn_models`. Detail: topic `agent-tools`. 🟡

## Read more

- Cloud assets: https://sbox.game/dev/doc/assets/resources/cloud-assets.md (literal and runtime examples)
- Your own asset types: https://sbox.game/dev/doc/assets/resources/custom-assets.md; extensions:
  https://sbox.game/dev/doc/assets/resources/gameresource-extensions.md
- Files and saves: https://sbox.game/dev/doc/assets/file-system.md,
  https://sbox.game/dev/doc/assets/storage-ugc.md
- Texture names and materials: https://sbox.game/dev/doc/assets/naming-conventions.md
- Models: https://sbox.game/dev/doc/editor/model-editor.md
- The Cloud API and its literal check:
  https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Engine/Services/Packages/Cloud/Cloud.cs,
  https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Generator/Units/CloudAssetProvider.cs
- The package and asset tools: https://github.com/Facepunch/sbox-public/blob/26.12.18/game/addons/tools/Code/Mcp/Packages.cs,
  https://github.com/Facepunch/sbox-public/blob/26.12.18/game/addons/tools/Code/Mcp/AssetSystem.cs
