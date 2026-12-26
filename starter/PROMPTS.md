# <GAME>: prompts for Claude Code

The design desk keeps this file current and says which prompt to send next. Each prompt says where
it goes and which model and effort to use (check `guide/MODELS_AND_EFFORT.md` in the playbook for
today's options). Before any session: the s&box editor open with the project loaded, Claude Code
started in the game's folder, auto mode on.

Labels, as used on this page: ✅ used in a real project (SIEGE) in this form; 🟡 from a trusted source,
or adapted from that project's version, and not yet run in this form; 🔶 new and untried: a draft, so
say in your report how it went.

---

## FOUNDATION: set the project up (once, the first session) 🟡

Claude Code in the game's folder · Opus · `/effort xhigh` · auto mode. Fill in `<GAME NAME>` (it
appears twice) and `<MY NAME>` first. The `sbox-docs` restart in step 7 is 🔶 (not yet run).

```
This is a brand-new s&box game project called <GAME NAME> (a placeholder name). I'm <MY NAME>, the
owner and director; I don't read code. This first session sets the project up from my playbook.
No game features today.

1. The playbook. If %USERPROFILE%\Documents\vibe-coding-playbook doesn't exist, git clone
   https://github.com/Mr-Mangos-Git/Mangos-playlist-is-real into exactly that folder; if it does, `git pull`
   there (a folder that came from a zip can't pull: use it as it is 🔶). Read its README.md,
   guide/WORKFLOW.md, guide/SBOX.md, guide/FAILURE_MODES.md and
   starter/README.md. Never change, commit or push anything in the playbook folder.
2. Copy the playbook's starter/ into this folder, following starter/README.md: everything except
   .claude/ and the starter's own README.md first, then .claude/ last (once the safety hook is in,
   it blocks writes to the design desk's files, which is intended). Keep every file the s&box
   template made; merge .gitignore.
3. Fill the placeholders in the files you own (CLAUDE.md, AGENTS.md, PROGRESS.md, docs/, UnitTests/,
   tools/, .claude/skills/ except sbox-library/, which is never edited):
   the game's name, my name, the code namespace the template uses (if it has none, one made from
   the game's name), and a short log tag such as
   [<GAME NAME>] (also in UnitTests/ArchitectureTests.cs LogTag and tools/log.py TAG). In CLAUDE.md's
   first note, put the playbook's version and date (its README.md, Status). Leave the
   design desk's files (GAME_DESIGN.md, ROADMAP.md, PROMPTS.md, docs/NOTES_LOG.md) to the desk.
4. In my user settings (%USERPROFILE%\.claude\settings.json) add "cleanupPeriodDays": 365, keeping
   everything already there.
5. The safety hook: check python runs, then `python .claude/hooks/guard.py --selftest` must print
   "selftest: OK". Then the first three live checks in .claude/hooks/README.md (the forced push, the
   git rm and the write to ROADMAP.md). Its two commit checks wait for step 8.
6. Unit tests: the UnitTests folder must exist when the editor starts, so tell me when to restart the
   s&box editor, and to type /mcp afterwards and reconnect sbox; wait for me. Then `cd UnitTests`
   and `dotnet test`: everything must pass. If the template's own code breaks an architecture rule
   (for example an untagged log line, a folder under Code/ that docs/SYSTEMS.md doesn't name yet,
   or a console command without the dev gate in docs/CODING_STANDARDS.md §1: make DevMode first,
   as docs/TESTING.md §5b says), fix that.
7. Tools: check the editor connection (the sbox tool server) answers, the sbox-docs server answers a
   search for "Component", and Facepunch's s&box skill is installed (%USERPROFILE%\.claude\skills\sbox).
   For a missing editor connection or skill, give me numbered steps from the playbook's
   setup/SETUP_WINDOWS.md (C3, C4) and wait. If sbox-docs isn't there or is waiting for approval (it
   comes from the .mcp.json copied in step 2, after this session started), tell me to close Claude
   Code, open it again in this folder and approve sbox-docs if it asks, and give me one line to
   paste so you carry on from here.
8. Git and GitHub: git init if needed (if git has no user name and email yet, ask me for them).
   Then the hook's two commit checks (.claude/hooks/README.md): a commit with a scratch failing
   test must be blocked; remove the scratch test, then a normal commit of the whole project must
   go through. Create a PRIVATE GitHub repo for this folder with gh and push. Check it shows as
   private (`gh repo view --json visibility`). Tag the commit `foundation` and push the tag.
9. PROGRESS.md: today's date, the s&box version (from the install), the compile warnings count
   (compile_status), "foundation done", and the next step: design v1 from the design desk.
   Commit and push it.
10. Report in plain words, in the shape CLAUDE.md gives, with a line for each of steps 1 to 9 (done,
    or what's missing and what I need to do).
```

## NORMAL START (every session, after every `/clear`) ✅

Claude Code · Opus · `/effort high` (or what the desk says).

```
Continue <GAME>. Do the start-of-session steps in CLAUDE.md, then work on the next item in
PROGRESS.md. Plan first if it touches several files: the plan names the files it will touch and the
existing systems it reuses. Change only what this item needs. Finish with the definition of done in
CLAUDE.md, then stop and report.
```

## FOLD: take in a new design version, then stop ✅

Claude Code · `/clear` · Opus · `/effort high`. Send when the desk has made a new design version.

```
GAME_DESIGN.md has a new version from the design desk. Do the start-of-session steps in CLAUDE.md:
commit the design desk's files as they are, then fold the new version in as its §0 says (record the
version in PROGRESS.md, update the next steps, put changes to finished work in the backlog). Don't
start any milestone. Commit and push, then tell me in plain words what it changes for the build.
```

## CHANGED: the design changed while Claude Code is mid-run ✅

Same session, no `/clear`.

```
GAME_DESIGN.md has been updated. When you finish your current step, fold the new version in (don't
redo finished milestones), then continue in the build plan's order.
```

## WRAP: stopping for the day, or the allowance is at about 85 to 90% 🟡

Same session. The wording of a real project (SIEGE) ✅, plus one 🔶 line: what was tried that
didn't work goes in `PROGRESS.md` too, so the next session doesn't try it again.

```
Wrap up now. Don't start anything new. Finish or safely park the current step, get the project
compiling, update PROGRESS.md so the next session can carry on from the files alone (including
anything you tried that didn't work, and why), then commit and push. Tell me in two lines where we
are.
```

## CONTINUE: right after a short interruption only ✅

In the desktop app, click the session in the sidebar 🟡; in a terminal in the game's folder, `claude
--continue`. Then send the prompt below. (Claude Code docs, desktop app, "CLI flag equivalents", checked
2026-12-26.) After a break of more than about an hour, use `/clear` and NORMAL START instead (the old
conversation's cache has gone cold, so reopening it costs more).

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
value and a sensible range. Remind me how to mark a moment when something looks wrong. Commit and
push anything you changed.
```

## PT2: after the play-test 🟡

Same session as PT, or `/clear` · Opus · `/effort high`. Paste your notes after the prompt. For each
bug, write what you did just before it, in order, and whether it happens every time: that's the
quickest way to the cause (🔶 a draft tip).

```
Here's what I found playing (my notes are below). For each mark I mention, read the log around its
[MARK] line first. Sort them into: bugs (fix them with game-bug, most serious first, one commit each),
feel tweaks that are just numbers (do them and record each in docs/DECISIONS.md; a value I set with
the tune command becomes the default and leaves the tune list), and design ideas (don't build them:
list them for the design desk under "Notes for the design desk" in PROGRESS.md). For each old/new
switch, keep the version I picked (ask me if I didn't say), delete the other and record the choice in
docs/DECISIONS.md. If someone new played, keep apart what they did, what they said, any hint I gave,
and what we think it means. Log the play-test in docs/PLAYTESTS.md (date, what was tried, what was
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
words, the fix, its cost, and which milestone could own it. Commit and push, then tell me the top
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

## RESTORE: check the GitHub copy rebuilds the game (each phase end) ✅

Claude Code · `/clear` · Sonnet · default effort. After each `phase-N` tag. It needs you once: to open
the copy in the editor (about fifteen minutes in all). ✅ tested in a real project (SIEGE,
2026-12-23, on the PC that has the game). 🔶 Not run yet: its cloud-asset check, and
what that run added (comparing by content, the saved-data warning, the "On a new PC" list).

```
A restore check: prove the copy on GitHub rebuilds the game on its own. 1. Check everything here is
committed and pushed, then clone the repo from GitHub into %TEMP%\<GAME>-restore (never into this folder).
Change nothing in the copy. 2. Compare the copy with this folder by content, ignoring line endings and
leaving out what .gitignore leaves out on purpose (note those for step 5), and list anything the game
needs that the copy lacks: assets, settings, tools. 3. Tell me to open the copy's .sbproj in the s&box
editor in place of the main project, and wait. 4. When I say it's open, from the copy's folder: check it
compiles (editor_status, then compile_status, through `sbox-cli --call` if the tools aren't connected),
that the main scene loads and plays, and that each cloud asset in docs/ASSETS.md shows up; run the unit
tests there; then run the smoke check (docs/TESTING.md §5). The copy shares, and may change, the game's
saved data on this PC, so this can't show a first start without any: say so in your report. 5. Fix what
was missing here in this folder. In docs/TESTING.md §1, write or update "On a new PC": the programs,
add-ons, settings and paths that belong to this PC, and the saved data that isn't on GitHub. Commit and
push. Add an entry to docs/PLAYBOOK_SUBMISSIONS.md saying what the check found, even if nothing. Report in
plain words what was missing and whether the copy passed, then tell me to reopen the main project and
delete the copy.
```

## LIBRARY UPDATE: bring the s&box library up to date 🔶

Claude Code in the game's folder · Sonnet · default effort. When the builder says the library is more
than one s&box release behind, or the playbook has a newer library.

```
Update this project's s&box library from my playbook. 1. In
%USERPROFILE%\Documents\vibe-coding-playbook run `git pull` (if the folder is missing, git clone
https://github.com/Mr-Mangos-Git/Mangos-playlist-is-real into exactly that folder; if it came from a zip,
use it as it is and tell me it may be out of date 🔶); change nothing there. 2. Compare the
version line near the top of its starter/.claude/skills/sbox-library/SKILL.md with this project's
.claude/skills/sbox-library/SKILL.md (no such folder here: the playbook's counts as newer). If
the playbook's isn't newer, say so and stop. 3. Replace this
project's .claude/skills/sbox-library/ folder with the playbook's, whole (this project never edits that
folder; its own traps live in docs/GOTCHAS.md); Claude Code may ask before writing inside .claude/,
which is expected. 4. Read the new references/whats-new.md entries newer
than the old version line, and the topics that changed; list anything that touches this game's code
or set-up (search the code for the types and tools they name), each with what to do. Change no game
code. 5. Commit ("chore: s&box library to <new version line>") and push. 6. Report in plain words:
which version it was and is now, what s&box changed that matters to this game, and what you suggest
doing about each.
```

## OTHER TOOL: give one job to another AI tool (rare) 🔶

Claude Code in the game's folder, between tasks (never while another session is working there) · Opus
· `/effort high`. Only when you've decided to use another tool; the playbook's `guide/WORKFLOW.md` §12
says what suits it. It then works in a folder of its own, so Claude Code can go on building.

```
I want another AI tool, <TOOL>, to do one job: <THE JOB>. It works <in a folder on this PC / in the
cloud, from GitHub>. Set that up; don't do the job yourself.
1. Say if the job doesn't suit a helper, and stop: who decides what in multiplayer, saved data,
   anything under docs/adr/, scenes and prefabs, or anything that needs the editor.
2. Commit the design desk's files if they've changed, as CLAUDE.md says. Then, if this folder isn't
   on the main branch with nothing uncommitted, or PROGRESS.md says another job is still out, tell me
   and stop.
3. If there's no AGENTS.md here, copy it from
   %USERPROFILE%\Documents\vibe-coding-playbook\starter (git pull there first, unless it came from a
   zip 🔶; change nothing there) and fill in its names. If there is one and it isn't the
   starter's, change nothing: tell me how the two differ, and stop.
4. Write the brief, docs/plans/helper-<job>.md: the goal; the files it may change or add; the types and
   names it must use; each s&box API it may use, with a file here that already uses it; how you'll
   check the work (it can't run the unit tests itself: the project file they need is the editor's and
   isn't in git); when to stop. In PROGRESS.md, put a line at the top of the next steps: this job and
   its files are out with <TOOL>, so leave them until it's back. Commit and push the brief,
   PROGRESS.md and AGENTS.md, nothing else.
5. On this PC, make its folder beside this one: git worktree add "../<this folder's name>-helper"
   -b helper/<job> <main branch>. If that folder is there from an earlier job, first commit anything
   left in it on the branch it's on, then in it: git switch -c helper/<job> <main branch>.
   In the cloud: it needs no folder.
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
The other AI tool says it has done docs/plans/helper-<job>.md. Take its work in. The main branch
changes only after every check has passed.
1. Commit the design desk's files if they've changed, as CLAUDE.md says. If this folder isn't on the
   main branch with nothing uncommitted, tell me and stop. Then git pull: if it brings in anything but
   the design desk's files, stop and list it, because the tool's work may have gone in unchecked.
2. Find the work. On this PC: in "../<this folder's name>-helper", commit what's uncommitted on
   helper/<job>. From the cloud: git fetch, and use origin/<its branch>.
3. List every file it changed: git diff --name-status <main branch>...<its branch>. Stop and tell me
   if the list is empty, or if a file isn't in the brief, or is a test that was already there,
   CLAUDE.md, AGENTS.md, .mcp.json, anything in .claude/, or a file the design desk writes.
4. git switch -c check/<job> (check/<job>-2 if that's there from a first try; then use that name
   below too), then git merge --no-ff --no-commit <its branch>. Then git commit as a separate call.
   The safety hook looks before a command runs, so a plain merge, git merge --continue, or a merge
   and commit in one call would skip the tests.
5. On check/<job>, do the definition of done in CLAUDE.md, all but its commit-and-push step, with
   game-review whatever the size. Its report is a claim, not proof: check every s&box name it used.
   Fix small things here and commit them. Then move the brief to docs/plans/done/, take the job's
   line out of PROGRESS.md, and commit.
6. All passed: git switch <main branch>, git merge --ff-only check/<job>, push, then
   git branch -d check/<job>.
   Not passed, and the fix isn't small: stop there, and leave this folder and the branches as they are.
   Tell me what was wrong, every file here that differs from the main branch, and how you'd get back
   to the main branch without losing any of them, above all a file the design desk saved meanwhile.
   Wait for my yes before you do it. Then either give me the message that sends the job back to the
   tool (once at most), or say you'd do it yourself (only then does its line come out of PROGRESS.md).
7. Report as usual, and say how much of its work you had to change.

Its report:
```

## LONG RUN: keep going while I'm away (later, once the tests and hook are proven) ✅

Claude Code · Opus · `/effort high`. Not before the project has a solid set of tests. Not stopping
for a play-test is 🔶 (2026-12-21; it used to stop there).

```
Continue <GAME> as in NORMAL START, but don't stop after one item: after each one is done
(compiled, tested, reviewed where the definition of done says, committed, pushed), go on to the next
in PROGRESS.md. Don't start anything that needs a decision from me; stop there and leave me a note
at the top of PROGRESS.md. Don't stop for a hands-on play-test: finish what you can check yourself,
list what I should try by hand at the top of PROGRESS.md, and go on to the next item. Leave for
later any item that builds on something I haven't tried yet. Stop after <N> items at most. Follow
the Git safety rules in CLAUDE.md strictly.
```
