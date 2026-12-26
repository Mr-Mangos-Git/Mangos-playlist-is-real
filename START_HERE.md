# Start here

**If this is your first vibe-coding project, read this whole page.** If you've done a project with
this playbook before, skip to [Starting another project](#starting-another-project).

You're about to make a game in s&box without writing code yourself. Claude writes the code, and
you direct: what the game is, what it should feel like, and whether it's working. This page gets
you to the point where your own Claude takes over and walks you through the rest, one step at a
time.

## The four things you'll use

| Thing | What it is | What you do there |
|---|---|---|
| **Your operations manager** | A *Project* in the Claude app: a set of chats that share the same instructions and files | Ask "what's next?", send your game ideas, answer its questions, paste back what Claude Code reports |
| **Claude Code** | Claude running on your PC, inside your game's folder | Paste the prompts your operations manager gives you. It writes the code, tests it and saves it |
| **s&box** | The game engine (on Steam). Its editor is where the game runs | Keep it open while Claude Code works; play the game when asked |
| **GitHub** | An online backup of your project (private: only you, and anyone you invite, can see it) | Mostly nothing. Claude saves to it for you |

Your operations manager is also your **design desk**: it keeps the game's design document, plans
the order things get built in, and writes the prompts. Claude Code is the **builder**. They don't
talk to each other directly. You carry messages between them, and the files in your project folder
are their shared memory.

## Six habits that matter most

1. **Ask your operations manager first.** Before doing anything, ask it what to do next. Every
   step it gives you says *where* (which app), *which model and effort*, *exactly what to paste*,
   and *why*.
2. **One step at a time.** Do a step and say how it went (paste what you see) before the next.
3. **Paste prompts exactly** as given. They're written to work with the files in your project.
4. **Start a new thread when it tells you to.** Long chats get slower, cost more and lose focus.
   It will say "Thread context is getting long, start a new thread" and give you the first message
   for the new one.
5. **Game ideas go to the operations manager, not to Claude Code.** Ideas pasted straight into
   Claude Code skip the design document and get forgotten at the next fresh start.
6. **Stopping is always safe.** Press **Esc** in Claude Code to stop it at once. What's written is
   saved, and the next session checks for half-done work first.

## The first hour

You need a Windows PC with Steam, about an hour, and these accounts: **Claude Pro** (paid monthly;
today's price is on https://claude.com/pricing) and **GitHub** (free).

**That hour covers this page only.** Installing the tools, setting up the game's folder and the first
design take several more sittings. The session that sets the project up is a big one, and on Pro it may
have to wait for your allowance to refill.

*How sure:* 🟡 the buttons and names come from the tool makers' own pages (Claude's on Projects: checked
2026-12-24). We have no record yet of a first-timer following this page from start to finish, so say where
it goes wrong ([`REVIEWERS.md`](REVIEWERS.md)).

1. **Claude Pro.** Sign up at claude.ai and upgrade to Pro. *Why: Claude Code needs a paid plan.*
2. **The Claude desktop app.** Download it from claude.ai/download, install it, sign in. *Why: it
   can read and write files on your PC, which the website can't.*
3. **GitHub.** Make an account at github.com. This playbook is public, so you need no invite: open
   `START_HERE.md` at https://github.com/Mr-Mangos-Git/Mangos-playlist-is-real and carry on from there, so its links work.
   *Why: your Claude reads this playbook from GitHub, and your own game gets a private backup there.*
4. **Make your operations manager.** In the Claude desktop app, where you chat (not its **Code** tab):
   **Projects → New project**. Name it after your game (a placeholder name is fine). **If the window
   shows a "Project coordinator" switch, turn it off** before you create the project. *Why: with it
   on, you get Claude's new kind of Project. It works differently from the steps here, and it uses up a
   Pro allowance faster.*

   **Your project looks different?** If it opens as one conversation with a list called **Threads**, it's
   the new kind. Make another one with the switch off, or, if there was no switch, follow
   [`OPS_MANAGER.md`](OPS_MANAGER.md), section 5, instead of the rest of this step and step 5.

   Then do two things in it:
   - Open the project's **instructions** (the "Set project instructions" box, or the edit icon next
     to "Instructions") and paste the block from [`OPS_MANAGER.md`](OPS_MANAGER.md), section 1.
     Put your name where it says `<YOUR NAME>`, and put in the "first project" line.
   - In the project's **Files** (also called project knowledge), press **+ → GitHub**, paste
     `https://github.com/Mr-Mangos-Git/Mangos-playlist-is-real`, tick **everything** in its file picker, then add it. If
     Claude asks you to connect GitHub, do. 🟡 (Claude's GitHub integration help page, checked 2026-12-26;
     pasting the address of a repo that isn't yours isn't tried by us. If it doesn't work, 🔶 download the
     repo with **Code → Download ZIP** on its GitHub page, unzip it, and add the files in `guide/`,
     `setup/` and the front folder, plus `PROMPTS.md`, `GAME_DESIGN.md`, `ROADMAP.md` and
     `docs/NOTES_LOG.md` from `starter/`, and `submissions/TEMPLATE.md`, instead. Files added this way
     don't update themselves: after a change, download the zip again and swap them.)
   *Why: the instructions make Claude act as your operations manager, and the playbook is what it
   knows about doing this well.*
5. **Say hello.** Start a new chat in the project, choose **Opus** as the model, and send the first
   message from [`OPS_MANAGER.md`](OPS_MANAGER.md), section 2a.

From here, your operations manager takes over. It walks you through installing Claude Code and
s&box, making your game's folder, and your first build session ([`setup/SETUP_WINDOWS.md`](setup/SETUP_WINDOWS.md)
is the list it follows).

## Starting another project

For anyone who has already run a project with this playbook. Your tools are installed and you know
the loop, so this is short.

1. **See what's new:** the version is in [`README.md`](README.md), under Status.
2. **A new Claude Project for the new game,** with **Project coordinator** off if the window shows that
   switch (why: step 4 above). If yours is the new kind all the same, do [`OPS_MANAGER.md`](OPS_MANAGER.md)
   section 5 instead of the rest of this step and step 3. Paste the `OPS_MANAGER.md` section 1
   block with the **"done this before"** line, and add this playbook from GitHub (`OPS_MANAGER.md`
   section 4 names one folder you can leave out). If you're
   reusing an older Project, bring the playbook up to date in it first (`OPS_MANAGER.md` section 4,
   "The playbook sync").
3. **Send the first message for returning users** ([`OPS_MANAGER.md`](OPS_MANAGER.md), section 2b).
   Your operations manager quickly checks your tools still work (`setup/SETUP_WINDOWS.md`, B), then
   starts at C2: the new s&box project, the folder link, the FOUNDATION session and the first design.
4. **Bring your lessons:** if your last project's `docs/PLAYBOOK_SUBMISSIONS.md` has playbook-log
   lines, or entries that haven't been sent, send that file first (`submissions/README.md`; if the
   log has lines no retro has checked, run `/game-retro` there before you send). Don't wait for an answer.

The rest of this page is for first-timers.

## About your Claude Pro allowance

Claude Pro gives you an allowance that refills every five hours, plus a weekly cap. Chats and Claude Code
share the same allowance. You *will* hit the limit sometimes, and that's normal: almost nothing is lost (a
helper's unsaved work may need redoing), and you just wait for the reset. Your operations manager plans
around it (it keeps long jobs saving as they go, and tells you when to wrap up). Type `/usage` in Claude
Code to see where you are.

**Reviews use allowance too.** Fresh Claude helpers check work before it counts as done; they catch
what the builder misses. Small changes get only automatic checks. Milestones, saved games and
multiplayer code get a light review: two helpers, one re-check. A full review (up to three rounds,
written record) uses more; it's how this playbook checks itself. Ask for it when a mistake would
cost a lot. For a quick game, tell your builder to set its reviews to quick: milestones are then
reviewed only when you ask ([`guide/REVIEW.md`](guide/REVIEW.md); 🔶, a draft: still being tried).

## Words you'll see

| Word | Means |
|---|---|
| **Thread / chat** | One conversation. A new thread starts fresh but still has the project's instructions and files |
| **Prompt** | The message you send Claude. Your operations manager writes the important ones for you |
| **Milestone** | One step of the game's build plan, built and checked as a whole. Your operations manager splits the game into them |
| **Model** | Which Claude you're talking to. **Opus** is the strongest that Pro includes; **Sonnet** is quicker and lighter on your allowance. If the menu shows **Fable**, leave it: on Pro it costs extra (`guide/MODELS_AND_EFFORT.md` §2) |
| **Effort** | How hard Claude thinks. Higher means more careful but uses more allowance. Set in the app's model menu, or with `/effort` in Claude Code |
| **`/clear`** | Typed into Claude Code: starts a fresh session. Done between tasks |
| **Repo** | A project folder tracked by git, usually with a copy on GitHub |
| **Commit / push** | Commit = a save point. Push = send the save points to GitHub |
| **Skill** | A saved set of instructions Claude Code can follow (for example "how we fix a bug") |
| **Hook** | A small safety check that runs automatically (for example, it blocks commands that could destroy work) |
| **MCP** | A plug that lets Claude talk to another program, such as the s&box editor |
