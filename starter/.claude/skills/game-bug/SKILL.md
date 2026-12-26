---
name: game-bug
description: >-
  Find and fix a bug or slowdown the disciplined way: first a check that goes red on this exact bug, then the cause, then the fix with a regression test. Use when the owner or a play-test reports something broken, wrong, throwing or slow, when a test or log shows a fault, or when a compile error or a step has failed twice on the same idea, in any task.
---

# Fixing a bug

The heart of this skill is step 1. With a fast check that goes **red** on this bug, the cause will be
found; without one, staring at code won't save you.

When exploring, read `docs/TERMS.md` for the names, `docs/GOTCHAS.md` early (many "bugs" are known
s&box traps: statics surviving hot reloads, stale compile errors, the wrong scene after a restart),
the "Traps" part of the `sbox-library` skill's topic for the area, and any `docs/adr/` record in the
area.

## 1. Build a check that goes red on this bug

Try these in order and stop at the first that works:

1. **A failing unit test** at a pure seam (`cd UnitTests`, `dotnet test`).
2. **Dev commands through the editor connection** (`docs/TESTING.md`): a short sequence of the game's
   dev commands (one dependent command per call) plus a log line that shows the symptom, read with
   `read_console` (or `python tools/log.py` without the connection).
3. **Two instances** (host plus client, `docs/TESTING.md`) for anything a client sees or sends; the
   host logs what each client sees.
4. **A bot-only match,** once the game has bots, for bugs that need a long or busy match.
5. **Screenshots** through the editor connection for something visual, compared before and after. For
   something the player can't see (a hit area, a ray, a path, a range), draw it first with debug drawing
   behind the dev gate (`docs/TESTING.md` §4).
6. **Last resort, the owner's hands:** a numbered checklist of at most five exact steps (keys, clicks,
   what to look at) and what to tell you back. Ask only when nothing above can reach it.

Done when you can name **one** check you have already run once, that shows the symptom the owner described
(not a different one nearby), gives the same answer every run (or fails often enough to work with), and is
as quick as the bug allows. If it fails only some of the time, run it several times and write down how
often (failed 3 of 10): that count is the bug's starting point (✅ tested in a real project (SIEGE,
2026-12-24): 5 of 6 before the fix, 0 of 6 after, where one good run would have proved nothing). No check,
no theories: if you can't build one, say so, list what you tried, and ask the owner for what's missing.

## 2. Reproduce and shrink

Run the check and watch it go red. Then cut it down, one piece at a time, to the smallest setup that
still goes red.

## 3. Guess, then test the guesses

Write 3 to 5 ranked guesses, each with a prediction ("if X is the cause, changing Y makes it go away").
If one depends on how the game is *meant* to behave, ask the owner that as a design question in plain
words, with a suggested answer. Otherwise carry on.

## 4. Probe one thing at a time

Change one thing per run. Temporary log lines start `[<Tag>] [DEBUG-a4f2]` (a unique tag), so
`tools/log.py` shows them and they can all be found and removed at the end. For slowness, measure
first, then change (`sbox-library` skill, topic `performance`).

## 5. Fix it, with a regression test

- If there's a seam where a test can exercise the real bug, write the failing test first, watch it
  fail, fix, watch it pass, then re-run the step 1 check.
- If there's no such seam, say so: "no seam to lock this bug down" is a finding. Note it in the
  `PROGRESS.md` backlog rather than writing a shallow test that proves nothing. If the bug was
  found in play and the step 1 check is a dev command and a log line that stays, add it, with the
  line you now expect, to the smoke check (`docs/TESTING.md` §5) 🔶.
- **Two fixes built on the same guess have both failed:** stop. Write the guess down in one sentence
  and test it directly (a check that would come out differently if it were wrong) before a third fix.
  If it holds and fixes still fail, tell the owner in plain words that the approach may be wrong, with
  a suggested way forward. If the owner isn't there, park the work the way
  `docs/CODING_STANDARDS.md` §3 parks a test that looks wrong (the stash command is there), and go
  on to other work; the report gives three choices: try again with what's missing, drop the task,
  or send it to the design desk to re-plan. (🔶 a draft: say in your report whether it helped.)
- **A rule that remembers something, found faulty twice** 🔶: build it again from a table
  (`docs/CODING_STANDARDS.md` §3) instead of patching it. That counts as fixing only the bug.
- **A wait is not a fix.** A delay, a retry or a timer added because two things happen in the wrong order
  hides the cause, and such patches pile up. Find why the order is wrong. In multiplayer, the host's
  pending `Invoke`s and `async` waits are also lost when the host leaves (`docs/CODING_STANDARDS.md`
  §1.6) 🟡. (✅ tested in a real project (SIEGE, 2026-12-24): a short timer had been planned; the real cause
  was s&box's own order of events.)
- **Fix only the bug.** Anything else you notice goes in your report, not in this fix.
- **Never weaken another test to get the fix through.** If an existing test now fails, either the fix
  broke something or that test is out of date: find out which, and say so in your report
  (`docs/CODING_STANDARDS.md` §3).

## 6. Clean up

- The step 1 check is green. For a bug that came and went, run it as many times as before and give
  the new count (0 of 10): one green run proves nothing. The regression test passes (or the missing
  seam is noted).
- Every `[DEBUG-...]` line is gone (search for the tag; the architecture tests, and so the commit,
  fail while one is left in `Code/`).
- The commit message says what the cause was, so the next session learns from it.
- Tell the owner in plain words: what was wrong, what fixed it, and what to try by hand.

Adapted from a real project's (SIEGE) `siege-bug`, itself adapted from Matt Pocock's
`diagnosing-bugs` skill (MIT licence; see `.claude/skills/CREDITS.md`).
