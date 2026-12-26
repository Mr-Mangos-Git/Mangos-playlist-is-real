# <GAME>: systems map

What already exists and where, so new work builds on it instead of beside it. Kept by the builder:
read it before touching a system you haven't read and before adding any new class or system; update
it (in the definition of done) when a system is added or changes shape. Short entries: only what the
code doesn't say plainly (who owns what, the one front door, the one home). Not a file listing:
Claude reads the layout for itself. An architecture test fails if a first-level folder under `Code/`
that holds a file isn't named here (write it as `Code/<Folder>`; a file as `Code/Save.cs`), or if a
`Code/<Folder>` named anywhere on this page doesn't exist or is empty. So a system that is only
planned, or gone, isn't named here. Keep a planned system in its plan. Use project-relative
paths with exact case and forward slashes. Put names with spaces in backticks. Give a dotted
folder a trailing slash to distinguish it from a file.

| System | What it owns | Front door (what to call) | Where it lives | Notes |
|---|---|---|---|---|
| <for example: Match> | <match state, start, end, win> | <`MatchManager.StartMatch()`> | <`Code/Core/MatchManager*.cs`> | <decision record, if any> |

## One home for each kind of thing

| Kind | Its home |
|---|---|
| Shared gameplay defaults | `<Namespace>.Tuning` |
| Feature settings | <name each owning class or resource above, with units, range and default at the definition> |
| Asset path and colour literals in code | `<Namespace>.GameAssets`, partial by feature as needed |
| Dev console commands | <the file they live in>; each starts with `DevMode.Allow()`, and `DevMode` is made with the first one (`docs/TESTING.md` §5b) |
| The game's words | `docs/TERMS.md` |

## How the parts talk

<A few lines once there's more than one system: who calls whom.>

**Who owns what** 🟡. For a multiplayer game: one row per
networked thing, added with it (`docs/CODING_STANDARDS.md` §1.7):

| Thing | Kind and network root | Simulated by | Who may change what | On host change |
|---|---|---|---|---|
| <for example: `MatchManager`> | <scene component, networked> | <host> | <host via `[Sync( SyncFlags.FromHost )]`> | <new host continues the same countdown> |
