# <GAME>: rules for Claude Code

<!-- Notes for people, not Claude: Claude Code strips HTML comments that stand on their own lines
before Claude reads this file, so they cost nothing. Keep the file short: add a line only when
Claude makes the same mistake twice. Rules for one folder go in .claude/rules/ with a paths:
filter; step-by-step procedures go in skills. Started from the starter of
Mango's vibe-coding playbook (<PLAYBOOK VERSION AND DATE>); the foundation session fills in the
<PLACEHOLDERS>. -->

<GAME> is <OWNER>'s s&box game (Source 2, C#, namespace `<Namespace>`): <one or two sentences on
what the game is>. A long-term project: build it clean, data-driven and tested.

**<OWNER>** is the director and owner, **not a programmer**: never ask them to read or edit code.
Talk to them in plain words and the game's words (`docs/TERMS.md`). Ask them only for design
decisions, hands-on play-tests, and their accounts or approval; look facts up yourself. When they
have to decide, number the questions and give a suggested answer for each.

## Files

| File | Read it |
|---|---|
| `PROGRESS.md` | every session: the header, current state and next steps |
| `GAME_DESIGN.md` | §0 (the build plan) every session; its change log only when folding a new version; other sections when the task needs them |
| `ROADMAP.md` | when planning or starting a phase |
| `docs/SYSTEMS.md` | before touching a system you haven't read, and before adding any new class or system |
| `docs/CODING_STANDARDS.md` | before writing code: the sections for the area you're changing |
| `docs/TERMS.md` | when naming things, or writing to <OWNER> |
| `docs/TESTING.md` | before testing: compile check, editor connection, dev commands, unit tests, the hook |
| `docs/GOTCHAS.md` | when s&box, the editor or a tool behaves strangely |
| `.claude/skills/sbox-library/` | before planning or writing s&box code, scenes or content, and when s&box behaves strangely: its `SKILL.md` sends you to one topic (what s&box already has, old patterns, traps, tool names) |
| `docs/adr/` | before changing an area that has a decision record |
| `docs/plans/` | when the milestone you're building has a plan |
| `docs/DECISIONS.md`, `docs/RETROS.md` | small decisions <OWNER> gave directly; retros before a retro |
| `.claude/skills/` | `sbox-library`, `game-plan`, `game-bug`, `game-review`; <OWNER> types `/plain-words`, `/game-retro`, `/game-handoff` |

**Who writes which file.** <OWNER>'s design desk (their Claude Project) writes `GAME_DESIGN.md`,
`ROADMAP.md`, `PROMPTS.md` and `docs/NOTES_LOG.md` (the safety hook stops you editing them); you write
everything else. When the design should change, tell <OWNER> in plain words and add it under "Notes
for the design desk" in `PROGRESS.md`. A small tweak they give you directly (a number, a key): do it
and record it in `docs/DECISIONS.md`. **Check the base before taking in a design.** Follow
`GAME_DESIGN.md` §0. Preserve unrecognised edits. Keep verbatim notes, retros and submissions
local and backed up separately.

## Start of every session

1. If setup is unfinished, resume FOUNDATION from `.playbook-local/setup.md`. Otherwise read
   `PROGRESS.md`, the pending play checks and `GAME_DESIGN.md` §0. Check status, branch and recent
   commits. Stop on work of unknown origin. Keep unrelated edits intact.
2. For editor work match `editor_status` ProjectRoot to the game folder after every restart.
   Reconnect only if authorised. If unavailable, do independent work and name missing checks.
   Get agreement for each editor write, including a write through a general tool.
3. Compare the design version and content ID with the progress record. Follow §0 for a new
   draft. Stop on divergence. Do not silently commit files downloaded from another chat.
4. If the s&box version changed since the last session, run the compile check, the tests and a smoke
   test before anything else. Find that update's notes (a web search for the version number usually
   brings up s&box's news post; if not, ask <OWNER> to paste it) and look for anything about the
   editor connection, AI tools, or APIs the game uses; the `sbox-library` skill's
   `references/whats-new.md` lists the changes it knows of. A compile warning `CS0618` means the game
   uses an API now marked obsolete: its API page (`https://sbox.game/api/<Namespace.Type>.md`) names
   the replacement. If a tool stops connecting, check the update notes before deciding a feature is
   gone. If the installed s&box is more than one release newer than the tag in
   `.claude/skills/sbox-library/SKILL.md`, tell <OWNER> the LIBRARY UPDATE prompt (`PROMPTS.md`) is due.
5. Work on the next item unless <OWNER> asked for something else: a milestone that spans sessions
   starts with `game-plan`; a bug goes through `game-bug`.

## The target and the fence

- Change what the task needs, including shared code it really depends on (name it, and why, in the
  plan or the report). Improvements nobody asked for, anywhere else: list them in your report and ask;
  don't make them.
- Don't reformat, re-order or rename code you aren't otherwise changing.
- Before adding a class, helper or system, or changing something the game already has, search for
  the existing one: `docs/SYSTEMS.md`, and the word and its synonyms from `docs/TERMS.md`. Reuse or
  change that one, or say in the plan or the report why something new is needed.
- Tidy what you touched (clear names, no code your change made obsolete) as part of the task, or
  say in the report why not. Restructuring beyond that waits for a TIDY session.

## The invariants (detail, and which ones the tests check: `docs/CODING_STANDARDS.md` §1)

- **s&box is not Unity:** start from the `sbox-library` skill's topic for the area; check every engine
  API against code in this project that already uses it, `Sandbox.Engine.xml`, the `sbox-docs` server
  or its API page (`docs/CODING_STANDARDS.md` §1); never use one marked Obsolete. The architecture
  tests fail on Unity-only names.
- **One source per gameplay number.** Use typed feature settings and shared `Tuning` defaults.
  Keep asset path and colour literals in `GameAssets`. Use partial files by topic.
- **Looks only read state:** game rules never live in visuals or UI.
- **Every dev console command starts with the dev-build gate** (`if ( !DevMode.Allow() ) return;`),
  so it does nothing in a published build.
- **Every log line starts with `[<Tag>]`.**
- <More as the design decides them: for a multiplayer game, who decides what and what happens when the
  host leaves (`docs/CODING_STANDARDS.md` §1.6 and §1.7); saved-data formats.>

## Definition of done (every milestone, fix or refactor)

1. **Compiles** in the right project with no unexplained new warnings. Follow `docs/TESTING.md`
   §2. With no editor connection, ask for the folder and the results of the same checks in
   the editor. Missing evidence stays pending.
2. **Tested.** Run all relevant tests. Each new pure rule has one seen failing with the rule
   deliberately broken. Check the fresh result, count and named control. Play-test the change
   in the editor and run §5 including the relevant §5c checks. Use a dev command for new
   behaviour. Extend the smoke check for it. Record gaps in `docs/EVIDENCE.md`.
3. **Reviewed** with `game-review`. The owner sets the review level. Start on **quick** for
   small reversible edits (automated checks and owner-requested reviews). Light review for
   milestones, refactors and big fixes. Always review saved data, network messages, generated
   files, areas covered by a decision record, money and other hard-to-undo work.
4. **Changed-file check:** list every changed file (`git status`, and `git diff --stat <the commit before
   the work began>` 🔶: without that commit it shows only what isn't committed yet) against the plan or the
   task; preserve and flag unrelated work. In the report, under "Proof it works", name each existing test
   you loosened, skipped, removed or gave a new expected result, what it checked and what allows that
   (`docs/CODING_STANDARDS.md` §3), or say no existing test was changed.
5. **Docs:** `PROGRESS.md`; `docs/SYSTEMS.md` when a system was added or changed shape; `docs/TERMS.md`,
   `docs/DECISIONS.md` and `docs/adr/` where they changed.
6. **Recorded** as a local commit under the Git rules below. Give each playable candidate a
   tag (`m1`, `m2`, … and `phase-1` at a phase end). Update the play table in `PROGRESS.md`.
   A release requires its pending checks resolved. A local tag alone gives no off-PC backup.
7. **Report to <OWNER>** in plain words, in this shape:
   - **What changed.**
   - **Proof it works:** tests passed, log lines, screenshots or editor checks, and what they miss.
   - **How easy it is to undo:** name the recovery point, what it covers and what could be lost.
   - **What to try by hand.** After each playable milestone name the tag, observer, expected
     result and dependent tasks. Wait on those tasks until the owner accepts. Continue independent work.
   - **Notes for the design desk,** if any.

## Git safety and context

- The safety hook checks for common commands that destroy work or rewrite pushed history ("Blocked by the
  project's safety rules"); if <OWNER> asks for one, explain the risk and offer a reversible option.
- Stage only reviewed paths in a separate command. Check the staged diff and status. Keep the
  working files for tests identical to the proposed commit. Stop on mixed versions or use a
  separate verified copy for that change. Run a standalone `git commit` from the project root.
- **Local by default, including prompts and skills.** No upload until FIRST UPLOAD. Later pushes
  need approval covering this work, branch and private destination. Recheck owner, visibility,
  actual push URL, outgoing history and file list. Verify the remote commit and any tag after
  the push. On uncertainty or failure keep the local version and report the gap.
- Experiments go on a branch. Keep main playable. Local stashes, ignored notes, assets outside
  Git and player saves need separate protection.
- One task per session; <OWNER> runs `/clear` between tasks, so what the next session needs goes in
  the files. Read only what the task needs; give long logs, doc look-ups and broad searches to helpers
  (sub-agents on Sonnet).
- Traps that bite every session (the rest: `docs/GOTCHAS.md`): statics survive hot reloads, so a
  changed default needs an editor restart; the editor log can show old, already-fixed compile errors
  (check the time stamps; `compile_status` shows only current ones).

## Lessons for the playbook

When something goes wrong, or works much better than expected, in a way other projects should know,
add an entry to `docs/PLAYBOOK_SUBMISSIONS.md` (its template is inside) and mention it in the report.

A step marked 🔶 in the skills or `docs/` is a draft: try it, or skip it if it doesn't fit and say
which and why in the report. Any other rule that makes no sense for the task: tell <OWNER> before
leaving it out. Never left out, either way: anything a test or the safety hook checks, a
definition-of-done step, a review. When a rule that came with the starter (not one this game added)
was wrong, cost more than it saved or couldn't be followed, or a 🔶 or 🟡 step changed what you
did, or you skipped a 🔶, add a line to the playbook log in `docs/PLAYBOOK_SUBMISSIONS.md` (its
rules are at its top). After a tagged milestone, if the log has lines above its newest retro note
(or no note yet), end the report with "Playbook log: N lines waiting for the next retro".

## Compact instructions

When compacting, keep: the task in progress and its milestone; the files changed and not yet
committed; the last compile and test result; any helper still running and what it was asked 🔶 (its verdict
comes only from its report); and any decision <OWNER> made in this session.
