# Performance

Label: 🟡 sourced (✅ and 🔶 where marked) | s&box 26.12.18 | Last checked: 2026-12-22 | Sources: the engine's dev tools, profiler, animation, navigation and renderer code at the tag, `game/addons/benchmark`
API types: Sandbox.Diagnostics.ProfileScope, Sandbox.SkinnedModelRenderer, Sandbox.ModelRenderer, Sandbox.NavMeshAgent, Sandbox.Navigation.NavMesh, Sandbox.GameObjectSystem, Sandbox.Scene, Sandbox.GameObject, Sandbox.Utility.Parallel, Sandbox.SceneModelInstances, Sandbox.Light, Sandbox.ParticleEffect, Sandbox.Rigidbody, Sandbox.Sound

Mostly read in Facepunch's code; what we measured ourselves is marked ✅. A number below says where to
look, not what your game will do: measure first.

## Contents
- What s&box offers, and which to pick
- Find the slow part
- Name your own code
- Many characters
- Many objects, lights and particles
- Traps
- Small examples
- Read more

## What s&box offers, and which to pick

The `perf_` and `profiler_` names are editor tools, called through `call_tool` (topic `agent-tools`).

| Need | Pick |
|---|---|
| What limits the frame | `perf_overview`: the last ~2 seconds, with advice |
| Time by group (Update, NavMesh, Animation, Physics, UI, Render) | `perf_cpu` |
| Which code | `profiler_capture`, then `profiler_frames` (slowest first), then `profiler_call_tree` with a frame's `SpanIndex` |
| A stutter every few seconds | The same, with `seconds: 10` (a capture is 1 second unless told): its `GcPauses` say if it was garbage. A rarer one: `profiler_start`, then `profiler_stop` (its `Warnings` say if it filled up first) |
| What makes garbage | `perf_memory` with `allocationSeconds`: the types. A capture's `AllocationsByScope`: the code |
| The graphics card | `perf_gpu`: its `Tree`, not its short list (step 3 below) |
| A slow HUD | `perf_ui` for layout and drawing. It leaves out rebuilds: look in a capture for `<YourPanel>.BuildRenderTree`. One on every frame usually means `BuildHash` changes, or code calls `StateHasChanged()`, every frame (topic `ui-razor`) |
| Which RPCs and synced values cost most | `perf_network` with `seconds: 10` (without it, no list) |
| The same numbers for the person | F11 (the dev tools), or `cl_showfps 3` on screen |
| One loop over many units, not an `OnUpdate` in each | `GameObjectSystem` with `Listen` (topic `scene-components`) |
| Thousands of props placed in the scene that never move or break | Tick the object's own **Static** (below), then **Scene > Scene Compiler**, which merges them (topic `level-building`) |
| Many still copies made by code, only to look at | `SceneModelInstances`: one object, many positions. Opaque models without a skeleton only, no collision |
| Grass and debris | The clutter system (topic `level-building`, "Terrain and clutter") |

## Find the slow part

1. **Run the slow scene** at its busiest and call `perf_overview`. It names a limiter: the frame cap,
   VSync, the GPU, or (all the rest) the CPU.
2. **CPU:** `profiler_capture`, twice (the first also registers the scopes), then down the tree. Times
   include waiting. Scopes sit inside each other, so don't add them up.
3. **GPU:** `perf_gpu`. Its list `LeafPasses` (and `GpuPasses` in `perf_overview`) can leave out the biggest pass: in the
   lab it added up to 0.45 of 2.26 ms, and `Opaque Forward`, 0.62 ms, was only in `Tree`. ✅ lab run on 26.12.18. Rows of
   `Tree` contain each other: fix the deepest one that still has the time. For weak cards read it even when the limiter says CPU,
   with **Graphics Quality** in the scene view's toolbar on Low. It changes the person's own setting: put
   it back. Low already turns off post-processing, volumetric fog and anti-aliasing.
4. **Change one thing, capture again on the same scene,** and compare with `profiler_compare`. The same
   scene means: seeded random numbers, the same camera path, and bodies already asleep. The editor keeps the last
   four captures at most, fewer when they're large. 🟡

What the scopes in a capture tell you:

| Scope | It is |
|---|---|
| `<YourComponent>.Update`, `.FixedUpdate`, `.PreRender` | Your component's own code |
| `System.<YourSystem>.<name>` | A `GameObjectSystem` callback |
| `System.SceneAnimationSystem.UpdateAnimation` | Animating every character |
| `Navigation.SimulateAgents` | All agents steering, **and** the routes `MoveTo` asked for |
| `Navigation.GroundAgentsAndWait` | The sphere traces that keep agents on the ground |
| `Navigation.CalculatePath` | Only routes your own code asked for with `CalculatePath` |

## Name your own code

Every component's `OnUpdate`, `OnFixedUpdate` and `OnPreRender` already has a scope, so wrapping a whole
one adds nothing. Name the parts inside: a `static readonly ProfileScope` with `using var _ = Scope.Start();`
for code that runs often, or `using ( ProfileScope.Open( "name" ) )` once. It's in `Sandbox.Diagnostics`.
It costs almost nothing when nobody records, so it can stay in. End it on the thread that started it, and
never across an `await`.

## Many characters

Start with the one your capture names:

- **Your own thinking.** Choosing a target, traces and `GetAll` in every unit on every frame: do it a
  few times a second, a slice of the units at a time (small example, below).
- **Routes.** While an agent is moving, `MoveTo` plans again only once the target has moved more than a
  quarter of a navmesh cell. One that has arrived or can't get there plans again on **every** call, even
  if nothing moved. Call it a few times a second, not every step.
- **Animation.** The engine animates on several threads, but visits every enabled `SkinnedModelRenderer`,
  however far away or off screen.
  - **`UseAnimGraph = false` with one looping `Sequence`** is the big saving, for characters that only
    walk or idle: aiming and looking come from the graph. ✅ our own test (s&box 26.12.01, the
    Citizen, one PC): animating 1,000 took 7 to 8 ms, not 20. ✅ lab run on 26.12.18: 100 undressed Humans took
    0.6 ms, not 1.3. Neither setting is synced, so set both on every machine, and `Sequence.Name` again when it
    stops or starts.
  - `LowDetailAnimation` skips the bones a skeleton marks as high detail. The shipped Human's skeleton
    marks none, and the same test measured no difference on the Citizen.
  - 🔶 Turning the renderer off where nobody can see it saves the rest.
- **Hundreds on screen at once:** in the same test the PC held 80 fps with 250 characters with the graph on,
  500 with the graph and shadows off, and 2,000 to 10,000 copies of a simple still model drawn with
  `CommandList.DrawModelInstanced`. ✅ our own test (26.12.01). You move the copies by
  their transforms; legs that walk need your own shader 🔶 (not tried).
- **Clothing.** A bone-merged piece with its own animations, anim graph or physics bones, or with bones or
  morphs the body lacks, costs an update of its own. Give a crowd fewer pieces.
- **Ground traces.** Each `NavMeshAgent` runs two sphere traces every 2 to 4 ticks, also standing still.
  Disable agents that have stopped for good.
- **Shadows.** `RenderType = ModelRenderer.ShadowRenderType.Off` on small or far characters.

**Slow frames feed themselves:** fixed updates run at 50 a second and catch up with as many as 5 in one
frame, and agents steer inside them. At 20 fps, fixed-update work runs two or three times per drawn frame.
So thin out fixed-update work first: fewer units each step. Movement, forces and rules stay there.

## Many objects, lights and particles

- **Static** on things that never move helps shadows, physics, the navmesh and the Scene Compiler, which
  skips anything without it. It's the box beside the object's name in the inspector, and children follow
  their parent. A `Prop` has an **Is Static** of its own: a prop with physics needs both, or its Rigidbody
  keeps it out. No editor tool has an argument for the object's box: the person ticks it. Copies of one
  model are drawn together (instancing) with or without it.
- **`Scene.GetAll<T>()`** uses an index, so it's quick, but allocates on each call: `Clear()` a list you
  keep and pass it to `Scene.GetAll( list )`. `GetAll<Component>()` is the slow case: it walks everything.
- **Still models with no levels of detail** get them made by the renderer. Characters and models built in
  code don't.
- **Lights cast shadows by default:** turn `Shadows` off on every light that doesn't need them.
  Swaying plants are redrawn into each shadow map on every frame.
- **Particles** run on the CPU. Each `ParticleEffect` allows 1,000 (`MaxParticles`): lower it on effects that
  play often.
- **Resting physics:** `Rigidbody.StartAsleep` for piles placed in the scene.
- **A hitch the first time something appears:** load it early, with `Sound.Preload( eventName )` or
  `Model.LoadAsync( path )`, and keep the model it returns in a field, or it can be unloaded again. 🔶
  (What was measured: the first `Model.Load` of a small prop took 3 to 4 ms, the second nothing. ✅ lab run on 26.12.18)
- **Other threads:** `Sandbox.Utility.Parallel` for work that only computes, `NavMesh.CalculatePathAsync`
  for a route. Making or destroying a GameObject there fails (topic `csharp-in-sbox`).

## Traps

- **The editor isn't the game.** Its numbers include the editor, and code compiled there can be a Debug
  build, while published games are always built optimised. Compare editor with editor. 🔶 Check the final
  number in a published or exported build.
- **A window in the background is capped** by `fps_max_inactive`: click the game before reading its frame
  rate.
- **A reading under the wrong conditions looks like any other.** 🔶 Have a measuring command print, with each
  result, what it depends on (the view, whether the game's window is in front, the frame limit, the build),
  and give no number when one is wrong. Keep them the same on both sides of a comparison. (A real project
  (SIEGE) read numbers in the wrong view, and compared a window held to a frame limit with one that wasn't.)
  Last checked 2026-12-26.
- **Unity's names aren't here:** for `Profiler.BeginSample` use `ProfileScope`; there's no `LODGroup`
  component (levels of detail are made in the model, in ModelDoc).
- **No object pool is built in** 🔶 (we found none that a game can use). Write a small one only when a
  capture shows spawning is the cost.

## Small examples

Enemies think in turns, under a name the profiler shows. `Enemy` and its `Think()` are your own.
✅ lab run on 26.12.18: 100 enemies (16 traces a thought) thought 5 times a second each, and `Enemy.Think` took 0.1 ms a
step, against 1.0 ms when all of them thought every time.

The scope starts **after** `Scene.GetAll`. At a stable count and order, each step makes one
tenth as many decisions. At 50 steps/s an enemy can wait about 200 ms between decisions.
Measure the full frame including enumeration and compare response time, movement and missed
reactions at matched quality. Test spawning and despawning too. If the list reorders, an
index can be skipped or visited twice across slices. Track each enemy's longest wait.
Keep the workload, hardware, repetitions and raw captures as in [Measure it](networking-at-scale.md#measure-it).

```csharp
using Sandbox.Diagnostics;

public sealed class EnemySystem : GameObjectSystem<EnemySystem>
{
	const int Slices = 10;    // at 50 fixed updates a second, each enemy thinks 5 times a second
	static readonly ProfileScope ThinkScope = new( "Enemy.Think" );
	readonly List<Enemy> _enemies = new();
	int _slice;

	public EnemySystem( Scene scene ) : base( scene )
	{
		Listen( Stage.StartFixedUpdate, 0, Think, "Think" );
	}

	void Think()
	{
		if ( Scene.IsEditor || !Networking.IsHost ) return;    // systems also run in the open editor scene
		_enemies.Clear();
		Scene.GetAll( _enemies );

		using var _ = ThinkScope.Start();
		for ( var i = _slice; i < _enemies.Count; i += Slices )
			_enemies[i].Think();
		_slice = (_slice + 1) % Slices;
	}
}
```

## Read more

- Engine at the tag: [dev tools](https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Engine/Systems/DevTools), [ProfileScope](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.System/Diagnostics/ProfileScope.cs), [SceneModelInstances](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Engine/Systems/SceneSystem/SceneModelInstances.cs)
- [Facepunch's benchmark game](https://github.com/Facepunch/sbox-public/tree/26.12.18/game/addons/benchmark): scenes that stress one thing each
- [GPU instancing](https://sbox.game/dev/doc/rendering/shaders/gpu-instancing.md), for your own shaders
- Big maps: [level-building](level-building.md#big-maps). Network traffic: [networking-at-scale](networking-at-scale.md)
