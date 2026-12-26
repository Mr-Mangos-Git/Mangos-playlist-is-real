# Mango's vibe-coding playbook

> **Here to review it?** Start with [`REVIEWERS.md`](REVIEWERS.md): what this is, what to read for your
> background, and how to send what you think.

How to build software, games first, with Claude when **you direct and Claude writes all the code**.
It comes from building SIEGE, an s&box game made 100% by Claude Code since November 2026 and still in
development, plus four rounds of research checked against the tool makers' own docs.

- **First vibe-coding project?** Read [`START_HERE.md`](START_HERE.md) from the top. It sets up your
  Claude "operations manager", which then walks you through everything else one step at a time.
- **Done this before and starting another project?** Go to
  [`START_HERE.md`, "Starting another project"](START_HERE.md#starting-another-project).

**Status:** v0.68, 2026-12-26. An early release, not a finished book. It holds everything learned so
far. Some of it is tested, some is sourced and some is an educated guess, and each part is labelled
(below).

- **What has been proved:** the ✅ marks come from very few places, mostly one game, SIEGE, and our own small
  test project. There's no record yet of a new game started from the starter files.
- **This is a public copy.** The owner's working notes, evidence files and change log aren't in it, and only
  the owner edits it. Send thoughts through the **Issues** tab: it's public, so say nothing there about a
  game that isn't out.
- **No licence is given yet,** so for now it's here to read, review and try out. Ask the owner (in
  an issue, saying nothing about the game itself) before you publish or sell anything built
  with its files. The parts that come from others keep their own licences and credits:
  [`starter/.claude/skills/CREDITS.md`](starter/.claude/skills/CREDITS.md) (Matt Pocock's skills, MIT) and
  [`the s&box library's CREDITS.md`](starter/.claude/skills/sbox-library/CREDITS.md) (Facepunch's docs,
  CC BY 4.0, and engine code, MIT).

## Try one small feature first

Start with the [key and door exercise](TRIAL.md) and the [planning pack](setup/PLANNING_PACK.md).
Keep the game local while you learn. Sharing, external tools and account changes are separate
choices. The starter now includes an [evidence record](starter/docs/EVIDENCE.md) distinguishing
source checks, local fixtures and work that still needs a real player. Changes to setup, checks,
reviews and recovery in this proposal are drafts. Historical results apply to the old procedures.

Maintainers can [check a release](setup/CHECKS.md) on Windows before trying both editor templates.

## How sure are we? (the labels)

A mark can apply to a whole section. See [the starter guide](starter/README.md) for each
file's history. A more specific label inside a file takes precedence. A local simulation
covers only the cases exercised. Check [the evidence record](starter/docs/EVIDENCE.md) for
what still needs a real project or player.

| Label | Means | What Claude does with it |
|---|---|---|
| ✅ **Tested** | Used in a real project of ours and it worked | Follow it. Don't skip it without telling the person |
| 🟡 **Sourced** | From the tool maker's own docs or a trusted source, not yet tried by us | Follow it, and note how it went |
| 🔶 **Draft** | An educated guess that fits what we know | Try it where it fits, and tell the person it's a draft. It may be skipped, with the reason logged (below) |

**A draft may be skipped, with a reason** 🔶. Never skip an approval, isolation or data
protection check. If one is missing, stop before the affected action. When an optional 🔶
step doesn't fit the task, or would cost more than it could give, Claude may leave it out. It says
which draft and why in its report, and adds a line to the project's playbook log
([`submissions/README.md`](submissions/README.md#the-playbook-log-)).

A ✅ or 🟡 rule that gives a result that makes no sense for the task is different: Claude tells
the person before leaving it out, and logs it, so the rule can be amended here.

**Never left out, either way,** whatever the label beside it:

- anything a test or the safety hook checks (the hook is the starter's script that blocks risky
  commands);
- a step the project's definition of done names (the checklist in the project's `CLAUDE.md`);
- whether a review happens. How a review runs may be a draft; that it runs is not
  ([`guide/REVIEW.md`](guide/REVIEW.md)).

**A label moves on evidence** 🔶: up to ✅ when a real project has used the rule and it held up;
reworded, moved down or cut when real use shows it wrong or not worth its cost. Only the
playbook's owner moves one. The bars are in
[`submissions/README.md`, "How a label moves"](submissions/README.md#how-a-label-moves-).

Watch for: drafts that are skipped every time, so nothing is ever tried.
*Source: the owner's decision, 2026-12-21: when a rule gives a result that makes no sense, the rule gets
amended. Untried. Last checked 2026-12-22.*

The s&box library (`starter/.claude/skills/sbox-library/`) uses the same three marks for something
else: how sure an engine fact is. Its `SKILL.md` says what to do with each.

**Recheck dates.** The AI scene changes every few months. Recheck a rule against its source when
its "last checked" date is more than about **three months** old, and recheck anything about
models, plans, prices or install steps when it's more than about **one month** old.

## What's in it

| Path | What it is | Who reads it |
|---|---|---|
| `REVIEWERS.md` | For reviewers: what to read and what to ask yourself | Anyone reviewing it |
| `START_HERE.md` | Plain-words start for a newcomer: what's what, and the first hour | The person |
| `OPS_MANAGER.md` | The instructions that turn a Claude Project into your operations manager | The person (pastes it), then their Claude |
| `guide/WORKFLOW.md` | How a project runs day to day: who does what, threads, sessions, checking work | Claude, every time it advises |
| `guide/REVIEW.md` | How much checking a change gets before it counts as done: automatic checks only, a light review or a full one, and when a second model reads the work (🔶) | Claude, before it calls work done |
| `guide/PRINCIPLES.md` | The rules, each with its reason, label, source and date | Claude |
| `guide/FAILURE_MODES.md` | What goes wrong when AI codes (wrong target, regressions, duplicate systems, spaghetti, Unity habits) and the fixes | Claude, before planning work |
| `guide/SBOX.md` | s&box for the desk and the person: AI tools, s&box vs Unity, what each check is for, the traps that change a plan. Engine detail is in the s&box library | Claude, for any s&box work |
| `guide/CLAUDE_CODE.md` | Driving Claude Code: modes, commands, settings, undo, usage limits | Claude, when writing steps for the person |
| `guide/MODELS_AND_EFFORT.md` | How to pick the model and effort for a task, plus today's snapshot | Claude, whenever it gives a next step |
| `guide/GIT_AND_GITHUB.md` | Save points, backups, GitHub | Claude |
| `guide/LESSONS.md` | Dated lessons from real projects | Claude, when a situation looks familiar |
| `guide/NOT_YET_COVERED.md` | Blender, art, audio and more: starting points only | Claude, when work goes there |
| `guide/TURNED_DOWN.md` | Tools and ideas already judged and not adopted | Claude, before adopting anything new |
| `guide/SOURCES.md` | Where the ideas come from | Anyone checking a rule |
| `setup/SETUP_WINDOWS.md` | Every install and account step, in order, for Windows | The ops manager, walking the person through it |
| `starter/` | The files a new s&box game starts with: builder rules, templates, skills (including the s&box library, `sbox-library`, being built topic by topic), safety hook, tests | Copied into each new project |
| `submissions/` | How lessons from other projects get proposed, vetted and added; the playbook log (🔶), which shows which rules earn their keep in a real project | Everyone |
| `CLAUDE.md` | Rules for Claude when it reads this repo | Claude |

## The idea in one picture

```
 You ──ideas, decisions, play-testing──▶ Design desk (a Claude Project chat)
  ▲                                         │ writes the design, the plan, the prompts
  │                                         ▼
  └──report: what changed, proof, ◀── Builder (Claude Code on your PC)
     how to undo, what to try             writes and tests the code, commits to git
                                            │
                     the project folder + its private GitHub repo = the shared memory
```

Each new project starts from this repo and adapts it. When a project learns something, the lesson
comes back here through `submissions/`, so the next project starts smarter.
