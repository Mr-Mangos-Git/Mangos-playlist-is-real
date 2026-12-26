# Submission template

## Public summary for a released project

- Anonymous lesson ID and revision
- Playbook version, relevant file and section
- Small made-up example, expected and observed behaviour
- What was actually checked, what is uncertain and suggested change

The owner checks this text for private information before posting. Leave raw evidence local.
Keep feedback on an unreleased game private.

## Local record

Copy this block for each entry. The same template is in each project's
`docs/PLAYBOOK_SUBMISSIONS.md`, with the line format for the playbook log, which is also at the
end of this page.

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

---

## A playbook log line 🔶

One line each time a playbook rule mattered in a task; at most three lines a task, and each
`- <date>` item counts as one line, however it wraps. What the log is for, and who checks and
judges it: [`README.md`](README.md#the-playbook-log-).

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
