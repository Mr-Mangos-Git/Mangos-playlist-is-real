# C# in s&box: what's allowed, attributes, async, hot reload

Label: 🟡 (✅ where marked, 🔶 draft) | s&box 26.12.18 | Last checked: 2026-12-21 | Sources: the engine at the tag
(`engine/Sandbox.Compiling` access rules and their test corpus, `Sandbox.Generator`, `Sandbox.CodeUpgrader`,
`Sandbox.System/Tasks/TaskSource.cs`, `Systems/Scripting`), docs `code/` and `scene/components/async`
(commit 9ac735b), tests in a real project (SIEGE)
API types: Sandbox.GameTask, Sandbox.TaskSource, Sandbox.Internal.TypeLibrary, Sandbox.Game, Sandbox.ConVarAttribute, Sandbox.ConCmdAttribute, Sandbox.ChangeAttribute, Sandbox.RangeAttribute, Sandbox.SkipHotloadAttribute, Sandbox.CodeGeneratorAttribute, Sandbox.ScriptSystem, Sandbox.Http, Sandbox.Json, Sandbox.FileSystem

## Contents
- What s&box offers, and which to pick
- The allow-list: what game code may call
- Repeatable random choices
- Async: which wait to use
- Hot reload and statics
- The code generator, and why starting values must be constants
- Attributes worth knowing
- Built-in scripting (.csx); libraries are gone
- Old patterns: don't use
- Traps
- Small examples
- Read more

## What s&box offers, and which to pick

| .NET habit | In s&box |
|---|---|
| `Console.WriteLine` | `Log.Info`, `Log.Warning`, `Log.Error` (start each line with the game's `[Tag]`) |
| `System.IO.File` | `FileSystem.Data` (`ReadAllText`, `WriteJson`, `ReadJson<T>`): the game's own data folder |
| `HttpClient` | `Http.RequestStringAsync`, `RequestJsonAsync<T>`; host names only (no IP addresses), no private addresses |
| `Task.Run`, `new Thread` | `await GameTask.WorkerThread()` or `GameTask.RunInThreadAsync(…)`, then `await GameTask.MainThread()` |
| `Thread.Sleep`, a timer | In a component: `await Task.DelaySeconds( 2 )`; for state that must survive: a `[Sync] TimeUntil` (below) |
| `System.Reflection` | `TypeLibrary` (`GetType<T>()`, `GetTypes<T>()`, `Create<T>( "name" )`, `GetTypesWithAttribute<T>()`); no docs page covers it |
| `new Random()` | `Game.Random`; its `Int( min, max )` **includes** `max` (unlike `Next`). A seeded sequence: `new System.Random( seed )` (below) |
| JSON | `Json.Serialize`, `Json.Deserialize<T>` or `System.Text.Json` (both allowed) |
| `StringBuilder`, `ArrayPool`, zip and gzip streams | Allowed directly. Sandboxed code has its own shared array pool |

All 🟡. Game, editor and test code build for **.NET 11, C# 15** (from 26.12.08; topic `project-setup`).

**`using` lines.** 🟡 Last checked 2026-12-22 · `game/templates/game.minimal/Code/Assembly.cs:1–3`,
`game/templates/game.playercontroller/Code/Assembly.cs:1–3`, `Project.Compiling.cs:115–117`,
`game/addons/sandbox/Code/Assembly.cs:1,4`. A project made from a template has three global usings, in
`Code/Assembly.cs`: `Sandbox`, `System.Collections.Generic` and `System.Linq`. Nothing adds `System`.
So a file that uses `Math`, `MathF`, `Action`, `Func`, `Guid`, `HashCode`, `DateTime`, `Exception` or any other type from `System` needs
`using System;` (`@using System` in a `.razor` file), and `Task` as a return type needs
`using System.Threading.Tasks;`. Or add both as `global using` lines to `Assembly.cs` once, as
Facepunch's Sandbox game does.

## The allow-list: what game code may call

- **It's an allow-list:** any .NET API no rule names is refused. The editor's compile fails with
  **`SB500` "Prohibited API 'X' used"**, one per line (the docs page says `SB1000`: that id no longer
  exists). 🟡
- **Refused, from Facepunch's own test list:** `Task.Run`, `new Thread`, `Process.Start`,
  `Assembly.Load`, `AppDomain`, `Environment.Exit`, `new HttpClient()`, `File.*`,
  `new StreamReader( "path" )`, `Path.GetFullPath`, `Path.Exists`, `Array.Clone()`, and `Console.*` (no
  rule names it). 🟡
- **Allowed:** LINQ, collections, `Math`, `DateTime`, `Guid`, regex, `System.Text.Json`,
  `CancellationToken`, `Interlocked` and `lock`, `MemoryStream`, `BinaryReader`/`Writer`, `Path.Combine`,
  hashing, and everything in s&box's own assemblies. Reflection is cut to type names, base types and
  attribute data. 🟡
- **Base classes** (from 26.12.11): game code may derive from only a few .NET classes: `object`,
  exceptions, attributes, `EventArgs`, streams, readers and writers, the `System.Collections.Generic`
  and `.ObjectModel` collections, JSON converters, `Random`, `StringComparer`, `Lazy<T>`,
  `CancellationTokenSource`, `TaskCompletionSource`, `ConcurrentDictionary`. Any other fails with `SB500`
  "'X' can't be used as a base class by game code". s&box's own classes are fine. 🟡
- **Where it applies:** the game's `Code/`; `.csx` scripts meet the same refusals and base-class rule
  from 26.12.11. Not `Editor/` (editor code may call anything), not tool projects. A project with the whitelist off can't be published. 🟡
  For code only an exported game needs, see [export-only code](publishing-and-workshop.md#export-only-code).
- **`dotnet build` doesn't run it:** only the editor's compile does, so the compile check is
  `compile_status` (topic `testing-and-verifying`). 🟡

## Repeatable random choices

🟡 Last checked 2026-12-21 · `Game.cs` 98–105, `Rand.cs` 12–29, `BaseAccess.cs` 61,
`Scatterer.cs` 37–50, 203–208, `RandomExtension.cs` 39–50, 68–71, 102–125, 186–215, 231–237.
Use `Game.Random` for ordinary rolls.
`Game.SetRandomSeed( seed )` replaces the generator shared on that thread. Another caller can
consume your next roll. Its comment says it's seeded each tick, but nothing in the engine at the tag
reseeds it. For a repeatable sequence, use a separate `new System.Random( seed )` as the scatterer does.
`Next`, `Float`, `Int` and `FromList` use plain arithmetic; `Gaussian`, `Rotation`, `Angles` and the
circle and sphere helpers use `Log`, `Sin`, `Cos` or `Pow`. The engine's clutter seeds are made with
integer maths.

🔶 Have the host send the seed number itself before generation. Never make a seed from a
string's `GetHashCode()` or `HashCode.Combine`: .NET gives those a different value in each process. On
matching builds, create the generator once per sequence. Visit inputs in a stable order and make
identical draws with the same bounds. Keep cosmetic rolls separate. An extra draw on one machine
shifts later results. For results that must match on every machine (servers can run on Linux), use
integer or uniform draws, not `Gaussian`, `Rotation` or `Angles`, or send the result: maths like
`Sin` may differ in the last bit between systems. Compare the ordered output on two instances. A late
joiner needs to replay from the start or receive the current result. For rewards, keep the decision
on the host and send the result. Don't rely on a seed alone to reproduce a save across runtime versions.

## Async: which wait to use

Async code runs on the main thread. Engine objects assert it and throw off it; from 26.12.11 that
includes physics bodies, shapes and joints, GPU buffers, compute dispatch and video. 🟡

| Where | Use | Cancelled when |
|---|---|---|
| In a component | `Task.DelaySeconds( s )`, `Task.Frame()`, `Task.FixedUpdate()` (the component's own `Task`, a `TaskSource`) | The GameObject is **disabled** or destroyed, or the game ends |
| Outside a component (a system, a static helper) | `GameTask.DelaySeconds( s )`, `GameTask.Yield()` | Only when the game session ends |
| Anywhere, by mistake | `System.Threading.Tasks.Task.Delay` (allowed) | Never: a wall-clock timer |

- **The same text means two things:** inside a component `Task.Delay` is the component's cancellable
  game-time wait; in a static class it's .NET's timer. 🟡
- **After any `await`,** check `this.IsValid()` before touching the component: a destroyed one isn't
  `null`. A cancelled wait throws `TaskCanceledException` at the `await`. 🟡
- **A loop started before a disable ends** and doesn't restart when the object is enabled again. 🟡
- **Game rules don't wait in `await`s** in a multiplayer game: an `await` on the host is lost when the
  host leaves. Keep a deadline as a synced `TimeUntil` checked each update (topic `networking-basics`;
  `docs/CODING_STANDARDS.md` §1.6). Facepunch's host-migration page calls the
  `await GameTask.DelaySeconds( RoundEnds )` version "not fine". 🟡
- `Delay` and `DelaySeconds` count game time; `DelayRealtimeSeconds` counts wall-clock time. 🟡

## Hot reload and statics

- **Every saved `.cs` or `.razor` file recompiles and reloads live.** If only method bodies changed, the
  change is patched in place; otherwise live objects are upgraded. 🟡
- **Statics keep their running value across a hot reload,** so a changed default of a static (or of
  any field) does nothing until the editor restarts. `const` and `=> value` properties pick up the
  change. ✅ tested in a real project (SIEGE), and docs `code/advanced-topics/hotloading`
- **Statics are lost when the host leaves** (the new host never had them) and forgotten on every reload
  in a generic type (warning `SB3000`). So state the game needs lives in components, systems or
  `[Sync]`, not statics. 🟡
- **Statics also keep their value from one play session to the next** when nothing recompiled in between.
  Reset what must reset per match in code. ✅ lab run on 26.12.18
- A new field with an initialiser gets that value on objects that already exist; removing or renaming a
  type nulls every reference to it. If errors cascade after a reload, restart the editor. 🟡
- `[SkipHotload]` on a static leaves it out (for caches); Facepunch's page says use it carefully. 🟡

## The code generator, and why starting values must be constants

The generator rewrites game code before it compiles: wrappers for `[Sync]`, `[Rpc.*]`, `[ConVar]`,
`[Change]`; update hooks only for components that override `OnUpdate`, `OnFixedUpdate` or
`OnPreRender`; a `[Description]` (the inspector tooltip) from each `/// <summary>`. 🟡

- **For an auto-property of type `int`, `float`, `bool`, an enum, or `string` with a literal, the
  generator copies its starting value into a `[DefaultValue( … )]` attribute,** and attribute
  arguments must be constants. So `public float Speed { get; set; } = Tuning.Speed;` fails unless
  `Tuning.Speed` is a `const`. It applies to every such property, not only `[Property]` or `[Sync]`.
  Fix: make it a `const`, or set the value in `OnAwake`. Other types (`Vector3`, `Color`, classes) can
  start with anything. ✅ tested in a real project (SIEGE; the error text wasn't recorded)
  **Not in `OnAwake` for a `[Property]`:** saved values load before it, so it would replace what the scene or
  prefab holds. Use a `const` there. If one is already in a scene or prefab, its saved value (it may be 0) wins
  over the `const`: set that value in the same change. 🟡
- A wrong `[Sync]` or RPC shape is a hard error `SB200` to `SB206` (static, not an auto-property, an
  unknown type). 🟡
- A file named `*.Server.cs` compiles only for dedicated servers (topic `dedicated-servers`). 🟡

## Attributes worth knowing

| Attribute | Know this |
|---|---|
| `[ConCmd( "name" )]`, `[ConVar( "name" )]` | **Static only**: on an instance member they silently never register. Flags: `Saved`, `Replicated` (host sets, all see), `UserInfo`, `Server` (a command runs on the host; first parameter may be `Connection caller`), `Cheat`, `Hidden`, `GameSetting`. Dev commands keep the dev gate (`docs/CODING_STANDARDS.md` §1.4) |
| `[Change]` | Calls `On<Property>Changed( old, new )` when the value really changes; **not while loading**, so set up loaded values in `OnStart` too. Doesn't fire for `NetList` contents |
| `[Range( min, max )]` | A slider that **doesn't clamp** typed values; `Range( min, max, clamped: true )` clamps. `[Step( n )]` for the step |
| `[RequireComponent]` | On a component-typed property: found on the object, or added |
| `[Title]`, `[Icon]`, `[Group]`, `[Description]`, `[Hide]` | On a class, not inherited by subclasses |
| `[Button]` | An inspector button on a method |
| `[ShowIf( "Other", value )]`, `[HideIf]` | Show a property depending on another |

All 🟡 (`engine/Sandbox.System/Attributes`). Inspector attributes in full: docs `editor/property-attributes`.

## Built-in scripting (.csx); libraries are gone

- **Scripting** (from 26.11): `.csx` files in `Assets/` (components, startup code, functions) and
  `Game.Scripting.Run<T>( "…" )` for text at runtime. A subset of C#; errors come back at runtime, not in
  `compile_status`. Scripting is unavailable in the menu. Startup code can run again on each reload.
  The docs recommend a C# base for
  `[Sync]` and RPCs. The engine also generates wrappers for some script members (`ScriptNetworkWrappers.cs:31–67`), but
  don't assume every member works: keep the C# base unless you've tested it. 🟡
- **Which to use:** an addon can only carry behaviour as scripts (or ActionGraph), because addons can't
  ship compiled C#. A game keeps its logic in `Code/` (`docs/CODING_STANDARDS.md` §1.8); scripting is for
  text players or modders type, or formulas meant to be edited live. 🟡
- **Libraries are gone** (from 26.12.11): the engine no longer loads a `Libraries/` folder, so code
  there isn’t compiled into the game, and `compile_status` doesn't mention it (✅ lab run on 26.12.18). Library projects are unsupported and the old docs page is gone.
  Put shared code in the game's own `Code/`. 🟡
- **ActionGraph** (visual scripting): topic `editor-extending`; a game doesn't use it for logic without
  a decision record (§1.8). 🟡

## Old patterns: don't use

| Old | Now |
|---|---|
| `Console.WriteLine`, `File.*`, `HttpClient`, `Task.Run`, `Thread`, `Array.Clone()`, `System.Reflection` | The table at the top (they fail with `SB500`) |
| `[Broadcast]`, `[Authority]`, `[HostSync]` | `[Rpc.Broadcast]`, `[Rpc.Owner]`/`[Rpc.Host]`, `[Sync( SyncFlags.FromHost )]` (topic `networking-basics`). The editor doesn't rewrite your old code for you |
| `[Range( min, max, step )]` | `[Range( min, max )]` plus `[Step( step )]` (the docs' console-variables page still shows the old one) |
| `[HideInEditor]` | `[Hide]` |
| `[MakeDirty]`, `OnPropertyDirty` | `OnValidate` (topic `scene-components`) |
| `[Event( "name" )]` in game code | An interface and `Scene.RunEvent<T>(…)` (topic `scene-components`); `[Event]` is for editor code |
| Unity's `transform.position`, `Instantiate`, `void Update()` | topic `scene-components` |
| A library under `Libraries/` | the game's own `Code/` (libraries aren't loaded from 26.12.11) |

All 🟡 (`[Obsolete]` or refused at the tag).

## Traps

- **A whitelist failure looks like a compile failure:** read the `SB500` lines in `compile_status`;
  don't rewrite working logic. 🟡
- **Statics survive hot reload but not the host leaving** (above): a changed starting value of a static
  shows the old value until a restart. ✅ tested in a real project (SIEGE)
- **`[ConCmd]` or `[ConVar]` on an instance member** and **`[Range]` expecting a clamp** both compile
  with no error and don't do what you meant. 🟡
- **`compile_status` never shows the `SBOX00x` and `SB3xxx` warnings** (old attributes, host-migration risks):
  `dotnet build`, `dotnet test`, Visual Studio and Rider do
  ([testing-and-verifying](testing-and-verifying.md#the-compile-check-exactly)). `CS0618` (an obsolete API) is a normal
  C# warning and does show. 🟡
- **`Game.Random.Int( 1, 6 )` can return 6.** 🟡
- **Async in a disabled object stops:** the component's `Task` waits are cancelled on disable, not only
  on destroy. 🟡

## Small examples

A wait inside a component, safe if the object goes (docs `code/code-basics/is-valid`, lines 54 to 64). 🟡
The `Task` return type needs `using System.Threading.Tasks;` ("`using` lines", above).

```csharp
async Task ShootAfterDelay()
{
	await Task.DelaySeconds( 1.0f );   // the component's Task: cancelled if disabled or destroyed
	if ( !this.IsValid() ) return;
	Shoot();
}
```

A dev command (shape from docs `code/code-basics/console-variables`, lines 14 to 20; the gate is this
project's rule). 🟡
**API fragment.** Put this method in a class with the project's `DevMode` gate and replace `mygame` with the command prefix.
Replace `[<Tag>]` with the game log tag in your copy. Leave this library unchanged.

```csharp
[ConCmd( "mygame_status" )]
static void StatusCommand()
{
	if ( !DevMode.Allow() ) return;
	Log.Info( "[<Tag>] status: …" );
}
```

A starting value from tuning, without breaking the generator. 🟡

```csharp
public float Speed { get; set; }                     // not a [Property]; no initialiser: no [DefaultValue] copied
protected override void OnAwake() => Speed = Tuning.PlayerSpeed;
```

More: a script run with arguments (docs `code/scripting/index`, lines 30 to 40); the timer that
survives the host leaving (topic `networking-basics`).

## Read more

- Hot reload: https://sbox.game/dev/doc/code/advanced-topics/hotloading.md
- Async: https://sbox.game/dev/doc/scene/components/async.md
- Code generation: https://sbox.game/dev/doc/code/advanced-topics/code-generation.md
- The whitelist (its error id is stale): https://sbox.game/dev/doc/code/code-basics/api-whitelist.md
- Console commands and variables: https://sbox.game/dev/doc/code/code-basics/console-variables.md
- Scripting: https://sbox.game/dev/doc/code/scripting/script-files.md
- The real allow-list and its tests:
  https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Compiling/Compiler/Access/Rules and
  https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Tests/Sandbox.Test.Unit/Compiling/CodeAccess/CodeAccessCorpusTest.cs
- API: https://sbox.game/api/Sandbox.GameTask.md, https://sbox.game/api/Sandbox.TaskSource.md
