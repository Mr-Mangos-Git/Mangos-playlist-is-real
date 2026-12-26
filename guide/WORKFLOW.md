# How a project runs

SIEGE used the two roles below. 🔶 The revised local workflow still needs a first-time
[trial](../TRIAL.md). Marks below apply only to the part and date named. Check the
[evidence notes](../starter/docs/EVIDENCE.md) for limits on changed procedures.

## 1. Who does what

| Where | Its job | Writes |
|---|---|---|
| **Design desk** (a Claude Project; also the operations manager) | Talks ideas through, decides with the person, plans, writes prompts, checks the builder's reports | The design doc, the roadmap, the notes log, the prompt book |
| **Builder** (Claude Code on the person's PC, in the project folder) | Writes and tests the code, keeps the build's state | The code, `CLAUDE.md`, `PROGRESS.md`, everything else in `docs/` |
| **The local project folder** | The shared memory. GitHub backup is optional. | Nothing by itself |

Neither side edits the other's files. The builder logs proposed design changes in
`PROGRESS.md` and the person takes them to the desk. The hook checks certain operations.
Always check the actual files. The builder commits the approved shared files locally after §5.
Verbatim notes, feedback and retrospectives stay private by default. Back them up separately
([Git and GitHub](GIT_AND_GITHUB.md)).

**Why two sides:** the desk keeps the big picture across many short builder sessions; the builder
starts every session fresh from the files. Design talk in the builder gets lost at the next `/clear`.

## 2. The files that matter

| File | What it holds | Owner |
|---|---|---|
| `GAME_DESIGN.md` | **What** the game is. §0 = change log and the build plan | Desk |
| `ROADMAP.md` | **In what order**, phase by phase, plus decisions still open | Desk |
| `docs/NOTES_LOG.md` | The person's notes, word for word, by date | Desk |
| `PROMPTS.md` | The prompt book (the desk keeps it current) | Desk |
| `CLAUDE.md` | The builder's rules, read automatically every session | Builder |
| `PROGRESS.md` | **Where the build is now**, and the next steps | Builder |
| `docs/` except the notes log | Standards, systems map, word list, testing, gotchas, decisions, plans, retros | Builder |

Templates for all of these are in `starter/`.

## 3. The loop

1. **The person has an idea or a question** → the desk.
2. **The desk talks it through:** it asks numbered questions with suggested answers, then folds the
   decisions into the design (§5).
3. **The desk writes the next builder prompt** and gives a next-steps block (where, model, effort,
   prompt, why).
4. **A build session** (§4) ends with a report.
5. **The person shares the relevant redacted results.** The desk checks them (§7) and gives
   the next steps.
6. **Every playable milestone** gets a human play-test. Retros are less frequent (§10).

## 4. A build session, step by step

1. **Check the folder and current changes.** Record the starting commit, staged, unstaged and
   untracked work. Preserve it. If this is a restore, complete the isolation check **before**
   opening the editor (§10). Code-only jobs can skip the editor.
2. **Start Claude Code** in the same folder, with manual approvals
   ([Claude Code §2](CLAUDE_CODE.md)). For editor jobs, verify the project in the editor.
   If connected, compare `editor_status.Paths.ProjectRoot` before acting.
3. **Read and paste the prompt** the desk gave you. Confirm the intended task and what stays
   untouched. Never approve a permission request you don't understand.
4. **Watch the first step.** Use Esc if it heads somewhere unexpected.
5. **Check the report** (§7). What changed, which checks ran, what do you still need to try,
   and how can the step be undone?
6. Play the candidate when due and give the desk the relevant results with personal details removed.
7. Use `/clear` between tasks only after the current task is saved or parked.

## 5. Sending game notes (the desk's process)

1. **One active draft.** Follow [GAME_DESIGN §0](../starter/GAME_DESIGN.md) for FOLD.
   The builder gives the owner the accepted version, design commit and Git file ID from
   `PROGRESS.md`. Hand that base to the desk. Keep a dated comparison copy of the other
   files locally. Pause competing writers. The latest code commit may be a different ID.
2. Agree on decisions. Keep approved words in local `docs/NOTES_LOG.md`. Let the person
   save sensitive details themselves. Mark guesses as interpretations to check. Return a
   separate named draft with its base, next design version, §0 changes, affected tasks and
   matching prompts. Keep the accepted files intact.
3. Send **FOLD** with the draft and base. Before the owner replaces anything, compare the
   current files, including uncommitted edits, to the base. Pause on a mismatch. Preserve
   both drafts and reconcile with the owner. Identical accepted files need no new commit.
   Check all intervening changes if a version was skipped.
4. The owner applies only the agreed changes. The builder verifies the diff and records
   the design commit, version, file ID and affected backlog items in `PROGRESS.md`.
   If interrupted between the commit and progress update, verify the commit and finish once.

- **Intent review.** After a big fold, compare the approved words locally against the design.
  A fresh thread may review redacted excerpts the owner agrees to share. A fresh thread can catch
  drift that the thread that did the fold won't. A real project's (SIEGE) reviews have caught real
  misreadings ✅.
- **Push back** where an idea hits a technical limit, with numbers, and suggest what would work.
- **Not to the builder:** big design changes pasted straight into Claude Code skip the design doc.
  The only exception is a tiny tweak (a number, a key); the builder records it in `docs/DECISIONS.md`.

## 6. Threads and sessions

**Desk threads** (chats in the Project; in Claude's new kind of Project, `OPS_MANAGER.md` §5): one
thread per job (a batch of notes, a question, a review). The
desk says "Thread context is getting long, start a new thread" when a job is finished, the thread
has run long (roughly 15 to 20 back-and-forths, or several big files read), or the topic changes 🔶.
Carry the version note, accepted design and open checks into the next chat. Provide only
the files needed for that job.

**Builder sessions.** One task per session. Save the current result or a restart note before
`/clear`. If interrupted, use [the restart card](../START_HERE.md#stopping-and-coming-back).
An unfinished FOUNDATION resumes from its own record. On ordinary jobs inspect pending
changes and `PROGRESS.md` before a fresh NORMAL START. After two unsuccessful corrections,
record what failed before trying one clearer prompt.

## 7. Checking the work

🔶 The [DESK procedure](../starter/docs/EVIDENCE.md) is a draft. SIEGE's missed completion
claim motivated it, but the revised comparison has no independent beginner result.

1. **Did it do what was asked, and only that?** Compare with the prompt and the plan.
2. **Is there proof?** Tests run and their result, log lines, screenshots, and what they *don't*
   cover. "All tests pass" with no output is not proof. After a build or a fix, the report also
   names each existing test that was loosened, skipped, removed or given a new expected result,
   with what allows it, or says no existing test was changed 🔶 (`FAILURE_MODES.md` §2, added
   2026-12-22). The desk checks the reason against the design, and the names against the commit
   where it can see one.
3. **Is it saved?** Compare the commit ID and changed paths with the intended task and tested
   files. If an upload was separately approved, verify the remote IDs too. Report a missing
   backup as a gap. A local commit can still be valid.
4. **Is `PROGRESS.md` true?** A real project (SIEGE) once had a session die on the usage limit after
   `PROGRESS.md` had already marked the milestone done ✅ (2026-11-26). A "done" claim is checked
   against the commits and the review, not the progress file alone.
5. **What needs human acceptance?** Record software checks first. For each pending observation
   record the candidate tag and commit, person, expected result and dependent tasks. Use the
   states **software checked**, **awaiting play** and **accepted** in `PROGRESS.md`. A tag
   such as `m1` identifies a candidate. Record acceptance only after the named person reports
   what happened on that version. Failed or changed behaviour needs another check. An
   untried camera holds aiming work. Independent menu wording can continue.

If something's missing, the desk writes the prompt that finishes it.

How much checking the builder's own work gets before it reports (automatic checks only, a light
review or a full one) is in `REVIEW.md`. 🔶

## 8. Stopping, usage limits and turning the PC off

- **Esc** interrupts the current turn. Check for partial files and work still running.
- **WRAP** in `starter/PROMPTS.md` parks ordinary work, updates `PROGRESS.md` and records
  what was saved locally. Use FOUNDATION's own record during setup.
- **Usage.** Check `/usage`. Allow time for checks and a handoff before a limit.
- **Big jobs save as they go.** A job that writes its result only at the end loses everything if
  the limit cuts it off. **Plan mode can't save until the end**, so it's for short plans only.
  (A real project (SIEGE) lost a whole audit this way on 2026-11-14 ✅.)
- **Chats and Claude Code share one allowance** on Pro and Max, so run one big job at a time.
  (Claude support, "Using Claude Code with your Pro or Max plan". Checked 2026-12-08 🟡.)
- **Turning off.** Wait for work to stop, check the save point and keep any unfinished
  changes. Inspect editor save prompts before closing.

## 9. Leaving it to run alone

Keep setup, approvals, uploads and recovery supervised. Before any unattended local task,
agree on a small scope, a stopping point, independent checks, a recovery copy and a time
or usage budget. Verify the installed checks. Hooks alone can't limit every action.
Stop at a permission request, conflict, human dependency or unexpected result. Leave a
restart note and review the result before continuing.

## 10. Looking back and keeping the code clean

- **Name what's overdue** 🔶: the game's `PROGRESS.md` §1 says when the play-test, retro, survey and
  restore check last ran. When one is due by the lines below, the desk puts it in its next steps.
  Watch for: the dates going stale because a session forgot to set one. *Source: the playbook's own
  check of where it's heading, 2026-12-21; the owner, 2026-12-22. Untried. Last checked 2026-12-22.*
- **Play-test** every playable milestone: the person plays. The builder addresses
  regressions from this work and logs independent old issues separately.
- **Now and then, a fresh player** 🟡: before others see the game, or when a feature only works if
  players work it out, someone who hasn't played it gets only the goal: no keys, no explaining.
  Watch and note what they try first, where they get stuck and any hint you had to give (and when);
  talk only afterwards. The PT prompt has a line for it. (Penny Kyburz, "Conducting Playtesting",
  COMP3540/6540 Game Development lecture: observe, don't explain, note what players do and say.
  Checked 2026-12-10.)
- **Retro** every two or three tagged milestones and at each phase end: the builder reads its
  recent sessions and suggests fixes to its *set-up* (rules, checks, docs, tools); the person picks
  (`<prefix>-retro`). By hand, never automated 🟡. **After a new model** becomes the one the builder
  uses, the next retro starts with its "Dead lines" check 🔶: skills and rules were written for the old
  model (Anthropic, "Skill authoring best practices": skills depend on the model, so test them with
  each one you use; Claude Code docs, best practices, "What you can stop doing". Checked 2026-12-10.)
- **Survey** at checkpoints (after a big system, before a new phase): a read-only look for code
  that's getting tangled 🟡 (a real project (SIEGE) has the prompt; not run yet).
- **Tidy** right after a survey: a session that only restructures, with behaviour unchanged and the
  tests green throughout 🔶. See `FAILURE_MODES.md` §4.
- **Restore check** at each phase end. SIEGE exercised a clone on the same PC on 2026-12-23.
  🔶 For the revised RESTORE, check [save isolation](GIT_AND_GITHUB.md#safety) before opening
  a separate copy. Test files, assets, build and play. List what still needs a new PC.
- **Lessons.** Only the builder appends to local `docs/PLAYBOOK_SUBMISSIONS.md`. The desk
  passes a short dated note through the person. Check its ID before appending to avoid
  duplicates. Keep raw notes private. A [submission](../submissions/README.md) is optional
  and needs separate review and approval. Count ordinary attempts as well as striking ones
  in the [trial](../TRIAL.md).

## 11. Two Claude Code settings for day one

- The starter sets `autoMemoryEnabled` false for this project. Keep decisions and state in
  the agreed files.
- Leave user-wide settings alone. Session retention varies by client and policy.
  [Retention settings](https://code.claude.com/docs/en/settings-reference#cleanupperioddays)
  affect other projects. If history is unavailable, use local records and name any gaps.

## 12. Safety

- Make small local commits and keep a separate private backup. Follow
  [Git and GitHub](GIT_AND_GITHUB.md) before any upload.
- Check the hook is loaded and its live checks pass. It can miss actions. Inspect the
  selected files and test results for the actual commit. Never bypass permissions.
- Tool servers are optional. Review their source, scope and permissions before use.
  Decline unclear requests. [Windows setup C](../setup/SETUP_WINDOWS.md) includes
  alternatives and how to disconnect.

### Another AI tool in the same project 🔶

You'll rarely need this: Claude Code can do the job itself, and has to check another tool's work
anyway. If the other tool only reads, `REVIEW.md` ("A second model's read") covers it. If it's to
change files (Codex, or a cloud agent):

- **Why it needs its own rules:** the safety hook is set up for Claude Code; don't count on it in
  another tool. There, a commit can go in while tests fail, the desk's files can change, and two
  tools can write in one folder at once.
- **One job, in its own folder, on its own branch.** Never let it change files in the game's own
  folder. Keep main and the design base fixed until the job is reviewed. Only independent
  work in a separate folder can proceed. Stop if the base moves.
- **What suits it:** rules in plain C#, tools, tests. Nothing that needs the editor.
- **Its work goes in only through Claude Code.** If a remote is involved, obtain separate
  approval for any upload. Fetch and inspect the exact helper commit on an isolated branch.
  Test the combined result and recheck the starting revision before integration. Stop on
  unexpected changes. Never pull unreviewed work into the main copy.
- **How:** the prompts OTHER TOOL and OTHER TOOL BACK in the game's `PROMPTS.md`, and the starter's
  `AGENTS.md`, the rules the tool reads. A game started before v0.59 needs nothing until you want
  this: then take both prompts from the playbook's `starter/PROMPTS.md`.
- **Watch for:** checking that costs more than doing the job would have; two of its last five jobs
  redone or heavily fixed (then stop using it for that kind of work); Unity names in s&box code.

*Source: SIEGE used a stricter version with Codex from 26 November 2026
(`LESSONS.md` 2026-11-27). The revised handoff needs a fresh rehearsal. Check which
instructions the tool loads. [Claude Code memory settings](https://code.claude.com/docs/en/memory#when-claude-reads-agents-md)
can affect this. Rechecked 2026-12-26.*

## 13. When it goes wrong

- **Wrong direction:** Esc, then say what you want instead.
- **Undo the last edits:** Esc twice, or `/rewind`. It only undoes edits Claude made with its own
  file tools in this conversation: not files a command rewrote, not changes made through the editor,
  nor all helper edits. Check what the tool offers and preserve other work before deciding.
- **Bigger trouble.** Ask for a recovery plan against an exact save point. Keep your current
  changes and verify the older version in isolation before deciding what to undo.
- **The editor freezes or a tool fails:** tell Claude what you see; known fixes are in the
  project's `docs/GOTCHAS.md`.

## 14. The person's jobs (only they can do these)

- Ideas, decisions, and answers to the desk's questions.
- **Playing it:** real keys and mouse, sound, and whether it's fun.
- Anything that needs their accounts (GitHub, Steam, sbox.game) or approval.
- Check the independent backup. Verify destination and history before each optional upload.
- Keep the correct editor project open for editor checks, after any required isolation check.
- Run a retro now and then and pick its fixes.
