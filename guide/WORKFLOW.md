# How a project runs

The day-to-day loop, as a real project (SIEGE) runs it (✅ unless marked). Claude: read this before
you advise.

## 1. Who does what

| Where | Its job | Writes |
|---|---|---|
| **Design desk** (a Claude Project; also the operations manager) | Talks ideas through, decides with the person, plans, writes prompts, checks the builder's reports | The design doc, the roadmap, the notes log, the prompt book |
| **Builder** (Claude Code on the person's PC, in the project folder) | Writes and tests the code, keeps the build's state | The code, `CLAUDE.md`, `PROGRESS.md`, everything else in `docs/` |
| **The project folder** and its private GitHub repo | The shared memory | Nothing by itself |

Neither side edits the other's files. When the builder thinks the design should change, it says so
in its report and notes it in `PROGRESS.md`; the person takes it to the desk. The safety hook stops
the builder editing the desk's files. The builder commits the desk's files *as they are* whenever
they've changed, so GitHub always has the latest.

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
| `docs/` | Standards, systems map, word list, testing, gotchas, decisions, plans, retros | Builder |

Templates for all of these are in `starter/`.

## 3. The loop

1. **The person has an idea or a question** → the desk.
2. **The desk talks it through:** it asks numbered questions with suggested answers, then folds the
   decisions into the design (§5).
3. **The desk writes the next builder prompt** and gives a next-steps block (where, model, effort,
   prompt, why).
4. **A build session** (§4) ends with a report.
5. **The person pastes the report to the desk** (or the desk reads the folder). **The desk checks
   it** (§7) and gives the next steps.
6. **Every few milestones:** a play-test by the person, then a retro (§10).

## 4. A build session, step by step

1. **Open the s&box editor** with the project loaded, and wait until it's ready. *The builder tests
   the game through it.* Code-only jobs can skip this.
2. **Open Claude Code in the project folder.** Check the model (`/model`) and effort (`/effort`):
   the desk says which (`MODELS_AND_EFFORT.md`). Permission mode: **auto mode** (Shift+Tab until the
   bottom line says auto mode, if it isn't already). Never "bypass permissions".
3. **Paste the prompt** the desk gave (usually "normal start", `starter/PROMPTS.md`).
4. **Let it work.** Watch the first minute; press Esc if it heads somewhere you didn't mean.
5. **It ends with a report:** what changed, proof it works and what that proof misses, how easy it
   is to undo, what to try by hand.
6. **Try what it says,** then paste the report to the desk.
7. **`/clear`** before the next task.

## 5. Sending game notes (the desk's process)

- **A new thread per batch of notes.** The desk logs them **word for word** in `docs/NOTES_LOG.md`
  first, so nothing the person said is lost to a summary.
- **Open choices become numbered questions,** each with a suggested answer worded so "yes" accepts
  it. The person can reply "yes to all" or "Q1 yes, Q2 no: …". Small gaps the desk fills itself and
  marks *interpretation to check* in the design.
- **Then the fold:** `GAME_DESIGN.md` gets the change and a new version number (its §0 change log
  says what changed), `ROADMAP.md` and the prompt book stay in step, and the desk tells the person
  what to send the builder (usually the "fold a new design version" prompt).
- **Intent review:** after a big fold, a *fresh* thread compares the person's exact words in
  `NOTES_LOG.md` against the new design version ("review the last fold"). A fresh thread catches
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
*Why:* every reply re-reads the whole thread, so long threads cost more allowance and lose focus.
When a thread can read the project folder, that and the Project's files carry everything it needs.

**Builder sessions** (Claude Code): **one task per session.** `/clear` between tasks; a fresh
session re-reads `CLAUDE.md` and `PROGRESS.md` and is up to speed in a minute or two.
- **After a break of more than about an hour** (a usage-limit wait, overnight): `/clear` and the
  normal start prompt, rather than reopening the old conversation. *Why:* its cache has gone cold,
  so reopening re-reads all of it at full price. (Claude Code docs, best practices, "Keep cost and
  context down": the cache lasts about an hour on a subscription. Checked 2026-12-08.)
- **Right after a short interruption** only, reopen the last conversation: click the session in the desktop
  app's sidebar, or `claude --continue` in a terminal.
- **Corrected the same thing twice?** Esc, `/clear`, and one better prompt that says what you
  learned. (Claude Code docs, best practices, "Steer the session". Checked 2026-12-08.)

## 7. Checking the work

The desk never takes "done" on trust. When a report comes back it checks:

1. **Did it do what was asked, and only that?** Compare with the prompt and the plan.
2. **Is there proof?** Tests run and their result, log lines, screenshots, and what they *don't*
   cover. "All tests pass" with no output is not proof. After a build or a fix, the report also
   names each existing test that was loosened, skipped, removed or given a new expected result,
   with what allows it, or says no existing test was changed 🔶 (`FAILURE_MODES.md` §2, added
   2026-12-22). The desk checks the reason against the design, and the names against the commit
   where it can see one.
3. **Is it saved?** The commit is in `git log` and on GitHub (the person can check the repo page;
   the latest commit's message and date should match the report).
4. **Is `PROGRESS.md` true?** A real project (SIEGE) once had a session die on the usage limit after
   `PROGRESS.md` had already marked the milestone done ✅ (2026-11-26). A "done" claim is checked
   against the commits and the review, not the progress file alone.
5. **What should the person try by hand?** Real keys, real mouse, how it feels.

If something's missing, the desk writes the prompt that finishes it.

How much checking the builder's own work gets before it reports (automatic checks only, a light
review or a full one) is in `REVIEW.md`. 🔶

## 8. Stopping, usage limits and turning the PC off

- **Esc** stops at once. Everything written is saved; the next session checks for half-done work.
- **The clean stop is the wrap-up prompt** (`starter/PROMPTS.md`, WRAP): it finishes or parks the
  current step, gets it compiling, updates `PROGRESS.md`, commits and pushes.
- **Usage:** type `/usage` now and then; send the wrap-up prompt at about **85 to 90%**. Hitting the
  limit loses almost nothing; it pauses until the reset.
- **Big jobs save as they go.** A job that writes its result only at the end loses everything if
  the limit cuts it off. **Plan mode can't save until the end**, so it's for short plans only.
  (A real project (SIEGE) lost a whole audit this way on 2026-11-14 ✅.)
- **Chats and Claude Code share one allowance** on Pro and Max, so run one big job at a time.
  (Claude support, "Using Claude Code with your Pro or Max plan". Checked 2026-12-08 🟡.)
- **Turning off:** wrap up, wait for the commit, close Claude Code, close the editor (say no to
  saving unless you changed something there yourself), shut down.

## 9. Leaving it to run alone

Before a long run nobody watches, check five things (Claude Code docs, best practices, "Let Claude
run without you"; checked 2026-12-08):

1. **It knows what "done" looks like:** a plan, a list, or a test that must pass.
2. **It can check its own work:** tests, the safety hook, a review step.
3. **It can only touch what it should:** the hook and the permission settings.
4. **Something stops it:** the end of the list, a decision only the person can make, a turn limit.
   Auto mode itself goes back to asking after 3 blocked actions in a row or 20 in a session, so check
   on a long run now and then 🟡 (Claude Code docs, permission modes, "When auto mode falls back",
   checked 2026-12-10).
5. **A person signs off at the end:** before anything that can't be undone.

Not before the project has tests and the safety hook. Don't let the PC sleep during a long run.

## 10. Looking back and keeping the code clean

- **Name what's overdue** 🔶: the game's `PROGRESS.md` §1 says when the play-test, retro, survey and
  restore check last ran. When one is due by the lines below, the desk puts it in its next steps.
  Watch for: the dates going stale because a session forgot to set one. *Source: the playbook's own
  check of where it's heading, 2026-12-21; the owner, 2026-12-22. Untried. Last checked 2026-12-22.*
- **Play-test** every playable milestone: the person plays, the builder fixes what's found.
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
- **Restore check** at each phase end ✅ tested in a real project (SIEGE, 2026-12-23): clone the game from
  GitHub into a spare folder, open it in the editor, and check it compiles, plays and passes its tests. It
  proves the files, not a new PC, so it ends with an "On a new PC" list 🔶 (added after that run). It
  finds what lives only on the PC: a cloud asset installed with the editor tools changes no file git
  tracks (our small test project, 2026-12-09; that part 🔶: not tried in a game yet). (Libraries,
  which s&box didn't restore either, are gone from s&box 26.12.11; checked 2026-12-12.) The starter's
  `PROMPTS.md` has the prompt (RESTORE).
- Anything learned that other projects should know → `docs/PLAYBOOK_SUBMISSIONS.md` → the playbook.
  The same file holds the playbook log 🔶: a line each time a playbook rule mattered in a task, so
  the playbook's owner can see which rules earn their keep (`submissions/README.md`, "The playbook
  log").

## 11. Two Claude Code settings for day one

- **Claude Code's hidden notes ("auto memory") off:** `"autoMemoryEnabled": false` in the project's
  `.claude/settings.json`. *Why:* they live on the PC, outside the folder, so the desk and GitHub
  never see them. One memory, the one you can read: the files ✅.
- **Keep session logs longer:** Claude Code deletes them after 30 days by default
  (`cleanupPeriodDays`), and retros read them. Set it to 365 in the user settings
  (`%USERPROFILE%\.claude\settings.json`) ✅.

*Source: Claude Code docs, "How Claude remembers your project" and "Claude directory". Checked
2026-11-20.* Both are already in `starter/.claude/settings.json` and the setup steps.

## 12. Safety

- **Backups:** git commits are save points, tags mark known good versions, GitHub is the copy off
  the PC. Push after every commit ✅.
- **The safety hook** blocks commands that destroy work or rewrite the backup, edits to the desk's
  files, and commits while tests fail. "Blocked" means it worked ✅.
- **Never "bypass permissions"** (`--dangerously-skip-permissions`). Auto mode plus the hook is
  enough ✅.
- **Pin each tool server's version** in `.mcp.json` (`name@1.2.3`), so a tool doesn't change under
  you at the next start ✅ (a real project (SIEGE) found an unpinned docs server, 2026-11-20).
- **A permission prompt you don't understand:** choose No and ask Claude what it was trying to do.

### Another AI tool in the same project 🔶

You'll rarely need this: Claude Code can do the job itself, and has to check another tool's work
anyway. If the other tool only reads, `REVIEW.md` ("A second model's read") covers it. If it's to
change files (Codex, or a cloud agent):

- **Why it needs its own rules:** the safety hook is set up for Claude Code; don't count on it in
  another tool. There, a commit can go in while tests fail, the desk's files can change, and two
  tools can write in one folder at once.
- **One job, in its own folder, on its own branch.** Never let it change files in the game's own
  folder. Claude Code can keep building meanwhile: a line in `PROGRESS.md` says what to leave alone.
- **What suits it:** rules in plain C#, tools, tests. Nothing that needs the editor.
- **Its work goes in only through Claude Code,** which puts it on a branch, checks it there as its own
  work, and only then moves the main branch. The tool never reviews its own work, and you never press
  Merge on its pull request.
- **How:** the prompts OTHER TOOL and OTHER TOOL BACK in the game's `PROMPTS.md`, and the starter's
  `AGENTS.md`, the rules the tool reads. A game started before v0.59 needs nothing until you want
  this: then take both prompts from the playbook's `starter/PROMPTS.md`.
- **Watch for:** checking that costs more than doing the job would have; two of its last five jobs
  redone or heavily fixed (then stop using it for that kind of work); Unity names in s&box code.

*Source: a real project (SIEGE) has run a stricter version with Codex since 26 November 2026
(`LESSONS.md` 2026-11-27); this shorter one is untried. Its git steps were
run through the starter's safety hook in a stand-in game, with stand-in tests. Claude Code reads
`AGENTS.md` only where there's no `CLAUDE.md` (Claude Code docs, "How Claude remembers your
project"); Codex reads it by itself in a project it trusts (its own code, `openai/codex`). Last
checked 2026-12-22.*

## 13. When it goes wrong

- **Wrong direction:** Esc, then say what you want instead.
- **Undo the last edits:** Esc twice, or `/rewind`. It only undoes edits Claude made with its own
  file tools in this conversation: not files a command rewrote, not changes made through the editor,
  not a helper agent's edits. For those, say "undo that" and Claude uses git ✅ (Claude Code docs,
  "Checkpointing". Checked 2026-12-08).
- **Bigger trouble:** "go back to the last tagged milestone" or "go back to the last commit where it
  worked". Going back adds a commit, so nothing is lost.
- **The editor freezes or a tool fails:** tell Claude what you see; known fixes are in the
  project's `docs/GOTCHAS.md`.

## 14. The person's jobs (only they can do these)

- Ideas, decisions, and answers to the desk's questions.
- **Playing it:** real keys and mouse, sound, and whether it's fun.
- Anything that needs their accounts (GitHub, Steam, sbox.game) or approval.
- Now and then: open the game's GitHub page and check the latest commit matches the last report.
- Keep the editor open while the builder works.
- Run a retro now and then and pick its fixes.
