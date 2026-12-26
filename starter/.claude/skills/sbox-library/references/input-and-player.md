# Input and the player: actions, PlayerController, camera, body and clothing

Label: 🟡 sourced (✅ where marked, 🔶 draft) | s&box 26.12.18 | Last checked: 2026-12-21 (undated parts 2026-12-21) | Sources: the engine at the tag
(`engine/Sandbox.Engine/Scene/Components/Game/PlayerController`, `Dresser.cs`, `Systems/Input`),
template `game/templates/game.playercontroller`, Facepunch's Sandbox game (`game/addons/sandbox`),
docs `gameplay/input/`, `scene/components/reference/player-controller.md` (commit 9ac735b)
API types: Sandbox.PlayerController, Sandbox.PlayerController.IEvents, Sandbox.Movement.MoveMode, Sandbox.Movement.MoveModeWalk, Sandbox.Dresser, Sandbox.ClothingContainer, Sandbox.Input, Sandbox.InputGlyphSize, Sandbox.HapticEffect, Sandbox.CameraComponent, Sandbox.ICameraModifier, Sandbox.SkinnedModelRenderer, Sandbox.NetworkHelper, Sandbox.CharacterController, Sandbox.Component.IPressable, Sandbox.Mapping.Button, Sandbox.Mapping.Door, Sandbox.Mouse, Sandbox.MouseVisibility, Sandbox.Rect, Sandbox.Frustum, Sandbox.SceneTrace, Sandbox.SceneTraceResult, Sandbox.ModelRenderer, Sandbox.Rigidbody, Sandbox.Input.PlayerIndex, Sandbox.NavMeshAgent, Sandbox.MeshComponent, Sandbox.Component.ITintable

## Contents
- What s&box offers, and which to pick
- PlayerController: the settings by their real names
- The body: Human, Dresser, animation
- Input: actions, gamepads, glyphs, rebinding
- A fixed or overhead camera and clicks in the world
- Using things in the world
- Selecting a group and giving an order
- Fading things that hide the player
- Custom moves and moving ground
- Local players on one PC
- Multiplayer: what only the owner runs
- Checking and correcting owner movement
- Old patterns: don't use
- Traps
- Small examples
- With the editor's tools
- Read more

## What s&box offers, and which to pick

| You need | Pick | Not |
|---|---|---|
| A player that walks, runs, jumps, crouches, swims, climbs ladders, with a camera and animated body | The engine's **`PlayerController`** component: no movement code | Hand-written movement; `CharacterController` (a bare mover: no input, camera or animation; it only moves when you call `Move()`) |
| Your own controls (top-down, AI) on the same body | `PlayerController` with `UseInputControls = false` and `UseLookControls = false`, then set `WishVelocity` and `EyeAngles` in `OnFixedUpdate` | Replacing the controller |
| [Drivers and passengers](physics.md#drivers-and-passengers) | 🟡 The seat handles the body and sets player movement to zero (`Sit.cs:41–47,63–68`, 2026-12-21) | Steering with `WishVelocity` |
| The player's body | `CreateBodyRenderer()` (inspector button): a child `Body` with the Human, `models/citizen_human/human.vmdl` | The Citizen model |
| Clothes and the player's own avatar | A **`Dresser`** on the body; in multiplayer `Source = OwnerConnection`, and the player cloned switched off ([The body](#the-body-human-dresser-animation)) | `ClothingContainer.Apply` (obsolete) |
| Health, damage, death, respawn | Your own component beside the controller (it has none): host-decided health in `networking-basics`, [death and respawn](game-loop-and-saving.md#death-watching-and-respawn), [healing and armour](weapons-and-inventory.md#healing-armour-and-brief-protection) | Looking for them on `PlayerController` |
| One player per connection | A **prefab**, spawned by a few lines of your own ([example](networking-basics.md#small-examples)), or by `NetworkHelper.PlayerPrefab` if players don't wear their own clothes (`NetworkSpawn` sets its Network Mode) | A player placed in the scene |
| Reading buttons | Input **actions** (`Input.Down( "jump" )`) | Raw keys (`Input.Keyboard.Down( "W" )`) except for a rebind screen |

Input (`UseInputControls`), Camera (`UseCameraControls`), Animator (`UseAnimatorControls`) and Look (`UseLookControls`,
which also runs Use) start on. Stock look and Use need both Input and Look. The controller makes a capsule and feet box on a child called `Colliders`.
See `physics` for what that means for triggers and traces. 🟡

## PlayerController: the settings by their real names

All are `[Property]` on `PlayerController` unless marked. Defaults from `PlayerController.Input.cs`,
`.Camera.cs`, `.Animation.cs` and `Modes/Walk.cs`. 🟡

| Want | Setting (default) |
|---|---|
| Speeds | `WalkSpeed` (110), `RunSpeed` (320), `DuckedSpeed` (70), `JumpSpeed` |
| Run | `AltMoveButton` ("run", Shift); `RunByDefault` makes holding it walk |
| **Crouch** | Already on: `DuckButton` ("duck", Ctrl, pad B); empty turns it off. `DuckDuration` (0.4 s), `UnduckDuration` (0.2 s), `DuckedHeight` (36; standing `BodyHeight` 72). 🟡 `UpdateDucking( bool )` changes posture at once if space allows. Read `IsDucking` for the result. To keep the crouch, turn off stock input or clear `DuckButton`. Otherwise the stock duck input undoes it (2026-12-21, `PlayerController.DefaultControls.cs:25,100–105`, `PlayerController.Input.cs:186,198–208,236–237`). The timed version is internal. |
| Jump | The "jump" action; `HoldToJump`; `CoyoteTime` (0). From code with stock input off (2026-12-21, `PlayerController.Input.cs:69,126–151`, `PlayerController.cs:253–258`, `.Ground.cs:38,62,72–75,211–214`, `MovementMath.cs:48–50`): if `IsOnGround`, call `Jump( Vector3.Up * JumpSpeed )` in a 3D scene, then `OnJumped()` for the animation (the controller's own `UpDirection` is internal, `PlayerController.cs:102`: game code can't use it; in a 2D scene it is `Vector2.Up`). This skips walking's jump rules (momentum, bunny-hop limit) and `IEvents.OnJumped`; post that yourself with `PlayerController.IEvents.PostToGameObject` (`Scene.Event.cs:127`) if game code listens for it. 🟡 Only the stock jump uses `HoldToJump` and `CoyoteTime`. For your own grace window read `TimeSinceGrounded`, and allow one grace jump per time off the ground (set your own flag while `IsOnGround` and clear it when you jump, as the stock jump does): `Jump()` leaves the ground at once, so the timer alone lets a second press jump again |
| Sprint-jump boost | `EnableJumpBoost`; its size `JumpBoost` (0.1 of `RunSpeed`) has no `[Property]`: code only |
| Air strafing, bunny hopping, friction, step height | On the **`MoveModeWalk`** component the controller adds beside itself, not on the controller: `EnableAirStrafing`, `AirAcceleration`, `EnableBunnyHopping`, `Friction`, `StepUpHeight` (18) |
| Look | `LookSensitivity` (1: extra, the player's own preference is already applied), `PitchClamp` (90) |
| **First person** | `ThirdPerson` **defaults to true**: set it false. `ToggleCameraModeButton` ("view", C) flips it in play |
| Seeing your own body in first person | `HideBodyInFirstPerson` (true); with it false, `ShowArmsInFirstPerson`, `UseFirstPersonAnimation`, `CastShadowsInFirstPerson` |
| Air control | `AirFriction` (0, in the Physics group: keeps momentum in the air) |
| Third-person camera | `CameraOffset`, `EyeDistanceFromTop` (8), `CameraCollisionIgnore` |
| Field of view | `UseFovFromPreferences` (true: the player's FOV setting) |
| Pressing things | `EnablePressing`, `UseButton` ("use", E), `ReachLength` (130). See Using things in the world |

React to the controller from a sibling component with `PlayerController.IEvents`: `OnEyeAngles( ref Angles )`
(change or cancel look), `OnJumped`, `OnLanded`, `StartPressing`, `PreInput`. Shape the camera on top of the
player's view with `ICameraModifier` (the player's view is order 0; vehicles about 100, held weapons about 200). 🟡

## The body: Human, Dresser, animation

- **`CreateBodyRenderer()`** makes a child `Body` with a `SkinnedModelRenderer` and the Human. It adds no
  `Dresser`: add one. The button only shows while the controller's `Renderer` is empty. 🟡
- **`Dresser`** puts skin and clothes on the body. Put it on the `Body` object (or its parent): it finds the
  `SkinnedModelRenderer` on its own object or below. `Source`: `Manual` (default; pick clothes in the inspector),
  `LocalUser` (this machine's avatar), `OwnerConnection` (the avatar of the object's owner: right for a networked
  player; the Sandbox-only player prefab uses it). From code: `Apply()`, `Apply( container )`, `Clear()`,
  `Randomize()`. `WorkshopItems` takes Workshop item ids as well as clothing package idents (from 26.12.11). A
  `Dresser` added in code dresses when it wakes: give it `BodyTarget` before that, or call `Apply()` after. 🟡
- **Clothes the other players can see:** in the prefab, set the `Dresser`'s `BodyTarget` to the body's
  `SkinnedModelRenderer` (with the tools: in the scene, before you make the prefab: [agent-tools](agent-tools.md#traps); in
  a prefab that exists: [in its file](scene-components.md#making-and-removing-things)).
  A copy made switched off doesn't find it by itself, and stays bare on the host. 🟡 (`Dresser.cs:309–317,379–391`)
  Then clone the player switched off and call `NetworkSpawn( connection )`. With a host and a client on one PC (so one
  avatar, its clothes already loaded), both bodies then wore all their clothes in both windows. Cloned switched on, the
  client's body was dressed only in the client's window, and the host's in neither. ✅ lab run on 26.12.18. Why: a
  `Dresser` dresses once, when it wakes, and there was no owner yet. `NetworkHelper` clones switched on
  (`NetworkHelper.cs:62–63`). 🟡
  - **Clothes the host has to download first** go on after the spawn and aren't sent, so the other players already there
    don't see them. Two windows on one PC may not show this. On the host, `await dresser.Apply();` and then
    `player.Network.Refresh();` sends them, as Facepunch's Sandbox does after a load. The refresh also undoes what the
    player's own machine changed, such as a HUD it switched on:
    [what to do](networking-basics.md#what-sbox-offers-and-which-to-pick). 🔶 (`Player.cs:754–758`; not run)
  - **After the host leaves, the new host's own body wears everything twice.** ✅ lab run on 26.12.18. In
    `Component.INetworkListener.OnBecameHost`, call `Apply()` on the `Dresser` of its own body only
    (`Network.IsOwner`): it takes all clothes off, then puts one set on. 🔶 (read; not run in the editor)
- **Animation:** the controller animates the body itself. With an AnimGraph 2 graph on the renderer it sets
  parameters such as `move_groundspeed`, `move_x/y/z`, `b_grounded`, `duck` (0 standing, 1 crouch, 2 low crouch),
  `b_jump`, `aim_body`, `aim_head`, `aim_eyes`, `holdtype` (docs `animation/animgraph/parameters-and-code`, "Using
  PlayerController"). Your own graph declares only the ones it uses. Authoring graphs: topic `animgraph`. 🟡
- **Citizen is no longer the default**, not removed: `models/citizen/citizen.vmdl` and `CitizenNpcAnimator`
  still ship, and the docs say old games keep the asset. Use the Human for anything new. 🟡
- **The scene needs a camera:** the controller drives the scene's main `CameraComponent`; it doesn't make
  one. The templates' scenes have one; check with `find_game_objects`. Where players appear: `SpawnPoint`
  objects, used by `NetworkHelper` (topic `networking-basics`); a spawner of your own picks the place itself. 🟡

## Input: actions, gamepads, glyphs, rebinding

- **Actions** live in Project Settings > Input (`ProjectSettings/Input.config`). A project with none gets
  the engine's defaults: Forward, Backward, Left, Right (WASD), Jump (Space, pad A), Run (Shift), Walk
  (Alt), Duck (Ctrl, pad B), Attack1, Attack2, Reload (R), Use (E), Slot0 to Slot9, SlotPrev, SlotNext,
  View (C), Voice, Drop, Flashlight (F), Score (Tab), Menu (Q), Chat (Enter). Add yours there; there's no
  code registration. Names aren't case-sensitive. 🟡
- `Input.Down`, `Pressed`, `Released` for buttons; `Input.AnalogMove` (WASD or left stick) and
  `Input.AnalogLook` (mouse or right stick, **already scaled** by the player's sensitivity: don't scale it
  again). Where to read presses: Traps. 🟡
- **Gamepads:** `Input.UsingController` (the last button was a pad's), `Input.GetAnalog( InputAnalog.LeftStickX )`,
  rumble with `Input.TriggerHaptics( ... )` or a `HapticEffect` preset, `Input.StopAllHaptics()`. 🟡
- **Button icons:** `Input.GetGlyph( "jump", InputGlyphSize.Medium, true )` gives a `Texture` for the
  current binding. Read it each frame to follow device changes. Unbound actions can show the unknown icon. 🟡
- **A rebind screen:** `Input.Keyboard.Capture( buttons => ... )` (from 26.11.24) takes the next key or mouse
  combination; Escape and the function keys can't be captured; `Input.Keyboard.CancelCapture()` backs out. 🟡
- **Function keys:** a game can't read F1 to F12 as key presses. s&box keeps them for itself and its
  editor. Pick another key. 🟡 (`InputContext.cs:341–343,426–438`, `InputRouter.Input.cs:288–302`;
  checked 2026-12-22)
- **Escape** opens the pause menu. To use it yourself, check `Input.EscapePressed` and set it back to
  false; then your own menu must reach the settings. 🟡
- **Steam Input:** the news says it arrived; there's no docs page and nothing to call in the engine
  beyond the glyphs. Leave it alone until tested. 🔶

## A fixed or overhead camera and clicks in the world
🟡 Last checked 2026-12-21 · `CustomTopDownController.cs:9–23`, `top_down_example.scene:222–225`,
`CameraComponent.cs:117–123,760–765,831–849`, `InputContext.cs:355–361`, `GameObject.GetComponent.cs:50`; others in notes. The template's top-down
scene turns the player with `EyeAngles` in `OnFixedUpdate` and, in `OnPreRender`, puts the camera at the player plus
a fixed offset with `WorldRotation = new Angles( 75, 0, 0 )`. It turns off `UseCameraControls` and
`UseInputControls`. This stops automatic look and Use. A move mode of your own can still change the view through `ModifyCamera` (`PlayerController.Camera.cs:86–90`).
`Orthographic` gives parallel projection; `OrthographicHeight` zooms. `ScreenToWorld` only reaches the
near plane. A mouse press on a panel with `pointer-events: all` doesn't reach your actions; its release does.

🔶 On the local player, set `Mouse.Visibility = MouseVisibility.Visible`. Ignore clicks outside `cam.ScreenRect`, and
act on a release only after its press. Use `var ray = cam.ScreenPixelToRay( Mouse.Position - cam.ScreenRect.TopLeft );`
then `var hit = Scene.Trace.Ray( ray, distance ).IgnoreGameObjectHierarchy( player ).Run();` with your camera `cam`,
player GameObject `player` and chosen range. Filter for the surfaces you want. If `hit.Hit`, the clicked object is
`hit.Collider?.GameObject ?? hit.GameObject` (`GameObject` alone is the physics body's). A collider can sit on a
child: find your own component on it with `GetComponentInParent<T>()` (the object, then its parents). To face the
point on a Z-up floor, take `(hit.EndPosition - player.WorldPosition).WithZ( 0 )` and, if nonzero, set `EyeAngles`
from its `EulerAngles`. A standing body turns only once it is more than `RotationAngleLimit` (45°) off that aim; 0 makes
it face the point always (`Modes/MoveMode.Animation.cs:173–200`, `PlayerController.Animation.cs:69`; read 2026-12-22,
not run 🔶). Move with `WishVelocity` (Small examples); jump and duck: the Jump and Crouch rows.

## Using things in the world
🟡 Last checked 2026-12-21 · `IPressable.cs:6–66`, `PlayerController.Pressing.cs:23–180,276–298`,
`PlayerController.DefaultControls.cs:50–71`, `Door.cs:290–303,370`, `Button.cs:162–165,232–233`; others in notes.
Use `Sandbox.Mapping.Door` or `Sandbox.Mapping.Button`, or implement `Component.IPressable` on the hit object or a
parent. Return a prompt from `GetTooltip`; draw the controller's `Tooltips`. A false `CanPress` disables the prompt
and skips that target. Keep one `IPressable` per object: the press goes to the object's first one, not always the
hovered one. With Input or Look off, call `UpdateLookAt` each frame on the owner for Use. `Press`, `Pressing`, `Release`
run only on the presser's machine: for shared state, call an `[Rpc.Host]` method, like `Door` and `Button`.

🟡 **A refused press.** The interface says to release only after success, but `StartPressing` ignores the result of
`Press` and sets `Pressed`. `StopPressing` (which calls `Release`) runs if `Pressing` returns false during a hold,
the user lets go, the target leaves reach or the controller is disabled. Turning off Input or Look while stock look is running
stops the old press once on the next update. Before turning off only `EnablePressing`, call `StopPressing` yourself.

🔶 In `Press`, track accepted holds by `e.Source`; clear once on `Release`, death or removal; ignore unmatched
callbacks. On the host check `Rpc.Caller`, reach and permission. Test a refused `Press` and death mid-hold for a
stray release or stuck use.

## Selecting a group and giving an order
🟡 Last checked 2026-12-21 · `CameraComponent.cs:813–819,882–884`, `SceneCamera.cs:952–973`, `Scene.Trace.cs:163`,
`Frustum.cs:93–102`, `NavMeshAgent.cs:192`. Draw the drag box in camera pixels
([ui-razor](ui-razor.md#drawing-a-selection-box)). `var volume = cam.GetFrustum( box );`, with `box` in those camera
pixels, gives the space under it. `Scene.FindInPhysics( volume )` finds candidates in 3D physics. For objects
without colliders, test a chosen point with `volume.IsInside( point )`. For screen markers, use
`cam.PointToScreenPixels( point, out var behind )`; orthographic, that flag means off-screen.

🔶 Treat a tiny box (a few pixels) as a click (the ray above): a zero-size box likely finds nothing
(`Frustum.cs:159–162`). Filter for selectable units; decide whether walls hide them. Keep selection local. On a
ground click, the host checks the caller may command each unit, snaps the point with
`Scene.NavMesh.GetClosestPoint( point )` (null: refuse; with no radius it searches a box 1024 units each way, so also
check how far the point moved: `NavMesh.Queries.cs:180`), then calls each agent's [`MoveTo`](navigation-and-npcs.md).

## Fading things that hide the player
🟡 Last checked 2026-12-21 · `SceneCamera.cs:891–905`, `ModelRenderer.cs:45–55`, `standard.shader:17,96,164–165`,
`SceneObject.Flags.cs:160–168`, `MeshRenderFeature.Lists.cs:52,115`, `surface_passes.slangh:539–540`.
In an orthographic view each pixel's ray starts at a different point, so trace from the ray.
`ModelRenderer.Tint` belongs to the renderer and isn't synced. Lowering tint alpha fades translucent
materials smoothly. Standard opaque ones look speckled (dithered). Alpha-tested ones cut out when
texture alpha times tint alpha falls below the material's threshold (default 0.5).
A mesh made in Mapping mode is a `MeshComponent`, and its tint is `Color`; both implement `Component.ITintable`, so
`ITintable.Color` sets either (`MeshComponent.cs:11,51–62`, `ModelRenderer.cs:219`; read 2026-12-22: how a tinted
mesh looks isn't checked).
In third person the stock camera moves in when something solid is between it and the player, so a roof may never
cover them (the check is a physics trace: a model with no collider doesn't count). It ignores things with a tag
listed in the controller's `CameraCollisionIgnore`
(`PlayerController.Camera.cs:44,109–128`; read 2026-12-22, not run).

🔶 Test how a custom shader looks. Run it for the local player (`if ( IsProxy ) return;`) or on the
camera's object. Project the player to pixels and use `ScreenPixelToRay` there; trace from the ray's `Position` to
the player, ignoring their hierarchy, with `RunAll()` for overlapping blockers. Give fadeable props a translucent
material (or swap it when faded). Save each tint once, ease the alpha with `renderer.Tint = original.WithAlpha( alpha );`,
restore it when clear or on disable, and leave collision alone. Test every view (each split-screen camera, if any):
a shared renderer fades in all.

## Custom moves and moving ground
🟡 Last checked 2026-12-21 · `Modes/MoveMode.cs:7–23,57,99–107`, `PlayerController.Mode.cs:11–40`,
`PlayerController.cs:204–271`, `Modes/Walk.cs:6,52–113`, `Modes/Swim.cs:53`. For a faster run, change `RunSpeed`
from code; supply `WishVelocity` only once you've taken over movement (walking still accelerates). For a directional
launch use `Jump( velocity )`. For a slide with its own physics, derive from `Sandbox.Movement.MoveMode` on the
controller's object and override `AddVelocity` and `Score( PlayerController controller )`. The highest enabled score
wins; a tie goes to the first mode. Walking scores 0 (its `Priority`): outscore it during the slide and return less
otherwise (swimming returns -100). `Score` runs on every machine, and others' copies animate from its choice: base
it on synced state (a `[Sync]` flag the owner sets), never on `Input`. `AllowGrounding` and `AllowFalling` default
to false: override them for a grounded mode, and `IsStandableSurface( in SceneTraceResult )` too. The base returns
false, so nothing counts as ground; walking compares the surface's angle with `GroundAngle` (`Modes/MoveMode.cs:135–143`,
`PlayerController.Ground.cs:181`, `Modes/Walk.cs:244–250`, checked 2026-12-22). 🔶 A grounded mode also meets the
feet brakes: on the ground the controller raises feet friction whenever `WishVelocity` is under 5 or under 0.9 of
the real speed, then calls the mode's `UpdateRigidBody`. On ground that is neither dynamic nor moving, walking's
clears that friction; the base mode's doesn't, so a slide may stop almost at once. With stock input on, return the
slide's velocity from `UpdateMove` (it becomes `WishVelocity`); with it off, set `WishVelocity` yourself
(`PlayerController.Elements.cs:57–76,94,120`, `Modes/Walk.cs:198–212`, `Modes/MoveMode.cs:36–55`,
`PlayerController.Input.cs:123`, `PlayerController.DefaultControls.cs:100–103`; read 2026-12-22, not run). Set up
in `OnModeBegin`; undo your changes in `OnModeEnd`.

🟡 Walking carries `GroundVelocity`: engine tests keep an idle player on a platform whose `Rigidbody` has
`MotionEnabled` off, moved by its `Velocity` or `PhysicsBody.Move`, and on a turning or speeding-up one only with
enough feet friction (`PlayerControllerTransitionTests.cs:430–558`). The turning and speeding-up test gives the
same result for a platform with no `Rigidbody`: a collider under an object whose position is set in
`IScenePhysicsEvents.PrePhysicsStep`. That test doesn't cover one moved from `OnUpdate`.
🔶 Keep a lift's `MotionEnabled` off and move it by its `Velocity` or `PhysicsBody.Move`, as the tests do.
`SmoothMove` (`Rigidbody.cs:845–850`) also sets a velocity, but no test covers it. Add no carry code unless a test
shows slipping. Combat moves: [weapons-and-inventory](weapons-and-inventory.md).

## Local players on one PC
🟡 Last checked 2026-12-21 · `Input.Scoping.cs:9–40`, `Input.Actions.cs:15–31`, `Input.cs:130–133`,
`PlayerIndex.cs:15–25`, `CameraComponent.cs:145–149,760–765`, `PlayerController.Camera.cs:65–90`,
`.Animation.cs:362–363`, `.Pressing.cs:57,129`. Without a scope, actions combine keyboard and first pad. Read each
player's actions, `AnalogMove` and `AnalogLook` inside `using ( Input.PlayerScope( index ) ) { ... }` with an `Input.PlayerIndex`
such as `KeyboardAndMouse` or `Controller1`; leaving it restores the previous input. A pad's presses change once per
frame: read `Pressed` and `Released` in `OnUpdate` and keep them for the next fixed step (Traps). With stock
controls off, body hiding (needs `UseCameraControls`) and Use stop: call `UpdateLookAt()` in each player's scope.

🔶 Pair each body with its device and camera. Switch off stock input, look and camera controls (they read input
outside your block and drive only `Scene.Camera`). Drive each body from its own readings. Set each camera's
`Viewport` to a separate part of the window (normalized left, top, width, height). In first person, hide each body
from its own camera with a tag of yours in that camera's `RenderExcludeTags`. Pair the
[HUD](ui-razor.md#a-hud-for-each-local-player) too: a screen panel is still laid out on the whole window, so
place each HUD inside its view.

## Multiplayer: what only the owner runs

The controller guards with `IsProxy`: only the owner reads input, moves the body and drives the camera. So the
player must be network-spawned **owned by its connection** (`NetworkHelper` or your own spawner); a player placed in the scene
belongs to the host, and a client can't move it. Synced: `WishVelocity`, `EyeAngles` (interpolated), `IsDucking`,
and a jump RPC for the animation; the owner simulates, others follow the network transform. The owner's body is
hidden only for the owner (a `viewer` tag the owner's camera skips; proxies clear it), so others see the Human:
don't hide the renderer yourself, which hides it for everyone. Who writes what: `networking-basics`. 🟡

## Checking and correcting owner movement

🟡 Last checked 2026-12-21 · `PlayerController.cs:206-226`, `NetworkObject.cs:89,774-777,1032-1035`,
`Rpc.InstanceRpc.cs:23-24,109-118`, `BaseChair.cs:181-183`, `GameTransform.Interpolation.cs:186-194,284-297`.
When a remote owner moves the player, the host's copy is a proxy: the host doesn't control it. On a
host that also plays (not a dedicated server), that copy's `WorldPosition` is smoothed, a little behind
what the owner last sent. Run your game's checks under `Networking.IsHost` **before** returning
for `IsProxy`. Moving the host's copy won't send a correction.
The owner sends the transform. On the player's component, `[Rpc.Owner( NetFlags.HostOnly )]` lets
only the host call a correction method that runs on the owner. See
[Who writes what](networking-basics.md#who-writes-what-read-this-first) and [RPC traps](networking-basics.md#traps).

🔶 From the last position the host accepted, check distance against allowed speed and the host time since then.
Cap that allowance, or a refused jump becomes legal after a wait. Keep any fixed slack small: it is given again at
every check, so it adds up to extra speed. Reset the accepted position when the game itself moves the player.
Check when an action arrives too, not only on a timer. Refuse actions from an impossible position even if
the owner ignores the RPC. Send the accepted position back.
On the owner set `WorldPosition`, correct the controller's `Body.Velocity` as needed and call
`Transform.ClearInterpolation()`. Watch for false corrections on moving ground, after delayed updates
or right after a correction.

🟡 No built-in movement prediction and input replay found for a character the host simulates.
If you need them, build both in game code. Interpolation smooths received positions (`GameTransform.cs:397-412`).
See [client input](networking-basics.md#reading-client-input-on-the-host),
[Your own controls](#what-sbox-offers-and-which-to-pick) and
[Bots that use the same controls](testing-and-verifying.md#bots-that-use-the-same-controls).

## Old patterns: don't use

| Old | Now | Engine message or source |
|---|---|---|
| `EnableCrouching` | Doesn't exist. Crouch is on via `DuckButton` | — |
| `CitizenAnimationHelper` | The controller's own animator, or `renderer.Animation.Parameters` | "Uses obsolete AnimGraph1. Use an AnimGraph2 graph and SkinnedModelRenderer.Animation.Parameters instead." |
| `renderer.Set( "b_jump", true )` and the other string setters | `renderer.Animation.Parameters.Set` / `TrySet` | AnimGraph 1; kept only as a fallback |
| `ClothingContainer.Apply`, `ApplyAsync`, `Reset` | `Dresser.Apply`, `Dresser.Clear` | "Use Dresser.UpdateAppearance and Dresser.Apply instead." |
| `ClothingContainer.PrefersHuman` as a fix | The body model decides Human or not; this flag is only saved and loaded | — |
| Citizen model, Citizen body deforms | The Human; deform properties "have no effect" | Docs `citizen-characters.md` |
| `GameNetworkSystem.IsActive`, `.CreateLobby` and the rest | `Networking.*` | "Moved to Networking.CreateLobby" |
| `IEvents.PostCameraSetup`, a move mode's old camera override | `ICameraModifier`; `MoveMode.ModifyCamera( ref CameraView )` | "Implement ICameraModifier instead…" |
| `Input.PlayerScope( int )` | `Input.PlayerScope( PlayerIndex )` | "Use PlayerScope( PlayerIndex ) instead" |
| Unity's `Input.GetAxis`, `GetKey` | Actions, `AnalogMove`, `AnalogLook` | — |

The docs' player-controller page still shows the obsolete `PostCameraSetup` in its sample and names no setting:
the table above is from the engine. The docs' input page (June 2025) lacks `Capture` and the default list. 🟡

## Traps

- **`ThirdPerson` is true by default,** and copied set-ups carry their own value: the `game.playercontroller` basic
  scene is third person, the Sandbox-only player prefab first person. 🟡
- **A typo in an action name fails quietly:** `Input.Down( "jupm" )` logs one warning ("Couldn't find Input Action
  called") and returns false. A project with its own `Input.config` gets only its own actions, not the defaults. Put
  `[InputAction]` on a string property for an inspector dropdown. 🟡
- **Input reads nothing on a dedicated server** or while `Input.Suppressed` is set: put input code on the owner. 🟡
- **Stock view:** the controller writes only to `Scene.Camera` and resets its FOV from the player's setting each
  frame, so a hand-set `FieldOfView` does nothing: turn `UseFovFromPreferences` off or use an `ICameraModifier`. 🟡
- **Rotate a spawned player with `EyeAngles`,** not by rotating the GameObject: on enable (in play) the controller
  resets its own rotation and takes the yaw as `EyeAngles`. 🟡
- **Presses in fixed update** (2026-12-21, `Scene.Tick.cs:411–412`, `Input.cs:130–133`): the controller reads
  movement and jump in `OnFixedUpdate` (50 a second), look in `OnUpdate`. Each fixed step has its own input context,
  so a key or mouse press counts once there (a key: ✅ lab run on 26.12.18, at 20 frames a second); a
  gamepad's input changes per frame, so a pad press there can count
  twice or be missed. Read pad presses in `OnUpdate` and keep them for the next step; `Down` and `AnalogMove` work
  in either ([testing](testing-and-verifying.md#does-a-scripted-action-count-as-a-press) agrees). 🟡
- **A scaled player** (scale other than 1): from 26.12.11 its eye height, third-person camera and `ReachLength` grow
  with the scale, as its body already did; on 26.12.08a the eyes stayed at normal height. 🟡
- **A crouched player stays crouched under a low ceiling:** standing up waits for headroom. Not a bug. 🟡
- **No tool sends keys to the running game,** so walking, crouching and looking can't be tested by a tool: check the
  view with `play_start` and `camera_screenshot`, and ask the person to try the controls. 🟡

## Small examples

First-person player, in the editor (no code): new GameObject `Player`; add `PlayerController`; untick
`ThirdPerson`; press **Create Body Renderer**; add `Dresser` on `Body` (`BodyTarget` = the body's renderer; `Source` =
`OwnerConnection` for multiplayer); make it a prefab. In multiplayer, spawn it per connection
([example](networking-basics.md#small-examples)).
Crouch, jump and run already work. 🟡 (from the property names above; not yet built in one of our projects)

🟡 Movement only, beside the controller with stock movement off (`game.playercontroller/Code/CustomTopDownController.cs:3–9`).
The `IsProxy` line is ours (2026-12-13): without it, local keys go into other players' copies. `ClampLength` is ours
too (2026-12-22): two keys at once give `AnalogMove` a length of about 1.4, and stock movement clamps it the same way
(`Input.cs:114–118`, `Modes/MoveMode.cs:158`). The template's script also moves the scene camera in `OnPreRender`
with no `IsProxy` check (lines 19–24): add one before two players share it.

```csharp
[RequireComponent] PlayerController Controller { get; set; }
protected override void OnFixedUpdate()
{
	if ( IsProxy ) return;
	var speed = Input.Down( "Run" ) ? Controller.RunSpeed : Controller.WalkSpeed;
	Controller.WishVelocity = Input.AnalogMove.ClampLength( 1 ) * speed;
}
```

🔶 Slower look while aiming (`PlayerController.Input.cs:106`, untried)

```csharp
public sealed class AimSlow : Component, PlayerController.IEvents
{
	[Property] public bool Aiming { get; set; }
	void PlayerController.IEvents.OnEyeAngles( ref Angles angles ) { if ( Aiming ) angles *= 0.5f; }
}
```

🟡 A Razor hint that follows rebinding (docs `gameplay/input/glyphs`, line 35)
`<Image Texture="@Input.GetGlyph( "use", InputGlyphSize.Medium, true )" />`

## With the editor's tools

`create_game_object` and `add_component` (properties in the same call), `set_component` (for example `ThirdPerson`),
`get_component_type PlayerController` (every property, from your installed s&box), `save_scene`, `play_start`,
`camera_screenshot`. No tool presses **Create Body Renderer**: add a child with `SkinnedModelRenderer` and the
Human model instead (✅ lab run on 26.12.18: in play the controller finds it by itself). None turns an object into
a prefab: build it with `create_asset` ([how](scene-components.md#making-and-removing-things)), or ask the person
to right-click it in the editor.

## Read more

- PlayerController: https://sbox.game/dev/doc/scene/components/reference/player-controller.md (short; no
  setting names) and the code: https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Engine/Scene/Components/Game/PlayerController
- Input: https://sbox.game/dev/doc/gameplay/input.md, https://sbox.game/dev/doc/gameplay/input/controller-input.md,
  https://sbox.game/dev/doc/gameplay/input/glyphs.md
- The Human: https://sbox.game/dev/doc/assets/ready-to-use-assets/citizen-characters.md; what the
  controller feeds a graph: https://sbox.game/dev/doc/animation/animgraph/parameters-and-code.md
- Dresser: https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Engine/Scene/Components/Game/Dresser.cs
- Sandbox-only player, built on the controller (health, camera, noclip):
  https://github.com/Facepunch/sbox-public/tree/26.12.18/game/addons/sandbox/Code/Player and its prefab
  https://github.com/Facepunch/sbox-public/blob/26.12.18/game/addons/sandbox/Assets/prefabs/engine/player.prefab
- First, third person and top-down scenes: https://github.com/Facepunch/sbox-public/tree/26.12.18/game/templates/game.playercontroller
