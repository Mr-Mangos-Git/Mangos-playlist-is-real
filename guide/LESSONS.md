# Lessons

Dated, newest first. One line or two each, plus the project it came from. A lesson that turns into a
rule moves into `PRINCIPLES.md`, `WORKFLOW.md` or a guide file and stays here as history.

## December 2026

- 2026-12-26, a real project (SIEGE): conversations were limited to 200K to save. Up to half of that was
  full before any work began, and on paper 400K would have cost about a third less (`CLAUDE_CODE.md` §7).
  **Measure what's loaded at the start before you make the window smaller.**
- 2026-12-26, a real project (SIEGE): its own usage log looked up a model's price by the start of the
  name. A new model had no line, silently got an older one's price, and the log was wrong by more than a
  quarter. **A price list matches the exact name, and shows a model it doesn't know as "not priced".**
- 2026-12-23, a real project (SIEGE): its safety hook had passed its own checks for a month, and still
  missed a dangerous command written another way: split over two lines, after `timeout 60`, inside
  `$(…)`. What fixed it, in this order: a self-test that tries every way of writing a command with
  every kind of danger, then a reader that goes through the line as the shell does, then the old and the
  new one compared on thousands of commands: its real past ones, and made-up ones, which showed 43 that
  the new reader had lost. **A check that reads text is tested on every way
  of writing the same thing, not on one example each.**
- 2026-12-18, a real project (SIEGE): the s&box library's first real use. Read before planning a
  milestone, it stopped two wrong starts, by its builder's account (a file API the sandbox bans; the
  editor's old HTTP server).
- 2026-12-10 (playbook, the owner's earlier workflow): a July-August workflow, written with AI before any
  real project, grew to about 160 KB. Some of its checks couldn't work (a session-start freeze that
  can't block, a checksum the agent could recompute), and its tool facts and both its code samples
  were out of date within four months. **A rule earns its place by catching a failure a real project
  had;** what lasts is what a machine checks.
- 2026-12-10 (playbook, outside review 3, third pass): SIEGE's tests, made general for the starter,
  kept SIEGE's habits. The prefab check looked only in `prefabs/` and `scenes/`, the gate check read
  `[ConCmd]` only when written first, and the prefab check leaned on an asset rule the starter hadn't
  made a test yet. A run against a project written with other habits found all three. **A check made
  general from one project gets tested on code that project would never write.**
- 2026-12-10 (playbook, outside review 3): a trap in the general guide came from one
  project's own setting. Written in without that condition, it was wrong for a project on s&box's defaults.
  **A trap that comes from a project's own setting names the setting.**
- 2026-12-09 (SIEGE): SIEGE was set up after s&box had replaced its editor connection (26.10.13), but
  s&box's docs page and the community bridge both still gave the old address. It refused, SIEGE's
  notes concluded the editor had no connection, and for a month SIEGE used the bridge's older route.
  A check against s&box's update notes found `sbox-cli`, which worked first time. **A tool that won't
  connect isn't proof a feature is gone; for a fast-changing tool, the update notes beat the docs
  page.**
- 2026-12-08 (playbook, outside review 1): SIEGE's notes said tests that start the engine were "not
  set up"; when the playbook was written, that became "can't be unit-tested". An outside review caught
  it against s&box's docs. **When a limit goes into the guide, keep the reason it holds, and check it
  against the docs.**
- 2026-12-04 (SIEGE): When the person works away from the PC, **GitHub becomes the main copy**: the
  desk pushes its files there from the cloud, and the builder syncs the PC from GitHub at its next
  start, keeping any PC-only edits and listing them.
- 2026-12-04 (SIEGE): The owner asked the desk to **always push back** where an idea hits a technical
  limit, because a director who doesn't read code can't see it coming. The desk now says so plainly, with
  numbers, and suggests what would work (`PRINCIPLES.md` 21).
- 2026-12-03 (SIEGE): **Measure the technical limits before fitting the design to them.**
- 2026-12-02 (SIEGE): **Check another model's draft against the real project.** A proposal from
  another model used numbers far from the game's own; reading the game's own tuning files caught it.

## November 2026

- 2026-11-28 (SIEGE): The usage log showed Opus re-reading 150K to 320K tokens on every request in long
  sessions. Smaller contexts (`/clear` between tasks) cost less per step (earlier compaction didn't pay
  there, on paper: 2026-12-26, above); after a break of over an hour, a fresh session is cheaper than
  reopening the old one.
- 2026-11-27 (SIEGE): A second model (Codex) as a helper works when it's routed by exposure: pure C#
  and tools first, engine-facing code later, the riskiest code never; it never reviews its own
  work. Both models drifted to Unity habits, which is why the Unity-names test exists.
- 2026-11-27 (SIEGE): Two desk threads folding design changes in parallel both used the same version
  number. **One fold at a time,** and each fold checks the current version in the folder first.
- 2026-11-26 (SIEGE): A builder session died on the usage limit after `PROGRESS.md` had already marked
  its milestone done. **Check "done" against the commits and the review,** not the progress file.
- 2026-11-25 (SIEGE): A draft prompt that asked for three jobs at once worked far better split into three prompts, run in order.
- 2026-11-24 (SIEGE): An **intent review** of 83 answers against the folded design found two places
  where the design drifted from what the owner meant. A fresh thread reviewing the last fold catches
  what the folding thread misses.
- 2026-11-22 (SIEGE): The owner's notes are **logged word for word** before they're folded, so a
  later review can compare the design against what was actually said.
- 2026-11-21 (SIEGE, research batches 3 and 4): The best-known experts' skill packs mostly agreed
  with Anthropic's own advice. What was worth taking was three small ideas several of them shared,
  not anyone's whole method.
- 2026-11-21 (SIEGE): A repo's name can oversell it: "andrej-karpathy-skills" wasn't written by
  Karpathy. Check who actually wrote a source, not just its title.
- 2026-11-20 (SIEGE, research batch 2): Of about 80 links on "best practices", nearly all the new,
  true advice came from Claude Code's own docs. Read the tool maker's docs first, then judge outside
  sources against them.
- 2026-11-20 (SIEGE): A chatbot's list of links had five wrong or misleading claims in about 80
  entries. Check every claim against the source before it becomes a rule.
- 2026-11-20 (SIEGE): Claude Code keeps hidden notes per project and deletes its session logs after
  30 days, both by default. A project whose files are its memory, and whose retros read the logs,
  changes both settings on day one (`WORKFLOW.md` §11).
- 2026-11-19 (SIEGE): Name the builder's word list so it can't clash with a feature of the product
  (a game may have a "Glossary" of its own, so the builder's list is `docs/TERMS.md`).
- 2026-11-19 (SIEGE): Give project skills a prefix (`siege-review`), because Claude Code ships
  built-in commands with common names.
- 2026-11-19 (SIEGE): One shared editor or test bridge means one builder at a time. Parallel agents
  and worktrees don't help a project tested through a single desktop app.
- 2026-11-19 (SIEGE): Adapt outside skills as your own copies rather than installing a plugin that
  updates itself.
- 2026-11-19 (SIEGE): The safety hook must read a command line the way a shell does. Early versions
  matched plain text: they blocked a harmless search and let a force-push through when a quoted path
  contained a space.
- 2026-11-14 (SIEGE): Plan mode can't write files, so a long job in plan mode loses everything when
  the usage limit cuts it off. Big jobs run outside plan mode and save after every step.
- 2026-11-14 (SIEGE): Helpers (sub-agents) cut off mid-work lose their unsaved work. Use at most one
  at a time on long jobs, and have each save its part.
- 2026-11-13 (SIEGE): When one model hands over to another, everything the next one needs must be in
  files (rules, state, design), never only in a conversation.
- 2026-11-13 (SIEGE): The builder can only test through tools (console commands, logs, screenshots).
  Give it dev commands for everything, and keep the person for real keys, real mouse and feel.
