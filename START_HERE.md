# Start here

You decide how a game should feel. Claude writes code. **You play it to find out if it works.**
Try one small room first. Can you find the key, unlock the door once and reset the room?
[See the trial and the checks](TRIAL.md) before buying anything.

**Before you commit time or money**

- The setup below uses Windows, Steam, s&box and a paid Claude plan with Code access.
  [Check the current price and limits](https://claude.com/pricing). Allow several sittings.
  The first hour is an estimate for setting up a chat. Time to a playable game is unknown.
  Some sessions may have to wait for your allowance to reset.
- The kit is available to read, review and try. [Ask the author](README.md)
  before publishing or selling anything built with its files. Resolve permission and credits before adopting it
  for a release.
- Use a new, disposable project. Start with local save points. GitHub backup and extra tool
  connections are optional. Claude is an online service. Prompts, attachments and files its tools
  read can leave your PC. Keep passwords, private notes and unrelated folders out.
- 🔶 This shorter route still needs a first-time user's trial. [Record where you get stuck](TRIAL.md).
  No public issue needs your game files, raw reports, personal details or sign-in codes.

## The four things you'll use

| Where | What you do |
|---|---|
| **Desk** (the operations manager, a Project in Claude) | Describe the game. Check its plan. Ask for the next step. |
| **Builder** (Claude Code, in the game's folder) | Read the proposed change, then paste the desk's prompt. Check what the builder actually did. |
| **s&box editor** | Open the same project. Try the game with your own keys, eyes and ears. |
| **Git** | The builder makes a save point on this PC. Arrange a [separate backup](guide/GIT_AND_GITHUB.md). |

You carry the plan to the builder and bring a short report back to the desk. They don't share
a conversation. If a step looks wrong or you don't understand a request, decline it and ask
what would change, where, and how to undo it.

## The first hour

1. **Choose your trial.** Read the key and door example above. For the rest of these steps use a
   Claude account with Code access. This guide assumes Pro. Check your plan before upgrading.
2. **Get the [Claude desktop app](https://claude.ai/download)** and sign in.
3. **Get the playbook.** Open the [public project](https://github.com/Mr-Mangos-Git/Mangos-playlist-is-real).
   Follow [Planning pack](setup/PLANNING_PACK.md) to download one version. Keep it outside the
   game's folder. You can use the ZIP without connecting a GitHub account.
4. **Make the desk.** In the chat part of Claude choose **Projects → New project**. Name it after
   your trial. If offered a **Project coordinator** switch, turn it off for separate chats.
   **Seeing one conversation with Threads?** Use [section 5 of OPS_MANAGER](OPS_MANAGER.md)
   in place of the rest of steps 4 and 5.
   - Paste the block from section 1 of [OPS_MANAGER](OPS_MANAGER.md) into Project instructions.
     Use a nickname and the first-project line.
   - In **Files** or **Context**, add the [planning pack](setup/PLANNING_PACK.md).
     The builder uses the full download later.
5. **Check the desk.** Start a chat in the Project. Send the version note in the pack and the
   first message in [section 2a](OPS_MANAGER.md). Expect the matching version, the game's goal and
   one small setup step. If the files aren't visible, fix that first.

## From the chat to the game

Ask the desk to guide you through [Windows setup](setup/SETUP_WINDOWS.md), one step at a time.
It will give you the exact text for the builder from the [prompt book](starter/PROMPTS.md).

| Paste into the builder | What to look for before moving on |
|---|---|
| **FOUNDATION** | The right folder, a local save point and named checks with results. No upload. |
| **FOLD** | The design you approved, its version and the first small task agree. |
| **NORMAL START** | A runnable room, proof of what was checked, plus what you must still try. |

Play once with sound and once muted. Try the door without a key, with a key, twice quickly and
again after a restart. Give the builder **PT2** with your observations. Tell the desk what
happened and what you couldn't check.

## Stopping and coming back

- **Planned stop.** Ask for **WRAP** on an ordinary build. Keep the folder name, last saved
  step, pending checks and next prompt. During setup use the FOUNDATION
  progress record in `.playbook-local/setup.md`.
- **Unexpected stop.** Esc interrupts a running turn. Files may be partly changed. Keep both
  copies of any conflicting file. Don't repeat an installation or approve a replacement.
- **Next time.** Open the same folder, tell the desk where you stopped and paste this to the
  builder before new work. Fill in the brackets.

```
I stopped during [step]. Check the folder, setup record, PROGRESS.md if present, local
save points and unsaved changes. Tell me what is complete, what is uncertain and the next
safe step. Do not change anything yet.
```

If setup is unfinished, resume **FOUNDATION** from its record. Otherwise finish or park
the current task before clearing the chat. A fresh conversation can't recover unsaved work.

## Starting another project

Use a fresh Project, the [planning pack](setup/PLANNING_PACK.md) and
[OPS_MANAGER](OPS_MANAGER.md). Paste its section 1 with the returning-user line, then
send section 2b with the version note. Follow section 5 if you have a coordinator.
Recheck the required tools in Windows setup B. Start at C2.
Check the new folder and any editor connection again, even on the same PC. Bring over only
lessons you've reviewed and want to use. Sharing them is optional.

## About your Claude Pro allowance

Chats, builds and reviews consume allowance. Check `/usage` in the terminal or the account's
usage display. Save early and run one big job at a time. [Review levels](guide/REVIEW.md) let
small reversible tasks use ordinary checks. Saved progress and network changes need fresh eyes.

## Words you'll see

| Word | Means |
|---|---|
| Prompt | The message you paste into Claude |
| Model and effort | Which Claude you use and how much thinking time you request |
| Milestone | One piece of the game you can check |
| Repo | A project folder with Git history |
| Commit | A local save point for selected changes |
| Push | Send selected Git history to another computer, such as GitHub |
| Skill | Instructions for a particular job |
| Hook | A script that checks certain actions. It can miss things. |
| MCP | A connection that lets Claude use tools such as the editor |
