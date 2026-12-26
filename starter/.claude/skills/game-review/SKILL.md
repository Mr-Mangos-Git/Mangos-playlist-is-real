---
name: game-review
description: >-
  Review finished work before it's committed, with two fresh reviewers: "does it do what the design asked, and only that?" and "does it follow our standards?". Use at the review step of the definition of done (milestones, refactors, big fixes, and any change to saved data, network messages, generated files, an area with a decision record, money or anything else hard to undo), or when the owner asks for a review.
---

# Two-question review

Two questions, two fresh helpers, two separate reports:

- **Spec:** does the change do what the design asked, and only that?
- **Standards:** does it follow the project's written standards?

A change can pass one and fail the other, so the reports are never merged or re-ranked.

## 1. Pin the change

- Pick the **fixed point**: the commit before this milestone or fix began (`git log --oneline`; often
  the last tag). Say which one you picked.
- Review `git diff <fixed point>` and list untracked files with `git status --short -uall`.
  Read intended new files too. Stop on unexplained staged changes. Keep private and unrelated
  files out of the review and leave the index alone.
- **Leave out generated files** (`docs/TESTING.md` §8 lists them): exclude them from the diff. If their
  generator changed, its diff is what gets reviewed.
- **Budget the review.** One spec reader and one standards reader cover the whole change.
  For broad work, give each the full file list, prioritise risky boundaries and share context
  between areas. Report any gaps. If the pair cannot cover the risk, stop and propose a
  smaller change or ask the owner for a deeper review. Count actual runs and confirmed defects.

## 2. Gather the sources

- **Spec:** the `GAME_DESIGN.md` sections the milestone names (§0.1 and `PROGRESS.md`), the plan in
  `docs/plans/` if there is one (including its "Reuses" section), the backlog rows this work owns, and
  `docs/SYSTEMS.md` and `docs/TERMS.md`.
- **Standards:** `docs/CODING_STANDARDS.md` (always, including its smell list), the invariants in
  `CLAUDE.md`, `docs/TERMS.md` for names, `docs/SYSTEMS.md`, and any `docs/adr/` records in the areas
  touched.
- **For both** 🔶: if the work built something new where something like it existed and no plan in
  `docs/plans/` says why, write the reason in a sentence now. Do the same for each existing test whose
  expected result you changed, loosened, skipped or removed. Give the reasons to both reviewers, and put them
  in your report.

## 3. Run both reviews

Give each helper a **fresh context** using the Agent tool. Start both together for short
jobs and one at a time for long jobs. Save both reports. Give each the project folder,
the diff command, its sources (paths or pasted text) and its brief. Ask for a read-only
review with no edits or commits.

**Spec brief:** "Report (a) what the design asked for that is missing or only partly done; (b) what
was built that wasn't asked for, including anything marked UPCOMING or not scheduled yet, and any
changed file the task didn't need (scope creep); (c) what looks done but behaves wrongly, including
multiplayer cases (a client, a late joiner, the host leaving), the same event arriving twice (a double
click, a repeated message, a trigger entered twice: it should count once), and a rule that changes what
the player should do but that nothing on screen shows; (d) where it builds a second version of
something `docs/SYSTEMS.md`, `docs/TERMS.md` or a search of the code shows already exists, instead of
reusing it, unless the plan, or the reason you were given, says why;
(e) any existing test whose expected result was changed, loosened, skipped or removed, and whether a
design line, an entry in docs/DECISIONS.md or the reason you were given explains it.
Quote the design line for each finding. Keep it brief: the report comes back into the main session."

**Standards brief:** "Report each place the diff breaks a written standard (quote the rule and where
it's written) and each possible code smell from the standards file's list (name it, quote the lines;
smells are judgement calls, not hard breaches). Check every engine API it uses is real s&box, not
Unity. Check what actually ran and what it missed. Skip style. Real
problems only, briefly: the report comes back into the main session."

**Both briefs end:** "Give each finding a file and line you read (not a guess from a name) and a tag:
**Important** (a bug or breach this change made), **Nit** (small and optional) or **Pre-existing** (it
was there before this work)."

## 4. Check the findings, then act on them

- **A verdict counts only from a report that has arrived** 🔶: never write one for a helper that is still
  running, or from memory. Until it arrives: no "reviewed" in the docs, no tag, and no report that the work is
  done. Ask a missing reviewer once. A replacement uses the same budget as a
  recheck. Stop on missing coverage after three starts total. Ask the owner about a full review. (Why: the
  playbook's `guide/REVIEW.md`, "Both review levels", 2026-12-26.)
- Show both reports under **Spec** and **Standards**, each with a one-line count and its worst issue.
- **Check each finding against the code yourself before fixing anything.** For one about how the game
  behaves, show it failing first (a unit test, or an editor check as in `game-bug` step 1), then fix
  it, so the check stays as the regression test. Drop findings you can't confirm and style-only ones;
  list them in one line.
- Fix the confirmed Important ones (Nits are optional). Search for the same problem in
  other callers. Fix every instance introduced by this work and add a regression check.
- **Pre-existing** bugs go in the `PROGRESS.md` backlog with evidence, impact and a separate
  task. If one blocks the current fix or threatens saved work, pause for an owner decision
  about scope. Otherwise leave it for that task. See `docs/CODING_STANDARDS.md` §3 for repeated faults.
- Write down anything you chose not to fix, and why, in the docs the definition of done updates.
- **At most one re-review,** by one fresh helper 🔶 with both briefs and the list of what was fixed: the
  fixes, the code around each one and what calls it. Its report keeps the two headings. A changed approach needs a new plan and an owner decision before more reviews. (In a real project (SIEGE) four second
  looks, each by three reviewers, found one rare case and two gaps in tests; 2026-12-26. Watch for: a
  fault that the one helper missed.) If it still finds Important problems, stop and tell the owner in
  plain words instead of a third round: the approach may need rethinking.
- If a finding means the design doesn't fit the code, tell the owner in plain words and add it under
  "Notes for the design desk" in `PROGRESS.md`. Never edit the design desk's files.
- If the same kind of breach turns up a second time, note it in `docs/RETROS.md` under "For the next
  retro": a check may beat a written rule.

**A full review** is only for when the owner asks for one: a record file, up to three rounds of
fresh helpers, and a final review, as the playbook's `guide/REVIEW.md` ("Full") sets out.

Adapted from a real project's (SIEGE) `siege-review`, itself adapted from Matt Pocock's
`code-review` skill (MIT licence; see `.claude/skills/CREDITS.md`).
