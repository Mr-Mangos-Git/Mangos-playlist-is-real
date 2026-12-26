---
name: game-plan
description: Plan a milestone that spans several sessions before building it, as a plan file in docs/plans/ with what it reuses, test seams, risks and any design questions for the owner. Use at the start of a multi-session milestone, or when a task turns out bigger than one session.
---

# Planning a big milestone

**Size it first.** A change that fits in one session: plan it in your head and build. A milestone that
spans sessions, or is full of unknowns: use this skill, in its own session, before any code.

## 1. Gather the facts yourself

Read the milestone's row in `GAME_DESIGN.md` §0.1, the design sections it names, its backlog rows in
`PROGRESS.md`, `docs/SYSTEMS.md` for the systems it touches, `docs/TERMS.md` and `docs/adr/`. Facts
are your job: look them up (fresh helpers for broad searches). Never ask the owner a fact or a code
question.

**Start from the `sbox-library` skill:** read its topic for each area the milestone touches (what
s&box already offers and which to pick, old patterns, traps, the editor tools that check it). A
topic not written yet: its catalogue line and doc page. Plan on what s&box already has before
designing your own.

**Look at Facepunch's code first:** for a system most s&box games have (movement, weapons and hits,
networking, bots, UI, inventories), check how the engine's own components (`Facepunch/sbox-public`)
and Facepunch's public games do it: Sandbox (`game/addons/sandbox` in that same repo, MIT) and
`Facepunch/sbox-hc1` (an FPS sample with no licence file and a year old: borrow ideas, not code).
Check what you borrow against the installed s&box too, since the public repo may be newer. Their code is a reference, not a
rule: this game's design wins where they differ.

## 2. Write `docs/plans/<milestone>.md`

- **Goal:** one short paragraph in plain words, and what's out of scope.
- **Reuses:** the existing systems this milestone builds on (from `docs/SYSTEMS.md`), and for anything
  new, why nothing existing does the job.
- **What changes:** the modules and their interfaces, before and after, and **the files each step will
  touch**. For a big new seam, have two or three fresh helpers each design the interface a different
  way, then pick or combine. For shared code a step changes, name what else uses it, including what a
  code search misses (scenes and prefabs, saved data, network messages), and the check that shows it
  still works (🔶 a draft: say in your report whether it caught anything).
- **Borrowed from Facepunch:** what, and what was left and why.
- **Change cost:** list what must stay independent. For example, replacing a health bar
  must leave the damage calculation and its tests unchanged. Keep rules callable with
  plain inputs. Write one test with no scene, UI or live clock before adding a second adapter.
- **Test seams:** where tests go, each with a line on what it catches and what it misses. For a rule that
  remembers something, its table (`docs/CODING_STANDARDS.md` §3) 🔶. A new area of
  pure rules with its own folder (a rules engine, a simulation, a bot's brain) adds that folder to
  `EngineFreeFolders` in `UnitTests/ArchitectureTests.cs` (`docs/CODING_STANDARDS.md` §2).
- **Steps:** each sized for one session, in order, **riskiest unknown first** (a thin slice through
  every layer that proves the approach works), each with a done check and whether it's easy or hard
  to undo. When "done" depends on a long run, an earlier check first shows in a
  minute or two, with a dev command, that the end can be reached at all 🔶 (a real project (SIEGE) lost up to
  two hours to long test runs that could never finish, 2026-12; say in your report whether it helped).
- **Risks** and how each is checked.
- **Feel questions** no document can settle: name the prototype or play-test that answers each. A
  feel word can mean two things, so first ask the owner the one question that tells them apart
  (section 3). Only if their answer still can't settle it, keep the old version switchable by a dev
  command until the play-test, then delete the one they didn't pick (🔶 a draft method: say in your
  report how it went).
- **New words** for `docs/TERMS.md`, and **decision record** candidates for `docs/adr/`.

## 3. Design questions for the owner

Only real design choices the design doesn't settle. Ask them in **rounds**: number each question, give
a suggested answer worded so "yes" accepts it, and use the game's words, no code. A question that
depends on another one's answer waits for the next round.

- A small choice (a number, a key, a timing, which of two equal behaviours): the owner can answer in
  the session; record it in `docs/DECISIONS.md`.
- Anything bigger changes the design: list it for the owner to take to the design desk.
- If the owner isn't there, take the suggested answers, mark them "assumed, to confirm" in the plan
  and in `PROGRESS.md`, and say so in your report.

## 4. Finish the planning session

Done when the plan file exists, every step has a done check and a file list, and every design question
is answered or parked with an assumption. Commit under the project’s Git rules, then tell the owner the plan in plain
words, short enough to read on a phone. Build in fresh sessions, one step each, ticking the plan as you
go.

When the milestone is finished: move its lasting reasons into `docs/adr/`, its words into
`docs/TERMS.md`, update `docs/SYSTEMS.md`, then move the plan to `docs/plans/done/`.

Adapted from SIEGE's `siege-plan`, itself adapted from Matt Pocock's `grilling`, `wayfinder` and
`codebase-design` skills (MIT licence; see `.claude/skills/CREDITS.md`).
