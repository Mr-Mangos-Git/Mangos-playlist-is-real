---
name: game-retro
description: Look back over recent sessions and suggest fixes to the builder's working set-up (rules, checks, docs, tools), for the owner to approve.
disable-model-invocation: true
---

# Retro

The owner has asked for a **retrospective**. You're improving the builder's **environment**, so future
sessions go better: not the game, and not the design.

## 1. Read what actually happened

- **First, `/doctor prompt-audit`** (ask the owner to type it if you can't start it): Claude Code's own
  check of `CLAUDE.md` and `.claude/` for stale wording, missing files and clashing rules. Its findings
  join the candidates.
- **The set-up still holds:** auto memory is off (`"autoMemoryEnabled": false` in
  `.claude/settings.json`), and the safety hook still fires: run the first three live checks
  in `.claude/hooks/README.md` (step 6) and record "hook: blocked as expected" or what got through. Claude
  Code updates itself, and the hook's settings need recent versions (`onFailure` needs v2.1.295; Claude
  Code docs, hooks, "Command hook fields" and "Block the action when a hook fails", checked
  2026-12-22). 🔶
- **A new model since the last retro?** Then look at "Dead lines" (§2) first: rules and skills written
  for the old model may now be unneeded, or no longer followed (🔶 a draft: say in the retro whether it
  found any).
- **Which sessions:** the ones since the last retro (the newest entry under "Entries" in
  `docs/RETROS.md`; if there's none, the last two weeks), unless the owner named others.
- **Session logs are optional.** Get the owner's permission before reading them. Match the
  full project path and time range. Do not guess from a folder name. Skip missing or
  ambiguous logs and record the gap. Use Git and the local records below instead.
  They're large: give each fresh helper a few sessions and ask it to report where the builder got stuck
  or went round in circles, searched for the same thing twice, guessed wrong, broke a rule, changed
  files outside its task, built something that already existed, had a tool call fail, or spent a lot of
  tokens (screenshots, long logs, big file reads). Say in the retro how far back you could read.
- **Also:** `git log` since the last retro, `docs/PLAYTESTS.md`, the review findings, and the "For the
  next retro" notes in `docs/RETROS.md`.

## 2. Look for fixes in these areas

- **Finding things:** did the builder struggle to find the right file or system? Would a pointer in
  `CLAUDE.md` or an entry in `docs/SYSTEMS.md` help?
- **Checks:** could a test, an architecture test or the safety hook have caught a mistake? A rule a
  machine can check gets a check; then its sentence comes out of the docs.
- **Standards:** did the reviewer miss something? Add, sharpen or remove a rule in
  `docs/CODING_STANDARDS.md` (judgement calls only).
- **`CLAUDE.md`:** is it still only the every-session rules plus pointers? Note its line count.
- **Tools:** an expensive or failing call that a small tool or a better habit would fix.
- **Dead lines:** instructions in the docs or skills that change nothing the builder does anyway.
- **Missing information:** a log, a dev command or a doc the builder needed and didn't have.
- **Words and decisions:** a term missing from `docs/TERMS.md`; a "why" that keeps being asked and
  belongs in `docs/adr/`.
- **The playbook:** anything here other projects should know → an entry in
  `docs/PLAYBOOK_SUBMISSIONS.md`.
- **The playbook log** (in `docs/PLAYBOOK_SUBMISSIONS.md`) 🔶: check each line added since the last
  retro (the lines above the newest retro note) against the session logs and git. Did what it says
  happen? Skip lines marked `(desk)`: the logs don't hold the desk's chats. A line that didn't
  happen as written: list its correction with the other candidates (§3), and ask the owner there
  for their `/usage` readings, if they have any. A line you can't check (no logs that far back, no
  evidence): note it for §4. No new lines: say so, and that's all for this part. (A draft: say in
  the retro whether the check found a line that wasn't true.)

## 3. Bring it to the owner

List the candidates **most important first**, in plain words: what happened, the fix, what it costs,
and whether it's for the builder (docs, tools, tests: you can do it) or the design desk (its files: the
owner takes it there). Number them and give your suggestion for each, so the owner can answer
"1 yes, 2 no, …". Then apply the ones they pick, one commit each.

## 4. Record it

Add a dated entry at the top of "Entries" in `docs/RETROS.md`: sessions read, what was found, what
was changed, what was turned down and why, and what the playbook-log check found. If the log had new
lines (desk lines count): make the corrections the owner accepted, mark `(disputed)` a line you
found untrue that the owner wanted left, mark `(unchecked)` each line you couldn't check, and add
the retro's note at the top of the log (its shape is in that file): the lines checked, and the cost
since the last retro (sessions, re-dos, review rounds, times the limit was hit, and any `/usage`
readings the owner gives you; never your own guess at tokens). Commit only reviewed project files under
the project's Git rules. Keep raw notes local. Suggest a short anonymised summary for the owner
to check. Update "Last sent" only for an extract they confirm sending.

Run it by hand. Don't automate it or chain fixes on fixes: it would chase false alarms.

When editing any rules, docs or skills: keep each meaning in one place, point to detail rather than
copying it, state what to do rather than what not to do, and delete lines that change nothing.

Adapted from a real project's (SIEGE) `siege-retro`, itself adapted from Matt Pocock's `retro`
skill (MIT licence; see `.claude/skills/CREDITS.md`).
