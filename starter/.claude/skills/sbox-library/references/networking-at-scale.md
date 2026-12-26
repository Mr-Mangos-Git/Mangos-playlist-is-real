# Networking at scale: many players, many enemies, real connections

Label: 🟡 sourced (✅ and 🔶 where marked) | s&box 26.12.18 | Last checked: 2026-12-24 | Sources: the engine's networking code and dev tools at the tag, the docs' `networking/` pages, trials on Facepunch's own network simulator
API types: Sandbox.Networking, Sandbox.Connection, Sandbox.Component.INetworkVisible, Sandbox.Component.INetworkSnapshot, Sandbox.NetworkFlags, Sandbox.Rpc, Sandbox.NetFlags, Sandbox.SyncFlags

For more than a few players, for many networked objects, and for the first evening with real people. Who may write what,
spawning, owners and the host leaving come first: [networking-basics](networking-basics.md).

**The numbers here** come from trials on Facepunch's network simulator 🟡: s&box's own networking code and compression, 16 players,
60 frames a second, 50 ms each way, 1% lost. No Steam, internet line or editor took part. These are workload examples. The original fixture
and raw samples are unavailable here, so they cannot establish a supported player or enemy count.
Use the [measurement procedure](#measure-it) below before recommending a limit.

## Contents
- What s&box offers, and which to pick
- A play-test with friends, before you publish
- What the host has to send
- Many enemies: send less
- Who gets what
- Joining a game in progress
- Measure it
- Lag and fairness
- Traps
- Small examples
- Read more

## What s&box offers, and which to pick

| Need | Pick |
|---|---|
| Friends in a game you haven't published | Host from the editor (next section) |
| What costs the most | `perf_network` with `seconds: 10` on the host, while people play |
| Enemies far from a player | `Component.INetworkVisible` on the root, with `Network.AlwaysTransmit` off ([its limit](#who-gets-what)) |
| Hundreds of walking enemies that everybody sees | Send where each one is going, not where it is 🔶 |
| A thousand and more | No objects: plain data on the host, packed into small messages 🟡 |
| An effect or a message for some players only | `using ( Rpc.FilterInclude( … ) )` around the broadcast |
| An effect that may get lost | `[Rpc.Broadcast( NetFlags.Unreliable )]` |
| Data of your own for someone who joins late | `Component.INetworkSnapshot` |
| A player's connection on their HUD | `Connection.Local.Ping` and `Connection.Host.Stats.ConnectionQuality` (0 to 1); both 0 on the host |
| No player's PC as the host, or a host with too little upload | A dedicated server (Read more) |

## A play-test with friends, before you publish

Nothing needs publishing: a friend's s&box gets the game from your PC. Read in the engine and the docs 🟡, not yet tried with two
Steam accounts, so start with **one** agreed tester.

**Before hosting**, agree with the owner who can join, what may be downloaded and cached on
another PC and what evidence the tester consents to share. Use a stripped test project with an
approved file list. Check redistribution rights in `docs/ASSETS.md`. Remove private logs,
names, credentials and unreleased extras, including unused assets. Put a harmless dummy file
with the private material you exclude. Confirm it is absent from the test package before inviting
anyone. At the first approved join, compare the received files to the list and check the dummy
is absent there too. Stop if you cannot confirm the scope. Collect only necessary redacted
evidence and agree when to delete it.

**Friends Only can admit onward invites** ([JoinAccess.cs](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Engine/Systems/Networking/System/JoinAccess.cs#L7-L16)).
Use the following route only if that audience is acceptable. Test invitation behaviour only with
approved participants. A private source repository cannot prevent recipients retaining a download.

1. **You, in the editor, before you press Play:** click the network icon in the header bar and set **Lobby Privacy** to **Friends
   Only**. The editor uses this setting and not the game's own. It starts as Private, and is Private again after an editor
   restart. (In editor code: `EditorUtility.Network.HostPrivacy`. Whom to let in is the owner's decision: ask first.)
2. **Start the game** so that it makes its lobby (`NetworkHelper`, your own `CreateLobby`, or **Start Hosting** in that menu).
3. **Check it:** type `status` in the console (in the editor, the **Console** tab beside the Asset Browser). The first line must
   say `(friends only)`. The line under the map's name counts the players against the limit, such as `1/16 players`; you count as
   one. The limit is the project's **Maximum Players** (Project Settings > **Multiplayer**), unless your code sets one.
4. **Your friend** needs s&box (free on Steam), up to date, and must be **the host's own** Steam friend. In s&box's main menu the
   people icon in the bar at the bottom opens the friends list, with a play arrow beside the host. Or: in the console (the key left
   of **1** opens it), type `connect` and the number after `Lobby Id` in the host's `status`. Joining players
   may be able to invite others. Keep the test to the agreed audience.
5. **Refused?**
   - "This lobby is Friends Only": neither a friend of the host nor invited.
   - "This game is private": step 1 was missed; set it, stop and start again.
   - "The server is on a newer version of s&box than yours": the friend restarts Steam. "…on an older version": that's **you**.
     Close the editor, let Steam update s&box, and start again at step 1. Better: everybody lets it update before the evening.
   - "Failed to compile code archives": the reason is in the friend's log (in Steam, right-click s&box > **Manage** > **Browse
     local files** > `logs` > `sbox.log`). Errors while they play are only in there too: request only the relevant redacted lines with permission.

**The first join is a big download from the host's PC** 🟡: every compiled file under the project's `Assets/` (they end in `_c`),
used or not. For example, 500 MB sent separately to 15 friends over a shared 20 Mbit/s upload
takes at least 50 minutes at that rate. Schedule approved joins ahead of the test. Large files
(64 KB and up) can stay on their PCs for the next session with **the same host**. Changed files
are sent again. Packages from sbox.game come from there. This editor-hosted transfer is separate
from joining a published game through s&box's menu.

**Somebody who downloads while the others play can fill the host's line,** and then everybody lags 🟡: files go out at up to 8,192
KiB a second (67 Mbit/s). So on the evening itself, before anybody joins, type in the host's console `net_server_download_rate 1000`
and `net_send_rate 1000`. That's KiB a second: about 8 Mbit/s while one friend downloads, more with several, so let people back in
one by one. For half your line, take your upload in Mbit/s times 60. An editor restart sets both back.

**During the evening:** code changes reach friends while they play, so save nothing half-finished. **Stop** in the editor ends the
game for them too ("The host has left the game"): tell them first, and after the next **Play** they join again. To let them play
on without you, choose **Disconnect** in the network menu instead: the friend who joined first becomes the host, unless the
project sets **Destroy Lobby When Host Leaves** ([what survives](networking-basics.md#when-the-host-leaves)).

## What the host has to send

In a lobby each player's PC sends what it controls straight to every other player, and the host sends everything no player owns.
In the simulated workload the host's upload grew with the number of moving enemies and recipients.

| 16 players moving, and… | The host's upload |
|---|---|
| nothing else | 0.3 Mbit/s (each player sends as much) |
| 50 enemies that move and turn all the time | 3.4 |
| 100 | 6.5 |
| 300 | 19 |
| 1,000 | 63 |
| 300, with 8 players | 8.9 |
| 300, all standing still | 0.3 |

- **Only changes are sent,** 30 times a second. About a second after its last change an object goes quiet and costs nothing.
- **Sending takes bandwidth and frame time.** The simulation reports 3 ms for 1,000 movers,
  about 18% of a 60 FPS frame budget. Measure the entire frame on real hardware. A saturated line
  can cause packet loss and delayed or jerky movement on clients even when the host looks smooth.
  Measure client response and leave upload headroom for bursts.
- **These enemies are bare objects:** a place, a turn, a health value. Facepunch's `BaseNpc` and a `CharacterController` also sync
  their speed: with that, 300 took 33.5 Mbit/s, not 19. A moving `Rigidbody` syncs its speed and its spin. For a crowd, take a
  plain object with a `NavMeshAgent` and your own component.
- **A spawn costs too,** and goes to every player, near or not: the whole object as text. To 15 friends, 300 enemies with a model, an
  agent and a collider took 6.4 MB, or 2.6 seconds of a 20 Mbit/s line; clothes and bone objects add more. Spread a wave over some
  seconds, or spawn it inside one `using ( Scene.BatchGroup() )`: that took a third.
- **A player whose PC can't reach another directly** goes through the host, and adds to its upload.

## Many enemies: send less

All for the 300 enemies above. Do the first that fits your game, measure, then the next:

| Change | The host's upload |
|---|---|
| None | 19 Mbit/s |
| Send each enemy only to players near it (27 of the 300 were within 1,500 units of one player) | 1.5 |
| Send a goal (a new one every 2 seconds), and let every PC walk its own copy there 🔶 | 0.7 |
| No objects: plain data, packed | 3.7 (for 1,000: 11.6, not 63) |
| Leave the rotation out: each PC turns the model the way it moves (not for one that aims or sidesteps) | 14 |
| `net_update_rate 15` in the host's console (30 is normal; game code can't set it): everything arrives later | 9.5 |
| Also sync speed for animation. Compare visible quality before dropping it | 33.5 |

- **The first two are under [Small examples](#small-examples).** "Near" saves nothing where everybody sees the whole map, and is only
  for a game that ends when its host leaves ([why](#who-gets-what)).
- **Plain data** 🟡, as measured in the simulator:
  - The host keeps the enemies in an array of structs. One networked component sends them 10 times a second with an unreliable RPC
    that takes a `byte[]`: 9 bytes for each one that changed (id, place on flat ground in small steps, turn, state), and every one
    once a second, for late joiners and lost messages. Keep each message to one packet 🟡 ([below](#who-gets-what)).
  - Deaths go in a reliable RPC, and so does a list of who is alive, every few seconds: a late message can bring a dead enemy back.
    Give every one of these RPCs `NetFlags.HostOnly`, or any player's PC can send false ones.
  - Each PC makes its own objects for the enemies near its camera, flagged `NotNetworked` 🔶 ([why](networking-basics.md#traps)), and
    slides them between the last two places it heard of.
  - Keep the byte layout in one class, with a unit test that packs and unpacks it.
  - The price: no `NavMeshAgent`, collider or `[Sync]` on them, so your code does that work. And when the host leaves, they
    are gone, unless a `GameObjectSystem` also writes them with `Component.INetworkSnapshot` 🟡
    ([below](#joining-a-game-in-progress)). Start with objects; change over when the measurement says so.
- **Rotation:** `enemy.Network.Flags |= NetworkFlags.NoRotationSync;` on the host, before `NetworkSpawn`. A client may then turn
  its own copy, which it can't otherwise. Turned every frame towards where they had moved, copies were 1 degree off on average.
- **Walking speed, for the animation:** each PC works it out the same way, from how far its copy moved. Don't sync it for a crowd.
- **Let enemies rest:** one that stands still is free, so don't nudge its position every frame.
- **Their thinking, routes and animation** cost frames, not upload: [performance](performance.md#many-characters).

## Who gets what

- **Objects.** `AlwaysTransmit = false` alone hides nothing on a map without Hammer visibility
  ([the rule](networking-basics.md#traps)). `INetworkVisible` on the root is asked on the PC that controls the object: for enemies,
  the host. `connection.DistanceSquared( position )` measures from that player's main camera (with none, from 0,0,0).
- **A hidden object is switched off on that player's PC** after 2 seconds, and back on at once when it's seen. RPCs on it still
  arrive. Someone who joins gets it only when they first see it. So a minimap or a count made on a client has only the near ones:
  sync such a number from the host. To show "last seen here", keep a local stand-in.
- **If that player becomes the host,** an enemy that was hidden from them can stay switched off for good, even up close, and then
  nobody runs it 🟡. So hide enemies only in a game that ends when its host leaves (**Destroy Lobby When Host Leaves**).
- **Messages.** `Rpc.FilterInclude` and `Rpc.FilterExclude` take a connection, a list or a test, in a `using`. They decide whether
  the caller runs it too. One inside another throws.
- **Unreliable messages** can get lost, whole. Keep them to one packet (about 1,100 bytes) and to things nobody misses: a spark,
  never damage or money.

## Joining a game in progress

A joiner gets every networked object that isn't hidden from them, with its synced values. What isn't in those (blocks a player
placed, kept in an array), a component or a `GameObjectSystem` adds with `Component.INetworkSnapshot`: `WriteSnapshot` on the
host, `ReadSnapshot` on the joiner. Slow work with it goes in a component's `OnLoad`, which the loading screen waits for. When the
host leaves, the new one reads a `GameObjectSystem`'s data again, but not a component's on an object it already has.
`net_dump_snapshot` (console, on the host; a cheat) writes what a joiner would get, with the size of each part.

## Measure it

🔶 **Proposed repeatable experiment.** These are suggested settings for a new comparison.
They do not reconstruct the original trials.

1. Keep a fixture with the scene, movement script, seed, revision, engine build, CPU, GPU,
   resolution and graphics settings. Record host and client roles and connection type. Start
   in the simulator with 16 players, 300 all-visible moving enemies, 60 FPS, 30 updates/s,
   50 ms each way, 1% loss and a fixed position, rotation and health payload.
2. Warm up for 10 seconds, capture 60 seconds and repeat at least three times. Change one
   factor per trial. Add velocity, then compare against the baseline again with a slower
   connection, a spawn burst or a late join. Record actual rates and any changed conditions.
3. Keep raw samples with timestamps, wire upload, total CPU and GPU frame times, spawn and
   join costs, input-to-visible-response delay, late actions and visible errors. Report median,
   95th percentile and worst frames per run. Include dropped updates and motion glitches.
   Compare optimisations only if play quality still meets the same agreed threshold.
4. Repeat the same workload on separate PCs with the approved audience. Record actual counts
   and limitations. Keep simulator, single-PC and real-network charts separate. Retain a
   reproducible, redacted fixture and measurements with the report.

- **`perf_network`** (a tool; `seconds: 10`): each connection's ping, quality and KiB a second. On the host it shows the upload; on a
  client also the host's frame rate. Its lists of what used it count before compression, and a broadcast once.
- **`profiler_network`** counts that way too: use its **Wire** rows for upload.
- **Without the tools,** in the console: `net_diag_record 1`, play, then `net_diag_dump` writes every RPC and synced value to a file.
  `net_debug_culling` and `net_debug_dormancy` (cheats) show what is hidden and what is asleep.
- **Before the evening:** two windows on one PC with a lag of 75 and some loss
  ([how](testing-and-verifying.md#a-second-instance-and-the-host-leaving)); set both back to 0 afterwards. They share one processor
  and no internet line, so that tests behaviour, not whether your line copes. `perf_network` shows 0 for the second window; what one
  player costs is in the sent **Wire** rows of `profiler_network`, after a `profiler_capture` on the host.

## Lag and fairness

- **Everybody sees the others in the past:** two updates (67 ms at 30 a second) plus the trip.
- **Hits:** the engine's weapons let the shooter's PC decide what it hit, and the host may refuse
  ([claims](weapons-and-inventory.md#damage-and-hit-effects)). The engine has no lag compensation: nothing puts targets back where
  the shooter saw them.
- **A timed action** (a block, a dodge) reaches the host late by the trip there, on top of the late picture. 🔶 Let the host hold a hit
  on that player before it lands, for twice their `Ping` plus those 67 ms, and count a block that arrives meanwhile. Never hold it
  longer than a limit you choose (0.25 seconds, say), or a bad line becomes an advantage. (`Ping` is half the round trip.)
- **When a player's line drops,** they are out after 60 seconds without the host. The others see them stand still for up to 120.

## Traps

- **A synced plain `List` or `Dictionary`** keeps its object awake for good, as `SyncFlags.Query` does: use `NetList` and
  `NetDictionary`.
- **A value sent less than about 6 times a second isn't smoothed:** it rests, then jumps. A slow sync of your own needs its own
  smoothing.

## Small examples

Each enemy only goes to players within reach. On the enemy's root, in the prefab; the host also sets
`enemy.Network.AlwaysTransmit = false;` before `NetworkSpawn`. Make the reach longer than anybody can see or shoot. Only for a game
that ends when its host leaves ([why](#who-gets-what)).

```csharp
public sealed class SeenFromNear : Component, Component.INetworkVisible
{
	[Property] public float Reach { get; set; } = 4000;

	public bool IsVisibleToConnection( Connection connection, in BBox worldBounds )
		=> connection.DistanceSquared( worldBounds.Center ) < Reach * Reach;
}
```

🔶 A walker that sends its goal, its speed and when it set off. In the simulator 300 of them, each with a new goal every 2 seconds, were 6
units off the host's own on average (11 at most) at 50 ms each way. Someone who joined late, loaded slowly, or came back after 19
seconds out of reach had them in the right place too. They walked straight lines on flat ground. Round walls, let the host ask for
the route (`Scene.NavMesh.CalculatePath`) and call `GoTo` at each corner, so that no PC needs an agent: not tried. In a chase, send
a new goal only when the target has moved a good bit.

```csharp
public sealed class GoalWalker : Component
{
	public record struct Leg( Vector3 From, Vector3 To, float Start, float Speed );
	[Property, Sync( SyncFlags.FromHost )] public float Speed { get; set; } = 120;    // synced so that a new host has it too
	[Sync( SyncFlags.FromHost )] public Leg Current { get; set; }

	// The host calls these: the first once, before NetworkSpawn; the second for a new goal, and after a push or a new Speed.
	public void Prepare() => Network.Flags |= NetworkFlags.NoTransformSync;
	public void GoTo( Vector3 goal ) => Current = new Leg( WorldPosition, goal, Time.Now, Speed );

	protected override void OnFixedUpdate()
	{
		if ( Current == default ) return;
		var way = Current.To - Current.From;
		var done = Current.Speed * (Time.Now - Current.Start);    // Time.Now follows the host's clock on every PC
		WorldPosition = done >= way.Length ? Current.To : Current.From + way.Normal * done;
		way = way.WithZ( 0 );
		if ( way.Length > 1 ) WorldRotation = Rotation.LookAt( way );    // the flag stops the turn too; to aim, turn a child on every PC
	}
}
```

## Read more

- Docs: [Testing multiplayer](https://sbox.game/dev/doc/networking/testing-multiplayer.md), [Network visibility](https://sbox.game/dev/doc/networking/network-visibility.md), [Custom snapshot data](https://sbox.game/dev/doc/networking/custom-snapshot-data.md)
- A dedicated server: [set-up](https://sbox.game/dev/doc/networking/dedicated-servers.md), [with a project from your PC](https://sbox.game/dev/doc/networking/dedicated-servers/running-local-projects.md)
- Engine at the tag: [networking](https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Engine/Systems/Networking), [scene networking](https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Engine/Scene/Networking)
