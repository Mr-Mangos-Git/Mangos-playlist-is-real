# Physics: bodies, colliders, triggers, traces, water, joints

Label: 🟡 (✅ and 🔶 where marked) | s&box 26.12.18 | Last checked: 2026-12-21 (undated sections: 2026-12-21) | Sources: the engine at the tag
(`engine/Sandbox.Engine/Scene/Components/Collider`, `Joint`, `Water`, `Scene/Scene/Scene.Trace.cs`,
`Systems/Physics`, the engine's own tests `engine/Tests/Sandbox.Test.Integration/Scene`), Facepunch's
Sandbox game (`game/addons/sandbox`), docs `physics/` (commit 9ac735b; four short pages)
API types: Sandbox.Rigidbody, Sandbox.Collider, Sandbox.BoxCollider, Sandbox.SphereCollider, Sandbox.CapsuleCollider, Sandbox.HullCollider, Sandbox.ModelCollider, Sandbox.PlaneCollider, Sandbox.Component.ITriggerListener, Sandbox.Component.ICollisionListener, Sandbox.Collision, Sandbox.CollisionStop, Sandbox.CollisionSource, Sandbox.ISceneCollisionEvents, Sandbox.IScenePhysicsEvents, Sandbox.Joint, Sandbox.FixedJoint, Sandbox.HingeJoint, Sandbox.WheelJoint, Sandbox.SceneTrace, Sandbox.SceneTraceResult, Sandbox.ModelHitboxes, Sandbox.ManualHitbox, Sandbox.Surface, Sandbox.Physics.PhysicsSettings, Sandbox.WaterBody, Sandbox.ScenePhysicsMode, Sandbox.TriggerHurt, Sandbox.Prop, Sandbox.BaseChair, Sandbox.PlayerController, Sandbox.Movement.SitMoveMode, Sandbox.Component.IPressable, Sandbox.Connection

## Contents
- What s&box offers, and which to pick
- Bodies and colliders
- Triggers and collisions
- Traces
- Layers: tags and the collision matrix
- Timing: fixed update and the physics step
- Surfaces and impact sounds
- Water, joints, 2D
- Drivers and passengers
- Multiplayer: who simulates
- Old patterns: don't use
- Traps
- Small examples
- With the editor's tools
- Read more

## What s&box offers, and which to pick

The docs' physics section is thin; most of this comes from the engine and its tests. Without this library, Claude
got triggers right for one player but traced through its own player and missed hitboxes. 🟡

| You need | Pick | Not |
|---|---|---|
| A thing pushed by forces (crate, ball, grenade) | `Rigidbody` plus colliders (same object or children) | Moving it by hand each frame |
| A moving platform, door, lift | A collider with **no** Rigidbody on an object you move: it becomes keyframed, follows its transform and pushes dynamic bodies. For a lift that carries a player, see "Custom moves and moving ground" in `input-and-player` (the advice there keeps a `Rigidbody`, with `MotionEnabled` off, and says what the engine's test shows for both kinds); for a door players open, the stock `Sandbox.Mapping.Door` ("Using things in the world", same topic) | A Rigidbody with gravity off |
| Never-moving level geometry | A collider with `Static` ticked (concave colliders and static GameObjects are static anyway) | — |
| A walking player | `PlayerController` (topic `input-and-player`) | `Rigidbody` with your own movement |
| A ragdoll | `ModelPhysics` | Rigidbodies per bone |
| A breakable prop with health | `Prop` (the model defines health and breaking) | Your own |
| A damage zone | `TriggerHurt` (host only, polls what touches it) | Your own |
| "What's in front of me?" | `Scene.Trace` | Unity's `Physics.Raycast` |
| Water | `WaterBody` | `WaterVolume` (obsolete) |
| A car | No engine vehicle component: engine seats and the Sandbox-only vehicle example are in [Drivers and passengers](#drivers-and-passengers) | Expecting a vehicle component |

## Bodies and colliders

- Each collider joins the nearest enabled `Rigidbody` above it (itself included), so "Rigidbody on the
  root, colliders on children" is one body. 🟡
- `Rigidbody` names (not Unity's): `Gravity`, `GravityScale`, `LinearDamping`, `AngularDamping`,
  `MassOverride` (used only above zero), `Mass` (read-only), `Locking` (X, Y, Z, Pitch, Yaw, Roll),
  `MotionEnabled` (false: not simulated), `StartAsleep`, `EnhancedCcd` (fast projectiles),
  `Velocity`. Forces: `ApplyForce`, `ApplyForceAt`, `ApplyTorque` (one physics step's worth),
  `ApplyImpulse`, `ApplyImpulseAt` (instant: a bullet hit), `SmoothMove` (moving a held object
  while still colliding). 🟡
- Collider components: `BoxCollider`, `SphereCollider`, `CapsuleCollider`, `HullCollider` (box, cone,
  cylinder), `ModelCollider` (the model's own physics; takes the model from a `ModelRenderer` on the
  same object), `PlaneCollider`. There's no `MeshCollider`; editor meshes (`MeshComponent`), maps and
  terrain are colliders already. 🟡

## Triggers and collisions

- Tick `IsTrigger` on a collider. Listen with **`Component.ITriggerListener`** on a component of the
  trigger's object or a child (under a Rigidbody: the Rigidbody's object). A method called
  `OnTriggerEnter` without the interface is never called. 🟡
- **Pick the `GameObject` overload** for pickups: `OnTriggerEnter( GameObject other )` fires once per
  body, even when the body has two colliders (the player has a capsule and a feet box); the exit comes
  after the last collider leaves. The `Collider` overload fires once per collider. An engine test pins
  both counts. The pickup recipe (find the player, a "collected" guard): topic `scene-components`. 🟡
- A body that starts inside a trigger still gets an enter, a few physics steps later (test). Turning
  the trigger off from inside its own enter callback is safe (test). There's no `OnTriggerStay`: poll
  `Collider.Touching` (as `TriggerHurt` does). 🟡
- Collisions: **`Component.ICollisionListener`**: `OnCollisionStart( Collision )`,
  `OnCollisionUpdate( Collision )`, `OnCollisionStop( CollisionStop )`. `Collision` has `Self`,
  `Other` (each with `GameObject`, `Collider`, `Body`, `Surface`) and `Contact` (point, `NormalSpeed`).
  **`OnCollisionUpdate` is off** until you set `Rigidbody.CollisionUpdateEventsEnabled`. 🟡
- Scene-wide hooks need no component per object: `IScenePhysicsEvents` (`PrePhysicsStep`,
  `PostPhysicsStep`, `OnOutOfBounds( Rigidbody )` for a kill floor, `OnFellAsleep`) and
  `ISceneCollisionEvents`. The docs list only the first two. 🟡
- **Two triggers hear each other:** a trigger moving on a `Rigidbody` through a still trigger set off
  `OnTriggerEnter` on both (default collision rules). So check what came in before acting on it.
  ✅ lab run on 26.12.18

## Traces

`Scene.Trace` is a builder: a shape, then filters, then `Run()` (first hit) or `RunAll()` (every hit,
nearest first). Each call returns a new value, so keep the result. 🟡

- Shapes: `Ray( from, to )`, `Ray( ray, distance )`, `Sphere( radius, from, to )`, `Box( bbox, from,
  to )`, `Capsule`, `Cylinder`, `Body`; `.Radius( r )` turns a ray into a sphere. 🟡
- Filters: `IgnoreGameObjectHierarchy( go )` (it and all its children; `IgnoreGameObject` skips only
  that one object, not its children), `WithTag`, `WithAnyTags`, `WithoutTags`, `WithCollisionRules(
  tag )` (hit what an object with that tag would hit), `IgnoreStatic`, `IgnoreDynamic`, `HitTriggers`,
  `HitTriggersOnly`, `UseHitboxes`, `UseHitPosition`. 🟡
- **Triggers are skipped by default** (test). A trace through a pickup zone or water passes through
  unless you add `HitTriggers`. 🟡
- The result: `Hit`, `StartedSolid`, `HitPosition` (the point on the surface), `EndPosition` (where the trace
  stopped), `Normal`, `Distance`, `Fraction`, `GameObject`, `Collider`, `Component`, `Surface`, `Hitbox`,
  `HasTag( tag )`. 🟡
- **Hitboxes are not colliders.** `ModelHitboxes` (from the model) or `ManualHitbox` make them; only a
  trace with `UseHitboxes()` sees them, and a hitbox hit has `Hitbox` set and `GameObject` = the
  hitbox's object. Facepunch's weapon trace uses them, so heads and limbs can be told apart. 🟡

## Layers: tags and the collision matrix

No Unity layers. A GameObject's tags are copied to its colliders; Project Settings > Collision
(`Collision.config`) gives each pair of tags a result: `Collide`, `Trigger` (touch callbacks, no
blocking) or `Ignore`; where several rules apply, the least colliding wins. Built in: `solid` collides,
`trigger` and `water` are triggers, `ladder` is ignored. No editor tool edits this file. 🟡

## Timing: fixed update and the physics step

- `OnFixedUpdate` runs 50 times a second by default (Project Settings > Physics, `Physics.config`:
  `FixedUpdateFrequency`). Inside it `Time.Delta` is the fixed step: no `fixedDeltaTime`. A slow
  frame runs up to `MaxFixedUpdates` (5) to catch up; a fast frame may run none. 🟡
- The physics step runs after every component's `OnFixedUpdate`, so forces set there act in the same
  step; it sub-steps internally (about 120 Hz), and `SubSteps` (1) multiplies that if fast things pass
  through walls. 🟡
- Things moved in fixed update, rigidbodies included, are drawn smoothly between steps by
  themselves. 🟡

## Surfaces and impact sounds

A `Surface` asset (on `Collider.Surface`) holds friction (0.8), elasticity, density, impact and scrape
sounds and impact prefabs (`BulletImpact`, `BulletImpactDecal`). A trace result's `Surface` is how a
bullet knows which spark and hole to spawn. Impact and scrape sounds play by themselves when the surface
has them: impacts over 100 units a second (rate-limited), scrapes while a body slides with friction
(no speed cutoff of their own). `RigidbodyFlags.DisableCollisionSounds` turns a body's off. 🟡

## Water, joints, 2D

- **Water:** `WaterBody` draws the surface and makes its own hidden trigger tagged `water`; it floats
  dynamic bodies (in play, not on proxies) and `PlayerController` swims in anything tagged `water`.
  `Ocean` makes it endless; otherwise `Size` and `Depth`. 🟡
- **Joints are components:** `FixedJoint` (weld), `HingeJoint`, `BallJoint`, `SliderJoint`,
  `SpringJoint`, `WheelJoint`, `UprightJoint` (keeps a body upright), `ControlJoint`, and
  `PhysicsFilter` (only stops two bodies colliding). Shared: `Body` (the other object), `EnableCollision`
  (off), `BreakForce`, `BreakTorque`, `OnBreak`. No docs page; read the engine's `Scene/Components/Joint`. 🟡
- **2D:** set `Scene.PhysicsMode` to `Physics2D` when making the scene (Box2D; it can't change once the
  physics world exists). The same `Rigidbody` and colliders work. 🟡

## Drivers and passengers

🟡 Last checked 2026-12-21 · `BaseChair.cs:26–141,192–219,235–256`, `Sit.cs:85–92`, `Connection.Input.cs:159–268`,
`Scene.Tick.cs:280–285`, `UserCommand.cs:8`. The engine has seats but no vehicle component.
`BaseChair` handles Use. The host checks the caller and vacancy, then parents the player to
`SeatPosition` or the chair. `IsOccupied` includes [seated NPCs](navigation-and-npcs.md#build-a-character-with-basenpc).
`GetOccupant()` looks for a player anywhere under the chair's object in the hierarchy, so a seat placed
under another seat counts that seat's player as its own. In `SitMoveMode`, a failed Use calls `AskToLeave`.
Fill `ExitPoints` or the exit defaults to the seat. Facing ranks the points, without a clearance test.
Press and release in general: [Using things in the world](input-and-player.md#using-things-in-the-world).
Clients send their input to the host at the network update rate, and the host reads any
`Connection`'s input with its `Down( action )`, `Pressed`, `Released` and `GetAnalog( analog )`
([Reading client input on the host](networking-basics.md#reading-client-input-on-the-host)).

🔶 Put each seat on its own child object, never on the vehicle's root. Let seat occupancy, not the Use
press, decide who drives. On the host, in `OnFixedUpdate`, read held controls (`Down`, `GetAnalog`)
from the occupant's `Network.Owner` (`Connection.Host` if unowned, as in `BaseChair.cs:93`; on the host,
that reads the host's own input, so not for a bot, whose controls come from your own code).
Read nothing if `GetOccupant()` is null. For one-shot presses see **Input and forces** in [Traps](#traps).
Push a networked body the host owns or nobody owns (`ApplyForceAt`, `Rigidbody.cs:802`).
A steering RPC of your own needs an `Rpc.Caller` check. Check exit clearance yourself. Watch for: with
one client driving and another riding, only the driver's input moves the body, held controls stop on
exit, and no exit point puts a player in a wall.
🟡 **Sandbox-only** · Last checked 2026-12-21 · `FourWheelVehicle.cs:200–218,271–287`,
`ControlSystem.cs:89–126`, `ClientInput.cs:33–44,94`. In this example,
a driver needs a network owner. Some bindings can use the creator’s input instead, even with an empty seat.
Check the binding’s source before assuming the driver controls it.

## Multiplayer: who simulates

The owner simulates a networked (`NetworkMode` Object) body; other machines follow its synced transform
and velocity. A force or impulse on a proxy is undone by the owner's state, so push bodies where they're
simulated (the host for host-owned props). Bodies on objects that aren't networked are simulated on
every machine and can drift apart. Triggers and collision callbacks run on every machine: topic
`networking-basics`. 🟡

## Old patterns: don't use

| Old | Now | Engine message |
|---|---|---|
| `WaterVolume` | `WaterBody` | "Use WaterBody, which draws the water and gives it buoyancy, drag, swimming and waves." |
| `Scene.FixedUpdateFrequency`, `Scene.PhysicsSubSteps` | Project Settings > Physics | "Moved to Sandbox.ProjectSettings.PhysicsSettings" |
| `SceneTraceResult.Tags` | `HasTag( tag )` | "Use HasTag instead." |
| `PhysicsBody.GetGameObject()` | `.GameObject` | "Use GameObject property" |
| `Collider.KeyframeBody` | Move the GameObject | "We no longer offer a way to get the KeyframeBody." |
| `PhysicsWorld.PositionIterations`, `VelocityIterations` | Nothing: they do nothing | — |
| Unity: `OnCollisionEnter`, `OnTriggerStay`, `velocity`, `AddForce`, `isKinematic`, `useGravity`, `constraints`, layers, `Physics.Raycast` | `OnCollisionStart`, `Touching`, `Velocity`, `ApplyForce`, `MotionEnabled = false`, `Gravity`, `Locking`, tags, `Scene.Trace` | — |

## Traps

- **A trace hits the shooter.** It starts inside the player's own capsule: always
  `IgnoreGameObjectHierarchy( playerRoot )`, the object above the colliders, not the weapon if the
  weapon isn't under it. Facepunch's bullet trace also drops `trigger` and `playerclip`. 🟡
- **With a `Radius`, `EndPosition` isn't on the surface:** it's where the sphere's centre stopped. Place
  sparks and marks at `HitPosition`. ✅ lab run on 26.12.18, against a box collider. A sphere sent straight at the
  box's middle even said `StartedSolid`, with `Distance` 0 and its own start as `EndPosition` (not explained);
  `HitPosition` was right there too. The engine's comment says to ask for it with `UseHitPosition()`
  (`Scene.Trace.cs:839`), so do; the box gave it without asking too, and hitboxes weren't tried. 🟡
- **`tr.GameObject` is the body's object** (a crate's root with its Rigidbody), not the child collider's
  (`tr.Collider.GameObject`). Find health with `tr.GameObject.GetComponentInParent<...>()`; don't loop
  over `tr.GameObject.Root`, which can be a whole level. 🟡
- **Fast bodies hurt by default:** `EnableImpactDamage` is on and above `MinImpactDamageSpeed` (500) a
  hit calls `OnDamage` on any `IDamageable` it touches, so a thrown crate can hurt a player. 🟡
- **`FindMode.InAncestors` alone** (the docs' trigger example) also matches disabled components and
  skips the object itself; `GetComponentInParent<T>()` is enabled-only and includes it. 🟡
- **Setting `WorldPosition` on a body teleports it,** through walls, keeping its velocity: use
  `Velocity`, forces or `SmoothMove` for motion that collides. 🟡
- **Input and forces:** key and mouse presses count once per fixed step, but a gamepad's input changes per frame,
  so in fixed update a pad press can count twice or be missed: read pad presses in `OnUpdate`
  ([input-and-player](input-and-player.md#traps)). Apply forces in `OnFixedUpdate` (a force in `OnUpdate` pushes
  harder at high frame rates). 🟡 2026-12-21 (`Scene.Tick.cs:411–412`, `Input.cs:130–133`)
- A static GameObject's collider stays where it was; a `PlaneCollider` or other concave shape can never
  fall, Rigidbody or not. 🟡
- **Physics objects belong to the main thread** (from 26.12.11): creating bodies, adding shapes, setting a
  `PhysicsBody`'s position or removing a joint inside `GameTask.RunInThreadAsync` throws "... must be
  called on the main thread!". Component callbacks are on the main thread already. 🟡
- `scene_trace` (the editor tool) is a plain ray: no ignore, tags, triggers or hitboxes. It can find a
  floor, not test a weapon's trace. 🟡

## Small examples

A weapon trace by hand: Facepunch's own (engine `Scene/Components/Game/Weapon/BaseCombatWeapon.Shooting.cs`,
lines 34 to 39). The engine's weapon components already do this; see `weapons-and-inventory` before
writing your own. 🟡

```csharp
var tr = Scene.Trace.Ray( ray, distance )
	.IgnoreGameObjectHierarchy( shooterRoot )
	.WithoutTags( "trigger", "playerclip" )
	.Radius( radius )
	.UseHitboxes()
	.Run();
```

A zone that acts on what's inside each step, on the host (shape of engine `TriggerHurt.cs`, lines 37 to
45). 🟡

```csharp
public sealed class UpdraftZone : Component
{
	[Property] public Collider Zone { get; set; }   // a collider with IsTrigger ticked

	protected override void OnFixedUpdate()
	{
		if ( !Networking.IsHost || !Zone.IsValid() ) return;
		foreach ( var body in Zone.Touching.Select( x => x.GetComponentInParent<Rigidbody>() ).Where( x => x.IsValid() ).Distinct() )
			body.ApplyForce( Vector3.Up * 500f * body.Mass );
	}
}
```

A trace that hits what a bullet-tagged object would hit (docs `physics/tracing`, line 32). 🟡

```csharp
var tr = Scene.Trace.Ray( startPos, endPos ).WithCollisionRules( "bullet" ).Run();
```

## With the editor's tools

`spawn_model` adds only a `ModelRenderer`: add `BoxCollider` or `ModelCollider` with `add_component`,
or make the object with `create_game_object` and `components: "ModelRenderer,BoxCollider"`.
`set_component` sets `IsTrigger` and sizes; `get_component_type Rigidbody` lists the properties your
installed s&box has. Physics only runs after `play_start`; a trigger firing is checked through the log
(`Log.Info` in the callback, then the console tools). 🟡

## Read more

- Triggers (the best page): https://sbox.game/dev/doc/physics/triggers.md
- Traces: https://sbox.game/dev/doc/physics/tracing.md; the whole builder:
  https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Engine/Scene/Scene/Scene.Trace.cs
- Listener interfaces: https://sbox.game/dev/doc/scene/components/component-interfaces.md
- Bodies and colliders: https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Engine/Scene/Components/Collider
- The engine's tests say the behaviour in words:
  https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Tests/Sandbox.Test.Integration/Scene/GameObjects/CollisionEvents.cs
  and https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Tests/Sandbox.Test.Integration/Scene/Trace/SceneTraceTest.cs
- Water: https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Engine/Scene/Components/Water
- Sandbox-only vehicle example: https://github.com/Facepunch/sbox-public/tree/26.12.18/game/addons/sandbox/Code/Vehicles
