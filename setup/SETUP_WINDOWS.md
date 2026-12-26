# Setting up on Windows

🔶 This local setup needs a first-time trial. Older labels apply only to the named checks.
**Operations manager**, give one step, where to do it, why, and how to tell it worked.
Wait for the result. Recheck install commands with the tool maker if older than a month.
Most install details below date from 2026-12-08. [New route sources](../guide/SOURCES.md).

**Returning?** Check required tools in B, then start at C2. Check optional tools only if wanted.
**Interrupted?** Use the [restart card](../START_HERE.md#stopping-and-coming-back).

**Typing a command:** open **PowerShell** (Start menu → type "PowerShell" → Enter), paste the
command, press Enter. After installing something, close PowerShell and open a new one before the
check, so it finds the new program.

## Progress

- [ ] A. Accounts and the operations manager (`START_HERE.md`, the first hour)
- [ ] B. Required tools on the PC (Git, Python, .NET, Claude Code)
- [ ] C. s&box and its AI tools
- [ ] D. How to transfer drafts and reports
- [ ] E. The foundation session (Claude Code sets the project up)
- [ ] F. The first design, then the first build

---

## A. Accounts and the operations manager

Follow [Start here](../START_HERE.md). The desk should identify the recorded version and
confirm it has the [planning pack](PLANNING_PACK.md). The game stays in local Git.
Never share a password, sign-in code or token with either chat.

## B. Tools on the PC

Run B1, B4, B5 and B6. Choose one builder interface. Sign in there (B7).
The optional rows retain their original numbers for returning users.

| Step | Do this | Why | Check (in a new PowerShell) | Label |
|---|---|---|---|---|
| B1. Git for Windows | Download from https://git-scm.com/downloads/win and install with the default options | Git makes the save points; Claude Code also uses its Bash shell | `git --version` prints a version | ✅ |
| B4. Python 3.12+ | Microsoft Store → search "Python" → install the newest Python 3 from the Python Software Foundation | Runs the copier, hook and log tool | `python --version` prints 3.12 or newer | 🔶 new copier |
| B5. .NET 11 SDK | `winget install Microsoft.DotNet.SDK.11` | Runs the game's unit tests outside the editor; `sbox-cli` (the editor connection) also needs .NET 11 and won't start without it | `dotnet --list-sdks` shows a line starting 11. | ✅ tested in a real project (SIEGE, 2026-12-18) for the unit tests needing it; 🟡 for the rest (s&box moved to .NET 11 in 26.12.08; Microsoft's .NET 11 download page, checked 2026-12-10) |
| B6. Claude Code | Terminal route, `winget install Anthropic.ClaudeCode`. Desktop route, open **Code** | Runs the builder | Terminal, `claude --version`. Desktop, a local session is available | 🟡 |
| B7. Sign in | Use the app's account or sign in when you start the terminal in C2's new folder | Check the plan before using it | You see the intended account and plan | 🟡 |

**Optional extras.** Leave these until you decide to use the named feature.

| Step | Only for | Install and check |
|---|---|---|
| B2. GitHub CLI | FIRST UPLOAD | `winget install GitHub.cli`, then `gh --version` |
| B3. Node.js | Community documentation server below | `winget install OpenJS.NodeJS.LTS`, then `node --version` and `npx --version` |
| B8. GitHub sign-in | FIRST UPLOAD | In your own terminal use `gh auth login --hostname github.com --git-protocol https --web`. Complete sign-in yourself. Check the account with `gh auth status`. |

Check each installer, publisher, permissions and terms before proceeding. Decline unexpected
requests. If WinGet is unavailable, use the maker's instructions.
[Claude Code installation](https://code.claude.com/docs/en/setup) covers alternatives and
manual WinGet upgrades. The desktop app has its own copy. Commands starting with `claude`
need the terminal install. The terminal examples below assume PowerShell.

## C. s&box and its AI tools

For the trial use **Game - Player Controller**. Choose a local folder outside other
repositories and automatic cloud sync. If Documents syncs, select another location.

| Step | Do this | Why | Check | Label |
|---|---|---|---|---|
| C1. Install s&box | Steam → **Store** → search "s&box" (it's free) → add it to your library and install it. Then **Library** → open the filter above the games list and tick **Tools** → search "s&box" → install **s&box editor** | The engine and its editor | The editor appears in the Steam library (under Tools) | 🟡 (Facepunch's "Download & Install" page, checked 2026-12-22) |
| C2. Make the game project | Launch the editor from Steam → **New Project** → pick **Game - Player Controller** if the game has a character that walks around (most first games), otherwise **Game - Empty** → title: a placeholder name; choose a fresh local location outside other repos and sync folders | The game's folder | The editor opens the new project | 🟡 (template names and the folder as in s&box 26.12.18, checked 2026-12-22) |

From C2 on, the game's folder is the **one containing the intended `.sbproj`**. In File
Explorer open that folder, right-click empty space and choose **Open in Terminal**.
Confirm `Get-Location` and `Get-ChildItem -Filter *.sbproj` match the project in the editor.

### Optional tools

You can skip all three. Read [the engine docs](https://sbox.game/dev/doc/) or the installed
XML reference ([SBOX §2](../guide/SBOX.md)). Play by hand and report the editor's compile
result, console errors and observations. Missing evidence stays unverified. If a check truly
requires a connection, pause that check and the work that depends on it.

- **C3. Facepunch's editor skill.** **Preferences → AI Agents → Claude Code** installs a pointer
  in `%USERPROFILE%\.claude\skills\sbox`. It can affect other projects. Skip it unless you want
  that scope. Check existing skills first. To stop using it, disable it or remove only your new
  installation, keeping previous files.
- **C4. Editor connection.** It lets Claude inspect the project and request changes, run the
  game and read its console. Review [Facepunch's instructions](https://sbox.game/dev/doc/editor/mcp-server.md).
  For the terminal route, check **Project Settings → AI → Enable MCP Communication**. Verify
  the executable in Steam's **Manage → Browse local files**. In the game folder, first use
  `claude mcp get sbox`. If missing and wanted, adjust the path below to your installation.

  ```powershell
  claude mcp add --scope local sbox -- "C:\Program Files (x86)\Steam\steamapps\common\sbox\bin\managed\sbox-cli.exe" --connect
  ```

  Restart Claude Code. Check `claude mcp get sbox` and the active session's `/mcp`.
  [Local scope](https://code.claude.com/docs/en/mcp#local-scope) means this user and project
  path. Recheck after a move, clone, restart or second project. Before any editor action,
  use a read-only `editor_status` and compare `Paths.ProjectRoot` with the actual game folder.
  If they differ or the path is unknown, stop. Reconnect and verify again. Approve only
  understood actions, with separate approval for writes. To disconnect a new local entry,
  use `claude mcp remove sbox --scope local` from the same folder. Restore the previous
  editor setting if you changed it.
- **Community documentation search.** After setup, inspect `.mcp.example.json` and
  [its source](https://github.com/fiedlermarius/sbox-mcp-documentation). With B3 installed,
  `npx -y sbox-mcp-documentation@3.0.0` may download and run third-party code without another
  install question. The version pins the main package only. If you choose this, copy the
  example to a new local `.mcp.json`. Never replace existing settings. Restart and check the
  named server and its command before approval. Test with a public term like `Component`.
  To stop using it, disable the server and undo only the entry you added. Restart and verify.

## D. How to transfer drafts and reports

**D1.** Start with manual transfer. Keep a desk draft in a separate folder. Check the current
version and contents before saving it in the game ([Workflow §5](../guide/WORKFLOW.md)).
Send back a short, redacted report. A classic chat may offer **+ → Add folder**. Only use it
if you understand which files the app could read or change. Check access again in each chat.
Disconnect the folder when finished. A coordinator thread uses manual transfer.

## E. The foundation session

The builder sets up the new game from the full starter. No features or GitHub upload yet.

1. **Confirm the folder** as in C2. Choose one way to run the builder. In the terminal run
   `claude --permission-mode default`. For desktop **Code**, choose the local PC, the exact
   folder, no separate worktree and **Manual** approvals. Check [the controls](../guide/CLAUDE_CODE.md).
   If trust is requested, check the folder, instructions, hooks and tools first. Stop if unsure.
2. **Choose an included model and effort** with the desk. Give the source folder, version and
   ID from [the planning pack](PLANNING_PACK.md) and paste **FOUNDATION** from
   [PROMPTS](../starter/PROMPTS.md) with the names filled in. The preview in
   [the starter guide](../starter/README.md) uses Python 3.12+ and [a manifest](starter.json).
   Expect a list of additions and conflicts. Preserve existing files. Pause on a collision.
3. **Follow the recorded checkpoints.** Expect an editor restart after the UnitTests folder is
   in place. Reopen Claude Code to load the project's new settings when requested. Reconnect
   and recheck C4 only if chosen. If interrupted, use the [restart card](../START_HERE.md#stopping-and-coming-back)
   and resume FOUNDATION from `.playbook-local/setup.md`. Verify results before writing.
4. **Check the report.** Ask for hook checks, named tests with counts, editor compile evidence,
   missing checks, local commit ID, `foundation` tag and next step. An optional server can be
   absent. A missing required check stays open. Send the desk only the relevant results.
   Keep an [independent backup](../guide/GIT_AND_GITHUB.md). FIRST UPLOAD is a separate decision.

## F. The first design, then the first build 🔶

1. In the desk chat use [the key and door trial](../TRIAL.md) or one similarly small goal.
   Agree the expected results. Keep the template's movement. Make a design v1, a roadmap and
   local notes as separate drafts. Keep accepted files intact ([Workflow §5](../guide/WORKFLOW.md)).
2. Paste **FOLD** in Claude Code with the draft and accepted base. Apply approved files only
   after the comparison. Check its report matches the agreed version and task.
3. After that step is saved, start a fresh session and paste **NORMAL START**.
4. Play the candidate. Use **PT2** to report the version, what happened with the real controls
   and sound, and any surprise. Send a redacted summary to the desk. Ask the builder to record
   each human check in `PROGRESS.md` and each tested claim in [the evidence log](../starter/docs/EVIDENCE.md).
   A missing human check holds dependent work.

Continue with [the day-to-day workflow](../guide/WORKFLOW.md).
