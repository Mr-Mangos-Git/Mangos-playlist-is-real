# Networking basics: who decides what in a multiplayer game

Label: 🟡 (✅ where marked) | s&box 26.12.18 | Last checked: 2026-12-21 (our own tests: 2026-12-26) | Sources: the engine at the tag
(`engine/Sandbox.Engine/Scene/Networking`, `Systems/Networking`, `GameObject.Network.cs`,
`Sandbox.CodeUpgrader`), Facepunch's Sandbox game (`game/addons/sandbox/Code`), docs `networking/`
(commit 9ac735b), our own tests
API types: Sandbox.Networking, Sandbox.Connection, Sandbox.SteamId, Sandbox.SyncAttribute, Sandbox.SyncFlags, Sandbox.Rpc, Sandbox.NetFlags, Sandbox.NetworkMode, Sandbox.NetworkOrphaned, Sandbox.OwnerTransfer, Sandbox.NetworkHelper, Sandbox.Network.LobbyConfig, Sandbox.Network.LobbyPrivacy, Sandbox.NetworkingSettings, Sandbox.Component.INetworkListener, Sandbox.Component.INetworkSpawn, Sandbox.Component.INetworkVisible, Sandbox.IGameObjectNetworkEvents, Sandbox.RealTimeSince

## Contents
- Who writes what: read this first
- What s&box offers, and which to pick
- Reading client input on the host
- Setting up: a lobby and a player per connection
- Ownership and permissions
- Rejoining after a drop
- When the host leaves
- Old patterns: don't use
- Traps
- Small examples
- Read more

## Who writes what: read this first

Check the object hierarchy and the writer separately. The cases below follow Facepunch’s
[Sync Properties](https://sbox.game/dev/doc/networking/sync-properties.md) guide (9ac735b).
Verify them on the installed build with the two-player checks in `docs/TESTING.md` §6. 🟡

| Thing | Who may write or call it | Otherwise |
|---|---|---|
| Plain `[Sync]` on a networked `Object` root | The root owner, or host when unowned | Proxy writes are dropped |
| Plain `[Sync]` on its `Snapshot` descendant | Same root owner, or host when unowned | Shares updates through the root. A separate spawn is unnecessary |
| `Snapshot` without a networked ancestor | No network owner for ongoing updates | The initial snapshot can reach a joiner. Later changes do not replicate |
| `[Sync( SyncFlags.FromHost )]` on that networked root or descendant | **The host only**, whoever owns the object | A client's write is dropped |
| `[Sync]` on a `GameObjectSystem` | The host | Dropped |
| `[Rpc.Broadcast]` | **Anyone**, unless `NetFlags.HostOnly` or `OwnerOnly`; runs on everyone, the caller too | With `HostOnly`, a client's call does nothing anywhere |
| `[Rpc.Host]` | **Anyone** can call by default. Only the host runs it. `NetFlags.OwnerOnly` limits calls to the object's owner (the host if unowned). Even the host can't call on a client's object with that flag. On a static or `GameObjectSystem` RPC it means host only. 🟡 Last checked 2026-12-21 · `Rpc.InstanceRpc.cs` 10–15, 21–41, 78, 118 and `Rpc.StaticRpc.cs` 80 | Check `Rpc.Caller` or use `OwnerOnly` to limit who calls. The host must still check the arguments either way. |
| `[Rpc.Owner]` | Anyone; runs on the owner, or on the host when there's no owner | |
| `NetworkSpawn`, destroy | Clients may by default (per-connection permissions); never an object they don't own | Nothing happens. A refused destroy logs a warning; a refused spawn may log nothing (below) |
| Trigger and collision callbacks | Run on **every** machine | Award points and destroy on the host |

So, for a game where the host decides (`docs/CODING_STANDARDS.md` §1.7):
- Anything that decides the game (health, score, round state, a timer): `[Sync( SyncFlags.FromHost )]`,
  written only inside `if ( !Networking.IsHost ) return;` code. Players own their player object, so a
  plain `[Sync]` health lets a client set its own and drops the host's writes. 🟡
- A client asks: `[Rpc.Host]`, then check `Rpc.Caller` before acting. 🟡
- RPCs are sent reliably unless the flags include `NetFlags.Unreliable`, or `NetFlags.DiscardOnDelay` without
  `NetFlags.Reliable`. Adding only a permission flag such as `NetFlags.HostOnly` keeps them reliable
  (`Rpc.Attributes.cs:22–28,47,60,73`, checked 2026-12-22). 🟡
- The host tells everyone: `[Rpc.Broadcast( NetFlags.HostOnly )]`; a plain broadcast lets any client
  fake a death or a kill-feed line. Facepunch's Sandbox game does this. 🟡
- A one-off event ("died", "round over") is an RPC, not a flag: `[Sync]` only promises the latest value
  arrives, not every value in between. 🟡

## What s&box offers, and which to pick

- **`IsProxy`** means "this machine doesn't simulate this object": false for its owner (and for the
  host when it's unowned), true for everyone else. A child object answers for its network root.
  `if ( IsProxy ) return;` at the top of `OnUpdate` keeps input and movement to the owner. 🟡
- **`Networking.IsHost`** for host work. It's also true with no network session (single player, editor
  play), so host-gated code still runs there. 🟡
- **`NetworkMode`** on each GameObject: 🟡
  - `Snapshot` (**the default**) shares a networked ancestor's owner and ongoing `[Sync]`
    updates. An independent scene snapshot has only the initial copy for a joiner.
  - `Object`: its own networked object, with an owner, `[Sync]` and RPCs. A scene object saved as
    `Object` becomes an unowned networked object when the scene loads; the host simulates it.
  - `Never`: kept off the network, with one exception: a host hand-over copies the old host's `Never`
    objects (not the map's own, nor ones flagged `NotNetworked`) to the new host (`SceneNetworkSystem.cs:637–643,1256–1276`,
    `GameObject.Serialize.cs:93,107–108`, engine test `GameObjects/HostMigration.cs:352–363`, checked
    2026-12-22). What that does to things each machine made for itself: [Traps](#traps).
- **Spawning at runtime:** `GameObject.NetworkSpawn` sets the mode to `Object` itself, so a player
  prefab doesn't need it set first. Three forms, three owners: 🟡
  - `go.NetworkSpawn()`: the caller's connection owns it.
  - `go.NetworkSpawn( connection )`: that connection owns it (the host spawning a player).
  - `go.NetworkSpawn( true, null )`: unowned; the host simulates it. **Use this for things the game
    controls** (enemies, pickups, props), as the Sandbox game does for props.
- **Clone a player switched off, then spawn it:** `prefab.Clone( where, startEnabled: false )`. `NetworkSpawn` sets
  the owner first and switches the object on after. Cloned switched on, it wakes with no owner yet, and a `Dresser`
  on `OwnerConnection` leaves it bare on the other players' screens. ✅ lab run on 26.12.18 (example:
  [Small examples](#small-examples)). On the host `IsProxy` is still false in `OnAwake` and `OnEnabled` while it spawns
  somebody else's player: set up a HUD or a camera for the owner in `OnStart` (how: the next point). 🟡
  (`NetworkObject.cs:28–33,150–160`)
- After spawning, later added components or children aren't sent: call `Network.Refresh()`. 🟡 It also puts every other
  machine's copy back to what the sender has: where it stands, what is switched on or off, `[Property]` values, and what
  that machine added in code (that goes, unless flagged `NotNetworked`: [Traps](#traps); a component has its own flag,
  `ComponentFlags.NotNetworked`). So let a component on the player switch the owner's HUD or camera:
  `Hud.Enabled = !IsProxy;` in `OnStart`, and again in `OnRefresh`. 🔶 (`GameObject.Serialize.cs:483,615–629,1039–1059`;
  not run in the editor)
- **Setting `NetworkMode` with the tools:** for a scene object, `run_csharp` with play stopped: find it in
  `Editor.SceneEditorSession.Active.Scene`, set `NetworkMode = NetworkMode.Object`, then mark the scene and save
  ([how](testing-and-verifying.md#traps)). For a prefab: `asset_read`, set the root's `"NetworkMode"` (0 Never,
  1 Object, 2 Snapshot), `asset_write` it all back. ✅ lab run on 26.12.18 (the values; no second player)
- **Collections:** `[Sync] NetList<T>` and `NetDictionary<K,V>` send only changes; only the controller
  can change them. `[Change]` doesn't fire for their contents: use their `OnChanged`. A plain
  `List<T>` with `[Sync]` gets warning `SB3007`. 🟡
- **What `[Sync]` and RPC arguments carry:** any struct, `string`, and references to a `GameObject`,
  `Component`, `GameResource` or `Connection` (sent as its id). `SyncFlags.Interpolate` smooths `float`, `double`,
  `Vector3`, `Angles`, `Rotation`, `Transform`; the object's own transform is interpolated already
  (`Network.ClearInterpolation()` for a teleport; it calls the networked object's
  `Transform.ClearInterpolation()`, so one of the two is enough: `GameObject.Network.cs:802–806`). 🟡
- **Sounds and effects are local.** `Sound.Play` in a handler plays only where it ran. Play it from a
  `[Rpc.Broadcast( NetFlags.HostOnly )]` the host sends, or from a synced change every machine reacts
  to. 🟡 An effect object each machine clones there needs the `NotNetworked` flag ([Traps](#traps)). 🔶
- **Players:** `Connection.Local`, `Connection.Host`, `Connection.All`, each with `DisplayName` and
  `SteamId`. `Connection.All` includes players still loading, and one who is just leaving
  ([Rejoining after a drop](#rejoining-after-a-drop)); to count players who are in the game, count the player objects you
  spawned in `OnActive`. Text and voice chat are built in (topic `platform-services`). 🟡

## Reading client input on the host

🟡 Last checked 2026-12-21 · `Connection.Input.cs:13-20,111-138,162-266`, `UserCommand.cs:8,22,50-53,172-190`,
`Scene.Network.cs:453-459`, `Scene.Tick.cs:466`, `GameInstanceDll.cs:559`, `Rpc.Attributes.cs:60`,
`GameObject.Network.cs:704`, `Connection.Static.cs:101-104`, `PhysicsSettings.cs:10`.
For held buttons, stick axes and aim, the host already gets samples at the network update rate.
Skip the per-frame RPC. Use each player's `Connection` (`Network.Owner`). It is null on an unowned
object, such as a bot, which has no client input, and on an object that isn't networked (never
network-spawned): `GameObject.Network.cs:672,704`, `Connection.Static.cs:101–104`. Plain `Input` is local:
in single player it is what to read on an object that isn't networked.
On that `Connection`, from its latest sample: `Down( action )` for a hold, `GetAnalog( InputAnalog.LeftStickX )`
for a controller axis and `AimAngles` for the angles of the client's main camera (an `Angles?`: can be null). Where a
player aims with a cursor (an overhead view, say), that's still the camera's angle: the cursor isn't
sent, so send its world point yourself ([clicks in the world](input-and-player.md#a-fixed-or-overhead-camera-and-clicks-in-the-world)).
A client can fake buttons, axes and aim. The host still has to check whether the action is allowed.

Remote `Pressed( action )` and `Released( action )` record whether a button went down or up.
With fixed update on (the physics setting `UseFixedUpdate`, on by default), the engine clears these
flags separately after each frame and each fixed step. Handle a press in `OnUpdate` or
`OnFixedUpdate`, not both, or it can count twice. `OnUpdate` also suits the host's own pad
([Input and forces](physics.md#traps)).
Several taps can merge. Delivery is unreliable, so a tap can go missing altogether.
For a one-off request that needs reliable delivery or extra details, use `[Rpc.Host]` and
[check the caller and arguments](#who-writes-what-read-this-first). See also
[Drivers and passengers](physics.md#drivers-and-passengers) and
[checking player movement](input-and-player.md#checking-and-correcting-owner-movement).

🔶 We found no built-in limit on how often a client may call a game's RPC (26.12.18). On an
`[Rpc.Host]` method, keep a `RealTimeSince` for each `Rpc.CallerId`, in one table per method for the
whole game, and ignore a call that comes too soon. Facepunch's chat does the same for messages, with
0.66 seconds between them (`Chat.cs:14,225–230`); its store on the connection is internal
(`Connection.KeyValues.cs:16,27`), so keep your own table. The host can't stop a plain
`[Rpc.Broadcast]` this way: that one [runs on everyone](#who-writes-what-read-this-first). Watch for
real presses ignored (the wait is too long, or calls the host makes itself, such as for its bots, all
count as one caller: `Rpc.cs:208`), and for a table that keeps players who have left. Read
2026-12-22, not run.

## Setting up: a lobby and a player per connection

No template networks anything (topic `project-setup`). Pick one: 🟡

| Way | When |
|---|---|
| **`NetworkHelper`** component in the startup scene | A quick start. Properties: `StartServer` (default true: makes a lobby when the scene loads), `PlayerPrefab`, `SpawnPoints` (else any `SpawnPoint` components, else its own position). It clones the prefab switched on and calls `NetworkSpawn( connection )` for each player: not for players who wear their own clothes (above). Nothing spawns if `PlayerPrefab` is empty, but the lobby is still made (`NetworkHelper.cs:40–63`) |
| **Your own `Component.INetworkListener`** | You decide teams, spawn points, what a joiner gets. Spawn in `OnActive`, when the client has finished loading |
| **A `GameObjectSystem` manager** (`INetworkListener` + `ISceneStartup`) | A game-wide manager with no object in the scene. Facepunch's Sandbox `GameManager` does this: lobby in `OnHostInitialize`, a player per connection in `OnActive`, tidy up in `OnDisconnected` |

- `INetworkListener`'s `AcceptConnection`, `OnConnected`, `OnActive` and `OnDisconnected` run **only on
  the host**. `OnBecameHost` runs on a new host, `OnHostChanged` on everyone else. 🟡
- **A lobby by hand:** `Networking.CreateLobby( new LobbyConfig { Privacy = LobbyPrivacy.Private,
  Password = "…", MaxPlayers = 8 } )`. `Privacy` is `Public`, `Private` (invite only) or
  `FriendsOnly`; also `Name`, `Hidden`, `DestroyWhenHostLeaves`. It does nothing if a session is
  already running and throws in the editor outside play. Launch options can override the name,
  player limit and password or make the lobby more private. The editor uses its own privacy setting
  (private by default): to let friends in,
  [networking-at-scale](networking-at-scale.md#a-play-test-with-friends-before-you-publish). On a
  dedicated server a positive `maxplayers` overrides the player limit.
  🟡 `Networking.cs:536,544–600,619–620,668–681`
- A `GameObjectSystem` also runs in the menu scene, where `IsHost` is true: guard lobby creation with
  `Game.IsOnMenu` (docs `platform/menu-scene`). 🟡
- **Changing level:** the host calls `Game.ChangeSceneAsync( "scenes/level2.scene" )` (from 26.12.11;
  `ChangeScene` blocks) and clients load it in parallel. A client that can't load it is disconnected,
  and a failed load on the host ends its session (topic `scene-components`). 🟡

## Ownership and permissions

- **Connection permissions:** `CanSpawnObjects`, `CanRefreshObjects`, `CanDestroyObjects`. Project
  defaults are on the editor's **Multiplayer** page (`ProjectSettings/Networking.config`), and all three
  are **on**. The host always has them; only the host sets them, per connection, in `OnActive`. A game
  where the host spawns everything turns client spawning off, as the Sandbox game does. 🟡
- A client can network-spawn only objects it owns, and can't destroy an unowned networked object. The
  host logs a warning for the refused destroy. It drops a client's spawn for another owner, or for no
  owner, with no log line (`SceneNetworkSystem.cs:1659–1661,1698–1700,1819–1835`, checked 2026-12-22).
  A client's `Destroy()` on a standalone `Snapshot` object removes it only on that
  client. 🟡
- **Ownership:** `OwnerTransfer` is `Fixed` by default (only the host changes the owner), or `Takeover`
  or `Request`. `Network.TakeOwnership()`, `Network.AssignOwnership( connection )`,
  `Network.DropOwnership()` (unowned: the host simulates it). 🟡
- **When an owner leaves:** `NetworkOrphaned`: `Destroy` (default), `Host`, `Random`, `ClearOwner`. 🟡
- Refuse a joiner in `AcceptConnection` (return false); remove a player with `connection.Kick( reason )`. 🟡

## Rejoining after a drop

🟡 Last checked 2026-12-21 · read in the engine, not run. A connection gets a new random `Id` each
time (`Connection.cs` 72, 537), so key a returning player by `SteamId` (a struct; `.Value` is a
`long`). `OnDisconnected` and `OnActive` run on the host (`INetworkListener.cs` 30–47); a host
change is a separate event.
- **Which `SteamId` is trusted.** The host takes it from Steam on lobby connections, and checks a Steam
  ticket on a dedicated server's Steam connections. Only a connection from the same PC (a local test
  instance, over loopback) reports its own, and a game can't ask which kind it has
  (`NetworkSystem.Handshake.cs` 304–310, 324–326, `SteamConnections.cs` 178, `Networking.cs` 755). The
  doubt in `Connection.cs` 635 is different: over IP, a client can't verify the host's Steam ID.
- **The old connection is gone before the new one arrives.** A lobby (`Networking.CreateLobby`, the
  usual way) keeps one connection per Steam account. It removes the old one, with its `OnDisconnected`,
  when Steam says the account left the lobby, and makes a new one when it joins again
  (`SteamLobbySocket.cs` 17, 483–496). A dedicated server takes players on Steam listen sockets (one
  socket for many players; `Networking.cs` 646–647). There, once a joiner's ticket checks out, the
  host closes any older connection with the same `SteamId` ("They might have crashed",
  `SteamConnections.cs` 141–144). That runs the old connection's `OnDisconnected` at once, before the
  newcomer reaches `AcceptConnection`, `OnConnected` or `OnActive`, even if you then refuse it
  (`NetworkSystem.Handshake.cs` 299, 350, 407).
- **`OnDisconnected` runs while the leaver is still listed.** `Connection.All` still has them
  (`NetworkSystem.Connections.cs:198–205`), so leave out the connection the event hands you before you count who is
  here. Test "leave, and do the next thing at once" with a real second window: a pause of a second hides the fault.
  ✅ our own test on 26.12.18.
- **It also runs before the engine's orphan clean-up** (`SceneNetworkSystem.cs` 1060, 1071): the leaver's objects still
  exist then ✅ our own test. Copy what you keep there. 🔶
- **It gives no reason** (`INetworkListener.cs` 32): a deliberate leave and a drop look the same.

🔶 Have the host keep what a returning player can reclaim (their progress record), keyed by trusted
`SteamId`. Put it where neither the leaver's nor the host's departure removes it: synced host state
on an unowned networked object (`NetworkSpawn( true, null )`); see
[When the host leaves](#when-the-host-leaves). Synced values reach every player, so keep secrets out.
On departure, retire the old body. In `OnActive`, look up the arriving `SteamId`: if a record is kept
for it and no other live connection in `Connection.All` has that `SteamId`, it's that player coming
back, so attach it to the new connection, once. After any wait, recheck before
[spawning once](game-loop-and-saving.md#death-watching-and-respawn).
To treat a leave differently from a drop, have the client tell the host (an `[Rpc.Host]` message)
before it disconnects, and check it arrives. If Steam still lists a crashed player when they come
back to a lobby, what happens is untested. Test a drop during respawn. A local test instance's return
shows the flow, not the trust: its `SteamId` is made up (below).

🟡 **One-PC tests:** each local instance gets a made-up `SteamId` from its instance number
(`Steam.cs` 56–58). The editor numbers a new instance by counting running `sbox` processes
(`LocalInstances.cs` 30–32), so a relaunched window can reuse a number: a return to test, or a clash
with a window still open. Log `SteamId` to tell which. In a clash both connections stay live: only a
dedicated server's Steam sockets close an older one with the same `SteamId` (`SteamConnections.cs`
141–144), and local instances join over loopback (`Networking.cs` 719, 745–755). Sandbox-only:
`GameManager.cs` 90–102 deletes the player record on departure, and that record is client-owned
(line 114). Separately, on reconnect it uses a saved connection ID for that Steam account to reassign
matching `Ownable` components (`GameManager.cs:64–79,92–93`).

## When the host leaves

🟡 If the host runs an older network protocol, the player it hands the game to leaves instead of taking over (`NetworkSystem.HostMigration.cs:303–315`).

**Host migration is on by default** (from September 2026): a host who leaves hands the game to another
player, unless the project sets **Destroy Lobby When Host Leaves** (Multiplayer page) or the
`LobbyConfig` sets `DestroyWhenHostLeaves`. A host that crashes ends the game; a dedicated server never
migrates. Decide which you want before writing host code (`docs/CODING_STANDARDS.md` §1.6). 🟡

- **Survives:** networked objects ([not one that was hidden from the new host](networking-at-scale.md#who-gets-what)),
  `[Sync]` values, the old host's `Never` objects and what it made in code without spawning it ([Traps](#traps): some things
  are then there twice), `Time.Now`, permissions. **Lost:** the old host's plain fields, statics, pending `Invoke`s and
  running `async` methods.
- **Check changed `[Property]` values.** The [handover guide](https://sbox.game/dev/doc/networking/host-migration.md)
  lists them as surviving. The code review at this tag suggests an existing object on the new host
  may keep its local value. Change a property after join and record before and after on this build.
  Keep critical state synced. Repeat with a pending pickup, a countdown, hidden objects, client
  reconnect, late join, abrupt host loss and explicit lobby closure (`docs/TESTING.md` §6). 🟡
- **A timer is state:** `[Sync( SyncFlags.FromHost )] TimeUntil RoundEnds`, checked by the host each
  update. `TimeUntil` holds an absolute time on the shared clock, so a new host reads the same countdown
  and nothing is sent each tick. Facepunch's page calls the `await` version "not fine". 🟡
- **On the new host:** `OnBecameHost( previousHost )` restarts what the host was doing (a round loop);
  `OnActive` isn't called again for players already in, and `ISceneStartup.OnHostInitialize` doesn't
  run. 🟡
- **Objects the old host owned are orphaned** when it leaves, and the default orphan action is
  `Destroy`: what the host had spawned with `NetworkSpawn()` went with it, and what it had spawned with
  `NetworkSpawn( true, null )` stayed. ✅ lab run on 26.12.18. So spawn game-controlled things unowned, or set
  `NetworkOrphaned.Host` (read only 🟡).
- **Warnings** `SB3002` to `SB3006` flag code that won't survive (a `Connection` in an unsynced field,
  an unsynced timer read by host code, `Invoke` or `async` host code, `[Sync]` written after an `await`).
  `compile_status` doesn't show them: read them in `dotnet build` or `dotnet test`
  ([why](testing-and-verifying.md#the-compile-check-exactly)). 🟡
- **With Destroy Lobby When Host Leaves on,** s&box closes the game on each client when the host
  leaves, before your code can react, and those warnings are off. ✅ our own test
- **Test it:** `network_migrate_to_new_instance` (or the network menu's **Migrate host to new
  instance**); the new instance's log shows `Becoming the host`. The two-instance set-up: topic
  `agent-tools`; what to check: topic `testing-and-verifying`. 🟡

## Old patterns: don't use

| Old | Now |
|---|---|
| `[Broadcast]`, `[Authority]` | `[Rpc.Broadcast]`, `[Rpc.Owner]` or `[Rpc.Host]` |
| `[HostSync]` | `[Sync( SyncFlags.FromHost )]` |
| `NetPermission` (`Permission = …`) | `NetFlags.HostOnly`, `NetFlags.OwnerOnly` |
| `SyncFlags.Query`, `[Sync( Query = true )]` | assign synced values through their property setters (the docs page still teaches Query Mode) |
| `GameNetworkSystem.IsHost`, `.IsActive`, `.CreateLobby`, … | `Networking.IsHost`, `Networking.IsActive`, `Networking.CreateLobby( LobbyConfig )` |
| `Networking.CreateLobby()` with no argument | `Networking.CreateLobby( new() )` (the docs' `ISceneStartup` page still uses the old one) |
| `Networking.HostConnection`, `.Connections`, `.FindConnection` | `Connection.Host`, `Connection.All`, `Connection.Find` |
| `GameObject.Networked`, `Network.Spawn(…)`, `Network.OwnerConnection` | `NetworkMode`, `GameObject.NetworkSpawn(…)`, `Network.Owner` |
| `Network.EnableInterpolation()` / `DisableInterpolation()` | `Network.Interpolation` |
| `LobbyConfig.AutoSwitchToBestHost` | nothing: the host changes only when it leaves |
| `ProjectSettings.Networking.UpdateRate`, `Scene.NetworkFrequency` | the host's `net_update_rate` console variable (default 30 a second); the project setting does nothing from 26.12.11 |
| Unity's `[Command]`, `[ClientRpc]`, `[SyncVar]`, `NetworkBehaviour`, `isServer` | `[Rpc.Host]`, `[Rpc.Broadcast]`, `[Sync]`, `Component`, `Networking.IsHost` |

All 🟡 (`[Obsolete]` in the engine at the tag; the analyzers SBOX001, SBOX002 and SBOX004 flag the first
two rows).

## Traps

- **`IsProxy` is false on every machine for an object that isn't networked** (an independent
  `Snapshot` scene object), so `if ( IsProxy ) return;` doesn't stop a client running host logic there. Use
  `Networking.IsHost` on scene objects. 🟡
- **A trigger fires on every machine** (a coin pickup runs on each player's PC): award and destroy only
  on the host, and make the coin a networked object the host spawned, or the client's destroy is local
  or refused. 🟡
- **`Rpc.Owner` on a host-spawned object runs on the host,** not on "the player it belongs to", unless
  that player owns it. ✅ our own test
- **One editor in play mode is the host,** so proxy and authority bugs never show there. Test with a
  second instance before calling networking done. ✅ our own test
- **`default( LobbyConfig )` skips its constructor:** 0 players and migration on whatever the project
  says. Write `new LobbyConfig { … }` or `new()`. 🟡
- **An RPC finds its target by object id.** An object each machine made for itself with
  `new GameObject` has a different id on each, so a broadcast the host called on it ran only on the host; the other
  player's console said `IncomingRpc: Unknown GameObject …`. ✅ lab run on 26.12.18. A client's `[Rpc.Host]` on such an
  object runs nowhere. RPCs go on networked objects, or on objects saved in the scene. 🟡 (`Rpc.InstanceRpc.cs:108–113`)
- **Turning a networked object does nothing on a machine that doesn't control it,** and no warning says so. So a
  coin that spins itself in `OnUpdate` shows only the controller's turn. For looks, turn a child object (the
  model): every machine turns its own. ✅ lab run on 26.12.18. The same goes for moving and scaling it 🟡
  (`GameObject.cs:261–282`). For a crowd you can leave the turn out of what is sent, and then every machine may set it:
  [networking-at-scale](networking-at-scale.md#many-enemies-send-less).
- **Something every machine makes for itself in code can be there twice.** After the host left, the new host had
  two of each: its own and the old host's, in the default mode and in `Never`. ✅ lab run on 26.12.18. Read in the
  engine: a player who joins later also gets the host's copy, in the default mode. 🔶 In the step that makes such an
  object (`new GameObject`, or `Clone` without `NetworkSpawn`), add `go.Flags |= GameObjectFlags.NotNetworked;`, as the
  engine does for its own effects (`Prop.cs:750`). Never on something saved in the scene, or in a prefab you
  network-spawn: the other players wouldn't get it. Nor on anything above something you network-spawn: the spawn returns
  false, with no message. 🟡 (`GameObject.Network.cs:174`)
- **`TakeOwnership()` on a `Fixed` object** returns true for a client, but nobody else accepts it. 🟡
- A client can't put a networked object back to `Snapshot` or `Never`; only the host can. 🟡
- **Every networked object goes to every player** while `AlwaysTransmit` is on (the default). Turn it
  off on an object's root and a player stops getting its updates after 2 seconds unseen: it goes
  inactive on their machine (RPCs still arrive) until it's seen again. A player who joins while it's
  unseen doesn't get it until then. The object's owner decides "seen": a `Component.INetworkVisible`
  on the root, else the map's baked visibility (Hammer VIS) from the player's camera; with neither,
  nothing is culled. The engine doesn't cull by distance on its own ([an example that does](networking-at-scale.md#small-examples),
  only for a game that ends when its host leaves). 🟡 Last checked 2026-12-21: docs
  `networking/network-visibility` (33, 97, 108), `NetworkObject.cs` 520, 636–667, 746–756,
  `Scene.Network.cs` 431–436, 528–549.

## Small examples

Host-owned health (Facepunch's Sandbox `Player/Player.cs` at the tag, lines 7, 17 to 18, 525 to 530
and 588 to 593, shortened; MIT). `Component.IDamageable` lets the engine's weapons and NPCs hurt it. 🟡

```csharp
// public sealed class Player : Component, Component.IDamageable
[Property, Range( 0, 100 ), Sync( SyncFlags.FromHost )]
public float Health { get; set; } = 100;

public void OnDamage( in DamageInfo dmg )
{
	if ( !Networking.IsHost ) return;   // only the host changes health
	Health -= dmg.Damage;
}

[Rpc.Broadcast( NetFlags.HostOnly | NetFlags.Reliable )]
void BroadcastDeath( /* … */ ) { /* effects and feed lines on every machine */ }
```

A client's request, checked on the host (`Player.cs` lines 391 to 399). 🟡 On an object that isn't networked
the owner is null and the caller isn't, so this check refuses every call
(`Rpc.cs:199–208`, `Rpc.Wire.cs:220`, `Connection.Static.cs:13`, checked 2026-12-22; [Reading client input on the host](#reading-client-input-on-the-host)).

```csharp
[Rpc.Host]
void EquipBestWeapon()
{
	if ( Rpc.Caller != Network.Owner ) return;   // only this player may ask for this player
	// … act
}
```

A timer that survives the host leaving: docs `networking/host-migration`, lines 18 to 27 (`RoundEnds =
120` sets "120 seconds from now"; `if ( Networking.IsHost && RoundEnds )` once it has passed; a HUD
shows `RoundEnds.Relative`). On an object a client owns, add `SyncFlags.FromHost`. 🟡

A player per connection, spawned switched off so that a `Dresser` set to `OwnerConnection` knows whose clothes to wear.
What that `Dresser` needs in the prefab, and clothes the host must download first:
[input-and-player](input-and-player.md#the-body-human-dresser-animation). Put the component on an object where players
should appear; all of them start on that one spot ([choosing a spawn](game-loop-and-saving.md#spawning-modes-and-teams)).
A `NetworkHelper` in the same scene with `PlayerPrefab` left empty makes the lobby. 🔶 (the clone and the spawn ran in
the lab; not as this component)

```csharp
public sealed class PlayerSpawner : Component, Component.INetworkListener
{
	[Property] public GameObject PlayerPrefab { get; set; }

	void INetworkListener.OnActive( Connection connection )   // on the host, for its own player too
	{
		var player = PlayerPrefab.Clone( WorldTransform.WithScale( 1 ), startEnabled: false );
		if ( !player.NetworkSpawn( connection ) ) player.Destroy();   // the spawn switches it on
	}
}
```

Who spawned what, checked before a host RPC changes it: Sandbox `Components/Ownable.cs` (lines 8 to 9 and 60 to 89).

## Read more

- Sync, `FromHost` and collections (skip Query Mode): https://sbox.game/dev/doc/networking/sync-properties.md
- RPCs and flags: https://sbox.game/dev/doc/networking/rpc-messages.md
- Ownership: https://sbox.game/dev/doc/networking/ownership.md
- Host migration: https://sbox.game/dev/doc/networking/host-migration.md
- Permissions: https://sbox.game/dev/doc/networking/connection-permissions.md
- API: https://sbox.game/api/Sandbox.Networking.md, https://sbox.game/api/Sandbox.Rpc.md
- Facepunch's Sandbox game, a full multiplayer example:
  https://github.com/Facepunch/sbox-public/tree/26.12.18/game/addons/sandbox/Code/GameLoop
- This project's rules: `docs/CODING_STANDARDS.md` §1.6 and §1.7; the two-instance test: topic
  `agent-tools`
