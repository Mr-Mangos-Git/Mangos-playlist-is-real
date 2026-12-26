# Game loop and saving

Label: 🟡 sourced (✅ and 🔶 where marked) | s&box 26.12.18 | Last checked: 2026-12-21 | Sources: Facepunch docs on menus, scenes, networking and files (9ac735b), engine at the tag, Sandbox game GameLoop, PlayerData and Save
API types: Sandbox.Game, Sandbox.LaunchArguments, Sandbox.SceneLoadOptions, Sandbox.GameObjectSystem, Sandbox.ISceneStartup, Sandbox.NetworkHelper, Sandbox.SpawnPoint, Sandbox.Component.INetworkListener, Sandbox.Networking, Sandbox.Network.LobbyConfig, Sandbox.Connection, Sandbox.NetworkMode, Sandbox.SyncFlags, Sandbox.TimeUntil, Sandbox.CookieContainer, Sandbox.FileSystem, Sandbox.Storage, Sandbox.Services.Database, Sandbox.Services.Database.Record, Sandbox.Services.DatabaseException, Sandbox.Component.IDamageable, Sandbox.Rpc, Sandbox.Time, Sandbox.RealTime, Sandbox.FireDamage, Sandbox.TriggerHurt, Sandbox.Services.Inventory, Sandbox.NetDictionary, Sandbox.GameObject, Sandbox.Scene

## Contents
- What s&box offers, and which to pick
- From menu to match
- Spawning, modes and teams
- Death, watching and respawn
- A round clock that survives a host change
- Timed abilities and ongoing effects
- Settings, save files and cloud records
- Saving placed objects and links
- Shared supplies and personal records
- Old patterns: don't use
- Traps
- Small examples
- Read more

## What s&box offers, and which to pick

| Need | Pick |
|---|---|
| A title screen and Play button | Menu Scene and a change to a gameplay scene |
| A HUD or spawner shared across maps | System Scene. Exclude the menu if necessary |
| One player per join | `NetworkHelper` with a player prefab; your own spawner if players wear their own clothes |
| Custom join rules and team spawns | `Component.INetworkListener` on a manager |
| A clock all players can see | A host-run scene component or `GameObjectSystem` with synced phase and deadline |
| Options a player picks when starting a game (round length, friendly fire) | The **Game Settings** page (from 26.12.11). See [project-setup](project-setup.md) |
| Local settings, a save slot, a shareable creation | `Game.Cookies`, `FileSystem.Data`, `Storage.CreateEntry` respectively |
| Player-owned cloud data | `Sandbox.Services.Database` |
| Each player's best and a global top ten | Stats and Leaderboards. See [platform-services](platform-services.md) |

## From menu to match

1. Under **Project Settings > Game Setup**, choose a **Menu Scene** for your title screen.
   Without one the platform shows the Workshop page. A `ScreenPanel` leaves room for the
   dock. Set the **Startup Scene** too for launches that skip the menu and specify no map.
2. Put shared objects in the **System Scene**. Its objects load with each non-additive scene
   that wants them, including the menu by default. Untick **Wants System Scene** there to
   exclude them. A `GameObjectSystem` still exists in the menu. Guard shared startup with
   `if ( Game.IsOnMenu ) return;` and skip editor scenes in gameplay systems.
3. Set `LaunchArguments` before changing scenes. A positive `MaxPlayers` and nonempty
   `ServerName` and `Password` override lobby settings. The more private choice wins for
   `Privacy`, then the editor applies its own override (Private by default). For a dedicated server, see
   [`networking-basics`](networking-basics.md#setting-up-a-lobby-and-a-player-per-connection).
4. On the host await `Game.ChangeSceneAsync` with a `SceneFile`, target string or
   `SceneLoadOptions`. Check the returned bool. Clients follow. `Scene.LoadAsync` loads
   locally. Both async APIs are present at **26.12.11**. A failed load can disconnect players.
5. If handling startup yourself, create the lobby in `ISceneStartup.OnHostInitialize` when
   off the menu and `!Networking.IsActive`. From 26.12.11 it runs on the host after every
   scene change, so keep that guard. Pass a `Sandbox.Network.LobbyConfig`.
   `Game.ReturnToMenu()` leaves the session. Joining someone else's server or having no menu
   can mean the game closes instead.

🟡 Menu Scene and Loading docs, `Game.Scene.cs`, `Game.Menu.cs` and `Networking.cs`, lines 574–675.

## Spawning, modes and teams

- **Simple game.** Put a `NetworkHelper` in the play scene, assign `PlayerPrefab` and leave
  `StartServer` on to host when needed. It randomly chooses from its own `SpawnPoints` list.
  Otherwise it takes the highest-priority enabled `SpawnPoint` (ties shuffled), falling back
  to its own transform. It doesn't check occupancy or team. 🟡 `NetworkHelper.cs`, `SpawnPoint.cs`. Players in their
  own clothes need the next way ([why](input-and-player.md#the-body-human-dresser-animation)).
- **Custom rules.** Replace the helper's spawning with one listener. The host can reject a
  join in `AcceptConnection` with a reason. Wait past `OnConnected` until `OnActive` when
  the player has loaded. Check for an existing body, clone at the chosen spawn's
  `WorldTransform` with `startEnabled: false`, call `NetworkSpawn( connection )`, which turns it on, and check
  success ([example](networking-basics.md#small-examples)). On false, destroy the
  clone: it stays as a local, unnetworked copy. For a fresh start, delete the record on `OnDisconnected`,
  which runs before the engine removes the leaver's objects. 🟡 Network Events docs,
  `GameObject.Network.cs` 161–236, `SceneNetworkSystem.cs` 1060–1071, Sandbox-only `GameManager.cs`
  157–172. 🔶 To [restore progress](networking-basics.md#rejoining-after-a-drop), copy it there first.
- **Across respawns.** Sandbox gives each connection a networked player record separate from
  its replaceable body. Keep score there. Its client-owned `PlayerData` uses
  `[Sync( SyncFlags.FromHost )]` for kills and deaths. 🟡 `Player/PlayerData.cs`, lines 1–8.
- 🔶 **Team games.** Have the host assign a synced team ID on that record, pick an unoccupied
  spawn for the team and reuse the ID for scoring, chat and voice. The docs' `GetTeam` is
  yours to implement. For several modes, put each mode's rule components on a prefab and
  respond to scene events. Sandbox's join event shows the mechanism.

## Death, watching and respawn

🟡 Last checked 2026-12-21 · `IDamageable.cs` 16–19, 63–91, 143, 154, `BaseNpc.cs` 540–570, 610–611,
`NetworkHelper.cs` 48–64, `GameObject.Network.cs` 109–122, `NetworkObject.cs` 571–573, 746–756.
Your damageable component chooses whether to publish (raise on the host) the scene events in
`Component.IDamageable.IEvents`. Listeners expect them in this order: `OnDamaging`, `OnDamaged`,
`OnDying` (which can cancel the death), then `OnDied` (it happened). Setting health alone raises none.
To publish a death, do as `BaseNpc` does:
1. Guard against re-entry: damage dealt inside `OnDying` must not start a second death.
2. Run `Scene.RunEvent<Component.IDamageable.IEvents>( x => x.OnDying( dying ) )` with a `DyingEvent`.
3. Stop if the victim was destroyed meanwhile. If `dying.Cancelled`, put health back to at least 1
   (the engine leaves that to you) and stop. Stop too if a listener healed it to 1 or more.
4. Commit the death once, raise `OnDied` with a `DeathEvent`, then remove or replace the body.

The helper spawns only on joining; your game handles coming back after death.

🔶 Build on [damage and hit effects](weapons-and-inventory.md#damage-and-hit-effects).
On the host, commit a lethal hit once, update the separate score record and retire the body.
Block play commands while dead. Locally, point the camera at a player your game's rules let
them watch. 🟡 By default every networked object reaches every player (`AlwaysTransmit` on). If
your game turns that off, the target is sent only while it counts as visible to this player
([culling](networking-basics.md#traps)). 🔶 If it vanishes or freezes, switch target or view.

🟡 If the body stays, `UseInputControls = false` on the owner's machine stops the stock move, jump,
duck, look and Use. The last `WishVelocity` stays and the move mode keeps using it, so set it to
`Vector3.Zero` too (`PlayerController.DefaultControls.cs:54–71,100–106`, `PlayerController.Input.cs:123`,
`PlayerController.cs:213`, `Modes/Walk.cs:60`; read 2026-12-22, not run).

🟡 Sandbox-only example (`PlayerObserver.cs` 19–50, `GameManager.cs` 138–178, 241–259).
Its observer watches a corpse. On a respawn request the host uses `Rpc.Caller`, checks
for a current record and no live body **again after callbacks**, attaches that record
and checks `NetworkSpawn( owner )`. It removes the observer only on success. The observer's
`OnUpdate` returns immediately on proxies. The host looks up the caller’s player record
before spawning (`PlayerObserver.cs:27–39`, `GameManager.cs:248–258`).
🔶 In yours, send the request only from the owner (`if ( IsProxy ) return;`), key the host on
`Rpc.Caller` and reuse one spawn path for joins and respawns. Once the new body is ready, return
the local camera and controls to it. Test two requests together and a veto.

## A round clock that survives a host change

🟡 Put one manager component on a scene root with **NetworkMode = Object** and use
`OnUpdate` (or `OnFixedUpdate`, if the project keeps its rules there: the deadline check
works in either). A standalone Snapshot root won't carry ongoing changes. For a scene-wide system
register a `Listen` callback at `Stage.StartUpdate` in its constructor. Systems support
`[Sync]` too. See Sync Properties and Host Migration in the networking docs.

Only the host advances the game. Sync the phase, a `TimeUntil` deadline, the winner or draw,
team assignments and scores with `SyncFlags.FromHost`. Assign seconds **once on entry**
to each timed phase. The deadline is true when elapsed. The HUD reads the synced phase and
`Relative` time remaining. A late joiner then sees the current round. Use a reliable host-only
broadcast for a one-off announcement because sync can skip intermediate values.

🔶 One possible ruleset with a minimum player count, using the clock below. The count and the times
are the game's own numbers.

| Phase | Host action |
|---|---|
| Waiting | Count loaded participants from player records. At the minimum or more, enter Countdown and set its seconds |
| Countdown | Return to Waiting if fewer than the minimum remain. At expiry reset scores, enter Playing and set the round's seconds |
| Playing | Let late arrivals spectate. At expiry freeze scores, record the winner or draw, enter Results and set its seconds |
| Results | Keep the result visible until expiry. Then return to Waiting and count players again |

🟡 On a graceful handover the next host gets the synced state and game time. It can continue
on its next update. `OnBecameHost` precedes `OnDisconnected` for the departing host.
Existing players don't get `OnActive` again. Rebuild any local roster from surviving records.
A crash can end the session. See [networking-basics](networking-basics.md).

## Timed abilities and ongoing effects

🟡 Last checked 2026-12-21 · `TimeSince.cs` 68–105, `SyncFlags.cs` 10–12, `Rpc.Attributes.cs` 52–60.
A `TimeUntil` becomes true when due. One you never set is already due (its time is 0), so assign it
before you rely on it: an unset cooldown reads ready, and an unset protection window reads over
(`TimeSince.cs:70,73`). Use `Relative` for seconds left and `Fraction` for
progress through a positive duration. Assigning seconds again restarts the countdown.

🔶 For each equipped ability, keep a ready time as `[Sync( SyncFlags.FromHost )]` state: that
survives a host change (a plain host field doesn't), and the HUD can read it. On an
[RPC request](networking-basics.md#small-examples), check `Rpc.Caller`, the loadout,
target and ready time. Start the cooldown once on acceptance, before applying the effect.
Let the host decide readiness.

🟡 `FireDamage.cs` 25–53 skips proxies, then calls `OnDamage` on every enabled `IDamageable`
on its root and the root's descendants, so a body with two receivers is hit twice. On a
client-owned player the host is a proxy (`NetworkObject.cs` 89), so the owner runs it and
host-only health ignores it: the fire does nothing. `TriggerHurt.cs` 39–61 checks
`Networking.IsHost`; run damage over time from host code, as it does.
🔶 Keep an effect's end time and next tick as synced host state too. Apply each tick that was due by the end time
([damage](weapons-and-inventory.md#damage-and-hit-effects)), advancing the tick, then check expiry:
checking expiry first drops a tick due right at the end. For a stun, the host rejects affected requests, and the owner's movement code reads
a host-synced deadline (`[Sync( SyncFlags.FromHost )] TimeUntil`) and skips input until it
passes: movement runs on the owner, so the host can't stop it alone (Sandbox `Player.cs`
569–572). Decide what repeats do (refresh or stack) and clear body-specific effects when
that body goes away.

## Settings, save files and cloud records

- **Preferences.** Use `Game.Cookies.Set( key, value )` and `Game.Cookies.Get( key, fallback )`
  on the player's machine. The normal timeout is 30 days. Reads can renew it and cleanup
  allows a day's grace. Keep permanent progress elsewhere. 🟡 `Sandbox.UI/Settings/CookieContainer.cs`.
- **Save file.** Write a small data object with public properties through
  `FileSystem.Data.WriteJson`. Ordinary fields are skipped by default. Use `ReadJson<T>`
  and handle malformed JSON. `ReadJsonOrDefault<T>` returns a fallback on errors, so take
  care before overwriting a damaged save. A host write saves on the host's machine.
  🟡 File System docs and `BaseFileSystem.cs`, lines 494–524.
- **Log file**. `FileSystem.Data.OpenWrite( path, FileMode.Append )` adds to the end of a file;
  the default, `FileMode.Create`, overwrites it. Write bytes (`Encoding.UTF8.GetBytes`) to the
  stream: `StreamWriter` isn't on the allow-list (topic `csharp-in-sbox`). Close the file after each
  batch of lines (a `using` block does it). To clear old logs,
  `FindFile( folder, "*.log" )` returns names relative to the folder, so join each to the folder
  before `DeleteFile`. 🟡 (`BaseFileSystem.cs`, lines 136–175 and 477, and `Rules/BaseAccess.cs`; that a second
  `Append` adds to the file: ✅ lab run on 26.12.18)
- **Which clock to stamp a line with.** Your game picks. `Time.Now` is the scene's game clock: it slows
  or stops with the scene's `TimeScale`, and a client's is pulled towards the host's. `RealTime.Now` is
  real seconds since the program started, and is never slowed. `DateTime.UtcNow` is the real date and
  time, and a game's code may use it. 🟡 `Scene.Tick.cs` lines 21, 325–352 and 354–360,
  `RealTime.cs` lines 11–32, `Rules/BaseAccess.cs` line 55 (checked 2026-12-22).
- **Shareable save.** `Storage.CreateEntry( "save" )` starts a local folder with files and
  metadata. Upload is separate. For a whole world, study Sandbox's versioned changes against
  scene sources, ownership and package requirements. Its `SaveSystem` is internal to that
  game. Sandbox addons can store namespaced data in `BeforeSave` and read it in `AfterLoad`
  on the host. 🟡 Sandbox `Code/Save`.

**Database** (🟡 `Game/Services/Database/Database.cs`, lines 10–117 and 182–375).
Use an active Workshop-published game with an initialized backend. Writes require an eligible
signed-in player. Operations are asynchronous and fetch current records.

1. Get a table with `Sandbox.Services.Database.GetTable( name )`. Names are case-sensitive
   and at most 64 characters. Await `Create( key, value )` for a private record. Keys and
   optional immutable group labels allow 128 characters each. Values allow 65,536 **UTF-8
   bytes**. For JSON use `Deserialize<T>()` and handle bad data.
2. Keep the numeric `Id` for `Get( id )`. Public records are readable by anyone. Only the
   owner can update. `ListOwned` includes private records. `List` shows public records.
   A null group selects only ungrouped rows. Follow `NextCursor` with the same group until
   null, 1–100 rows per page in ID order.
3. Keep the returned snapshot after `Update`, `MakePublic` or `MakePrivate`. A stale revision
   or duplicate create can give 409. Refetch and reconcile. Missing or inaccessible records
   can give 404. Check `DatabaseException.StatusCode` and handle network errors separately.

## Saving placed objects and links

🟡 Last checked 2026-12-21 · `GameObject.Serialize.cs:125–164,176–240,322,341,702,854`,
`GameObject.Reference.cs:41,117–126`, `GameObject.Network.cs:69,221–229,923`, `Scene/Scene/Scene.cs:300,325–338`,
`Scene.Deletes.cs:18`, `GameObjectDirectory.cs:65–69`, `Channel/Connection.cs:638`. `GameObject.Serialize()`
turns an object and its children into JSON (null for one marked not to save). It keeps each object's ID;
a prefab copy stores its prefab and its changes. What's saved and how links work:
[scene-components](scene-components.md#what-gets-saved-and-links-between-objects) (only `[Property]`
members, so keep links and state you need back in properties). Owners aren't saved.

🔶 Have the host save each object players placed (its top object, the root, with its children) once. Include
the objects it links to, or keep them in the scene. Load saves your host wrote. For one that could come from
another player, also pass `new GameObject.DeserializeOptions { DisableScripts = true }` (it refuses scripts
stored in the data). Check the file before replacing the previous build. Leave the map and players out.
🔶 Before saving and before destroying the build, have the host eject seated players: for each
`BaseChair` in it whose `GetOccupant()` isn't null, call `chair.Eject( chair.GetOccupant() )`.
A seated player is a child of the seat, so it is saved with the build, and destroying a seat destroys
a stock player still in it. Test saving and loading with a player seated (`BaseChair.cs:101,161–162,256`,
`GameObject.Serialize.cs:102`, `GameObject.Destroy.cs:40–43`).
Destroy the old build, then call `Scene.ProcessDeletes()`. An object loaded while its ID is still taken gets a
new one (a log warning) and links to it break. Then wrap the load in `using ( Scene.BatchGroup() ) { … }`:
call `var go = Scene.CreateObject(false)` then `go.Deserialize(root)` for each saved root. Still inside, once
all exist, go through every restored object: for each `NetworkMode.Object` one with `IsNetworkRoot` still
false, call `go.NetworkSpawn(go.Enabled, null)` (inside the batch, linked objects are sent together). Null
means the host simulates it. For a player's object, save a key such as their
[`SteamId`](networking-basics.md#rejoining-after-a-drop). Pass their `Connection` if they're here.
Otherwise spawn with no owner (`null`). When the saved key matches a new connection, have the host
call `go.Network.AssignOwnership( connection )`. Check the returning player can control it.
An owned object is destroyed when its owner leaves (`NetworkOrphaned.Destroy`, the default, is saved
with it), so the build goes on their next drop. Before handing it over (before `NetworkSpawn` with
their connection or `AssignOwnership`), set `go.Network.SetOrphanedMode( NetworkOrphaned.ClearOwner )`
or `NetworkOrphaned.Host`, on it and on each networked object nested in it (each keeps its own mode):
once a player owns it, the host's call does nothing. Or keep it unowned
([rejoining after a drop](networking-basics.md#rejoining-after-a-drop)). Test a second drop
(`GameObject.Network.cs:86,589–603,690,811–815`, `NetworkObject.cs:89,899–936`, `Scene.Network.cs:413–419`).
After the batch, check the links. Load twice and look for duplicates.

🟡 **Sandbox-only** · Last checked 2026-12-21 · `SaveSystem.cs:339,348–365,398–404,433–477,666–673`.
An in-place restore misses objects on `Snapshot` mode, scene settings and links between them on
connected clients. With other players present, Facepunch's Sandbox game reloads the whole saved
scene for everyone. 🔶 Your own load is in place too, and it spawns only `NetworkMode.Object` objects:
a restored root left on `Snapshot` (the default) won't reach players already connected. Test it with a
second instance joined. Check objects and links.

## Shared supplies and personal records

🟡 Last checked 2026-12-21 · `Inventory.cs` 59–62, `Connection.cs` 50–55, 705–729, `Database.cs` 80–86, 156–167.
`Services.Inventory.HasItem` says whether the local player owns an item (by definition id). On the
host, `connection.HasInventoryItem` checks what that player proved at join: never a later purchase,
and false for other players on other clients. Neither gives a shared balance. A public database
record lets others read it. Only its owner can update it, using its revision.
🔶 Watch for `HasInventoryItem` turning false after a host change: only the host that let a player
in checked the proof (`NetworkSystem.Handshake.cs` 271, `NetworkSystem.HostMigration.cs` 390–403;
read, not run). To keep an item gate, have the host copy it into a `FromHost` synced property on join.

🟡 For live counts, a synced `NetDictionary` offers `OnChanged`; a write from anyone but its
controller is silently ignored (`NetDictionary.cs` 56, 142–143, 236–237, 596). 🔶 Keep it on an
unowned networked object (`NetworkSpawn( true, null )`, or a scene object set to `Object`), so a
host change doesn't remove it ([When the host leaves](networking-basics.md#when-the-host-leaves)).
Have clients request an action, then let the host check the caller, calculate the cost and debit
the available amount before granting anything. Don't wait between checking and debiting.
Test two players spending the last supply together. Only one should succeed.
Save personal progress separately. Making a save public won't coordinate those requests.

## Old patterns: don't use

- Replace `[HostSync]` with `[Sync( SyncFlags.FromHost )]`. Drop `SyncFlags.Query` and use setters.
- Replace parameterless `Networking.CreateLobby()` with the config overload and global
  `Cookie` with `Game.Cookies`.
- The Menu Scene page's `LaunchArguments.Map` handoff to a `MapInstance`. Load the scene or
  map directly and use a System Scene, as the Loading page shows. The engine still runs the
  old handoff for older games.

## Traps

- 🟡 **Lobby opens on the title screen or duplicate players appear.** Keep the helper out of
  the menu and use one spawner. Its `OnLoad` has no menu guard (`NetworkHelper.cs`, lines 35–64).
- 🟡 **The host writes a score and it vanishes.** Plain `[Sync]` is owner-written. Use
  `FromHost` on the score itself, even on a client-owned player (Sync Properties docs).
- 🟡 **A timer stalls or fires every frame.** An awaited delay, static or plain field on the
  old host won't transfer. An expired deadline stays true. Check the phase and change it
  on expiry (Host Migration docs and `TimeSince.cs`).
- 🟡 **An unpublished prototype.** Database access throws, stat writes silently return.
  For a published top ten, each client submits its own best with `Stats.SetValue` and the
  board needs `SetAggregationMax()`. See [platform-services](platform-services.md).

## Small examples

🟡 Adapted from [Facepunch's Host Migration clock](https://sbox.game/dev/doc/networking/host-migration.md)
to let only the host write it. On the manager, set the duration in seconds when Playing starts
(Last checked 2026-12-21 · `TimeSince.cs:93`).

```csharp
[Sync( SyncFlags.FromHost )] public TimeUntil RoundEnds { get; set; }
```

🔶 In `OnUpdate`, check the phase as well as the clock. Here `Phase`, `RoundPhase` and
`EndRound` are game code. Have `EndRound` enter Results and set the next deadline.

```csharp
if ( Networking.IsHost && Phase == RoundPhase.Playing && RoundEnds )
    EndRound();
```

**API fragment only.** These two calls illustrate property serialization with a disposable file
and a game-defined data class. Writing the same path replaces its only copy. Keep player progress
out of this example.

```csharp
FileSystem.Data.WriteJson( "example.json", sample );
var copy = FileSystem.Data.ReadJson<ExampleData>( "example.json" );
```

### Two local save slots for one player

🔶 **Starter example to verify in your editor.** Use a single writer and new paths. Adapt the
level range and score rules to the game. Version 1 has `Version`, `Generation` and `Level`.
Version 2 adds `Points`. Upgrade a copy in memory. Save to the older or empty slot **only**
after reading both, then read the result back. The most recent good slot stays untouched.
This is a recovery strategy for interrupted writes. It makes no guarantee about disk durability
or concurrent writers. A plausible but incorrect value can pass range checks. If verification
fails after a write, preserve both files for recovery before restarting or accepting the newest slot.

```csharp
using System;
using Sandbox;

public sealed class PlayerSave
{
    public int Version { get; set; }
    public int Generation { get; set; }
    public int Level { get; set; }
    public int? Points { get; set; }

    const string A = "player-a.json";
    const string B = "player-b.json";

    // Missing is different from present but unreadable. Keep errors visible to the caller.
    public static PlayerSave ReadSlot( bool second )
    {
        var path = second ? B : A;
        if ( !FileSystem.Data.FileExists( path ) ) return null;
        var row = FileSystem.Data.ReadJson<PlayerSave>( path );
        if ( row == null ) throw new InvalidOperationException( "Unreadable save" );
        if ( row.Version > 2 ) throw new InvalidOperationException( "Open with a newer game" );
        if ( row.Version is not (1 or 2) || row.Generation < 1 || row.Level is < 1 or > 100
            || (row.Version == 2 && row.Points is null or < 0) )
            throw new InvalidOperationException( "Invalid save" );
        return new PlayerSave {
            Version = 2, Generation = row.Generation, Level = row.Level,
            Points = row.Version == 1 ? 0 : row.Points
        };
    }

    static (PlayerSave Latest, bool WriteB) Inspect()
    {
        var a = ReadSlot( false );
        var b = ReadSlot( true );
        if ( a == null && b == null )
            return (new PlayerSave { Version = 2, Level = 1, Points = 0 }, false);
        if ( a == null ) return (b, false);
        if ( b == null || a.Generation > b.Generation ) return (a, true);
        if ( a.Generation == b.Generation ) throw new InvalidOperationException( "Ambiguous saves" );
        return (b, false);
    }

    public static PlayerSave Load() => Inspect().Latest;

    public static PlayerSave Save( int expectedGeneration, int level, int points )
    {
        var (previous, writeB) = Inspect();
        if ( previous.Generation != expectedGeneration || expectedGeneration == int.MaxValue
            || level is < 1 or > 100 || points < 0 )
            throw new InvalidOperationException( "Stale or invalid progress" );
        var next = new PlayerSave {
            Version = 2, Generation = expectedGeneration + 1, Level = level, Points = points
        };
        FileSystem.Data.WriteJson( writeB ? B : A, next );
        var check = ReadSlot( writeB );
        if ( check == null || check.Generation != next.Generation
            || check.Level != level || check.Points != points )
            throw new InvalidOperationException( "Save verification failed" );
        return check;
    }
}
```

Call `Load()` to start. Only two absent files mean first launch. Retain the generation returned
by `Load()` or the last successful `Save(generation, level, points)`. A migration takes effect on
disk only at a successful save. If upgrading another format, keep the originals and write to new
paths after explicit confirmation. Never treat an older unversioned profile as a new player.

**Required UI at the call site.** Catch read, parse and write failures. Pause automatic saving
and show “Progress could not be verified. Retry, open a verified backup read-only, or cancel.”
Read each slot separately with `ReadSlot(false)` and `ReadSlot(true)`, handling errors independently.
Offer only a validated slot and show its level and generation. For a future format, ask the
player to use the newer game. Preserve both files. Restore to new paths only after user choice.

On disposable data, try an empty pair, a current save, version 1, version 3 in either slot,
out-of-range values, duplicate generations and truncated JSON. Interrupt the alternate write
and simulate a read-back mismatch. Check the last valid file byte for byte, no write on
unsupported input and a visible recovery choice. Run again on the installed engine before
relying on file handling or claiming recovery works.

## Read more

- [Menu Scene](https://sbox.game/dev/doc/platform/menu-scene.md) and [Loading](https://sbox.game/dev/doc/scene/scenes/loading.md)
- [Network Events](https://sbox.game/dev/doc/networking/network-events.md), [Host Migration](https://sbox.game/dev/doc/networking/host-migration.md) and [File System](https://sbox.game/dev/doc/assets/file-system.md)
- [TimeUntil API](https://sbox.game/api/Sandbox.TimeUntil.md) and [Database API](https://sbox.game/api/Sandbox.Services.Database.md)
- [Sandbox game loop](https://github.com/Facepunch/sbox-public/tree/26.12.18/game/addons/sandbox/Code/GameLoop), [saves](https://github.com/Facepunch/sbox-public/tree/26.12.18/game/addons/sandbox/Code/Save) and [Database implementation](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Engine/Game/Services/Database/Database.cs)
