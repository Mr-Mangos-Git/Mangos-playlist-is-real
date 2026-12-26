# <GAME>: gotchas

Traps in s&box, the editor and the tools, and their fixes. Kept by the builder: add one whenever
something behaves strangely and the cause is found. It starts with general ones, for any
s&box game. General s&box traps are moving into the
`sbox-library` skill as its topics are written (the editor connection's are in its `agent-tools`
topic); this file keeps this game's own, and the general ones whose topic isn't written yet.

## s&box and C#

General s&box traps live in the `sbox-library` skill now; this section keeps this game's own. Where
the moved ones went (from 2026-12-11):
- Statics surviving hot reloads; starting values that must be constants; `Array.Clone()` and the rest
  of the allow-list: topic `csharp-in-sbox`.
- A property called `Id`; a component used only by scenes and prefabs: topic `scene-components`.
- `Rpc.Owner` on a host-owned object; the host leaving (what survives, warnings `SB3002` to `SB3006`,
  testing it): topic `networking-basics`.
- Mixed text and `@expressions` in one razor `<label>`; a `.razor` without `@inherits`; a HUD that
  freezes or steals the mouse: topic `ui-razor`.

## The editor

- **The compile check and its traps** (nothing logged on success, the 50-per-compiler list, a failed
  compile leaving the old code running): the `sbox-library` skill, topic
  `testing-and-verifying`; the steps for this game: `docs/TESTING.md` §2.
- A failed compile in the editor log can be an old one, already fixed: check its time stamp against the
  last edit. The editor also recompiles half-way through a multi-file edit and logs a failure for each
  half-done state.
- **The editor connection and its tools** (restarts and `/mcp`, a tool that won't connect, unsaved
  scene edits, the wrong scene after a restart, an editor that hangs on a failed compile at start,
  reading s&box's pages as text): the `sbox-library` skill, topic `agent-tools` (its connection, traps
  and docs-as-text parts).

## Publishing

- For assets loaded only by code (such as a `GameAssets` path), Resource Files rules and checking
  the upload before publishing, see the `sbox-library` topic `publishing-and-workshop`.

## Unit tests (`dotnet test`)

- The machine needs the .NET 11 **SDK**, not just the runtime (s&box moved game and test projects to
  .NET 11 in 26.12.08; an older SDK can't build them).
- A `.razor` panel without `@inherits` fails with "no suitable method found to override" (seen first
  in `dotnet test`): always write the `@inherits` line. Detail: topic `ui-razor`.
- The test project appearing only after an editor restart, tests that start the engine (and the
  `FACEPUNCH_ENGINE` variable they need): the `sbox-library` skill, topic `testing-and-verifying`.

## Git and Windows

- The repo's text files use LF line endings. A Python script that writes with plain `open(p, 'w')` on
  Windows writes CRLF, and `git diff` shows every line as changed: write with `newline=''`.
- In the Bash tool on Windows, a heredoc that contains an apostrophe can fail: write the text to a file
  and pass the file (`git commit -F file`).
- After installing a program (such as `gh`), a Claude Code session started before the install can't
  find it: restart Claude Code, or call it by its full path.

## The safety hook

- A "Blocked by the project's safety rules" message stopped the **whole** tool call: in
  `git add X && git commit ...`, the `git add` didn't run either. Fix the cause, then send it again.
