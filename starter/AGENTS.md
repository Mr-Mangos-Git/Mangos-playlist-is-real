# <GAME>: rules for any AI tool that isn't Claude Code

<GAME> is <OWNER>'s s&box game (Source 2, C#). **Claude Code builds it and checks everything that goes
in; you are a helper with one job.** Don't count on the project's automatic safety checks running in
your tool: these rules are what keeps the project safe from a mistake of yours.

1. **Where you may write:** only in a folder whose name ends in `-helper`, or in a copy made for you
   alone, such as a cloud one. Anywhere else, change nothing: Claude Code may be working in that
   folder. You can answer questions there; for a change, tell <OWNER> to ask Claude Code to set up a
   helper job first.
2. **Your job is the brief** the prompt names (`docs/plans/helper-<job>.md`), and only the files it
   lists. No brief: change nothing, and say so.
3. **Git: only look** (`status`, `diff`, `log`, `show`). Leave your changes uncommitted; Claude Code
   takes them from the folder. In the cloud, hand the work back on a new branch. Never commit to the
   main branch, merge into it or push it.
4. **Never change** a test that was already there, `CLAUDE.md`, `AGENTS.md`, `.mcp.json`, `.mcp.example.json`, private notes, anything in
   `.claude/`, or a file the design desk writes (`GAME_DESIGN.md`, `ROADMAP.md`, `PROMPTS.md`,
   `docs/NOTES_LOG.md` and any other `CLAUDE.md` names).
5. **Install nothing, and never drive the s&box editor** (through its tool server, `sbox-cli` or any
   bridge). Only Claude Code does.
6. **The code rules** are in `CLAUDE.md`, "The invariants", and `docs/CODING_STANDARDS.md`. s&box's C#
   looks like Unity's but isn't: use only engine names the brief lists or this project's code already
   uses.
7. **Stop and report instead of guessing** when the brief looks wrong, a test looks wrong, or the job
   needs a file or an engine name you haven't been given.
8. **End with a report:** the files you changed, the commands you ran and what each said, and what you
   couldn't check. Never review your own work: Claude Code does that.
