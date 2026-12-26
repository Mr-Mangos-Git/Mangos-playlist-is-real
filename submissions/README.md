# Submissions: lessons from other projects

**Reviewing the playbook, not running a project?** You don't need this page: plain notes are welcome, and
[`REVIEWERS.md`](../REVIEWERS.md) says how to send them.

How a lesson learned in one project gets into this playbook, without anyone but its owner
changing the playbook itself. 🔶 (new in v0.4; adjust after the first few submissions)

## The flow

1. **Collect.** In each project, the builder alone adds lessons (including suggestions from the desk) to the project's
   `docs/PLAYBOOK_SUBMISSIONS.md`, using the template there (the same as [`TEMPLATE.md`](TEMPLATE.md)).
   Only things other projects should know: a trap, a fix that worked, a playbook rule that turned out
   wrong or out of date, a 🟡 or 🔶 item that proved itself (or didn't). The same file holds the
   project's playbook log 🔶 (below): a line each time a playbook rule mattered in a task.
2. **Send only a summary the owner has checked.** Keep the working file private, even after
   release. For a public issue use the short form in [TEMPLATE.md](TEMPLATE.md). Remove names,
   private links, local paths, identifiers, logs, screenshots, credentials, unreleased details
   and commercial plans. Give each lesson a short neutral ID and mark revisions. Check the
   text with the sender before posting. An edit cannot take back what was shared.
   For an unreleased game, use an agreed private route for a reviewed extract or keep it local.
3. **Review.** The owner reviews it with Claude. Each entry is judged and gets a
   suggested answer: **Keep** (goes in, with a label), **Note** (one line in `guide/LESSONS.md`), or
   **Drop** (with a one-line reason). Match the summary ID so **an entry is judged once** 🔶
   (2026-12-22): one that already has an outcome is left out, or, if more than its
   Status line has changed since, only what changed is judged.
   An old entry that changed nothing then (a Note or a Drop) is still named beside a new entry or log
   line about the same rule, as an earlier use, unless that rule has changed since. Watch for: a changed entry left out by mistake. Log
   lines aren't judged one by one. They are grouped by the rule they name, and each rule that shows up
   gets a suggested outcome: **Promote**, **Tweak**, **Demote**, **Cut** or **Keep as it is** ("How a
   label moves", below). The owner answers each.
4. **Fold.** Kept items go into the right file with their source and date; a rule's outcome changes its
   label or its words everywhere that label appears, with the log lines as its evidence; the change is
   reviewed (`guide/REVIEW.md`), and the sender gets the outcome of each entry.

**Outside documents** (a review, a proposal, a link list, a guide someone sends) go through the same
review. Their ideas aren't evidence: a kept point needs its own source, or goes in as an honest 🔶.

## The bar

Lenient by choice (the owner, 2026-12-08): an untested idea can go in, **labelled** for what it is.

| An entry is… | It goes in as… |
|---|---|
| Seen working in a real project, with evidence | ✅ |
| From the tool maker's docs or a trusted source, not tried | 🟡, with the source and date |
| A sensible guess that fits what we know | 🔶, with what to watch for |
| Already covered, only true for one project, or not worth what it costs to read | Note or Drop |

Every kept item still has to be **true** as far as anyone can check, **current** (dated), **relevant**
to someone directing Claude, and **worth its cost** (every line here is something Claude reads). An
entry that changes a ✅ rule needs evidence, not just a feeling.

## How a label moves 🔶

Only the playbook's owner moves a label, and on evidence: a project's entries and log lines, or a
recheck against the rule's source. For each rule a log names, the review suggests one outcome:

| Outcome | When |
|---|---|
| **Promote** to ✅ | At least one logged use in a real project, with evidence (a commit, a test, a log line), where the rule did what it says. One project is enough |
| **Tweak** (reword it) | A real use shows the rule wrong, or two uses show it isn't worth what it costs, and a change of words would fix it |
| **Demote** | A real use shows a ✅ or 🟡 rule wrong, new words won't fix it, and it is still worth trying: a ✅ goes to 🟡 only if an outside source still backs it, otherwise to 🔶; a 🟡 goes to 🔶 |
| **Cut** (with a line saying why) | A real use shows a rule wrong, new words won't fix it, and it isn't worth trying again (a 🔶 has no label below it, so a failed draft is reworded or cut); or two uses show a rule isn't worth what it costs, whatever its label, and new words won't fix that |
| **Keep as it is** | Anything else. If the lines about one rule disagree, the label stays and both are shown |

Watch for: a rule promoted on one lucky use; labels that never move.
*Source: the owner's decision, 2026-12-21; the bars come from a check of the playbook made that day.
Used once, 2026-12-26 (a real project (SIEGE)). Last checked 2026-12-26.*

## The playbook log 🔶

A record of which playbook rules made a difference in a real project, so the playbook's owner can
see which ones earn their keep. New in v0.44; one retro of the two below is done (a real project (SIEGE),
2026-12-26).

- **What goes in.** One line each time a rule from the guide or the starter mattered in a task: it
  was wrong, cost more than it saved or couldn't be followed; or a 🔶 or 🟡 item changed what was
  done; or a 🔶 was skipped. A line says what was done because of the rule and what came of it, as
  facts. The format is in [`TEMPLATE.md`](TEMPLATE.md). **At most three lines a task.** The s&box
  library's notes keep their own route: an entry naming the topic, as the library's `SKILL.md` says.
- **Who writes it.** Only the builder. Mark lines from the desk `(desk)`.
- **Who checks it.** The project's retro (`game-retro`) compares the builder's lines with the
  session logs and git, because the playbook's reviewer can't see the project. It leaves a dated
  note in the log; lines above the newest note haven't been checked yet. It marks `(unchecked)` a
  line it couldn't check, and `(disputed)` one it found untrue that the game's owner wanted left.
  Desk lines stay unchecked: Claude Code's logs don't hold the desk's chats. A project with no retro
  sends its lines unchecked.
- **When it's sent.** Use step 2 after a retro. Include only approved, redacted observations
  and mark their verification status. Missing context stays unknown.
- **When a line is judged: once** (2026-12-22), the first time it arrives below a retro
  note. Lines above the newest note wait for the next send. A log with no note at all: if the
  project has a retro skill, its lines wait too; if it has none, they are judged the first time they
  arrive, as unchecked. The owner's record names every line judged, under its rule's outcome, so the
  next review can leave those out. One
  exception, because some outcomes need two uses: if a rule's newest outcome is Keep as it is, the
  lines named under it count again beside a new line about that rule. Watch for: a judged line
  that no outcome names.
- **Who judges.** The review (step 3), in a fresh thread that sees the log but not the reasoning inside
  the task. For each rule: an outcome from "How a label moves". Overall: is the playbook helping
  this game, and where is it costing more than it gives? The log is a selection, and it leans
  towards problems: a tested rule that simply worked isn't in it, nor is a draft that was used and
  changed nothing. So the answer is about the rules that showed up.
- **Cost.** First from what the retro can count: extra sessions, re-dos, review rounds, times the
  limit was hit. Then the game owner's own `/usage` readings at milestones, marked as rough (chats
  and Claude Code share one allowance, so a reading includes desk chats). Exact token counts only
  where a project already keeps a usage log. Never the builder's own estimate of its tokens.

**Count routine work too.** For a fixed period, record all tasks attempted, including unchanged
outcomes and abandoned work. Compare like tasks and name the versions. Use the
[trial sheet](../TRIAL.md) for time, interventions and escaped defects. One logged success
supports a specific example, never a general effectiveness claim.

**The log itself becomes ✅** when, in one real project over two retros:

- the lines get written without a pasted reminder;
- the retro finds them true;
- the review gives at least one rule decision the owner accepts that came from a log line, not from an
  ordinary entry.

**It is cut** if two retros give no accepted decision, or the owner judges it not worth the
allowance. **Watch for:** every line saying the rule helped; the builder spending turns working
out which rule applied; a log too long for one review thread.

*Source: the owner's decisions, 2026-12-21 and 2026-12-22. Last checked 2026-12-26.*

## A project started before the log ✅

✅ tested in a real project (SIEGE, 2026-12-23): all four steps worked (the list of names in the prompt's
first lines, and taking the starter's template, were added after that run 🔶). A game copies the starter
once, so a project that began before v0.44 has no log section, no log sentence in its rules and no log
check in its retro. To add them, send this once to Claude Code in the game's folder (a small docs task:
pick the model with `guide/MODELS_AND_EFFORT.md`). Watch for: an older entry changed or lost; a project
with no retro, whose lines then go in unchecked. **Catching up on many versions of the playbook at once**
fills a conversation over and over: agree the list of changes in one session, save it to a file, and make
them in the next 🔶 (a guess, not tried).

```
Add the playbook log to this project. In %USERPROFILE%\Documents\vibe-coding-playbook run `git
pull` (if the folder is missing, git clone https://github.com/Mr-Mangos-Git/Mangos-playlist-is-real
into exactly that folder; if it came from a zip, use it as it is); change nothing there.
First list where this project uses another name or number for something the starter has (a file, a skill, a rule), and use that list in every step. Then, in this project only:
1. docs/PLAYBOOK_SUBMISSIONS.md: bring its introduction in line with the playbook's
   starter/docs/PLAYBOOK_SUBMISSIONS.md, add that file's "Playbook log" section above the entries, and add
   the two new Kinds to the template (no template there: take the starter's). Keep every entry as it is.
   If the file is missing, copy the playbook's.
2. CLAUDE.md: bring "Lessons for the playbook" in line with the same part of the playbook's
   starter/CLAUDE.md, keeping this project's own names (add the part if it's missing).
3. The retro skill, if this project has one: add the playbook-log check and the retro's note from
   the playbook's starter/.claude/skills/game-retro/SKILL.md. If it has none, say so in your report
   (the log's lines will then go in unchecked), and leave the "waiting for the next retro" notice
   out of step 2.
4. docs/CODING_STANDARDS.md, where it has the "reuse before you build" and "tidy what you touched"
   rules: mark them as drafts the way the playbook's starter/docs/CODING_STANDARDS.md does.
   CLAUDE.md, where it has the reuse and tidy rules: bring them in line with the playbook's
   starter/CLAUDE.md. The review skill, if it has the Spec brief's line on building a second version
   of something: bring that line, and what its step 2 gathers for it, in line with the playbook's
   starter/.claude/skills/game-review/SKILL.md.
Tell me in plain words what you'll change, and wait for my yes before you commit and push. In your
report, tell me how to bring the playbook up to date in my design desk's Project (the playbook's
OPS_MANAGER.md section 4, "The playbook sync"), and remind me to paste the whole block from its
section 1 into the Project's instructions again (in Claude's new kind of Project, with the lines
from section 5 under it).
```
