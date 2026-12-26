# Reviews: checks only, light, full 🔶

Work is checked before it counts as done. This page covers changes that get committed or pushed.
A project's own rules can add prompts, reviews of someone else's work and choices put to the owner;
ordinary questions aren't reviewed. How much checking depends
on the change: the less the automatic checks can see, the more review. Say which level you used
and why.

This page is marked 🔶 because how a review runs (each level's steps, helpers and rounds) is still
being tried. Whether work gets the review its level asks for is not a draft: neither way of
leaving a rule out in `README.md` ("A draft may be skipped", and the paragraph after it) covers it.

## Pick the level

1. **Full:** a change to what a rule, label or procedure shared with other projects says (this page
   included); guidance that adds facts from outside sources; anything the owner asks to have fully
   reviewed.
2. **Light at least, always:** saved data, network messages, generated files (review the
   generator), an area with a decision record, money, anything else hard to undo.
3. **Light by default:** milestones, refactors, big fixes. A game whose owner sets it to **quick**
   (one word in the game's `CLAUDE.md`, definition of done) reviews these only when the owner
   asks; item 2 still holds. Only the owner sets or changes it; unset means normal.
4. **Checks only:** a typo, a wording change that keeps the meaning, a pointer, a value the owner
   gave, a small code change; never anything in 1 or 2. Run every automatic check and re-read the
   whole change once before the push.
5. Unsure: the higher level. Related changes since the last review count as one.
6. Where a project's rules cover a prompt, a review of someone else's work or a choice put to the
   owner, it gets the level those rules name, or else the level of the work it starts, judges or
   decides. A push or a choice that is part of a reviewed job is covered by that job's review. The
   briefs, levels and records made while running a review aren't reviewed themselves.

Rough cost in fresh-helper runs (estimates): checks only, none; light, 2 to 4; full, up to 9.

## The checks, every level

- The AI runs every automatic check itself and doesn't stop to ask: compile, unit tests, the smoke
  check, checker scripts. A check replaces a helper only if it covers everything the change touches.
- What only a person can judge (real keys and mouse, how it feels) never stops the work. The AI
  lists it under "What to try by hand" in its report, and after a playable milestone or another
  big change tells the owner it's a good time to play. Work that builds on something not yet tried
  by hand waits; the AI moves to another item.

## Light

`PRINCIPLES.md` 17's two-question review is ✅ tested in a real project (SIEGE), for code. The
`game-review` skill is that review written for any game: 🟡, with 🔶 parts (the starter's
`README.md` names them). The rest of this level is 🔶.

1. Automatic checks first.
2. Fresh helpers, one per question that has a source to check against, each with its own report;
   usually two. Code: Spec and Standards (`game-review`). Documents: accuracy against the sources;
   gaps and links (and, for playbook pages, keeping it generic).
3. Each finding names a file and line the helper read. Check it before fixing; real problems only.
4. At most one re-review, by one fresh helper with every brief and the list of fixes: the fixes, what's
   around them and what depends on them. All the helpers again only if a fix changed the approach (a real
   project (SIEGE): four second looks, each by three reviewers, found one rare case and two gaps in tests;
   that one helper finds as much isn't measured. Last checked 2026-12-26).
   Still serious (Important, in `game-review`'s words): stop and tell the owner; the approach
   may need rethinking. The owner may ask for full (the rounds already run count towards its
   three).
5. Re-read every fix and re-run every check before the push.

## Full

Used on this playbook's own work since 2026-12-13; not yet on a game.

1. **Main pass:** do the work and check it. Start a record file; note each step as it starts and
   ends.
2. **First audit:** fresh helpers get the work, the goal, the sources and what counts as serious,
   never your conclusions. Split by focus or by related parts: the fewest that cover it, five at
   most (ask the owner before more). They also check what neighbouring parts share. Helpers may
   run on a second model ("A second model's read", below).
3. **Repeat on what changed** until a round finds nothing serious: three audit rounds in all, the
   first included. One fresh helper per repeat round (two if the fixes add sourced facts), never
   the session that made the fixes. It gets the fixes, what's around them and what depends on
   them. A passed part stays passed unless a fix touches it or what it depends on.
4. **Final review,** just before the push or the question: the goal is still met (compare with the
   owner's own words); re-read every fix; re-run every check; check how the parts fit.

## Both review levels

- **Fixes** cut or narrow. Add a fact only where the audit's evidence shows it; fill a gap only if
  serious; a new claim is checked at its source and goes to the next round. Code: show it failing
  first (`game-review`). Documents: name the smallest wrong or missing claim; say what the source
  shows (who, when, under what conditions); try one case that would make the new wording false; if
  another file or section owns the explanation, keep the safe action and point there. A fix that
  needs several new conditions to be accurate becomes a safe action and a pointer whose target
  you've read.
- **Serious:** a wrong fact or step; code that won't compile, crashes or gives wrong results; a
  required part missing; a gap a reader would fall into; a broken link; a label claiming more than
  its source; anything that could lead the owner to a wrong or risky action. Fix it, or show it
  wrong from the source with the reason written down; never just relabel it. Smaller issues start
  no round: fix them before the final review or list them for the owner. A problem found outside
  the change: code, to the backlog; documents, fix it if serious.
- **When a full review won't settle** (its last round or the final review still finds something
  serious): in documents, when the problem is in a fix, put back wording an earlier round passed
  or cut the sentence, and check whether that leaves a gap. If it does, or in any other case,
  hold that part, ship the rest only if nothing depends on it, and tell the owner whether the
  fixes or the work itself keep failing. A second model may read the failing part first ("A
  second model's read", below).
- **Records** (full; light puts its counts in the report): after a cut-off, carry on from the first
  step not marked done. End with helpers used, serious per round and how many the fixes caused. A
  serious problem found later in reviewed work adds a line.
- **A verdict counts only from a report that has arrived** 🔶: not from a notice without the report's text,
  nor from what the session remembers. (A real project (SIEGE), 2026-12-24: just after its conversation
  was shortened, Claude wrote a clean verdict itself while the reviewer was still working. Watch for: a
  wait on a helper that has died; ask it, or start a fresh one. Last checked 2026-12-26.)
- **Afterwards,** tell the owner the level and what each step found, including anything skipped.

## A second model's read 🔶

Optional. No project needs it, and it's never a reason to pay extra (a second plan or usage
credits). A model that didn't write the work may catch what the writer's own model misses. Its
report is a lead to check at the source, never a source.

- **A second strong model on the same plan** (`MODELS_AND_EFFORT.md` §2 says which plans include
  one): a review's helpers can run on the one that didn't write the work. If that model uses the
  allowance faster, use it only in these cases, one read each: a full review of a change to the
  project's own rules or of a milestone (one of the first audit's helpers; it never raises the
  level); a full review that won't settle; a fact that matters where the helpers disagree or
  the sources don't settle it (label it 🔶 until a source settles it). If it can't run within
  the plan's limits, skip the read or let a usual helper stand in, and say so in the report.
- **Another company's model** (usually the owner pastes the prompt in and the report back): a
  backup, and rare. Only when the owner asks, when there's a problem the review can't settle,
  or when an outside read will clearly help, such as before a costly choice that can't be
  undone. Unsure: don't.
- **The brief** is the one any audit helper gets (Full, step 2). For another company's model add:
  read only, report only; the exact version (its commit); what to read; one angle to look from;
  and the shape of the answer (serious points, each with where, what's wrong, the evidence and
  the smallest fix; five minor points at most; what it couldn't check).
- **What it finds:** check each point at the source before acting on it; fixes follow "Fixes"
  above. Keep the report word for word in the review's record. A point it calls serious that
  you'd reject goes to a fresh helper with the source, or to the owner with both sides in a line
  each. In a review that won't settle, the read adds no round, and its advice may only do what
  "When a full review won't settle" allows. Tell the owner which model read it, how many points
  it made and how many were accepted.
- **Keep a tally** of these reads (date, model, why, what it found that the others missed, what
  was rejected), so the owner can see whether they earn their cost. A review where every helper
  ran on the second model has nothing to compare, so it gets no line.

*Sources:* reads by another company's model of this playbook's own work, December 2026: an
independent gap check found 14 of 51 gaps that Claude's two checks had missed, and missed 18 that
they found; its advice on a review that had stopped became the questions in "Fixes". A second model
on the same plan: in the playbook's own reviews (21 and 22 Dec 2026) the writer was on one model and
every helper on another, so there's nothing yet to compare. The cases and the brief are the
playbook's own, untested. Last checked 2026-12-22.

*Watch for:* how often full reviews end held; the share of serious finds the fixes caused; problems
found later; helper runs per level; levels picked too low. If round 2 keeps finding serious
problems in round 1's fixes, make the changes smaller, not the reviews longer. *Sources:* Claude
Code docs, "Best practices"; Anthropic, "How the Claude Code team does code review", 15 Oct 2026;
Matt Pocock, `code-review`; the playbook's own audit records (kept by the
owner); the playbook owner's review rules (2026-12-13 and 2026-12-20). Last checked 2026-12-21.
