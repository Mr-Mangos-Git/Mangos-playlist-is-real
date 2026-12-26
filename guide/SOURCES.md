# Sources

This is a selective index. Older entries below cover releases through v0.20. Newer guide
pages carry their own references. The owner's evidence notes and outside reviews aren't in
this public copy. Missing or stale source dates need checking before use.

## Local setup and recovery, 2026-12-26

The following primary sources support individual product behaviours. The revised sequence
is a draft. See [the limits of the evidence](../starter/docs/EVIDENCE.md) and
[the first-user trial](../TRIAL.md). Record the playbook commit with each result.

- [Claude Projects](https://code.claude.com/docs/en/claude-projects) and
  [classic GitHub integration](https://support.claude.com/en/articles/10167454-use-the-github-integration)
  describe repository access, Context files and manual updates.
- [Windows installation](https://code.claude.com/docs/en/setup),
  [terminal permission modes](https://code.claude.com/docs/en/permission-modes) and
  [desktop controls](https://code.claude.com/docs/en/desktop) explain the two builder routes.
- [Local MCP scope](https://code.claude.com/docs/en/mcp#local-scope),
  [settings](https://code.claude.com/docs/en/settings-reference#cleanupperioddays) and
  [memory files](https://code.claude.com/docs/en/memory#when-claude-reads-agents-md)
  explain which choices can affect multiple projects.
- Git documents [stash](https://git-scm.com/docs/git-stash),
  [push](https://git-scm.com/docs/git-push) and [pull](https://git-scm.com/docs/git-pull).
  Upload approval and recovery checks are project recommendations.

## Checked for v0.20 (2026-12-11)

The s&box library's topics 3 to 6 (P4).

- **Facepunch's engine** at release tag `26.12.08a` (`8b0cf37`; still the latest on 2026-12-11):
  `engine/Sandbox.Engine/Scene` (components, GameObjects, the tick order, cloning, destroying,
  networking: `Component.Network.cs`, `NetworkObject*.cs`, `Rpc*.cs`, `GameObject.Network.cs`,
  `SceneNetworkSystem.cs`), `Systems/Networking` (lobbies, host migration), `Sandbox.Compiling` (the
  allow-list and its test corpus), `Sandbox.Generator`, `Sandbox.CodeUpgrader` (the `SBOX`/`SB3`
  warnings), `Systems/Threads/TaskSource.cs`, `Sandbox.AppSystem/TestAppSystem.cs`, the editor's tool
  code (`game/addons/tools/Code/Mcp`), the engine's own tests, and Facepunch's Sandbox game
  (`game/addons/sandbox/Code`). Each claim was checked against a quote from
  these files.
- **s&box docs** at `6f01c18` (9 Dec): `scene/`, `networking/`, `code/` (code basics, advanced topics,
  scripting, libraries), `scene/components/async`, `platform/menu-scene`, `physics/triggers`.
- **The live tool list** of a 26.12.08a editor (2026-12-09) and
  Facepunch's shipped `sbox-cli` skill as installed.

## Checked for v0.16 (2026-12-10)

The s&box library's skeleton and first two topics (P3), a test session's results, and the owner's
earlier workflow.

- **Facepunch's engine** at release tag `26.12.08a` (`8b0cf37`; still the latest on 2026-12-10): the
  editor tool code (`engine/Sandbox.Engine/Systems/Mcp`: only eight tools carry `McpListed`, so only
  they are listed to a client), `engine/Launcher/SboxCli` (connecting, `--new`, `--templates`, skills),
  `game/templates`, `Sandbox.SolutionGenerator/Templates/Project.cs` (`net11.0`, C# 15), the project
  settings pages (`game/addons/tools/Code/Editor/ProjectSettings`), `NetworkingSettings`,
  `ProjectAISettings`, the `PlayerController` modes.
- **s&box docs** at `6f01c18` (9 Dec): `editor/mcp-server`, `getting-started/` (project types,
  first project, publishing, monetization, system requirements), `scene/scenes/system-scenes`,
  `scene/scenes/loading`, `code/advanced-topics/unit-tests`.
- **A test session in the s&box editor** (2026-12-09, s&box 26.12.08a, Steam build 27246275):
  the live tool list with schemas (144 tools), the installed `sbox-cli` skill, the templates
  `sbox-cli --templates` gives, a project made by `sbox-cli --new`, what `install_package` does.
- **Microsoft**, ".NET 11.0" download page (GA 10 Nov 2026), for the SDK step.
- **Anthropic**, Claude Code docs, "Hooks reference" (`SessionStart` can't block; `PreToolUse` exit 2
  blocks; MCP tools match as `mcp__<server>__<tool>`), read 2026-12-10.
- **Facepunch's news posts** for the library's `whats-new.md`; each line says whether the engine at the tag confirms it.
- **Where the ideas came from, not evidence:** the owner's July-August 2026 workflow.

## Checked for v0.15 (2026-12-10)

A fresh review of outside review 3 and of the first two passes. Every fact they used held.

- **s&box docs** (Facepunch/sbox-docs, still at `6f01c18`): `networking/host-migration` (what
  survives; timers are state; `OnBecameHost`; warnings `SB3002` to `SB3006` in Visual Studio and
  Rider, off with Destroy Lobby), `scene/components/component-methods` ("OnFixedUpdate"),
  `assets/resources/custom-assets` (`GameResource`), `ui/localization` (tokens, `Language.GetPhrase`),
  `gameplay/input/glyphs` (players rebind actions); re-read for v0.13 and v0.14's facts:
  `networking/testing-multiplayer`, `getting-started/publishing`, `exporting/index`,
  `assets/file-system` (properties only "unless directed not to"), `physics/tracing`,
  `code/code-basics/console-variables`, `gameplay/input/raw-input`.
- **SIEGE's own tests**: `AssetPathsLiveInGameAssets`, `ColourValuesLiveInGameAssets` and others,
  made general for the starter.
  The starter's tests run against a new, a good, a bad and two engine-free projects with a stand-in for
  MSTest (.NET 8; NuGet wasn't reachable).
- **Anthropic:** "Skill authoring best practices" (platform.claude.com, "Test with all models you plan
  to use"); Claude Code docs, best practices ("What you can stop doing"; a worktree lacks gitignored
  files), read 2026-12-10.
- **Microsoft, Xbox Accessibility Guidelines** v3.2: 23 guidelines, the numbers v0.14 uses.
- **Matt Pocock, `tdd` skill** ("Rules of the loop": red before green; `mattpocock/skills` `1fffdf0`)
  and **abagames, `implementing-gameplay-invariants`** ("four of nine" fixed bugs; `23cc976`).
- **Where the v0.15 ideas came from, not evidence:** the third pass over outside review 3.

## Checked for v0.14 (2026-12-10)

The second pass over outside review 3, each idea followed up on its own pages.

- **s&box docs** (Facepunch/sbox-docs at `6f01c18`): `physics/tracing` (`DebugOverlay.Trace`),
  `code/code-basics/console-variables` (`[ConCmd]`, `[ConVar]` and their flags),
  `gameplay/input/raw-input` (raw keys can't be rebound; the key names) and
  `code/code-basics/cheat-sheet`; the API page `Sandbox.DebugOverlaySystem` as text (Line, Box,
  Sphere, Text, Trace and more); the editor tools `camera_screenshot`, `ui_screenshot` and
  `console_command` in our engine map.
- **SIEGE's own tests**:
  `PrefabAndScenePathsInGameAssetsExist` and `DevCommandsStartWithTheGate`, made general for the
  starter and run against a new, a good and a bad project with a stand-in for MSTest (.NET 8;
  NuGet wasn't reachable).
- **Microsoft, Xbox Accessibility Guidelines** v3.2 (docs.xbox.com): the index and XAG 117.
- **Robert Nystrom, *Game Programming Patterns*, "State"** (gameprogrammingpatterns.com; the fetch
  service's copy of 2026-12-09).
- **Skill packs read for single ideas**, at their latest commits: Lauren Tan's pstack `blast-radius`
  (cursor/plugins `1d1b72a`), abagames' `implementing-gameplay-invariants`
  (agentic-gamedev-skills `23cc976`), ECC's `save-session` (`4adeee6`).
- **Anthropic, "Prompting best practices"**, "Workflows across multiple context windows": progress
  notes and git as state (it doesn't mention recording failed attempts).
- **Where the v0.14 ideas came from, not evidence:** the second pass over outside review 3.

## Checked for v0.13 (2026-12-10)

Outside review 3, a workflow proposal and research brief for s&box with Claude Code (9 December),
checked against the tool makers' own pages.

- **Facepunch/sbox-docs at commit `6f01c18`** (2026-12-09, newer than v0.12's `a81e134`):
  `editor/mcp-server` (matches the playbook on every point it uses), `getting-started/publishing`
  (assets loaded from code), `assets/file-system` (JSON keeps properties only), `exporting/index`
  (standalone: Valve's approval, Facepunch's licence, replace Human and Citizen),
  `networking/host-migration` and `networking/testing-multiplayer` (host migration on by default;
  `net_local_port`), `code/advanced-topics/unit-tests`, `scene/scenes/loading` (updated
  2026-12-09), `gameplay/input`, `networking/ownership`.
- **Claude Code docs:** `best-practices` ("Give Claude a check to run"; a worktree lacks gitignored
  files), `checkpointing` ("Limitations"), `mcp` (tool availability, scopes).
- **Valve, Steamworks:** "Content Survey" §3 (AI-made content that ships and players consume;
  efficiency tools not its focus; safeguards for content made while the game runs) and "Testing
  Updates" (build branches).
- **Git docs:** `git-bisect` (exit codes, skip, log, reset).
- **Penny Kyburz**, "Conducting Playtesting", COMP3540/6540 Game Development lecture (smcclab.au).
- **Matt Pocock, `tdd` skill** ("Red before green"; read through the fetch service's copy of
  2026-10-25) and **Addy Osmani, `debugging-and-error-recovery`**, at the commit the document cites
  (for a flaky failure it says to note the conditions, not to count failures).
- **Where the v0.13 ideas came from, not evidence:** outside review 3.

## Checked for v0.12 (2026-12-09)

The s&box library's test tasks and baseline.

- **Facepunch/sbox-public at release tag `26.12.08a`** (still the latest): engine code, the shipped
  skills, the tool declarations, the templates and the Sandbox game, read for the eval answer key;
  every type and tool name in the baseline answers checked by script against it.
- **Facepunch/sbox-docs** (commit `a81e134`, still the latest): the pages for each task.

## Checked for v0.10 (2026-12-09)

Checks on the s&box library plan.

- **s&box news, read through the PC's browser:** every post from 8 July to 8 December 2026 (section
  headings; short summaries for the five posts since October) and `sbox.game/roadmap`.
- **Facepunch/sbox-public release tags** (`git ls-remote --tags`): 51 tags named `YY.MM.DD`; the latest,
  `26.12.08a`, is commit `8b0cf37`.
- **Anthropic:** "Skill authoring best practices" (platform.claude.com) and "Skills" (code.claude.com).
- **A fresh review** of the plan by a separate agent.

## Checked for v0.9 (2026-12-09)

The inventory for the s&box library.

- **Facepunch/sbox-docs** (CC-BY-4.0, commit `a81e134` of 2026-11-25): all 284 pages, mapped.
- **Facepunch/sbox-public** (MIT, commit `8b0cf37` of 2026-12-08): the shipped skills, every editor
  tool (144 in 15 toolsets), the addons (Sandbox's own `LICENSE` and `THIRD_PARTY_NOTICES`), templates,
  the licence notes. **Facepunch/sandbox** is no longer reachable; **Facepunch/sbox-skills**, named in
  the engine's tool README, wasn't found.
- **Facepunch/sbox-hc1** (no licence file, commit `865c53c` of 2025-11-28).
- **sbox.game, read through the PC's browser:** Facepunch's packages, source pages, code search,
  learn, forum, Workshop, the news list and the 8 December post, `/api/changes`, `/api/schema`;
  `llms.txt` (a saved copy of 2026-12-08).
- **Leads only:** the community bridge's `SOURCE-REGISTRY.json` (commit `5fc491e`), gavogavogavo/claude-sbox
  (MIT, commit `5cb3a0d`), and a web search for community s&box skills.

## Checked for v0.8 (2026-12-09)

- **s&box's own skill, from the engine's source** (github.com/Facepunch/sbox-public, MIT, commit
  `12c5582` of 2026-12-08): `engine/Launcher/SboxCli/bootstrap/sbox/SKILL.md` (the pointer skill the
  editor installs), `skills/sbox-cli/SKILL.md` and its `references/` (`tools.md`, `project.md`,
  `authoring-tools.md`), and `skills/sbox-publishing/SKILL.md`.
- **s&box docs**, read as text: `editor/mcp-server` (named pipe, no port; `sbox-cli --connect`;
  `[McpTool]` tools; on by default).
- **s&box's API pages as text:** `api.md` (the index), `api/i/components.md`,
  `api/Sandbox.Component.md`, `api/Sandbox.Component/Invoke.md` (a full signature) and
  `api/Sandbox.Citizen.CitizenAnimationHelper.md` (marked Obsolete, with its replacement).
- **s&box's release notes** (a saved copy from 2026-11-16 of `sbox.game/release-notes`): 26.10.13
  (HTTP MCP removed, `sbox-cli` added, the skill shipped, Hammer and `perf_` tools, project agent files
  no longer written), 26.10.27 (network simulation), 26.11.10. The page no longer opens as text
  (2026-12-09), and neither do the news posts.
- **Facepunch/sbox-docs issue #80** (opened 2026-11-02): the MCP page still described the removed HTTP
  server.
- **SIEGE's editor connection check** (2026-12-09):
  `sbox-cli` set up next to the bridge; 415 tools; the testing core run through it; the tool map.
- **The community Claude Bridge:** its `LICENSE` and `NOTICE` (source-available since 2026-07-02;
  earlier versions AGPL-3.0-or-later), its change log (2.3.0 of 2026-09-17 is the latest; the
  file route's retirement postponed in 2.2.0) and its README (still the HTTP address).

## Checked for v0.7 (2026-12-08)

- **s&box's own index for AI tools**, https://sbox.game/llms.txt (every doc page as a `.md` link; adding
  `.md` to a doc address gives the page as text).
- **s&box docs**, read as text: `code/advanced-topics/unit-tests` (the engine start-up is an
  `[AssemblyInitialize]` method); `assets/ready-to-use-assets/citizen-characters` (now "Human
  Characters"); `services/ai` (AI inside a game, paid from the player's credits);
  `getting-started/publishing` (only the "publish referenced assets" option, nothing on keeping an
  upload private); `getting-started/staging-branch`.
- **Microsoft, MSTest lifecycle docs**: an `[AssemblyInitialize]` method runs once, before any test in
  the assembly.
- **Community s&box tools, on their own pages:** LouSputthole/Sbox-Claude and its `docs/AGENT-GUIDE.md`;
  coffeegrind123/claude-sbox-setup; fiedlermarius/sbox-mcp-documentation; HYMMA/csharp-lsp-mcp;
  sbox.cool's "Tools API" wiki page; the VS Code Marketplace pages for Facepunch's "S&box Tools" and
  alexistb2904's "S&box API Tools"; Facepunch/sbox-docs and Facepunch/sbox-public's `AGENTS.md`.
  Some came back as the fetch service's saved copies; their dates are listed in outside review 2.
- **Autoloop**'s GitHub page re-read (a plugin for Claude Code, Codex CLI and opencode).
- **Couldn't be read as text** (drawn by script): the API browser, the "update 26-07-08" news post,
  the Claude Bridge's asset page.
- **Where the v0.7 links came from, not evidence:** outside review 2, a link list.

## Checked for v0.6 (2026-12-08)

- **s&box docs** (sbox.game/dev/doc/…): `code/advanced-topics/unit-tests` (a test project that starts
  the engine, then a test that builds a scene and adds a component); `assets/file-system`
  (`FileSystem.Data`) and `assets/storage-ugc` (saved-game examples); `scene` (scenes are JSON files);
  the API page for `PrefabFile` (a prefab file's root JSON object); `editor/mcp-server` re-read (it
  lists no way to send key presses, pause or step frames).
- **Anthropic, "Prompting best practices"**
  (platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices):
  the sections "Avoid focusing on passing tests and hardcoding" and "Workflows across multiple context
  windows" (don't remove or edit tests to get a pass; say when a test looks wrong).
- **Claude Code docs**: `plugins/code-intelligence` (the `csharp-lsp` plugin and its `csharp-ls`
  binary); `best-practices` re-read, with nothing in conflict.
- **Tools judged for `TURNED_DOWN.md`**, on their own GitHub pages: fobiat/sbox-skill, oraios/serena
  (programming languages page), dhanji/g3, fabioneves/autoloop, cleak/tea-leaves (`AGENTS.md`),
  Unity-Technologies/unity-agent-plugin (`LICENSE.md`).
- **Where the v0.6 ideas came from, not evidence:** outside review 1, "A production workflow for a
  long-lived s&box game" (a proposal by Codex, 2026-12-07).

## Checked for v0.4 (2026-12-08)

- **Claude Code docs** (code.claude.com/docs/en/…): `setup` (Windows install commands, Git for
  Windows, plans that include Claude Code), `model-config` (models, aliases, effort levels and
  defaults, Pro notes), `best-practices` (whole page, including "Change the model and effort", "Keep
  cost and context down", "Steer the session", "Let Claude run without you", "What you can stop
  doing"), `changelog` (2.1.334 to 2.1.339, 1 to 7 Dec 2026).
- **Claude support** (support.claude.com): "Change the model, effort, and thinking settings"
  (8664678); "Use the GitHub integration" (10167454: adding a repo to a Project, syncing, private
  repos); "Using Claude Code with your Pro or Max plan" and "About Claude's Pro plan usage" (shared
  allowance).
- **s&box docs** (sbox.game/dev/doc/…): `getting-started/installation` (game and editor on Steam),
  the first-project page, `editor/mcp-server` (stored copy of 2026-12-06: `sbox-cli.exe --connect`,
  Project Settings → AI); the earlier HTML version of the same page (HTTP on port 7269).
- **s&box docs, more:** `assets/resources/custom-assets` (loading a resource by path with
  `ResourceLibrary.Get<T>`) and `assets/resources/cloud-assets` (`Cloud.Model`).
- **GitHub docs**: "Permission levels for a personal account repository" (collaborators on a
  private personal repo always get write access); "About GitHub's plans" and "Managing protected
  branches" (branch protection on private repos needs a paid plan).
- **SIEGE's own files** (private, read 2026-12-08): its rules, skills, safety hook, settings, tests, prompt book and
  testing notes.

## From v0.3 (checked 2026-11-19 to 2026-11-21)


### Claude Code's own docs (Anthropic, code.claude.com/docs/en/…), checked 2026-11-20

- **best-practices**: what to write down and what not; hooks and deny rules vs written rules; give
  Claude a check to run and ask for evidence; reviews; steering a session; unattended runs; "What
  you can stop doing".
- **memory** ("How Claude remembers your project"): `CLAUDE.md` size and when to add to it;
  `.claude/rules/` with `paths:`; HTML comments; `/doctor prompt-audit`; auto memory; `AGENTS.md`.
- **checkpointing**: what `/rewind` can and can't undo.
- **claude-directory**: the 30-day clean-up of session logs (`cleanupPeriodDays`).
- **skills**: descriptions cost context every turn; user-only skills; size.
- **goal** (`/goal`, checked 2026-11-20): a fresh model checks the end condition after every turn;
  give it a turn cap.

### Anthropic, beyond the docs (checked 2026-11-21)

- **Lydia Hallie** (Claude Code team), "Rethinking Claude Code Best Practices", AI Engineer,
  YouTube, 12 Nov 2026 (https://www.youtube.com/watch?v=vlfCjWuv4es): the "can I take it back?"
  test; deny rules and hooks before auto mode; old prompt habits that now backfire.
- **"How the Claude Code team does code review"**, claude.dev blog, 15 Oct 2026 (Addy Osmani,
  Morgan Westlee Lunt, Qing Wang): reviewers point to file and line; findings checked before
  they're acted on; Important / Nit / Pre-existing; say what the checks would miss.
- **`skill-creator`**, https://github.com/anthropics/skills (Apache 2.0): testing a skill with and
  without it; explain why instead of ALWAYS and NEVER.

### Matt Pocock (checked 2026-11-19)

- **His skills**, https://github.com/mattpocock/skills (MIT licence). The playbook's skills are
  adapted from `code-review`, `diagnosing-bugs`, `retro`, `grilling`, `wayfinder`, `codebase-design`,
  `wait-what` and `handoff`; the standards template borrows from `tdd` and the code-smell list in
  `code-review`. Docs: https://aihero.dev/skills
- **His videos** (YouTube, January–November 2026), numbered as `PRINCIPLES.md` cites them:
  01 Your codebase is NOT ready for AI · 02 How to de-slop a codebase ruined by AI · 03 Ship working
  code while you sleep (the "Ralph" loop) · 07 Red Green Refactor is OP with Claude Code · 08 Never
  run claude /init · 09 How to force Claude Code to use the right CLI (hooks, not `CLAUDE.md`) ·
  10 The 7 phases of AI-driven development · 11 5 Claude Code skills I use every single day ·
  12 Building a REAL feature with Claude Code · 13 Never trust an LLM · 16 New skills: /handoff,
  /prototype, /review · 18 I stopped using /grill-me for coding · 19 Watch me ship a 21,000-line
  feature · 20 /handoff is my new favourite skill · 22 New skills v1.3: /pr, /implement-spec, /retro ·
  23 9 things people get wrong with my /grill-* skills · 25 New skills v1.1: /wayfinder, /to-spec,
  /to-tickets · 26 /wayfinder.
- **"The Home Repo Pattern"**, https://www.aihero.dev/the-home-repo-pattern

### Others (checked 2026-11-20 and 2026-11-21)

- **Birgitta Böckeler** (Thoughtworks), martinfowler.com: "Context Engineering for Coding Agents"
  (5 Feb 2026) and "Harness engineering for coding agent users" (2 Apr 2026): guides and sensors,
  keep context small, don't copy big outside rule sets.
- **ArjanCodes**, "7 Things AI Coding Agents Get Wrong (Because You Let Them)" (YouTube,
  6 Nov 2026): say what the agent must leave alone.
- **Context7**, https://github.com/upstash/context7: current library docs for the agent.
- **Nikolay Petrov** (Intel), "Your SKILL.md Is 70% Stuff the Model Already Knows", AI Engineer,
  YouTube, 11 Nov 2026 (https://www.youtube.com/watch?v=yzx4IuEh_tU): fact skills need exact facts.
- **Skill packs read for single ideas** (checked 2026-11-21, all MIT): Lauren Tan's pstack,
  https://github.com/cursor/plugins/tree/main/pstack (`principle-attack-the-premise`,
  `interrogate`); Jesse Vincent's superpowers, https://github.com/obra/superpowers
  (`systematic-debugging`, `receiving-code-review`); Addy Osmani's agent-skills,
  https://github.com/addyosmani/agent-skills (`doubt-driven-development`).
- Everything else read in batches 2 to 4, and why most of it was dropped: `TURNED_DOWN.md`.

### Books the ideas come from

John Ousterhout, *A Philosophy of Software Design* (deep modules); Eric Evans, *Domain-Driven
Design* (one shared language); Kent Beck, *Extreme Programming Explained* (test first); Martin
Fowler, *Refactoring* (code smells); Hunt and Thomas, *The Pragmatic Programmer* (tracer bullets);
Frederick Brooks, *The Design of Design* (the design tree).
