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
2. **Light at least, including quick projects.** Every milestone, refactor, big fix, change
   to saved data, network messages, generated files (check the generator), an area with a
   decision record, money or anything hard to undo.
3. **Quick by default.** A small, reversible change outside items 1 and 2 gets checks only.
   Examples include a typo, a pointer, a value the owner specified or a small code edit.
   Owners may request more review. Related edits since the last review count together.
4. If uncertain, use the higher level. A project's explicit rules about prompts, audits
   and decisions still apply. Do not start reviews of review briefs, records or verdicts.

Count actual helper starts and time. Checks alone use none. Light has a maximum of three
starts across the whole change. Full normally allows up to nine (see below). These are
limits, not measurements of cost or effectiveness.

## The checks, every level

- Run applicable automatic checks within approved scope. Record the tested version,
  named checks, counts and results. Read the whole change. If a required result is missing,
  report it as unverified and pause dependent work.
- For each playable milestone, name the person, candidate version, observation still needed
  and blocked tasks. Record the result in `PROGRESS.md`. Continue unrelated work only.
  See [Workflow §7](WORKFLOW.md) for acceptance and [the trial](../TRIAL.md) for an example.

## Light

`PRINCIPLES.md` 17's two-question review is ✅ tested in a real project (SIEGE), for code. The
revised `game-review` procedure and limits are 🔶. See [evidence notes](../starter/docs/EVIDENCE.md).

1. Automatic checks first.
2. At most **two initial helpers total** across all files and areas, one per distinct
   question with a source. Code uses Spec and Standards. Documents use accuracy against
   sources and gaps across links. Run one at a time on long jobs. If two cannot cover the
   work, stop to narrow it or agree on a full review. Don't multiply pairs per folder.
3. Check every finding against a file and line. Fix current regressions and their required
   callers. Preserve earlier edits. Log independent older bugs with evidence in the backlog.
4. Use at most **one fresh recheck** for the whole set of fixes and affected neighbours.
   If the approach changed or serious issues remain, stop and explain. Only the owner can
   request more review. If moving to full, count rounds already run towards its three.
5. Re-read fixes and rerun checks before calling the work ready. Record the total starts,
   including failed attempts. A missing verdict stays open even if the budget is spent.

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
4. **Final review,** before delivery or the question: the goal is still met (compare with the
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
  the change goes to the backlog with evidence. If it blocks this task or threatens saved
  work, pause and ask the owner about the wider scope.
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
  failed report. Retry only inside the agreed limit. Last checked 2026-12-26.)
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
- **Another company's model** only with the owner's separate approval for the exact redacted
  brief and material that would be shared. Count any extra helper inside the agreed budget.
- **The brief** is the one any audit helper gets (Full, step 2). For another company's model add:
  read only, report only; the exact version (its commit); what to read; one angle to look from;
  and the shape of the answer (serious points, each with where, what's wrong, the evidence and
  the smallest fix; five minor points at most; what it couldn't check).
- **What it finds:** check each point at the source before acting on it; fixes follow "Fixes"
  above. Keep the report word for word in the review's record. A point it calls serious that
  you'd reject goes to a helper within budget, or to the owner with both sides in a line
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
