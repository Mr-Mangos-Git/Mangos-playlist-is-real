# <GAME> — Design — v0

> **What** the game is. Written by the design desk (the owner's Claude Project); the builder reads it
> and never edits it. Sections marked **UPCOMING** are designed but not scheduled: keep room for them,
> don't build them. Small gaps the desk filled itself are marked *interpretation to check*.

## 0. Change log and build plan

### Accepting a design update (FOLD)

One draft at a time. Send the desk the accepted version, commit and file ID recorded in
`PROGRESS.md`. Include that base in the reply and return a separate draft. Keep the accepted
files intact until the owner and builder have compared them.

1. Re-read the accepted files and their Git history. Check the base commit is an ancestor
   and `git rev-parse <base>:GAME_DESIGN.md` matches the recorded ID. Re-read before replacement.
   A local edit, changed base, older draft or same number with different content stops the fold.
   Preserve both copies and ask the desk to reconcile. Identical accepted files need no action.
2. Review every intervening change log in order. Stop if one is missing. Have the owner apply
   only the agreed desk files. Keep personal notes separate. The builder confirms the resulting
   diff matches the approved draft and records a dedicated design commit.
3. Record its version, commit, file ID, next tasks and affected backlog rows together in
   `PROGRESS.md`. Leave finished work in the backlog until scheduled. If interrupted after
   the design commit, verify the same diff before completing the progress update once.
   Commit the progress update separately and confirm a clean handoff.

### 0.1 Build plan (as of v0)

| # | Milestone | Contents | Done check |
|---|---|---|---|
| F0 | Foundation | Local Git, tests, safety hook, `CLAUDE.md`. Record optional connections and backup separately. | The foundation session's report; tag `foundation` |
| M1 | <first playable slice> | <for example, find a key to unlock one door> | <locked before pickup, opens once, resets next round, tried by a person> |

### 0.2 What changed in v0

First version: the template, before the first design talk.

## 1. The pitch

<One or two sentences: what the player does and why it's fun.>

## 2. Scope

**In (first playable version):** <…>

**Out, for now:** <…>

## 3. Principles

<The owner's own rules for the whole game, in their words, for example "freedom over boxes".>

## 4. <One section per system: what it does from the player's side, the numbers that matter (each
marked TBC until tested), and what's UPCOMING>
