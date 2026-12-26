# <GAME>: prompts for Claude Code

The design desk keeps this file current and says which prompt to send next. Each prompt says where
it goes and which model and effort to use (check `guide/MODELS_AND_EFFORT.md` in the playbook for
today's options). Start in the game folder with ordinary permissions.
Open the editor only for tasks that need it. RESTORE has a separate stop before opening.
Every prompt uses the local-first Git rules in CLAUDE.md. A push requires explicit consent.

✅ means used in a game in the stated form, 🟡 sourced or adapted, 🔶 an untried draft.
Check `docs/EVIDENCE.md` for the limits on changed procedures.

---

## FOUNDATION: set up a local project 🔶

Claude Code in the game's folder. Use the same playbook revision as the desk.
Fill in the game name, an owner alias and where you extracted the playbook. Keep real names
and private game details out of the prompt. This setup leaves your account settings alone.

```
Set up <GAME NAME> for <ALIAS> from <PLAYBOOK FOLDER> at <COMMIT ID>. Build no features.
Keep this local. No uploads, account edits, tool installs or remote changes.

1. Check the source revision and README Status against the planning pack. Check the game
   folder, its one .sbproj, template, Git root, current changes and existing settings.
   Keep known template files. Stop on a parent repository, unexplained files, a shared
   folder or a mismatch. Explain
   the copy, what can change and the checks in plain words. Read starter/README.md.
2. Run the copy preview there. Show the plan and conflicts. After approval, keep a local
   checkpoint in .playbook-local/setup.md in the game. Record source, game path, choices,
   last confirmed result, next safe step and how to undo it. No credentials. Before each
   change mark it pending. Verify the result before recording completion. On a restart,
   recheck paths and actual results, skip completed work and stop on any unexplained
   difference. Never overwrite existing edits, reuse a tag blindly or repeat a transfer.
3. Apply the reviewed preview once. Read the merged ignore rules, attributes, game names,
   namespace and matching log tags. Leave the four desk files for the desk. Keep the
   community documentation server inactive unless I choose it after setup.
4. Check Python and run python -B .claude/hooks/guard.py --selftest. Require selftest: OK.
   Ask me to reopen Claude Code in this folder to load the hook. Give me one line to
   resume from the checkpoint. Run the harmless live checks in .claude/hooks/README.md.
   A missing or failed hook stops work. Preserve edits for manual recovery.
5. Have me restart s&box so it generates the UnitTests project. Confirm the exact project
   folder. If I chose the editor connection, reconnect it and verify ProjectRoot. Otherwise
   ask me to confirm the folder and compile results in the editor. Use installed XML and
   official docs if a server is absent. Follow docs/TESTING.md. Require a clean build or
   explained warnings, a fresh result with actual tests and a named architecture check.
   Diagnose template failures. Do not weaken checks to make the example pass.
6. Initialise local Git if needed. Ask before setting any missing identity locally. Check
   effective ignore rules and attributes as in starter/README.md. Review intended paths
   and contents with me. Exclude secrets, personal notes, local settings, raw logs, the
   checkpoint and generated files. Stage approved paths only. Follow the failing scratch
   test in .claude/hooks/README.md. A failed control stops setup. Remove only the test you
   made, check the staged diff and leave the normal commit for step 7.
7. Record the approved source and engine versions, actual checks, missing evidence,
   local backup status and next task in PROGRESS.md before the final commit. Record the
   initial design blob from the index, using the foundation tag as its base commit.
   Stage that update separately. Run the normal standalone commit and check the resulting
   tree against the reviewed index. Tag that commit foundation locally only when checks
   pass. On resume compare existing IDs first. Verify the tag, then finish the checkpoint.
8. Report what ran, what awaits me, the commit and tag IDs and the next step (design v1).
   Explain which local files need a separate private backup. Do not start FIRST UPLOAD.
```

## FIRST UPLOAD: optional private backup 🔶

Use separately. A private repository still sends files to an outside service.

```
1. Show the active GitHub account, proposed owner/name, intended local branch, foundation
   tag and every commit and file that would be sent, including deleted files in history.
   Check for private notes, secrets, logs, local config and unrelated history without
   printing private values. Stop on any doubt. Do not rewrite history on my behalf.
2. If I want this backup, ask before creating an empty PRIVATE repository with no push.
   Record its exact owner/name and creation result locally. Resume by checking for that
   repository first. Never replace an existing remote or create duplicates.
3. Verify gh repo view OWNER/NAME --json nameWithOwner,visibility,url shows the exact
   destination and PRIVATE. Verify the actual push URL, signed-in account, branch, tag,
   outgoing history and remote refs. Stop on any mismatch, unreadable result, public
   visibility, unexpected existing history or multiple destinations.
4. Ask for approval of the specific transfer. Recheck the above before pushing only that
   branch and tag. No force, no mirror. Verify remote branch and tag IDs against local IDs.
   A partial transfer is incomplete. Reconcile before retrying and never move a tag.
5. Record what was verified and what remains local. Ask separately about future pushes.
   Back up ignored files and saves privately. This transfer alone proves no restore.
```

## NORMAL START (new build session or after `/clear`) ✅

Finish any interrupted FOUNDATION or FOLD first. Resume from its checkpoint or recorded
design commit, even after a long break.

Claude Code · Opus · `/effort high` (or what the desk says).

```
Continue <GAME>. Do the start-of-session steps in CLAUDE.md, then work on the next item in
PROGRESS.md. Plan first if it touches several files: the plan names the files it will touch and the
existing systems it reuses. Change only what this item needs. Finish with the definition of done in
CLAUDE.md, then stop and report.
```

## FOLD: take in a new design version, then stop 🔶

Claude Code · fresh session. Provide the draft's starting commit and file ID.

```
Follow GAME_DESIGN.md §0. If the proposed files already match the accepted files and
PROGRESS.md is current, report no change. If only the design commit succeeded, verify it
and finish the progress update once. For a new draft check its base against the accepted
commit and file ID before applying it. On a conflict preserve both drafts and wait. Report
the version, what changed for the build and which tasks are waiting. Do not start a milestone.
```

## CHANGED: the design changed mid-run 🔶

```
Finish or safely park the current step. Run FOLD with the agreed base and report any conflicts.
Resume only independent approved work once the new design is recorded.
```

## WRAP: stopping for the day, or the allowance is at about 85 to 90% 🟡

Same session. The wording of a real project (SIEGE) ✅, plus one 🔶 line: what was tried that
didn't work goes in `PROGRESS.md` too, so the next session doesn't try it again.

```
Wrap up now. Don't start anything new. Finish or safely park the current step, get the project
compiling, update PROGRESS.md so the next session can carry on from the files alone (including
anything you tried that didn't work, and why), then commit under the local Git rules. Tell me in two lines where we
are.
```

## CONTINUE: right after a short interruption only ✅

In the desktop app, click the session in the sidebar 🟡; in a terminal in the game's folder, `claude
--continue`. Then send the prompt below. (Claude Code docs, desktop app, "CLI flag equivalents", checked
2026-12-26.) For a longer break, start fresh with NORMAL START. If setup or a design handoff
is unfinished, resume that procedure first.

```
Carry on where you left off. Check git status and compile first.
```

## PT: before a hands-on play-test 🟡

Claude Code · `/clear` · Opus · `/effort high`. The old/new switch, the tune command and the mark
command are 🔶 drafts: say in your notes whether they helped. **If someone new will play** 🟡 (the
playbook's `guide/WORKFLOW.md` §10), add: "Someone new will play. Give me one plain sentence to tell
them (the goal only, no keys) and what to watch for; keep the checklist for me."

```
I'm about to play-test <GAME>. Make sure it compiles and starts. Then give me, in plain words: what's
new since the last play-test, and a checklist of at most eight things to try, each with the exact
keys or clicks and what I should see. Where there's an old/new switch, give me its dev command and
what to compare. For any feel number I want to set myself, give me the tune command, its current
value and a sensible range. Remind me how to mark a moment when something looks wrong. Save any changes under the local Git rules.
```

## PT2: after the play-test 🟡

Same session as PT, or `/clear` · Opus · `/effort high`. Paste your notes after the prompt. For each
bug, write what you did just before it, in order, and whether it happens every time: that's the
quickest way to the cause (🔶 a draft tip).

```
First check the version I played. Record unrelated older bugs in the backlog. Stop on any
data risk. Fix only faults I reported for this work or that this work caused.
Here are my notes. For each mark I mention, read the log around its
[MARK n] line first. Sort them into: bugs (fix them with game-bug, most serious first, one commit each),
feel tweaks that are just numbers (do them and record each in docs/DECISIONS.md; a value I set with
the tune command becomes the default and leaves the tune list), and design ideas (don't build them:
list them for the design desk under "Notes for the design desk" in PROGRESS.md). For each old/new
switch, keep the version I picked (ask me if I didn't say), delete the other and record the choice in
docs/DECISIONS.md. If someone new played, keep apart what they did, what they said, any hint I gave,
and what we think it means. Update the play table in PROGRESS.md, including blocked tasks.
Log the play-test in docs/PLAYTESTS.md (date, what was tried, what was
compared and whether comparing helped, what broke, what was fun). Stop and report when the list is
done or the session is getting long.

My notes:
```

## RETRO: improve the builder's set-up (every two or three tagged milestones) 🟡

Claude Code · `/clear` · Opus · `/effort xhigh`. The skill name must be the very first thing in the
message. The editor isn't needed.

```
/game-retro The sessions since the last retro. Explain what you find in plain words, numbered and
most important first, with your suggestion for each, and wait for my answers before changing
anything. Anything for the design desk's files: list it for me to take there.
```

## SURVEY: check the code isn't getting tangled (at checkpoints) 🟡

Claude Code · `/clear` · Opus · `/effort xhigh`. Read-only; the editor isn't needed. The desk says
when (after a big system, before a new phase). Looking for copies of an older system, and for a rule
worked out in two places, is 🔶: a draft.

```
A read-only design survey. Don't change any code. Scope: the files that changed most since the last
survey (or since the tag foundation, for the first); find them with git log. With fresh helpers,
walk that code and note where it's getting tangled: one idea spread over many small pieces, classes
that only pass calls on, the same thing built twice (including new code that copies an older system
named in docs/SYSTEMS.md), a rule worked out in two places that must give the same answer (the fix
is one shared rule, or a test that they agree where two copies must stay), files growing past
docs/CODING_STANDARDS.md, rules that are hard to test, systems missing from docs/SYSTEMS.md. Write
the findings to docs/SURVEYS.md, dated, most valuable first: what it is, why it matters in plain
words, the fix, its cost, and which milestone could own it. Commit locally, then tell me the top
three in plain words and recommend which to tidy now.
```

## TIDY: restructure what the survey found 🔶

Claude Code · `/clear` · Opus · `/effort xhigh`. Only the items I approved from the survey. If the
report lists something that looks wrong today, take it to the desk: is it a bug, or meant?

```
A tidy session for the survey items I approved: <ITEM NUMBERS FROM docs/SURVEYS.md>. Restructure
only: the game must behave exactly the same. Run the unit tests before you start and after every
step; they stay green throughout (add a test first where a behaviour isn't covered yet: a case of
what the game does today, worked out by hand). If what it does today looks wrong, keep it as it is,
write no test for it, and list it in your report. No new features and no design changes. Run the
smoke check (docs/TESTING.md §5) before the first change and after the last. Small commits, one item
at a time. Update docs/SYSTEMS.md and docs/TERMS.md where names or shapes change, then run
game-review (both questions) on the whole tidy. Report what changed, the proof that behaviour
didn't, and anything you chose not to touch and why.
```

## RESTORE: prove a backup works without touching the real save 🔶

After a phase tag. The older SIEGE exercise used one PC. This revised procedure needs a trial.

```
Check the backup at <PHASE TAG>. Work in a new disposable folder. Never edit the original.
1. Verify the source, exact tag and commit against the backup record. For a GitHub backup
   verify the private remote and its tag, including the peeled commit for annotated tags.
   For an offline backup identify the separate archive and matching commit. Stop on mismatch.
2. Restore that version into a fresh folder. Verify its root and HEAD before opening anything.
   Inspect missing assets, tools, ignored files and settings. Leave evidence in the local
   checkpoint outside the restored folder. Never silently substitute the default branch.
3. STOP BEFORE LAUNCH. A second folder can share the real game's saves. First prove that
   the restored game cannot touch live local or cloud progress. Use a separate disposable
   profile or machine, check storage paths and cloud sync, and protect a verified private
   backup of the original. If unsure, stop before opening. Report a file-only check.
4. In isolation, have me open only the restored .sbproj. Confirm the editor's ProjectRoot.
   Stop on a mismatch. Check compile, tests, scene, cloud assets and docs/TESTING.md §5.
   Try an empty save, then a disposable copy of an older save. Never load the original.
5. Close the test game. Verify original save bytes and slot listing are unchanged. Report
   the tag, actual tests and every gap. Ask me to reopen the original and verify its path.
   Keep the test folder until I approve cleanup. Propose any fixes separately. A same-PC
   rehearsal cannot prove a clean installation elsewhere.
```

## LIBRARY UPDATE: bring the s&box library up to date 🔶

Claude Code in the game's folder · Sonnet · default effort. When the builder says the library is more
than one s&box release behind, or the playbook has a newer library.

```
Compare the installed s&box library with an approved clean playbook revision. Check its
source commit, manifest, engine tag and changed paths against the revision in PROGRESS.md.
Stop on local edits, an unverified ZIP, a different source than the desk uses or unclear order.
Show changed topics, references to affected APIs in our code and an undo plan first.
On approval, keep the starting commit, update only the library on a separate branch, verify
its manifest entries, and record the source and changed claims. Run skill and game checks.
If a check fails keep the working branch untouched and report what failed. On success review
the diff before integration. Never replace game-specific notes or push automatically.
```

## OTHER TOOL: give one job to another AI tool (rare) 🔶

Claude Code in the game's folder, between tasks (never while another session is working there) · Opus
· `/effort high`. Only when you've decided to use another tool; the playbook's `guide/WORKFLOW.md` §12
says what suits it. Pause changes to main until OTHER TOOL BACK finishes.

```
I want another AI tool, <TOOL>, to do one job: <THE JOB>. It works <in a folder on this PC / in the
cloud, from GitHub>. Set that up; don't do the job yourself.
1. Say if the job doesn't suit a helper, and stop: who decides what in multiplayer, saved data,
   anything under docs/adr/, scenes and prefabs, or anything that needs the editor.
2. Require a clean main branch, an agreed design base and no other helper job. Stop otherwise.
   For cloud work verify the approved private backup and that I allow sharing with this tool.
3. Confirm AGENTS.md matches the installed starter after personalisation. Stop on differences.
4. Write the brief, docs/plans/helper-<job>.md: the goal; the files it may change or add; the types and
   names it must use; each s&box API it may use, with a file here that already uses it; how you'll
   check the work (it can't run the unit tests itself: the project file they need is the editor's and
   isn't in git); when to stop. In PROGRESS.md, put a line at the top of the next steps: this job and
   its files are out with <TOOL>, so leave them until it's back. Save only those changes
   under the project Git rules. Record the exact starting commit in the local checkpoint.
5. Make a fresh sibling worktree ending in -helper on helper/<job> at that commit. Stop if
   that path or branch exists. Preserve all previous edits. Cloud work needs a separately
   approved transfer of the brief and an exact base commit on its own branch.
6. Tell me in plain words how to open the tool there (the folder's full path, or the GitHub repo), and
   give me this line to paste into it: "Read AGENTS.md and docs/plans/helper-<job>.md, then do that job
   and nothing else. End with the report AGENTS.md asks for." If it works from GitHub, remind me never
   to press Merge on its pull request.
```

## OTHER TOOL BACK: take its work in 🔶

Claude Code in the game's folder, between tasks · `/clear` · Opus · `/effort high`. When the other tool
says it's done. Paste its report under the prompt. If it made a pull request on GitHub, don't press
Merge.

```
Review the work for docs/plans/helper-<job>.md. Keep main unchanged through all checks.
1. Check main is clean, the design is unchanged and the brief and starting commit match
   the local checkpoint. If using a remote, fetch without integrating. Check incoming and
   outgoing commits. Stop if main moved, local or remote, since the agreed base.
2. Inspect the helper's branch, base, commits, status, staged and unstaged changes,
   untracked files, renames (both paths) and deletions. Inspect the full diff and new file
   contents before committing, copying or running any of it. Reject an empty job, divergent
   history, unlisted paths or changes forbidden by AGENTS.md, including an existing test.
   Stop on a conflict and preserve all copies. Never tidy a previous helper folder.
3. For local uncommitted work, transfer only the checked changes, including approved new
   files, to a fresh check/<job> branch at the agreed main commit. Leave the helper intact.
   For committed work merge the verified commit there with --no-ff --no-commit. Do not let
   a merge make its own commit. Recheck every path and the actual contents against step 2.
4. Reopen Claude Code in the check folder. Confirm the active hook. Before opening the
   editor, follow RESTORE's isolation checks. Stop if unsure. Confirm the exact editor root.
   Review as game-review,
   check every engine API and run the definition of done. Stage intended files then commit
   separately. Move the brief to done and update PROGRESS.md only on success. Never push
   the check branch. On any failure keep it for inspection and report the recovery path.
5. Recheck both histories, main, status, helper changes and any remote head. Stop if anything
   moved. Fast-forward only the unchanged main to the exact tested commit. Follow the project's
   upload policy, report what changed and retain helper work until cleanup is approved.

Its report:
```

## LONG RUN: keep going while I'm away (after proving the tests and hook) 🔶

Claude Code · Opus · `/effort high`. Not before the project has a solid set of tests. Not stopping
for a play-test is 🔶 (2026-12-21; it used to stop there).

```
Continue <GAME> as in NORMAL START, but don't stop after one item: after each one is done
(compiled, tested, reviewed where the definition of done says, committed under the Git rules), go on to the next
in PROGRESS.md. Don't start anything that needs a decision from me; stop there and leave me a note
at the top of PROGRESS.md. Don't stop for a hands-on play-test: finish what you can check yourself,
record the candidate and blocked tasks in the PROGRESS.md play table. Continue independent work. Leave for
later any item that builds on something I haven't tried yet. Stop after <N> items at most. Follow
the Git safety rules in CLAUDE.md strictly.
```
