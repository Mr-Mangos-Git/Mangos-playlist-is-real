# Lessons for the playbook

Only the builder writes here. The desk passes suggestions via the owner. Keep this file local,
backed up separately. The owner can share a reviewed, redacted extract under the playbook's
`submissions/README.md`. Never paste the whole file or discuss an unreleased game publicly.

- **Entries:** things this project learned that **other projects should know**: a trap, a fix that
  worked, a rule in the playbook that turned out wrong or out of date, a 🔶 draft that proved itself
  (or didn't). Not for things that only matter to this game.
- **The playbook log** 🔶: one line each time a playbook rule mattered in a task, so the playbook's
  owner can see which rules earn their keep in a real game.

## Playbook log 🔶 (Last sent: never)

At most three lines a task, and only where a playbook rule mattered (for the builder: a rule that
came with the starter, not one this game added). That is: it was wrong, cost more than it saved or
couldn't be followed; or a step marked 🔶 or 🟡 changed what you did; or you skipped a 🔶. Facts
only: the playbook's reviewer does the judging. Not for s&box library notes (a wrong or missing note
gets an entry naming its topic). Each `- <date>` item counts as one line, however it wraps. The
builder marks a suggestion from the desk with `(desk)` after the task. Newest first. `/game-retro` checks the lines and adds a
note above them; lines above the newest note (all of them, before the first retro) are waiting for
the next retro. When the owner confirms a summary was sent, record its date and which entries it covered.

```
- <date> · <task> · <the rule: its file and section, or the skill and step> (<its label, or "none shown">)
  · did: <what was done because of it>
  · result: caught <what> / no visible effect / cost <extra sessions, review rounds or re-dos>
    / got in the way: <how> / skipped: <why> / wrong: <what>
  · evidence: <a commit, a test, a log line, or "none">
```

The retro's note, one at each retro that finds new lines:

```
- <date> · retro: lines below checked (<N> corrected, <N> disputed, <N> couldn't be checked)
  · cost since the last retro: <sessions, re-dos, review rounds, times the limit was hit>
  · /usage readings from the owner (rough; they include desk chats): <readings, or "none given">
```

## Entries

Copy the template for each entry, newest first.

---

## <Short title>

- **Date:** <YYYY-MM-DD>
- **Project:** <GAME>
- **Kind:** new lesson / correction to the playbook / a 🟡 or 🔶 item proved / a 🟡 or 🔶 item failed / too costly / couldn't follow / out of date
- **Playbook file it touches:** <for example guide/SBOX.md §2, or "none yet">
- **What happened:** <two or three plain sentences: the situation and what went wrong or right>
- **The lesson or the change:** <the rule or fix, written so another project could follow it>
- **Evidence:** <commits, a test, a log line, a doc page with its date: whatever shows it's true>
- **How sure:** ✅ seen working here / 🟡 from a source, not tried / 🔶 a guess
- **Status:** not sent yet / sent <date> / in the playbook as of <version>
