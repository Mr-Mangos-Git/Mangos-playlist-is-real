---
name: game-handoff
description: Write a short handoff note so a fresh session can take over a side job (a bug found mid-task, a prototype, a question) without crowding this one.
argument-hint: "What will the next session do?"
disable-model-invocation: true
---

The project's normal memory is the files (`PROGRESS.md` and `docs/`) plus `/clear`. Use this only to
fork a side job off the current task into a fresh session.

Write a handoff note to the system temp folder (`%TEMP%` on Windows; `$TEMP` in Bash), named
`<project>-handoff-<date>-<time>.md`, not into the project. When the session runs in the Claude app and
it offers to start a new session, give the note to that session as its brief as well, so the owner only
has to open it. In the note:

- **What the next session is for** (from the owner's words, if they gave any).
- **Where things stand:** what's done, what's committed, what's uncommitted and where.
- **What was decided in this session** that isn't written anywhere else yet.
- **What was tried and didn't work,** and why, so the next session doesn't try it again.
- **Next steps**, and which skills to use (for example `game-bug`, `game-plan`).
- **Pointers, not copies:** name the design sections, docs, plan files and commits instead of pasting
  them.
- No secrets (keys, passwords, account details).

Then tell the owner the note's path and the one line to start the next session with: "Read <path> and
carry on from it."

Adapted from SIEGE's `siege-handoff`, itself adapted from Matt Pocock's `handoff` skill (MIT licence;
see `.claude/skills/CREDITS.md`).
