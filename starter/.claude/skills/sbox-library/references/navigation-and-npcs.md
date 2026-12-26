# Navigation and NPCs

Label: 🟡 sourced (✅ and 🔶 where marked) | s&box 26.12.18 | Last checked: 2026-12-21 (undated sections: 2026-12-21) | Sources: Facepunch navigation and NPC docs (9ac735b), engine NavMesh, NavMeshAgent, NPC layers and schedules, Sandbox examples at the tag
API types: Sandbox.Navigation.NavMesh, Sandbox.NavMeshAgent, Sandbox.NavMeshLink, Sandbox.Engine.Resources.NavMeshLinkType, Sandbox.Npcs.BaseNpc, Sandbox.Npcs.BaseCombatNpc, Sandbox.Npcs.Layers.NavigationLayer, Sandbox.Npcs.Layers.AnimationLayer, Sandbox.Npcs.CitizenNpcAnimator, Sandbox.Npcs.Layers.SensesLayer, Sandbox.Npcs.Layers.FlyingLayer, Sandbox.Npcs.Schedules.BaseSchedule, Sandbox.Npcs.Schedules.WanderSchedule, Sandbox.Npcs.Schedules.InvestigateSchedule, Sandbox.Npcs.Schedules.FollowSchedule, Sandbox.Npcs.Tasks.MoveToTask, Sandbox.PlayerController, Sandbox.Component.IDamageable, Sandbox.DamageInfo, Sandbox.TimeUntil, Sandbox.NavMeshArea, Sandbox.Engine.Resources.NavMeshAreaDefinition, Sandbox.Volumes.SceneVolume, Sandbox.Npcs.Factions, Sandbox.Npcs.Disposition, Sandbox.Npcs.BaseNpcInventory, Sandbox.Npcs.Stimulus, Sandbox.Npcs.NpcSystem, Sandbox.Npcs.Layers.BaseNpcLayer, Sandbox.BaseCombatWeapon, Sandbox.BaseInventoryComponent

## Contents
- What s&box offers, and which to pick
- Chase the nearest player
- Jumps, drops and ladders
- Blocked and expensive routes
- Build a character with BaseNpc
- Allies, enemies and NPC equipment
- Old patterns: don't use
- Traps
- Small examples
- Read more

## What s&box offers, and which to pick

| Need | Pick |
|---|---|
| Walk around walls to one goal | Scene navmesh, `NavMeshAgent` and a small component to pick the target |
| Health, senses, behaviour that changes with events | Subclass `BaseNpc` and pick schedules or override `Think()` |
| An NPC that fights with held weapons | Start with `BaseCombatNpc` |
| Flight straight towards a destination | `FlyingLayer`. It can slide along obstacles but doesn't plan around them |

## Chase the nearest player

1. Click **Enable NavMesh** in the scene header, or with play stopped run with `run_csharp`:
   `Editor.SceneEditorSession.Active.Scene.NavMesh.IsEnabled = true; Editor.SceneEditorSession.Active.HasUnsavedChanges = true;`
   and then `save_scene`. ✅ lab run on 26.12.18. In a running game, code sets `Scene.NavMesh.IsEnabled = true` and then
   calls `Scene.NavMesh.SetDirty()`: without the second there was no mesh after 10 seconds. ✅ lab run on 26.12.18, once.
   Toggle the mesh display beside the button. Look for a continuous route from spawn through doors to the play area.
   Generation uses the physics world. Give the floor and walls colliders. Check the scene's agent radius and
   height, body filters and `nonav` tags if a gap closes or the path crosses a wall.
2. Put a `NavMeshAgent` and your decision component on the enemy. Set `MaxSpeed`. The
   agent handles the route and local avoidance. Animate from its actual `Velocity`. On clients, where you keep the agent
   off ([Traps](#traps)), that is 0: send the host's in a `[Sync( SyncFlags.FromHost )]` property, as Facepunch's NPCs do. 🟡
   (`NavMeshAgent.cs:181–185`, `Npc/Layers/AnimationLayer.cs:65`) Not for a crowd: with hundreds, each PC works it out from
   how far its copy moved ([why](networking-at-scale.md#many-enemies-send-less)).
3. In multiplayer an enemy placed in the scene needs Network Mode **Object**
   ([how to set it](networking-basics.md#what-sbox-offers-and-which-to-pick)). One made at run time: the
   **host** creates it once and network-spawns the clone.
   `enemy.NetworkSpawn( true, null )` leaves it unowned and host-controlled. Run targeting,
   movement decisions and damage only on `Networking.IsHost`. Clients follow the replicated
   transform. See [networking-basics](networking-basics.md) for ownership and host migration, and
   [Traps](#traps) for what an enemy needs when the host leaves.
4. 🔶 Every quarter to half second, find the closest live `PlayerController` by distance.
   Give `MoveTo` its current position. A position doesn't follow a player on its own.
   `Stop()` if there's nobody left or the target is within reach and visible. The engine's
   own `MoveToTask` refreshes a moving target after half a second.
5. 🔶 Check both reach and line of sight before dealing damage. A thin wall can
   separate two nearby characters. Ignore the enemy's own hierarchy in the trace. Allow a hit
   on the player or its children. Use a cooldown so standing together costs a predictable
   amount of health. See the example below.

**Many NPCs?** `Scene.GetAll<T>()` allocates on every call (a small query, not a list:
`Scene.ObjectIndex.cs:172–176`). To avoid that, keep one
list, `Clear()` it and pass it to `Scene.GetAll( list )`. 🔶 Measure before you share the
player list between NPCs or spread their decisions over frames: topic [performance](performance.md),
"Many characters". What many enemies cost the host's upload, and how to send less:
[networking-at-scale](networking-at-scale.md).

## Jumps, drops and ladders

- Turn on `GenerateLinks` in the scene navmesh settings. It defaults off. Set `AgentMaxDrop`,
  `AgentMaxJumpDistance` and `AgentMaxJumpHeight`. For ladders use active, non-dynamic
  `BoxCollider` triggers tagged `ladder`. Generated links aren't saved with the scene.
- Place a `NavMeshLink` yourself for a specific crossing. A plain agent accepts all types by
  default. Turn off `AllowAllLinkTypes` and choose `AllowedLinkTypes` to limit it. An empty
  list then permits plain links only.
- An agent crosses automatically by default. For custom traversal turn off `AutoTraverseLinks`,
  handle `LinkEnter`, read `CurrentLinkTraversal`, move with `SetAgentPosition` and finish
  with `CompleteLinkTraversal()`. `NavigationLayer` takes over this job for walking NPCs.

## Blocked and expensive routes

🟡 Last checked 2026-12-21 · `NavMeshArea.cs:8–47,67–75,125–133`, `NavMeshAreaDefinition.cs:8,16–24`,
`NavMeshAgent.cs:91–110`, `NavMesh.Areas.cs:117,138–152,209–222`.
Shape a `NavMeshArea` with `SceneVolume`. The old `LinkedCollider` is obsolete.
For a wall [placed in play](level-building.md#building-during-play), enable a blocker over its footprint.
**IsBlocker defaults on** and cuts that ground out of the navmesh for all agents. It cuts exactly
its shape: set `Margin` to the agent radius so agents keep as far from it as from a wall.
On a box volume the margin extends sideways only. Moving the volume repeatedly costs tile rebuilds.

To leave a route open, turn off `IsBlocker` and assign a `NavMeshAreaDefinition` to `Area`: a
**NavArea Definition** asset (`.navarea`). Raise its `CostMultiplier` (1 to 100) on less desirable
ground. 1 is normal cost. A more expensive route can still win. To ban it for some agents, add the
definition to their `ForbiddenAreas`. If `AllowedAreas` lists any areas, the agent may cross only
those marked areas. A ban wins if both lists include it.
Choose separately whether each agent may cross unmarked ground with `AllowDefaultArea`.

## Build a character with BaseNpc

1. Assign a `SkinnedModelRenderer` to `Renderer` (with the tools, [by code](agent-tools.md#traps)). For walking add `NavigationLayer` and
   `NavMeshAgent`. Add a collider for hits and a `Rigidbody` for physical interactions.
   The layer defaults to **Physics**. A body with a solid collider can push and be pushed.
   **Kinematic** keeps the body on its route during ordinary walking.
2. `AnimationLayer` is added automatically. `CitizenNpcAnimator` still ships for the
   Citizen graph. For another rig, supply an animator that reads the layer's movement,
   grounded state and look target and drives that model's graph or sequences.
3. Add `SensesLayer` for perception. A schedule is an ordered list of tasks. Return a
   schedule from `SelectSchedule()`. To track a moving target use a `MoveToTask` with a
   GameObject and a stopping distance. For direct control use
   `Movement.MoveTo( destination, stopDistance: 32f )` and `Movement.Stop()`.
4. Inspect **Show Debug Overlay** for the active schedule and layer state. The host runs
   thinking, sensing and movement. Network-spawn runtime NPCs as above.
5. For a seated NPC the host can call `EnterSeat( chair )`. While seated it runs
   `SeatedThink` in place of `Think` and counts as the occupant until `ExitSeat()`.

## Allies, enemies and NPC equipment

🟡 Last checked 2026-12-21 · `BaseNpc.Disposition.cs:6–24,32,48–80,108–170`, `SensesLayer.cs:54–57,116,290–360`,
`NpcSensingSnapshot.cs:28–45`, `Factions.cs:22–29`, `BaseCombatNpc.cs:7–29,61–79,326–364,548–591`,
`BaseNpcInventory.cs:10–26`, `BaseInventoryComponent.Ammo.cs:15–18,41–53`, `BaseAmmoResource.cs:19`,
`BaseCombatWeapon.Ammo.cs:25,42,86–107,138–159,286–307`, `FireWeaponTask.cs:56–67`,
[Senses](https://sbox.game/dev/doc/gameplay/npcs/senses.md), [Combat](https://sbox.game/dev/doc/gameplay/npcs/combat.md).
Start with `BaseCombatNpc` (default `Factions.Enemy`: hostile to players, allies and citizens).
Add `SensesLayer` and include the right players or NPCs in **Targets**. The host scans
periodically. Without senses it won't spot anyone. Senses see only objects with a
`PlayerController` or a `BaseNpc`, and only with an active `Component.IDamageable` on them or a
child. A stock player has none ([Traps](#traps)). Set `Faction` on the host. Relationships go one way.
In `SetupRelationships()`, call the base to keep defaults, then `SetRelationship` for each faction
you want to change. A relationship set for one GameObject (`npc.SetRelationship( other, … )`, on
the host) wins over its faction. The base fallback is neutral. Every player counts as faction
`player`: to tell teams of players apart, set per-player relationships on the host or override `GetRelationship( other )`.

For the nearest visible enemy use `Senses.FindNearestVisible(Disposition.Hostile)`, then check
`BaseNpc.IsLiveTarget( target )`: the search works from the last scan and doesn't recheck that the target can still be hurt.
`BaseCombatNpc` picks its target with `FindBestTarget()` instead. Highest priority wins, then nearest.
On the host, `Scene.GetSystem<NpcSystem>().EmitStimulus(...)` can give NPCs a place to investigate.
Senses pick the nearest stimulus whose radius reaches the NPC; hearing range doesn't apply (`NpcSystem.Stimulus.cs:16–43`).

Assign a child `BaseCombatWeapon` to **Weapon** or put prefabs in **Weapon Choices** for a
random pick at spawn ([combat](weapons-and-inventory.md#swords-arrows-and-explosions)). The NPC
attacks only while it holds an active weapon. With no inventory, the host adds a `BaseNpcInventory`
itself. It skips player input and has unlimited reserve for defined ammo. For finite ammo, put a plain
`BaseInventoryComponent` on the NPC's own object. Give the weapon a `PrimaryAmmoType` (a
`BaseAmmoResource`) or its [reserve is bottomless](weapons-and-inventory.md#traps). On first pickup
the weapon adds `StartingAmmo` (default 0) only if that type's pool is empty. The type's `MaxReserve`
caps the pool. If you override `GetAmmo` and `TakeAmmo` to keep the reserve
elsewhere, `StartingAmmo` and pickups still add to the hidden base pool through `GiveAmmo`, which
isn't virtual. The stock `BaseCombatNpc` doesn't check ammo before engaging (`BaseCombatNpc.cs:551–553`),
so it can keep engaging without firing. 🔶 Override `SelectSchedule` to skip engagement while
`Weapon.ShouldAvoid` is true. This checks the magazine, reserve and secondary ammo. Test an NPC that runs dry.

🟡 On death, the NPC skips its weapon drop if `CanBeDropped` is false (`BaseCombatNpc.cs:666–688`).

## Old patterns: don't use

- Unity's `SetDestination` doesn't apply. Use `agent.MoveTo( position )`. Avoid setting a
  fresh destination every frame.
- Sandbox's NPC README shows `investigate.Target`. Use `investigate.TargetPosition` as in
  `ExampleNpc.cs:40`. `FollowSchedule.Target` really does take a GameObject.

## Traps

- 🟡 **A chase with no damage.** Stock `PlayerController` has no health. Put a component
  implementing `Component.IDamageable.OnDamage( in DamageInfo damage )` on the player.
  See the [player health example](networking-basics.md#small-examples).
  Sources `PlayerController.cs:10`, `IDamageable.cs:8–29`.
- 🟡 **A motionless agent.** The navmesh starts disabled. `MoveTo` before agent setup can
  do nothing. After changing the level's collision layout, `Scene.NavMesh.SetDirty()`
  requests a rebuild over the following frames. Sources `NavMesh.cs:72–82,212–217`,
  `NavMeshAgent.cs:192,205–209`.
- **An enemy that stands still once the host has left.** The new host had no navmesh: the old host's code had
  switched it on after this player joined. ✅ lab run on 26.12.18. Players get that setting only as they join 🟡
  (`Scene.LoadSave.cs:462–466,558`). So enable the navmesh in the scene, or switch it on in `OnBecameHost` too, with
  `SetDirty()`. 🔶 (not run)
- **An enemy that jumps back when the host changes.** On a client the agent stays where the enemy first stood on that
  machine, and moving the enemy doesn't move it. Once that client is the host, the agent pulls the enemy back there.
  Keep the agent off on clients, as the chaser below does: switched on, it starts where the enemy stands. 🔶 Read in
  `NavMeshAgent.cs:190,205–209,245–252,379–398`, not run.
- 🟡 **Jitter.** Give one system control of the transform. A plain agent writes position
  by default. For a physics-driven NPC let `NavigationLayer` handle the handover.
  Sources `NavMeshAgent.cs:82,382–390`, `NavigationLayer.Physics.cs:49–64`.
- 🟡 **Following stops too far away.** `FollowSchedule` keeps its distance and its
  `FollowDistance` is internal. Use `MoveToTask` for close contact. Set schedule inputs
  every time you return one. `GetSchedule<T>()` reuses instances.
  Sources `FollowSchedule.cs:14–26`, Facepunch Schedules & Tasks.

## Small examples

A simple chaser, written for this guide. With a host, one client and a wall, it walked round to a standing player
and hit only from the open side, and both windows agreed within 3 units. ✅ lab run on 26.12.18. That run let the agent
write the position on the host only; here the agent itself is on only there ([Traps](#traps)). 🔶 Try that with moving
players, and with a host that leaves.
Use a receiver with a public `float Health` property on the controller's object: that
property is `IDamageable.Health`, which reads 0 when the class doesn't have one, so this
example would skip that player (`IDamageable.cs:29`).
The warning `SB3003` about `nextSearch` is harmless here: a new host searches at once.
Tune the chest height, reach and timing to your models. Distance here is straight-line
distance. If players can be on disconnected islands, also check reachability.

```csharp
public sealed class Chaser : Component
{
    [RequireComponent] public NavMeshAgent Agent { get; set; }
    [Sync( SyncFlags.FromHost )] public TimeUntil NextHit { get; set; }
    private TimeUntil nextSearch;

    protected override void OnStart() => Agent.UpdateRotation = true;   // face the way it walks

    protected override void OnFixedUpdate()
    {
        Agent.Enabled = Networking.IsHost;
        if ( !Networking.IsHost || !nextSearch ) return;
        nextSearch = 0.3f;

        PlayerController target = null;
        float nearest = float.MaxValue;
        foreach ( var player in Scene.GetAll<PlayerController>() )
        {
            if ( player.GetComponent<Component.IDamageable>() is not { Health: > 0 } ) continue;
            float distance = WorldPosition.Distance( player.WorldPosition );
            if ( distance >= nearest ) continue;
            nearest = distance;
            target = player;
        }

        if ( !target.IsValid() ) { Agent.Stop(); return; }
        if ( nearest > 64f || !CanReach( target.GameObject ) )
        {
            Agent.MoveTo( target.WorldPosition );
            return;
        }

        Agent.Stop();
        if ( !NextHit ) return;
        NextHit = 1f;
        var victim = target.GetComponent<Component.IDamageable>();
        victim.OnDamage( new DamageInfo( 10f, GameObject, null ) );
    }

    private bool CanReach( GameObject target )
    {
        var up = Vector3.Up * 32f;
        var tr = Scene.Trace.Ray( WorldPosition + up, target.WorldPosition + up )
            .IgnoreGameObjectHierarchy( GameObject ).Run();
        // target.IsDescendant( x ) is true when x is inside the target's hierarchy.
        return !tr.Hit || tr.GameObject == target ||
            (tr.GameObject.IsValid() && target.IsDescendant( tr.GameObject ));
    }
}
```

🟡 For the schedule route, Facepunch's NPC introduction uses this override inside a
`BaseNpc` subclass with `Sandbox.Npcs` and `Sandbox.Npcs.Schedules` in scope.

```csharp
protected override BaseSchedule SelectSchedule()
{
    return GetSchedule<WanderSchedule>();
}
```

## Read more

- [Navigation](https://sbox.game/dev/doc/gameplay/navigation.md), [Agent](https://sbox.game/dev/doc/gameplay/navigation/navmesh-agent.md), [NPCs](https://sbox.game/dev/doc/gameplay/npcs.md), [Schedules](https://sbox.game/dev/doc/gameplay/npcs/behaviour.md), [Movement](https://sbox.game/dev/doc/gameplay/npcs/movement.md)
- [NavMeshAgent API](https://sbox.game/api/Sandbox.NavMeshAgent.md), [BaseNpc API](https://sbox.game/api/Sandbox.Npcs.BaseNpc.md)
- [Engine NPC layers](https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Engine/Scene/Components/Game/Npc/Layers), [Sandbox example](https://github.com/Facepunch/sbox-public/blob/26.12.18/game/addons/sandbox/Code/Npcs/Examples/ExampleNpc.cs)
