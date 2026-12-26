# Weapons and inventory

Label: 🟡 sourced (✅ and 🔶 where marked) | s&box 26.12.18 | Last checked: 2026-12-21 | Sources: Facepunch inventory and weapons docs (9ac735b), first-person animation and networking docs, engine Inventory, Weapon, PlayerController, damage, physics and surface assets at the tag
API types: Sandbox.BaseInventoryComponent, Sandbox.BaseInventoryItem, Sandbox.BaseCombatWeapon, Sandbox.BaseWeaponModel, Sandbox.BaseAmmoResource, Sandbox.PlayerController, Sandbox.Component.IDamageable, Sandbox.DamageInfo, Sandbox.Surface, TemporaryEffect, Sandbox.SyncFlags, Sandbox.WeaponHolds, Sandbox.RadiusDamage, Sandbox.FireDamage, Sandbox.Rigidbody, Sandbox.Prop, Sandbox.Gib, Sandbox.SkinnedModelRenderer, Sandbox.SceneTrace, Sandbox.Component.ICollisionListener, Sandbox.TimeUntil, Sandbox.PhysicsFilter

## Contents
- What s&box offers, and which to pick
- Give a player a starting item
- Stacks and containers
- Aim, input and models
- Damage and hit effects
- Healing, armour and brief protection
- Swords, arrows and explosions
- Old patterns: don't use
- Traps
- Small examples
- Read more

## What s&box offers, and which to pick

| Need | Pick |
|---|---|
| Carry items, switch slots and share ammo | **Inventory** (`BaseInventoryComponent`) on the player or NPC. NPC ammo: [navigation-and-npcs](navigation-and-npcs.md#allies-enemies-and-npc-equipment) |
| A pickup that can be held | `BaseInventoryItem` on the item prefab |
| A working game weapon | **Weapon** (`BaseCombatWeapon`) on the prefab. It already inherits `BaseInventoryItem` and handles input, tracing, damage, reload and effects |
| A held tool with its own action | Derive from `BaseCombatWeapon`, turn off `UsesAmmo` and override `PrimaryAttack`. Keep the switching and models |

## Give a player a starting item

1. Put the inventory alongside `PlayerController` on the player prefab. In multiplayer spawn
   the player for its connection (see [networking-basics](networking-basics.md)).
2. Enable **Loadout** (`UsesLoadout`), leave `GiveOnStart` on and add the **item prefab** to
   `StartingItems`. Set any reserve grants in `StartingAmmo`. The host spawns the items with
   the inventory's owner and selects the best if nothing is active.
3. Choose **Hotbar** for one item per slot or **Buckets** for categories. In a bucket use
   `PreferredSlot` for the category and `SlotOrder` for the order within it. `Switch( item )`
   deploys it. `Drop( item )` asks to put it in the world. The host refuses if `CanBeDropped` is false (`BaseInventoryItem.cs:47`, `BaseInventoryComponent.Actions.cs:152`). `Remove( item )` destroys it.
4. For pickups in the world, `PickupMode` defaults to **None**: nothing is picked up until
   your code calls `PickupWorldItem( item )`. Choose **Touch** to pick up by walking close, or
   **Use** to pick up with the use button. `AutoSwitchOnPickup` switches when the new item's
   `Value` is higher. Picking up a weapon you already hold can give its reserve ammo instead.
   Draw the hotbar yourself from `Items`, `GetSlot` and `ActiveItem`. `ActiveItem` is synced from
   the host and its setter is private: change it with `Switch( item )`, on the owner's
   machine or the host (`BaseInventoryComponent.cs:89–90`, `.Actions.cs:259–272`; checked 2026-12-22).

## Stacks and containers

🟡 Last checked 2026-12-21 · `BaseInventoryItem.cs:52,132–137,187`, `BaseInventoryComponent.cs:32,47–75`,
`BaseInventoryComponent.Actions.cs:11–118,184–249,288–293,337`, `BaseCombatWeapon.Ammo.cs:250–275`,
`GameObject.Destroy.cs:105–122`, `Component.cs:126`,
`ReflectionQueryCache.cs:161`, `BaseInventoryComponent.Update.cs:27–28`.
On the host, `Add` calls the **item's** `OnAdding(inventory)` before looking for a slot. A pickup can merge even with
a full hotbar. Override that hook to combine matching items and update counts. If you consume the pickup, return false
to stop insertion. When looking for the stack, skip this item and items already being destroyed.
Loadouts and code use `Pickup( prefab )`. It puts the copy in the inventory before the hook runs.
Keep the count in a `[Property, Sync( SyncFlags.FromHost )]` property (saved and synced): the hook runs
on the host, but the item belongs to the inventory's owner
([networking-basics](networking-basics.md#who-writes-what-read-this-first)). `BaseCombatWeapon` already overrides the
hook and refuses a second copy of the same weapon, so a stackable weapon shouldn't call the base hook.
Call `source.Transfer(item, destination)` on the host to move a held item without dropping it. Unlike `Drop` and
`Remove`, a client's call just returns false: send your own host request. Reserve ammo stays behind. Transfer checks
the destination slot **before** the item hook. A shared chest is an inventory on an object nobody owns: Transfer into
it drops the item's owner. A chest with slot mode **Buckets** never fills. **Add and Transfer can
return false after the hook consumes the item** (`Pickup( prefab )` then returns null). Check
`item.GameObject.IsDestroyed`. `IsValid()` stays true until the next frame. If a failed transfer
consumed the held item, call `source.ForceHolster()` then `source.SwitchToBest()` on the host.

🔶 Before changing counts, check access to both containers. If the destination hotbar
is full, merge separately on the host. Move only what fits and leave the rest at the source.
Recheck both counts before retrying.

## Aim, input and models

For **a fixed damage per click**, set these on the Weapon prefab in the inspector. With the tools, send every
field of `Ballistics` each time ([why](agent-tools.md#traps)). 🟡

| Setting | Why |
|---|---|
| `PrimaryAutomatic` off | Reads `Input.Pressed( "attack1" )` once per press. The default is held input. Attack1 normally maps to mouse1 |
| Shooting → `Ballistics` → `Damage` (the game's number) and `Pellets` 1 | The default is 12 damage **per pellet**. That's the amount sent to damage handling |
| Both components of `SpreadBase` and `SpreadGrowth` zero, `Radius` 0 | For a thin trace straight along the aim ray. The defaults allow spread and a wider trace |
| `PrimaryDelay` (optional) | The least time between shots, 0.1 s by default |

Each frame the inventory runs the active weapon's input on the owner's machine
(`OnControl`). Leave the inventory's `ManualPumping` off: it's for NPCs, which fire from code.
The weapon aims along `PlayerController`'s eyes, or the camera's line in third person.
To fire from code (a turret, an NPC), call `FirePrimary()`: it checks the cooldown and ammo
and waits `PrimaryDelay` before the next shot. Calling `PrimaryAttack()` directly skips the fire rate. A weapon
can't fire for half a second after it's drawn (`DeployTime`).

Assign `ViewModelPrefab` for the first-person holder and `WorldModelPrefab` for everyone
else. Every machine makes the world model for itself, the holder's too: there `PlayerController` hides it with
the body while in first person. 🟡 Put `BaseWeaponModel` on each model prefab, assign its renderer and wire up the empty
`MuzzleGameObject` and `ShellEjectGameObject` attachment objects for effects. Check `HoldBone`
for the hand attachment and match `HoldType` and `Handedness` to the holder's animation.
`HoldType` is a string, empty by default; `WeaponHolds` has the stock values, such as
`WeaponHolds.Pistol` (`"pistol"`) and `WeaponHolds.PistolTwoHanded` (`"pistol_two_handed"`)
(`BaseCombatWeapon.WorldModel.cs:35`, `WeaponHolds.cs:8–22`; checked 2026-12-22).

## Damage and hit effects

- The default trace ignores the holder's hierarchy, `trigger` and `playerclip`, and uses
  hitboxes. See [physics](physics.md) for collision shapes and `ModelHitboxes`.
- The owner sees the shot immediately. A client's hit is a **claim**. The **host** applies
  damage. It looks for `Component.IDamageable` on the hit object or up its parents.
  `OnTraceAttack` can handle an individual hit before the engine groups damage for `OnDamage`.
  **PlayerController has no health.** Add your own receiver on the player's root object,
  so a hit on any of its colliders finds it. Only the host should change health. Use `[Sync( SyncFlags.FromHost )]` for a player-owned object.
  See the [host-owned health example](networking-basics.md#small-examples).
- Build damage of your own with `new DamageInfo( damage, attacker, weapon )`: the attacker and the weapon
  are GameObjects. By default a hit from a `BaseCombatWeapon` names the holder's GameObject as `Attacker`
  (the weapon's own when nobody holds it) and the weapon's GameObject as `Weapon`
  (`DamageInfo.cs:80–85`, `BaseCombatWeapon.Shooting.cs:277,319`; checked 2026-12-22).
- For **a spark and a bullet hole**, check the hit `Surface`. Its `PrefabCollection.BulletImpact`
  supplies the effect and `BulletImpactDecal` supplies the mark. Each can fall back to the base
  surface. For a worked pair see `game/core/surfaces/metal.surface`. A missing surface skips
  both, and the decal needs a valid hit object.
- `ShootEffects` sends the shot's effects to every other machine, and each machine makes
  its own copy of the effect prefabs. **Never network-spawn them.** For timed cleanup put `TemporaryEffect`
  on the effect prefab and set `DestroyAfterSeconds`. `WaitForChildEffects` defaults on.
  For making the particles and decals, see [visuals-and-effects](visuals-and-effects.md).

## Healing, armour and brief protection

🟡 Last checked 2026-12-21 · `IDamageable.cs` 10–61. A pickup may find several receivers. Choose a
`Component.IDamageable` with positive `MaxHealth` or `MaxArmour` for the stat you want. A component that forwards
hits may report zero. Implement public float getters for the maxima and public float get/set properties for
`Health` and `Armour` (that spelling). A private setter can silently lose interface writes. A field, an `int`, another name or a
non-public property doesn't bind at all: others read 0, and nothing warns (`IDamageable.cs` 21–24). A subclass that adds
them to a base already implementing the interface must list `Component.IDamageable` again (`IDamageable.cs`
24–26). Setting health sends no damage events.

🔶 Have the host validate the pickup and clamp the restored value to its maximum. For a trigger pickup use
[the `GameObject` overload](physics.md#triggers-and-collisions), which runs once per body. Decide how armour absorbs a hit.
Sync current values from the host (Sandbox-only health example in `Player.cs` 17–21, 588–593). For a dodge, set a
[`TimeUntil` deadline](game-loop-and-saving.md#timed-abilities-and-ongoing-effects) on the host only after it
accepts the move. A `TimeUntil` turns true when due, so while the dodge runs it is false: `if ( !_dodgeUntil ) return;`
ignores the hit (`TimeSince.cs:73`). Do this before changing armour or health in `OnDamage`, and in
`OnTraceAttack( in DamageInfo hit )` if it returns true to handle damage itself. The window starts when the request
reaches the host, a little after the owner's move: decide whether
[that lag](networking-at-scale.md#lag-and-fairness) matters. Test hits during and just after the window, including on
a client-owned player.

## Swords, arrows and explosions

Last checked 2026-12-21. Each paragraph names its engine sources (weapon files are under
`Components/Game/Weapon/`); the quotes are in the notes.

🟡 **One hit per click.** Derive from `BaseCombatWeapon`. Turn off `UsesAmmo` and `PrimaryAutomatic`. In the
inspector set `PrimaryDelay` and a short `Ballistics.Range`, then `Radius`, `Damage` and `Force`. `Ballistics` is
a struct, so in code assign a copy: `Ballistics = Ballistics with { Range = reach };`. Write `"melee"` by hand:
`AttackDamageTags` defaults to `bullet`. `MeleeWeapon` and `DamageTags` are Sandbox-only. Sources
`BaseCombatWeapon.Ammo.cs:16`, `BaseCombatWeapon.Attacking.cs:17,26`, `BaseCombatWeapon.Ballistics.cs:14,44,51`.

🔶 **Aim the swing.** Try a short ray first, then a sphere sweep on a miss. `AimRay` suits first person.
In third person it starts at the camera, and the body can face up to 45° away from where the player
looks (`RotationAngleLimit`). So start the ray at chest height on the body and aim it with the eyes:
`new Ray( origin, Rotation.FromYaw( Owner.EyeAngles.yaw ).Forward )`, or `Owner.EyeAngles.ToRotation().Forward`
to swing up and down too. Top-down, use `(aimPoint - origin).Normal` on the play plane, where `aimPoint`
is the [cursor's point in the world](input-and-player.md#a-fixed-or-overhead-camera-and-clicks-in-the-world).
Sources `PlayerController.Animation.cs:69,342–348`, `Modes/MoveMode.Animation.cs:178–199`.
🟡 Sandbox-only example (`MeleeWeapon.cs:54–56,80–104`). With a third-person controller and a valid
camera, it aims from the camera and measures reach from the eyes. Otherwise it keeps `AimRay`.

```csharp
public override void PrimaryAttack()
{
    var trace = BulletTrace( AimRay, Ballistics.Range, 0 ).UseHitPosition();
    var tr = trace.Run();
    if ( !tr.Hit ) tr = trace.Radius( Ballistics.Radius ).Run();
    if ( !tr.Hit ) { ShootEffects(); return; }

    ShootEffects( new ShotEffect( tr.HitPosition, true, tr.Normal, tr.GameObject, tr.Surface ) );
    ShootBullet( tr, Ballistics.Damage, Ballistics.Force, tags: ["melee"], hitboxTags: false );
}
```

🟡 `hitboxTags: false` leaves out hitgroup tags such as `head`, as the engine advises for melee. Pass `true` if
head hits should count for swords (`BaseCombatWeapon.Shooting.cs:59–62,81–90,314`).

🟡 **Hit sound and mark.** Passing the hit to `ShootEffects` runs `OnShootImpact` on every machine that shows
effects (not a dedicated server). By default that is a **bullet's** impact: the surface's bullet sound,
`BulletImpact` and `BulletImpactDecal`. For a thud, override `OnShootImpact( in ShotEffect shot )`. Misses arrive
there too (no surface), so start with `if ( !shot.Hit ) return;`. Play `shot.Surface?.SoundCollection.ImpactHard`
(or the base surface's, from `GetBaseSurface()`) with `Sound.Play( sound, shot.HitPosition )`. Then call
`ImpactPrefab( shot.HitObject, shot.Surface, shot.HitPosition, shot.Normal, GetShotDirection( shot ) )`: particles,
bullet decal and splatter (such as blood), no sound (Sandbox-only example `MeleeWeapon.cs:129–142`). On a sword's
`BaseWeaponModel`, clear `MuzzleEffect`, `EjectBrass` and `TracerEffect`. Each starts as a gun prefab.
Where effects play, every shot with a hit point passed to `ShootEffects` splashes if the line
from its origin to the hit crosses a water surface with effects on. Sources
`BaseCombatWeapon.Effects.cs:15,102–154,186–238`, `WaterBody.Effects.cs:142–160`,
`BaseWeaponModel.cs:51,57,63,139–145`, `Surface.cs:95`, `Surface.Sounds.cs:38`.

🟡 **Check the claim.** The protected `ShootBullet` sends a client's claim to the host, and only the host
damages `Component.IDamageable`. The client fills in every field. The host damages the claim's `HitObject`;
`Position` only says where. So check both, plus the force and tags (see **Traps**). Sources
`BaseCombatWeapon.HitClaims.cs:17–38,60,69–111`, `BaseCombatWeapon.Shooting.cs:94,126–134`.

🔶 A sketch of that check. It runs on the host for each client claim; the host's own swings skip it.
The weapon's `Owner` is its holder's `PlayerController`, whose eye position updates on the host too.
With `hitboxTags: true`, also allow your models' hitgroup tags in the loop below.
Check that tagged hits pass. It is for the swing above, whose trace asks for the hit position and whose hits
are tagged `melee`. Don't reuse it as it is for a stock gun: a gun's hits are tagged `bullet` by default
(`BaseCombatWeapon.Ballistics.cs:51`), so the tag line refuses them all, and what its `Position` holds needs a
check in play first (Traps, "Where a claimed hit lands").

```csharp
TimeSince _sinceClaim;

protected override bool OnValidateShotClaim( in ShotClaim claim )
{
    if ( _sinceClaim < PrimaryDelay * 0.8f ) return false;                      // faster than a swing
    if ( claim.Damage > Ballistics.Damage || claim.Force > Ballistics.Force ) return false;
    if ( claim.Pellets.Length != 1 || !Owner.IsValid() ) return false;
    var p = claim.Pellets[0];
    const float slack = 64f;                                                    // forgive some lag
    if ( !p.HitObject.IsValid() ) return false;
    if ( p.Origin.Distance( Owner.EyePosition ) > slack ) return false;         // where the ray starts
    if ( p.Position.Distance( p.Origin ) > Ballistics.Range + slack ) return false;     // reach
    if ( !p.HitObject.GetBounds().Grow( slack ).Contains( p.Position ) ) return false; // on the target
    if ( Vector3.GetAngle( p.Direction, Owner.EyeAngles.Forward ) > 60f ) return false; // push where they look
    if ( p.Tags is not null ) foreach ( var t in p.Tags ) if ( t != "melee" ) return false; // only tags we send
    _sinceClaim = 0;
    return true;
}
```

The host pushes along the claimed `Direction`, so compare it with the owner's synced aim (60° is a guess). If your ray starts away
from the eye (third person), compare `Origin` with that point. For cover, also trace from `Origin` to `Position`
on the host and reject a blocked claim (for a stock gun, check its `Position` in play first). Sources `BaseCombatWeapon.cs:25`, `BaseCombatWeapon.HitClaims.cs:94`,
`PlayerController.Animation.cs:342–348`, `PlayerController.DefaultControls.cs:8–9,14,41–48`, `GameObject.cs:684`.

🟡 **Show the swing.** For `HoldType`, `WeaponHolds.Melee`, `MeleeTwoHanded` and `Knife` can map to `melee_weapons`,
and `Fists` to `melee_punch`. On a bare Human both swing the right hand when `b_attack` is set after `holdtype`
(✅ lab run on 26.12.18). The Human's `CitizenAnimationHelper.HoldTypes.Swing` and `Punch` belong to an
obsolete helper. Call public `ShootEffects()` once per swing, even on a miss (a delayed hit adds one impact-only
call, below). It relays to peers, plays the weapon's `AttackSound` (a `SoundEvent`, empty until you set it:
`BaseCombatWeapon.Attacking.cs:36`), calls `BaseWeaponModel.OnAttack()` on the shown model and posts the attack
event so `PlayerController` sets `b_attack` on the body. `TriggerGesture` is private. Sources `WeaponHolds.cs:18–21`,
`CitizenHoldTypes.cs:23–24`, `BaseCombatWeapon.Effects.cs:56–73,124–128`.

🔶 **Delayed contact.** Check the graph for [first-person tags](https://sbox.game/dev/doc/assets/ready-to-use-assets/first-person-weapons.md).
`melee_swing` spans the swing. On the owner, set a flag that one hit may land, then call `ShootEffects()`. Move the
trace and claim into the shown weapon model's `SkinnedModelRenderer.OnAnimTagEvent` callback (the view model in
first person). On `melee_hit` (`Fired` or `Start`), trace only if the flag is set, then clear it. Show the impact
with `ShootEffects( new ShotEffect( tr.HitPosition, true, tr.Normal, tr.GameObject, tr.Surface, NoEvents: true ) )`:
it leaves the mark without repeating the swing's sound, animation or event (a tracer still flies unless
`TracerEffect` is cleared, and crossing a water surface can still splash as in **Hit sound and mark**).
Cancel and unsubscribe on holster. Sources
`SkinnedModelRenderer.Events.cs:61`, `SceneModel.Events.cs:53,58`, `BaseCombatWeapon.Effects.cs:41–48,112–128`.

🔶 **Wide arc or projectile.** Keep `ShootEffects()` on the owner. Replace the claim with an attack request
marked `[Rpc.Host( NetFlags.OwnerOnly )]`: only the weapon's owner may call it (the host, if nobody owns
it). Check the active item, aim and a separate host cooldown (`NextPrimaryFire` is local). For host-only
hit tests, return `false` from `OnValidateShotClaim`. Sources `BaseCombatWeapon.HitClaims.cs:69`,
`Rpc.InstanceRpc.cs:21–39,118`, `BaseCombatWeapon.Attacking.cs:42–46`.

- **Arc.** When the swing lands, the host calls `Scene.FindInPhysics( sphere )` (also `BBox` or `Frustum`).
  Skip self. Require reach, line of sight by trace and `Vector3.GetAngle( forward, toTarget ) <= halfArcDegrees`.
  Damage each receiver once per swing, and tag the damage `melee` yourself: a `DamageInfo` you build starts
  with no tags (`DamageInfo.cs:62`). For the nearest target only, sort the results by distance. For a
  shot through a line of targets, use [`RunAll()`](physics.md#traces). Skip Unity's `OnTriggerEnter` and
  `Physics.OverlapSphere`. Sources `Scene.Trace.cs:148–164,684`, `Vector3.cs:653–655`.
  🟡 In 3D, `FindInPhysics` gives each physics body's GameObject once: under a `Rigidbody` that is the
  `Rigidbody`'s object, not a child collider's (`PhysicsWorld3d.Trace.cs:187–209`, `Rigidbody.cs:559`;
  read 2026-12-22, not run).
- 🔶 **Chained hit** (one that jumps on). Repeat the query around the last target hit and take the nearest not yet
  hit, checking reach and sight from there. Cap the jumps (the game's number). Watch that
  no target is hit twice. Source `Scene.Trace.cs:146,148`.
- **Physical projectile** (best for slow, lobbed, bouncing or rolling shots; use a simulated point for fast or thin
  ones). The host clones a prefab with a collider and `Rigidbody`, stores the shooter on it, calls `NetworkSpawn()`
  and sets `Velocity`. Peers see it move. Leave `CollisionEventsEnabled` on. For a fast body turn on `EnhancedCcd`
  (off by default). It checks along the path against dynamic (physics-simulated) bodies, except
  between two bodies that both have it. Before `NetworkSpawn()` add a `PhysicsFilter` with `Body`
  set to the shooter to prevent collisions between them (Sandbox-only `Weapons/Rpg/RpgWeapon.cs:175`).
  In `Component.ICollisionListener.OnCollisionStart`, on the host only, still skip contacts under the shooter's
  root. The event fires for each new contact, so set a hit flag and act once. Credit the shooter as the damage's
  `Attacker`. Turn off `EnableImpactDamage` if handling damage yourself: it credits the projectile and can hurt
  the shooter. Destroy the projectile after its hit, and give it a lifetime (a `TimeUntil` checked in
  `OnFixedUpdate`). 🔶 Don't spawn it inside `OnFixedUpdate`: there the filter starts one physics step
  late. From `OnUpdate`, or an RPC handler a client called, it starts before the next step. Watch
  for a bounce off the shooter on the first step. Sources
  `Rigidbody.cs:199,389–396,477–478,511,553–554,570–575`,
  `ICollisionListener.cs:10–13`, `Joint.cs:208–217,228–233,279–280`,
  `Scene.Tick.cs:106–108,252,269,421–439`, `GameInstanceDll.cs:533,553`, `Joint/FilterJoint.cs:3,8`.
  Sandbox-only `Game/Weapon/ProjectileEntity.cs:8,22–39`, `Weapons/Rpg/RpgProjectile.cs:75–80`.
- **Simulated point.** Each host `OnFixedUpdate`, compute the next position from velocity and `Time.Delta`. Trace
  that step with the weapon trace's rules: `Scene.Trace.Ray( old, next ).IgnoreGameObjectHierarchy( shooterRoot )`
  then `.WithoutTags( "trigger", "playerclip" ).UseHitboxes().Run()` (`playerclip`: invisible walls that block only players).
  On a hit, call `BaseCombatWeapon.ShootBullet( tr, damage, force, shooter, weapon, tags )` on the host, then stop.
  On a miss move on, up to a maximum range. Send launch and impact visuals via `[Rpc.Broadcast( NetFlags.HostOnly )]`.
  Sources `Scene.Trace.cs:344,520,605,636`, `BaseCombatWeapon.Shooting.cs:42–75,297–304`, `FixedUpdate.cs:34`.

🟡 **Blast.** Set `RadiusDamage.Radius` and `DamageAmount`. Use `Occlusion` for cover. Add `explosion` to `DamageTags`
(the component adds none), set `Attacker` to the shooter for credit, and `Ignore` to the projectile so it neither
takes the blast nor blocks it. Turn off `DamageOnEnabled` on the prefab and call `Apply()` once on the host: the
component has no host check. `PhysicsForceScale` scales the push on movable bodies this machine simulates (not
proxies, which another machine simulates). So on the host a client-owned player gets no push: send its knockback
to its owner with `[Rpc.Owner( NetFlags.HostOnly )]` (Sandbox-only example `Player.cs:568–583`). A client-owned
engine `Prop` gets neither push nor damage: its `OnDamage` ignores hits on a proxy (bullets, unlike blasts, are
forwarded to its owner). 🔶 So keep breakable props host-owned. Don't apply `DamageInfo.Impulse` again to a body the
blast already pushed. `Explosion` is Sandbox-only. Sources `RadiusDamage.cs:13–95,218,319–321`, `Prop.cs:428–432,613`,
`BaseCombatWeapon.Shooting.cs:205–208`, Sandbox-only `Game/Explosion.cs:85–89`.

- 🟡 **Once per target.** A blast calls every `IDamageable` on each object it reaches and on its parents;
  `FireDamage` calls every one under its root. So a part that forwards hits to the root's receiver hurts the
  root twice (weapon hits reach only the nearest). 🔶 Have the forwarder ignore `explosion`, `fire` and `burn`.
  Sources `RadiusDamage.cs:228–233,321`, `FireDamage.cs:38`, `GameObject.Event.cs:9`, `BaseCombatWeapon.Shooting.cs:94`.
- 🟡 `FireDamage` ticks on its root and skips proxies (`FireDamage.cs:23–54`). 🔶 For client-owned targets run burn
  ticks on the host. A stun also needs the owner's movement code: see [timed effects](game-loop-and-saving.md#timed-abilities-and-ongoing-effects).
- 🔶 Split large structures into host-owned `Prop` parts with positive `Health` and model break pieces for
  `Gib` debris (`Prop.cs:101,255–257,432–436,692`, `Gib.cs:10`).
- 🔶 For loadout abilities check a [TimeUntil cooldown](game-loop-and-saving.md#timed-abilities-and-ongoing-effects)
  on each [host request](networking-basics.md).

## Old patterns: don't use

- **Your own input loop and damage code for an ordinary gun.** The Weapon prefab reads the
  button, traces, and has the host apply damage.
- **`DrawHud` and `DrawCrosshair` taking a `HudPainter`.** Obsolete: override the versions
  that take a `Painter`.
- **`DamageInfo.IsExplosion`.** Obsolete: check `DamageInfo.Tags` for `explosion`.
- **`TimedDestroy`.** No such component at this tag: use `TemporaryEffect`.
- **Facepunch's `ClickToDamage` sample** (the component interfaces page) traces and calls
  `OnDamage` on the clicking machine. Fine alone; in multiplayer the host must apply damage.

## Traps

- 🟡 **A client's claim is trusted by default.** The host rejects only broken numbers (NaN, negative);
  `OnValidateShotClaim` accepts any target, force and tags. Override it to reject impossible shots (the sketch
  above is for a swing, and says why a gun needs its own version). On claimed hits `DamageInfo.Hitbox` is null and hitgroups arrive as tags, which the client also
  picks: a cheat can add `head` to every claim. Source `BaseCombatWeapon.HitClaims.cs:22,31,78–111`.
- 🟡 **No ammo type still allows reloads.** With clips on, an unset `PrimaryAmmoType` gives
  unlimited reserve. For finite ammo assign a `BaseAmmoResource`. Weapons using that type
  share a pool. Hide `Ammo1` for unlimited reserve and `Clip1` when it is -1. For no ammo
  checks at all turn off `UsesAmmo`. Source Facepunch Weapons, Ammo and HUD.
- 🟡 **Starting gear twice.** A manual `GiveLoadout()` on the host grants again. Turn off
  `GiveOnStart` if respawn code handles it. Source `BaseInventoryComponent.Loadout.cs:38–61`.
- 🟡 **Extra damage on contact.** Check `Rigidbody.EnableImpactDamage`. It starts on.
  Source `Rigidbody.cs:199`.
- 🟡 **The static `ShootBullet` on a client deals nothing.** It returns the trace for effects,
  and only the host applies damage. Call it on the host, or use the weapon's own attack.
  Source `BaseCombatWeapon.Shooting.cs:11–14,62–66`.
- 🟡 **A hit on something that can't take damage or be pushed isn't sent.** The client only
  claims pellets that hit an `IDamageable` or a `Rigidbody` (or their children), so a plain
  wall gets the spark and mark but no `OnDamage`. Source `BaseCombatWeapon.HitClaims.cs:56`.
- 🟡 **No crosshair by default.** The base `DrawCrosshair( Painter, Vector2 )` is empty at this tag, though
  its comment says it draws a cross: override it. Source `BaseCombatWeapon.Hud.cs:79–85` (checked 2026-12-22).
- 🔶 **Where a claimed hit lands.** The host places the damage at the client trace's
  `HitPosition`. The engine's own comment says that needs `UseHitPosition()`, which the
  weapon's trace doesn't ask for. A plain trace against a box had it all the same
  ([physics](physics.md#traps)), but a gun hits hitboxes on a character, and those weren't tried.
  Check the position in play before you place anything at it. Sources `BaseCombatWeapon.HitClaims.cs:60`,
  `BaseCombatWeapon.Shooting.cs:299–303`, `Scene.Trace.cs:839`.

## Small examples

🟡 Inspector example from the engine's [metal surface](https://github.com/Facepunch/sbox-public/blob/26.12.18/game/core/surfaces/metal.surface#L13-L19).
It pairs `prefabs/surface/metal_bullet.prefab` with `prefabs/surface/metal_bullet-decal.prefab`.
The first contains `impact.sparks`, the second a decal. Both have `TemporaryEffect`.
Check both slots when a hit makes a sound but leaves no mark.

🟡 Read the active item for a HUD, adapted from Facepunch's Inventory example on the player.
**API fragment.** Run once inside a player component with a `BaseInventoryComponent` installed.
Replace `[<Tag>]` with the game log tag in your copy. Leave this library unchanged.

```csharp
BaseInventoryItem item = GetComponent<BaseInventoryComponent>().ActiveItem;
if ( item.IsValid() )
    Log.Info( $"[<Tag>] {item.DisplayName}" );
```

## Read more

- [Inventory](https://sbox.game/dev/doc/gameplay/inventory-weapons/inventory.md), [Weapons](https://sbox.game/dev/doc/gameplay/inventory-weapons/weapons.md), [Weapon models](https://sbox.game/dev/doc/gameplay/inventory-weapons/weapon-models.md)
- [BaseInventoryComponent API](https://sbox.game/api/Sandbox.BaseInventoryComponent.md), [BaseCombatWeapon API](https://sbox.game/api/Sandbox.BaseCombatWeapon.md), [IDamageable API](https://sbox.game/api/Sandbox.Component.IDamageable.md)
- [Engine weapon code](https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Engine/Scene/Components/Game/Weapon), [Sandbox-only custom input and crosshair](https://github.com/Facepunch/sbox-public/blob/26.12.18/game/addons/sandbox/Code/Weapons/UspWeapon.cs)
