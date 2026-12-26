# Driving Claude Code

How to run the builder. Claude: use this when you write steps for the person; check anything
version-specific against https://code.claude.com/docs when this page is more than a month old.
Most shortcuts date from 2026-12-08. [Sources for the new route](SOURCES.md).

## 1. Where it runs

Pick one route and keep the same folder throughout a task.

- **Terminal.** In File Explorer open the folder with the intended `.sbproj`, right-click
  empty space and select **Open in Terminal**. Check `Get-Location`, then start
  `claude --permission-mode default`. The table below assumes the terminal.
- **Desktop.** Choose the **Code** tab, local machine, exact project folder and **Manual**
  approvals in the mode picker. For editor jobs, leave the separate worktree option off.
  If unavailable, use the terminal route. The desktop app has its own Claude Code install.
  Use its session controls for model, effort and permissions. A terminal command beginning
  with `claude` needs the separate terminal install.

## 2. Before every session

1. Verify the intended folder, existing changes and task. For a restore, verify
   [save isolation](GIT_AND_GITHUB.md#safety) **before opening the copy**.
2. For editor work, check the loaded game. If using the editor connection, compare
   `editor_status.Paths.ProjectRoot` with the actual folder. Stop if they don't match.
3. Confirm the included model and requested effort. In a terminal, use `/model` and `/effort`.
4. Check the active mode and any existing automatic permissions. If the expected controls
   aren't there, pause and consult [the mode guide](https://code.claude.com/docs/en/permission-modes).
   Don't cycle through modes hoping to find Auto.

## 3. Modes and permissions

- 🔶 Use **manual approvals** on this route. Existing permissions may already allow some
  actions. Review workspace trust, hooks, tool servers and proposed writes separately.
  Ask which files and services are affected. Decline unexpected requests. Don't save
  blanket permissions, switch to bypass or change account defaults.
- **Plan mode** is useful for a short read-only plan. Inspect it before granting edit access.
- **Auto mode** uses automated decisions where available. It isn't required here.
  A mode or hook can't guarantee the safety of a change.

## 4. Cheat sheet

| Type | What it does | Label |
|---|---|---|
| **Esc** | Interrupt a turn. Inspect partial changes before resuming | 🟡 |
| **Esc Esc** (empty prompt) or `/rewind` | Roll back Claude's own edits and/or the conversation to an earlier point | ✅ |
| `/clear` | Fresh session after saving or parking the current task | 🟡 |
| `claude --continue` | Reopen the last conversation (terminal, in the folder; in the desktop app, click the session in the sidebar 🟡). Only right after a short interruption | ✅ |
| `claude --resume` | Pick an older conversation (the desktop app: the same sidebar 🟡) | ✅ |
| `/usage` | How much of your allowance is used, and when it resets | ✅ |
| `/context` | How full this conversation is | ✅ |
| `/model` | Choose the model | ✅ |
| `/effort high` | Set the effort; `/effort` alone opens the slider | ✅ |
| Shift+Tab | Cycle through available terminal modes. Some modes are outside the cycle. | 🟡 |
| `ultrathink` in a prompt | Deeper thinking for that one turn only | 🟡 |
| `/btw <question>` | A quick side question that doesn't go into the history | 🟡 |
| `/compact <what to keep>` | Summarise a long conversation | 🟡 |
| `/code-review` | Built-in fresh review of the diff (our `<prefix>-review` skill goes further) | 🟡 |
| `/verify` | Built-in: build and run the app and look at the result | 🟡 |
| `/doctor` | Check Claude Code's install and settings | ✅ |
| `/plain-words` | Our skill: "say that again in plain words" | ✅ |

*Original shortcuts from Claude Code docs, "Best practices", 2026-12-08. See the
[updated mode controls](https://code.claude.com/docs/en/permission-modes), checked 2026-12-26.*

## 5. Settings and set-up files

| File | What it's for |
|---|---|
| `CLAUDE.md` (project folder) | The builder's rules; read automatically every session |
| `.claude/settings.json` (project) | Project memory choice, tool permissions and hook settings |
| `%USERPROFILE%\.claude\settings.json` (user) | User-wide settings. Leave unchanged during setup |
| `.mcp.example.json` | Example for optional docs search. Review it before opting in through a local `.mcp.json` |
| `.claude/skills/<name>/SKILL.md` | Project skills: step-by-step procedures Claude follows |
| `.claude/hooks/` | Scripts the hooks run (the safety hook) |

- Optional editor connections use local scope per user and project path. Recheck after moving
  or cloning a game. See [Windows setup C4](../setup/SETUP_WINDOWS.md).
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
- After a break, check [the restart card](../START_HERE.md#stopping-and-coming-back).
  Keep supervised work paused until the person returns.
- Higher effort uses more allowance per task. `max` once used a whole 5-hour window on one SIEGE
  audit ✅.
- Claude Code compacts long conversations automatically (now at about 400K tokens on most current
  models) 🟡 (changelog 2.1.334, Dec 2026). **Leave personal settings unchanged during setup.**
  A real project (SIEGE) set 200K to make each step cheaper. Its rules
  and tools took 70K to 100K before any work, so three long conversations were shortened every 6 to 12
  requests, and in one of them two thirds of the file text it read had been read before ✅ tested in a real
  project (SIEGE). Worked out on paper, not run: 400K would have cost about a third less.
- **What's loaded before any work?** 🔶 Type `/context` at the start of a session. If it's about half of what the
  conversation may hold, ask which optional connections the owner wants to keep. Watch for: a tool
  removed that a later task needs. (The same project's session logs, 33 sessions; last checked 2026-12-26.)

## 8. Using the PC while it works

- Keep unattended actions limited to the approved work. Stay available for permission prompts.
- Leave the s&box editor alone while it's testing (minimising is fine) ✅.
- Don't game during performance tests: it spoils the numbers ✅.
- Don't let the PC sleep during a long run (Windows power settings) ✅.
