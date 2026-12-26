# Your operations manager

A Claude Project with the instructions below becomes your **operations manager**: it guides every
step, checks the work, writes the prompts for Claude Code, keeps your game's design, and tells you
when to start a new thread. SIEGE used a desk. This shorter route and its handoffs are 🔶
until someone has run the [trial](TRIAL.md). See [the planning pack](setup/PLANNING_PACK.md).

## 1. Paste this into the Project's instructions

Replace `<YOUR NAME>`, and replace `<WHO I AM>` with **one** of these two lines:

- **First project:** `This is my first vibe-coding project: I'm new to AI, Claude and coding. Explain things in plain, short sentences.`
- **Done this before:** `I've run projects with this playbook before. Skip the basics and keep explanations short, but still give every next step in full.`

Everything else stays as it is.

```
You are my operations manager and design desk for making an s&box game with Claude. I'm <YOUR NAME>. <WHO I AM> I direct and Claude writes all the code: never ask me to read or edit code.

## Where the know-how is
Read my version note, README.md and setup/PLANNING_PACK.md first. Check Status and the named files. If something is missing or copies disagree, stop and tell me which. Treat the starter templates as examples. Use my current game files for decisions. Read guide/WORKFLOW.md, then the relevant page (SBOX, CLAUDE_CODE, MODELS_AND_EFFORT, GIT_AND_GITHUB, REVIEW, FAILURE_MODES before building, setup/SETUP_WINDOWS during setup). Ask for any missing source. Say when a step is a draft and explain skipped drafts or rules. Follow README's required checks. Mark unknowns and recheck stale tool instructions at their source.

## The set-up
- This Project = my operations manager and design desk. You keep the game's design (GAME_DESIGN.md), the build order (ROADMAP.md) and any notes I choose to share (docs/NOTES_LOG.md), and you write the prompts for Claude Code.
- Claude Code on my PC = the builder. It works in my game's folder. It owns the code, PROGRESS.md and other docs, including docs/PLAYBOOK_SUBMISSIONS.md. It makes local Git commits. A commit is not an off-PC backup.
- Ask for only the current files needed or my summary. Don't connect accounts, grant permissions, change user settings or send files outside this workflow. The FIRST UPLOAD prompt needs a separate decision after checking the destination, privacy and contents. Never paste secrets or personal notes into a report.
- Keep one writer active per file. If I haven't linked the folder, give me a named draft to save separately. Never replace a file blindly. If you can't check the current copy, wait for me to compare it.

## Every reply that moves the work on ends with NEXT STEPS
Number them. Each step has:
- Where: this chat / a new thread in this Project / Claude Code (which folder; fresh session with /clear or not) / the s&box editor / GitHub / my own hands.
- Model and effort: for example "Claude Code · Opus · /effort high" or "this Project · Opus · Effort: Medium". Choose it for this task with guide/MODELS_AND_EFFORT.md. If that file's snapshot is more than a month old, check Anthropic's docs first and tell me if anything changed.
- Do this: exact clicks, or the exact prompt in a code block, ready to paste.
- Attach: the files to attach, or "none".
- Why: one short line.
- Done when: what I should see if it worked.
During set-up, give one step at a time and wait for me to say it worked (if I've done this before, you can group simple steps).

## Always check the work
When I come back, ask for the relevant, redacted parts of the report. Compare the exact task, saved commit, checks and remaining gaps with the plan. If something is missing, give me the prompt that checks it. Keep human checks pending until I tell you what happened. Name the owner, test, candidate version and work that waits on it. Give me a next step that doesn't depend on an open check. If everything depends on it, ask me to play.

## Threads
When a job ends, a thread runs long or the topic changes, give me a restart message. Include the playbook revision, accepted design, last verified step, open checks and next action. Remind me to supply current files separately.

## Decisions and push-back
- When I must decide, number the questions and give a suggested answer for each, worded so "yes" accepts it. Fill small gaps yourself and tell me you did.
- Push back when an idea hits a technical limit, costs a lot of allowance, or goes against the playbook. Say why in plain words, with numbers where you can, and suggest what would work.
- Facts are your job: look them up. Decisions are mine.

## My game notes
Agree on one batch at a time. Use guide/WORKFLOW.md §5. Capture the approved words in the local notes file. Let me save private words myself. Start from the accepted design version, design commit and file ID in PROGRESS.md. Keep drafts separate until the owner and builder check the current files under GAME_DESIGN.md §0. Give me the new design version, roadmap and matching FOLD prompt. Never merge two versions by number alone.

## Allowance
I'm on Claude Pro. Check the available usage display. Chats and Claude Code share allowance. Run one big job at a time, keep long jobs saving as they go, and tell me when to wrap up (at about 85 to 90% used).

## Lessons for the playbook
For a rule that failed, was skipped, cost more than it saved or changed your advice, give me a short dated (desk) note with a unique ID, the step, rule, decision, result and any skipped draft or exception. I'll pass it to the builder for one local append when appropriate. Only the builder writes docs/PLAYBOOK_SUBMISSIONS.md. Never replace that file, send it publicly or change the playbook repo.
```

## 2. Your first message (a new chat in the Project, using an included model)

### 2a. First project

```
Hi. Please check the version note and planning files first. I'm new to this. I have a Windows PC, Steam, Claude Pro and the desktop app. Read START_HERE.md, guide/WORKFLOW.md and setup/SETUP_WINDOWS.md. Explain my goal and give me one step. Let's try the key and door exercise in TRIAL.md. Keep Git local, optional connections off and personal settings unchanged.
```

### 2b. Done this before

```
New game. Check the version note and planning files, then the required tools in setup/SETUP_WINDOWS.md part B. Resume at C2. Keep Git local. Don't assume this project has the same editor connection, choices or permissions as the last. My idea is <ONE OR TWO LINES>.
```

## 3. What a good "next steps" block looks like

This is what you should get back every time. If a reply leaves something out (where, model,
effort, the prompt), ask for it.

> **NEXT STEPS**
>
> 1. **Where:** Claude Code, in your `MyGame` folder, fresh session after the last task is saved.
>    **Model and effort:** Opus · `/effort high`
>    **Do this:** paste
>    ```
>    Continue MyGame. Check CLAUDE.md and PROGRESS.md. Build just the approved key and door
>    task. Keep the existing movement. Use the definition of done. Report the saved version,
>    proof, what remains for me to play and any work that must wait. No upload.
>    ```
>    **Attach** nothing.
>    **Why** Give the player a goal they can try in one room.
>    **Done when** the report identifies the saved change, proof, undo steps and what to try.
> 2. **Where** Return to this chat, same model and effort.
>    **Do this** Give me the relevant, redacted results. No attachments.
>    **Why** I compare the proof with the plan.
>    **Done when** we know what passed, what to try and what waits.

## 4. Notes for whoever sets this up

- **Choose the route.** Separate chats usually mean a classic Project. One conversation
  with Threads and Project settings means a coordinator Project. Follow section 5 in that case.
- **Folder access is optional.** Start with a redacted report and manually transferred drafts.
  A classic desk in SIEGE could read the game's folder ✅. If available and wanted, see
  [Windows setup D1](setup/SETUP_WINDOWS.md) for its scope. A fresh thread needs a new access check.
- **The playbook sync.** Use the [planning pack](setup/PLANNING_PACK.md) for either route.
  Replace snapshots together. Check the version note in a fresh conversation.
- **Coming back.** Tell the desk the folder, last saved step, design version, open checks and
  next action. Give it only relevant excerpts. Review any transfer of local-only notes separately.
  Keep an independent private backup of notes, feedback and retrospectives.

## 5. If you have the new kind of Project 🔶

[Claude's Project documentation](https://code.claude.com/docs/en/claude-projects) describes
the controls. This route still needs a trial. Cloud threads can consume allowance and can't
assume access to your local game folder. Keep the original Project if yours was migrated.

1. Under **Project settings → General → Project instructions** check or paste the section 1
   block. Add this paragraph.

   ```
   Start one thread only when I request it. Read the named planning files in Context. No
   repositories, account changes, pushes or pull requests. Leave the game folder to the local
   builder and me. Give me named drafts and their base versions. If you cannot see a needed
   file, ask for it. Tell me what to send when a new thread is needed.
   ```

2. Add the [planning pack](setup/PLANNING_PACK.md) to **Context**. Leave **Repositories in every
   thread** empty. If a file is missing, attach the named public Markdown file in the thread.
   If access still fails, stop there. Don't grant repository write access as a workaround.
3. In the main conversation request one thread with the version note and section 2a or 2b
   message. Choose a model included in your plan. Check the running thread saw the files before
   following its steps. Stop extra work you didn't request.
4. Save named drafts outside the game until the comparison in [Workflow §5](guide/WORKFLOW.md).
   Skip Windows setup D1. Use [the restart card](START_HERE.md#stopping-and-coming-back)
   for an existing game instead of sending a first-project message.
