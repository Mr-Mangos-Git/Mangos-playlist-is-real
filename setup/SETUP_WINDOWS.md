# Setting up on Windows

The full list of set-up steps, in order. **Operations manager:** walk the person through these one
at a time; for each, give the where, the exact clicks or command, the one-line why and the check,
then wait for "done" (or for what they see) before the next. Check install commands against the
linked docs if this page is more than a month old. Last checked 2026-12-08.

**Done this before?** Parts A and B are already done on your PC: run only the checks in B (the
"Check" column) to make sure nothing has broken, then start at C2.

**Typing a command:** open **PowerShell** (Start menu → type "PowerShell" → Enter), paste the
command, press Enter. After installing something, close PowerShell and open a new one before the
check, so it finds the new program.

## Progress

- [ ] A. Accounts and the operations manager (`START_HERE.md`, the first hour)
- [ ] B. Tools on the PC (git, GitHub CLI, Node.js, Python, .NET, Claude Code)
- [ ] C. s&box and its AI tools
- [ ] D. The game's folder, linked to the operations manager
- [ ] E. The foundation session (Claude Code sets the project up)
- [ ] F. The first design, then the first build

---

## A. Accounts and the operations manager

Done in `START_HERE.md`: Claude Pro, the Claude desktop app, a GitHub account, the Project with the
operations manager instructions, and the playbook added from GitHub (or from its zip 🔶). **Check:** the
operations manager can quote the first line of the playbook's `README.md`.

## B. Tools on the PC

| Step | Do this | Why | Check (in a new PowerShell) | Label |
|---|---|---|---|---|
| B1. Git for Windows | Download from https://git-scm.com/downloads/win and install with the default options | Git makes the save points; Claude Code also uses its Bash shell | `git --version` prints a version | ✅ |
| B2. GitHub CLI | `winget install GitHub.cli` | Lets Claude Code make the game's GitHub repo and push without passwords | `gh --version` prints a version | ✅ |
| B3. Node.js | `winget install OpenJS.NodeJS.LTS` | Runs the s&box docs server Claude uses to look things up | `node --version` prints a version | 🟡 |
| B4. Python 3 | Microsoft Store → search "Python" → install the newest Python 3 from the Python Software Foundation | Runs the safety hook and the log tool | `python --version` prints 3.something | ✅ |
| B5. .NET 11 SDK | `winget install Microsoft.DotNet.SDK.11` | Runs the game's unit tests outside the editor; `sbox-cli` (the editor connection) also needs .NET 11 and won't start without it | `dotnet --list-sdks` shows a line starting 11. | ✅ tested in a real project (SIEGE, 2026-12-18) for the unit tests needing it; 🟡 for the rest (s&box moved to .NET 11 in 26.12.08; Microsoft's .NET 11 download page, checked 2026-12-10) |
| B6. Claude Code | The install command below this table | The builder | `claude --version` prints a version | 🟡 |
| B7. Sign in to Claude Code | Type `claude`, follow the browser sign-in with the Pro account, then type `/exit` | Claude Code uses the Pro plan's allowance | It shows a welcome screen, not a login error | 🟡 |
| B8. Sign in to GitHub | `gh auth login --hostname github.com --git-protocol https --web`, then enter the code it shows at https://github.com/login/device | Pushing to GitHub | `gh auth status` says "Logged in" | ✅ |

B6's install command (paste the whole line into PowerShell):

```
irm https://claude.ai/install.ps1 | iex
```

Notes:
- B6: the install shows no progress while it downloads; wait for the prompt to come back. If it says
  `claude` isn't recognised afterwards, open a new PowerShell; if it still isn't, follow
  https://code.claude.com/docs/en/troubleshoot-install. *(Claude Code docs, "Advanced setup", checked
  2026-12-08.)*
- B6 alternative: the Claude desktop app's **Code** tab runs Claude Code without the terminal. Fine
  to use for building; the terminal version is still needed for the `claude mcp add` step in C4.
- Everything here is free except Claude Pro (s&box, in part C, is free too).
- 🔶 The first time, `winget` may ask you to agree to its terms: type `Y`. Windows may ask whether
  to allow changes: choose **Yes**. (Not re-checked on a fresh PC: tell your operations manager if
  you see something else.)

## C. s&box and its AI tools

| Step | Do this | Why | Check | Label |
|---|---|---|---|---|
| C1. Install s&box | Steam → **Store** → search "s&box" (it's free) → add it to your library and install it. Then **Library** → open the filter above the games list and tick **Tools** → search "s&box" → install **s&box editor** | The engine and its editor | The editor appears in the Steam library (under Tools) | 🟡 (Facepunch's "Download & Install" page, checked 2026-12-22) |
| C2. Make the game project | Launch the editor from Steam → **New Project** → pick **Game - Player Controller** if the game has a character that walks around (most first games), otherwise **Game - Empty** → title: a placeholder name; location: leave it as it is (`Documents\S&box Projects`): the editor makes the game's folder inside it | The game's folder | The editor opens the new project | 🟡 (template names and the folder as in s&box 26.12.18, checked 2026-12-22) |
| C3. s&box's skill | In the editor: **Preferences → AI Agents** → install it for **Claude Code** | Teaches Claude Code how to work with the s&box editor; it reads the skill that ships with your s&box, so it stays current | A folder `sbox` appears in `%USERPROFILE%\.claude\skills\` | ✅ |
| C4. Connect Claude Code to the editor | Open https://sbox.game/dev/doc/editor/mcp-server.md and follow it. On 2026-12-09 that meant: check **Project Settings → AI → Enable MCP Communication** is on (it is by default), then, in PowerShell **in the game's folder**, with the editor running: `claude mcp add sbox -- "C:\Program Files (x86)\Steam\steamapps\common\sbox\bin\managed\sbox-cli.exe" --connect`, then close and reopen Claude Code | Lets the builder run and check the game in the editor | `claude mcp get sbox` says Connected while the editor is open; the foundation session (E) checks the rest | ✅ tested in a real project (SIEGE), 2026-12-09 |

C2 notes: the title and ident can be changed later. From here on, "the game's folder" means the
folder with the `.sbproj` file in it. Keep the editor open whenever Claude Code works on the game.

C4 notes: s&box replaced its old editor connection with this one in October 2026, and its docs page
caught up weeks later, so trust the live page and s&box's update notes over this one
(`guide/SBOX.md` §2). The connection is saved on this PC only: on another PC, run the same command
there. After restarting the editor, reconnect it in Claude Code with `/mcp`.
If Steam keeps s&box somewhere else, use that folder in the command (Steam → s&box → Manage → Browse
local files shows it).
Opening PowerShell in the game's folder: in File Explorer, open the folder, right-click on empty
space → *Open in Terminal*.

## D. The game's folder, linked to the operations manager

| Step | Do this | Why | Label |
|---|---|---|---|
| D1. Link the folder | In the Claude desktop app, in a chat in the game's Project: the **+** menu → **Add folder** → pick the game's folder | The operations manager can read the build's reports and save the design files itself | ✅ tested in a real project (SIEGE): its desk works this way |

In Claude's new kind of Project, skip this (`OPS_MANAGER.md` §5 says why).
Without the link everything still works; the operations manager gives files to save, and the person
pastes reports back. If a new thread can't see the folder, add it again the same way. 🔶 (we haven't
checked whether today's app keeps the link from one thread to the next)

## E. The foundation session

Claude Code sets the project up from the playbook's `starter/`: rules, templates, skills, the safety
hook, tests, git and a private GitHub repo. No game code yet.

*How sure:* 🟡 the FOUNDATION prompt is adapted from a real project's (SIEGE) set-up and hasn't been run
in this form yet (`starter/PROMPTS.md`). It's a long session at high effort, so start it with most of
your allowance left. If something doesn't match, stop and paste what you see to your operations manager.

- **Where:** Claude Code, started in the game's folder, with the editor open and the project loaded:
  open PowerShell in the folder (the C4 notes say how) and type `claude` (the app's **Code** tab
  works too: the B6 note). If it asks whether you trust the folder, say yes (Claude Code's docs
  call this workspace trust; checked 2026-12-22).
- **Model and effort:** Opus · `/effort xhigh` · auto mode (the bottom line says *auto mode*; if not,
  press **Shift+Tab** until it does: `guide/CLAUDE_CODE.md`).
- **Do this:** paste the **FOUNDATION** prompt from `starter/PROMPTS.md`, with the game's placeholder
  name and the person's name filled in.
- **Why:** a project that can check its own work can be trusted with bigger steps; this is that check.
- **Done when:** the report says the safety hook's self-test passed, the unit tests (including the
  architecture tests) passed, the editor connection and the docs server answered, the private GitHub
  repo exists, and the first commit is pushed and tagged `foundation`.
- **The editor will need one restart** during this session (so it creates the unit-test project);
  Claude Code will say when. Afterwards, type `/mcp` in Claude Code and reconnect `sbox`.
- **Claude Code may need one restart too.** The docs server (`sbox-docs`) comes from a file this
  session copies into the folder. Claude Code may ask you to approve a server like that before it
  uses it: say yes. If the server doesn't show up, or `/mcp` shows it as pending approval, close
  Claude Code, open it again in the folder, approve it, and paste the line Claude Code gave you to
  carry on. 🔶 (Claude Code's docs, "MCP" and the "Check MCP servers" part of `debug-your-config`,
  checked 2026-12-22: a server from a project's file can need a one-time approval, and one shown
  as pending approval needs a restart. The MCP page doesn't say whether a running session picks up
  a new file. Not yet run by us.)

Then the person pastes the report to the operations manager, which checks it.

## F. The first design, then the first build 🟡

The loop is a real project's (SIEGE); these steps, for a new game made from the starter, are untried.

1. **The first design** (new thread in the Project · Opus · Effort: High): the person describes the
   game in their own words; the operations manager asks numbered questions with suggested answers,
   logs the notes word for word, and writes `GAME_DESIGN.md` v1 and `ROADMAP.md`. **Keep the first
   milestone tiny:** one player moving around one simple map, playable in the editor.
2. **Fold it in** (Claude Code · Opus · `/effort high`): the **FOLD** prompt from
   `starter/PROMPTS.md`.
3. **The first build** (Claude Code · `/clear` · Opus · `/effort high`): the **NORMAL START** prompt.
4. **Play it,** then paste the report and what you saw to the operations manager.

From here the loop in `guide/WORKFLOW.md` takes over.
