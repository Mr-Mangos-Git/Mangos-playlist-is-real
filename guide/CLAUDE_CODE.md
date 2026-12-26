# Driving Claude Code

How to run the builder. Claude: use this when you write steps for the person; check anything
version-specific against https://code.claude.com/docs when this page is more than a month old.
Last checked 2026-12-08.

## 1. Where it runs

Two ways, same Claude Code underneath:

- **The terminal:** open PowerShell in the project folder (in File Explorer, open the folder, then
  right-click → *Open in Terminal*) and type `claude`. 🟡 (Claude Code docs, "Advanced setup")
- **The Claude desktop app's Code tab:** pick the project folder there. SIEGE runs this way ✅. Two
  differences: the app keeps its own copy of Claude Code, so `claude` may not work from a separate
  terminal, and commands like `/doctor` or `/memory` are typed into the app's chat box.

Either is fine; a step should say which one the person uses.

## 2. Before every session

1. The s&box editor is open with the project loaded (unless the job is code-only).
2. Claude Code is running **in the project folder** (not a parent folder).
3. **Model:** `/model` shows the one the step asked for (`MODELS_AND_EFFORT.md`).
4. **Permission mode: auto mode.** The bottom line says *auto mode*; if not, press **Shift+Tab**
   until it does. New terminal sessions start in auto mode by default 🟡 (Claude Code docs, best
   practices, checked 2026-12-08). A separate safety check then reviews each action instead of
   asking you, and blocks risky ones.
5. **Effort:** `/effort high` (or what the step says). `/effort` alone opens a slider.

## 3. Modes and permissions

- **Auto mode:** the normal mode for building ✅.
- **Plan mode** (Shift+Tab until it says *plan mode*): Claude reads and plans but changes nothing.
  Good for a plan you'll read in one sitting. **Not for long jobs:** it can't save until the end ✅.
  Approving the plan ends plan mode and lets Claude start editing, so read the plan first.
- **"Yes, and don't ask again"** on a safe prompt that keeps coming back saves a rule for the project.
- **Never "bypass permissions"** (`--dangerously-skip-permissions`): it turns every check off ✅.
- A prompt you don't understand: choose **No** and ask Claude what it was trying to do.

## 4. Cheat sheet

| Type | What it does | Label |
|---|---|---|
| **Esc** | Stop now; everything so far is kept | ✅ |
| **Esc Esc** (empty prompt) or `/rewind` | Roll back Claude's own edits and/or the conversation to an earlier point | ✅ |
| `/clear` | Fresh session. Between every task | ✅ |
| `claude --continue` | Reopen the last conversation (terminal, in the folder; in the desktop app, click the session in the sidebar 🟡). Only right after a short interruption | ✅ |
| `claude --resume` | Pick an older conversation (the desktop app: the same sidebar 🟡) | ✅ |
| `/usage` | How much of your allowance is used, and when it resets | ✅ |
| `/context` | How full this conversation is | ✅ |
| `/model` | Choose the model | ✅ |
| `/effort high` | Set the effort; `/effort` alone opens the slider | ✅ |
| Shift+Tab | Cycle modes (auto mode, plan mode, …) | ✅ |
| `ultrathink` in a prompt | Deeper thinking for that one turn only | 🟡 |
| `/btw <question>` | A quick side question that doesn't go into the history | 🟡 |
| `/compact <what to keep>` | Summarise a long conversation | 🟡 |
| `/code-review` | Built-in fresh review of the diff (our `<prefix>-review` skill goes further) | 🟡 |
| `/verify` | Built-in: build and run the app and look at the result | 🟡 |
| `/doctor` | Check Claude Code's install and settings | ✅ |
| `/plain-words` | Our skill: "say that again in plain words" | ✅ |

*Source for the 🟡 rows: Claude Code docs, "Best practices", checked 2026-12-08.*

## 5. Settings and set-up files

| File | What it's for |
|---|---|
| `CLAUDE.md` (project folder) | The builder's rules; read automatically every session |
| `.claude/settings.json` (project) | Auto memory off, the allow list, the safety hook, other hooks |
| `%USERPROFILE%\.claude\settings.json` (user) | Personal settings for every project, for example `"cleanupPeriodDays": 365` |
| `.mcp.json` (project) | Tool servers for this project (for example `sbox-docs`), each version pinned |
| `.claude/skills/<name>/SKILL.md` | Project skills: step-by-step procedures Claude follows |
| `.claude/hooks/` | Scripts the hooks run (the safety hook) |

- **Tool servers** can also be added with `claude mcp add …` in the project folder (the s&box editor
  connection is added this way, `SBOX.md`).
- **Name project skills with a prefix** (`mygame-review`, not `review`): Claude Code ships built-in
  commands with common names (`/code-review`, `/prototype`) ✅.

## 6. Helpers (sub-agents)

Claude Code can start helpers for broad searches, long logs and independent reviews.
- A fresh reviewer helps because it hasn't seen the reasoning; delegating the same work doesn't make
  it better 🟡 (best practices, "What you can stop doing").
- Quick helper jobs (searches, doc look-ups) can run on Sonnet or Haiku to save allowance ✅ tested in
  a real project (SIEGE) for Sonnet; 🟡 for Haiku.
- **On long jobs, at most one helper at a time,** and each saves its own part: helpers cut off by a
  usage limit lose their unsaved work ("background tasks failed") ✅.
- **One builder at a time** on a project tested through one editor ✅.

## 7. Usage

- Pro and Max share one allowance between the Claude app and Claude Code: a 5-hour window and a
  weekly cap 🟡 (Claude support, checked 2026-12-08). `/usage` shows both.
- Wrap up at about 85 to 90% (the WRAP prompt) ✅.
- After a break of more than about an hour: `/clear` and the normal start, not `--continue` (the
  cache has gone cold) ✅.
- **In the desktop app,** "Auto-continue when limits reset" lets an interrupted session carry on by
  itself after the reset ✅.
- Higher effort uses more allowance per task. `max` once used a whole 5-hour window on one SIEGE
  audit ✅.
- Claude Code compacts long conversations automatically (now at about 400K tokens on most current
  models) 🟡 (changelog 2.1.334, Dec 2026). **Leave that limit on automatic** 🔶: update Claude Code, then type
  `/autocompact auto` once with each model you use (it's saved for each model 🟡, Claude Code docs, model
  configuration, checked 2026-12-26). A real project (SIEGE) set 200K to make each step cheaper. Its rules
  and tools took 70K to 100K before any work, so three long conversations were shortened every 6 to 12
  requests, and in one of them two thirds of the file text it read had been read before ✅ tested in a real
  project (SIEGE). Worked out on paper, not run: 400K would have cost about a third less.
- **What's loaded before any work?** 🔶 Type `/context` at the start of a session. If it's about half of what the
  conversation may hold, take it down: remove add-ons and connections nobody uses. Watch for: a tool
  removed that a later task needs. (The same project's session logs, 33 sessions; last checked 2026-12-26.)

## 8. Using the PC while it works

- Claude Code doesn't take over the mouse or keyboard; browse or play while it works ✅.
- Leave the s&box editor alone while it's testing (minimising is fine) ✅.
- Don't game during performance tests: it spoils the numbers ✅.
- Don't let the PC sleep during a long run (Windows power settings) ✅.
