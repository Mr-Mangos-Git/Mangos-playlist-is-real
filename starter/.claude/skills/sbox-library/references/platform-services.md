# Platform services

Label: 🟡 sourced | s&box 26.12.18 | Last checked: 2026-12-21 | Sources: Facepunch docs `services/` and `platform/` (9ac735b), engine `Game/Services`, `Services/Api`, `Systems/Chat`, Sandbox game `Code/GameLoop` at the tag
API types: Sandbox.Services.Stats, Sandbox.Services.Stats.PlayerStats, Sandbox.Services.Leaderboards, Sandbox.Services.Leaderboards.Board2, Sandbox.Services.Achievements, Sandbox.Platform.Chat, Sandbox.IChatEvent, Sandbox.ChatMessageEvent, Sandbox.Voice, Sandbox.Platform.VoiceChat, Sandbox.Friend, Sandbox.PartyRoom, Sandbox.Services.Inventory, Sandbox.Services.Auth, Sandbox.Http, Sandbox.WebSocket, Sandbox.Services.Ai

## Contents
- What s&box offers, and which to pick
- Each player's best and the global top ten
- Achievements and weekly rewards
- Text, voice, friends and parties
- Your server and the AI service
- Old patterns: don't use
- Traps
- Small examples
- Read more

## What s&box offers, and which to pick

| Task | Pick |
|---|---|
| Count wins or coins | `Sandbox.Services.Stats.Increment` and a Sum |
| Highest score or fastest time | `Stats.SetValue` and a leaderboard with Max descending or Min ascending |
| Remember progress without ranking it | Local files or player-owned Database records in [game-loop-and-saving](game-loop-and-saving.md) |
| Reward a milestone | Stat achievement for a threshold, manual achievement for a game event |
| Talk in a match | Built-in text and voice. Add components for special rules |
| Keep friends together before joining | `PartyRoom`. Use `Connection.All` for people in the match |
| Check a Steam item | `Sandbox.Services.Inventory.HasItem` takes a definition ID |

## Each player's best and the global top ten

Each fact below is from the engine or the docs (🟡). The five steps as a whole have not been run:
they need a published game. 🔶

1. Use one stat key such as `best_score` throughout. Set its display details on the game's page on
   sbox.game, under **Services > Stats**. A name can record even without metadata. Use letters, digits,
   dot, hyphen or underscore. Test with a Workshop-published game.
2. **The host decides the score. Each player submits their own.** On the host, send the result
   only to that player. Facepunch's Sandbox uses `Rpc.FilterInclude( connection )`, with the
   player's `Connection`, around a `[Rpc.Broadcast( NetFlags.HostOnly )]` call
   (`GameManager.Achievements.cs`). Call
   `Sandbox.Services.Stats.SetValue( "best_score", score )` on the recipient. Calling it on
   the host alone records the host's score. A dedicated server skips submission. A player object that
   isn't networked has no `Network.Owner` (null, topic `networking-basics`): with no network session
   (`Networking.IsActive` is false), call `SetValue` directly (our advice).
3. **Keep the highest score seen this session.** Send improvements only. Two `SetValue` calls
   for the same game, key and session before upload leave only the last in the queue. A 12
   followed by a 5 can lose the 12 even on a Max board (`Api.StatsManager.cs`, line 207).
4. On return, `await Sandbox.Services.Stats.LocalPlayer.Refresh()`. Use
   `Sandbox.Services.Stats.LocalPlayer.TryGet( "best_score", out var stat )` and read
   `stat.Max` on success. A missing result can mean no score or no data yet. `Get` alone
   returns a default. A player outside the top ten can still see their own best.
5. Build the board below. **The default is Sum.** A player who submitted 6 and 7 would beat
   someone who scored 10 once. Max ranks the 10 first. Leave friends, country, date filters
   and `CenterOnMe()` off for a global all-time top ten.

## Achievements and weekly rewards

Define an ident on the game's page on sbox.game, under **Services > Achievements**. For 100 lifetime coins, increment the coin
stat and configure a Stat achievement for Sum reaching 100. It unlocks in the background.
For a one-off feat call `Sandbox.Services.Achievements.Unlock` on the earning client. Respect
`IsVisible` when displaying `Achievements.All`. 🟡 Docs, achievements, and `Game/Services/Achievements`.

Weekly rewards use selected game achievements. All listed objectives are required, existing
unlocks can count and eligibility is separate. Adding an achievement doesn't guarantee a place
in a weekly challenge. 🟡 `engine/Sandbox.Services/Api/Models/RewardWindow.cs`, lines 35–61.

## Text, voice, friends and parties

- **Project Settings > Platform** controls chat. Save the settings. A published game without
  `Platform.config` can have text chat off even if it worked in the editor. For a custom feed
  keep chat enabled and turn off Show UI. 🟡 `PlatformSettings.cs`.
- `Sandbox.Platform.Chat.Say` routes through the host. `Chat.AddText` is local. For team chat,
  implement `IChatEvent.OnChatMessage( ChatMessageEvent e )`. On the host check `e.Sender`
  for null, look up teams in your game and set `e.RecipientFilter` before sending. Use
  `e.Suppress` to cancel. Clients accept broadcasts only from the host.
  Hiding a message on receipt cannot undo delivery. The host still sees it. 🟡 Text chat docs
  and `Systems/Chat/Chat.cs`.
- Multiplayer voice defaults to everyone. For proximity, lip sync or team rules put `Voice`
  on **each** player prefab. Even a disabled one switches off the scene's fallback. Override
  `ExcludeFilter()` on send or `ShouldHearVoice( Connection )` on receipt. Use
  `Sandbox.Platform.VoiceChat.IsTalking` or `GetLevel` for indicators. 🟡 `VoiceChatSystem.cs`,
  `VoiceComponent.cs`. In Manual mode `IsListening = false` blocks push-to-talk too.
- `new Friend( connection.SteamId )` represents a Steam user. Check `IsFriend` and `IsOnline`
  separately. `PartyRoom.Current` may be null. Its `Members` follow its `Owner` into games.
  Party voice works outside the game. 🟡 `Friend.cs`, `PartyRoom.cs`, `VoiceChat.cs`.

## Your server and the AI service

- Use `Sandbox.Http` or `Sandbox.WebSocket`. Request `await Sandbox.Services.Auth.GetToken(
  "YourServiceName" )` and handle null. **Your backend** posts the Steam ID and token to
  `https://public.facepunch.com/sbox/auth/token`. Require HTTP success, status `ok` and a
  matching Steam ID. That verifies the session. Your server still has to validate any score.
  The docs' `HttpClient` example belongs on that server. 🟡 Auth tokens docs.
- `Sandbox.Services.Ai` spends the player's credits. Check the balance (`Ai.Credits` can be
  unavailable), explain the cost and handle `Ai.RequestException`, including
  `insufficient_credits`. Configure instructions and tools before calling `CreateQuery()`
  for one question or `CreateChat()` for a conversation on an `Ai.Config`. 🟡 AI docs.
- For `Run()` check `IsSuccess` and `Refusal`. For `Run<T>()` check `HasData` and validate
  the result. Keep image textures alive through submission. A chat can invoke tools on its
  own. Check permissions and inputs in each tool, and remember retries can cost credits too.
  🟡 AI docs and `Game/Services/Ai.Chat.Tools.cs`.

## Old patterns: don't use

- `Stats.Map` and `Achievements.Map` are obsolete despite the docs. Use the game services.
- Replace the obsolete string-context overload of `Stats.Increment` with the two-argument
  form for a count. Prefer `Leaderboards.GetFromStat` to the legacy `Get`.
- Replace `PartyRoom.Create( maxMembers )` with `await PartyRoom.Create( maxMembers, name,
  isPublic )` and handle a null result.

## Traps

- 🟡 **Unpublished game.** With game ID zero the stat write silently returns. Database access
  throws. See `Stats.cs`, lines 59–65, and `Database.cs`, lines 16–24. 🔶 Two editor
  instances on one PC are one Steam account, so they can't show two players' bests: test
  the board with a second person.
- 🟡 **A predicted best can appear before upload.** `FlushAsync` and `FlushAndWaitAsync` call
  the same throttled method. It can return early. It can also wait: with stats pending, it holds until 20
  seconds after the last forced flush (`Api.StatsManager.cs:42–56`, checked 2026-12-22). Facepunch's stats page
  says to await `FlushAndWaitAsync` before reading a value back (docs `services/stats`, checked 2026-12-22); our
  advice is not to make a board wait on it. Flush at round end and allow for lag.
  Local refreshes within ten seconds can reuse cached data. See `Stats.cs`, `Stats.Player.cs`
  and `Api.StatsManager.cs`.
- 🟡 **Stats wait in memory between sends** (about every 30 seconds, sooner once 200 wait).
  Outside a standalone export, the engine tries to send what is left when it shuts down, and
  after some crashes, but the last ones can still be lost (`Api.StatsManager.cs:17,78–82,101`,
  `Api.cs:31–39`, `AppSystem.cs:148–160,184–197,251`;
  read 2026-12-22, not run).
- 🟡 **Negative scores.** The first local prediction takes the maximum of the score and a
  default zero. Keep the actual result for display until the server responds
  (`Stats.Player.cs`, lines 88–93 and 165–178).
- 🟡 **A board can stay empty or show previous entries** after an API error. `Refresh()` swallows an
  `ApiException` (the code's comment names 429 and 404 replies), so an empty list doesn't prove
  there are no scores. It catches nothing else, so keep a `try` of your own around the call.
  Queries share a lock. Refresh when the board opens and offer a retry. See `LeaderboardsEx.cs`, lines 127–161.
- 🟡 **Two lists of who's talking.** From 26.12.11 the built-in speaker list shows even when
  the game has its own `Voice` components (and its own list). If you draw your own, untick
  **Show Speaker List** under Project Settings > Platform (`PlatformSettings.cs`, lines 62–78).

## Small examples

🟡 Global best scores, adapted from Facepunch's leaderboard example (lines 106–121).
Run inside an async method, in a `try` of your own (Traps says why). The one-argument overload
uses the current game.
**API fragment.** Requires a published game with the named stat. Keep player names out of diagnostic output.
Replace `[<Tag>]` with the game log tag in your copy. Leave this library unchanged.

```csharp
var board = Sandbox.Services.Leaderboards.GetFromStat( "best_score" );
board.SetAggregationMax();
board.SetSortDescending();
board.MaxEntries = 10;
await board.Refresh();

foreach ( var entry in board.Entries )
{
    Log.Info( $"[<Tag>] Rank {entry.Rank}, value {entry.Value}" );
}
```

🟡 Count friends in this match, from Facepunch's Sandbox `GameManager.Achievements.cs`.

```csharp
var friendCount = Connection.All.Count( c =>
    c.SteamId != Connection.Local.SteamId && new Friend( c.SteamId ).IsFriend );
```

## Read more

- [Stats](https://sbox.game/dev/doc/services/stats.md) and [leaderboards](https://sbox.game/dev/doc/services/leaderboards.md)
- [Achievements](https://sbox.game/dev/doc/services/achievements.md)
- [Auth tokens](https://sbox.game/dev/doc/services/auth-tokens.md) and [AI](https://sbox.game/dev/doc/services/ai.md)
- [Stats API](https://sbox.game/api/Sandbox.Services.Stats.md) and [Leaderboards API](https://sbox.game/api/Sandbox.Services.Leaderboards.md)
- [Sandbox's recipient filter](https://github.com/Facepunch/sbox-public/blob/26.12.18/game/addons/sandbox/Code/GameLoop/GameManager.Achievements.cs) and [stat queue](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Engine/Services/Api/Api.StatsManager.cs)
- [Text and voice implementation](https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Engine/Systems/Chat)
