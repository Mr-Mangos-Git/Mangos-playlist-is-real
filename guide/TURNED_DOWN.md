# Turned down

Tools, frameworks and ideas already judged and not adopted, so a new batch of links can be checked
against this list instead of being judged again. Each line: what it is, why not, and what would
change the answer. Claude reads this only when judging something new, not every session.

Judged for SIEGE (an s&box game in C#, one builder, a director who doesn't read code). For a
different kind of project, the "look again if" column may already be true.

These are judgements, not facts: each is as of its date. A project that finds a "look again if"
condition has come true sends a submission (`submissions/`).

| What | Why not | Look again if | Judged |
|---|---|---|---|
| **GitHub Spec Kit** (spec → plan → tasks framework) | Does the design desk's job with more files and a Python install; built around Copilot and web apps | A project has no design desk | 2026-11-20 |
| **OpenSpec** (a folder per change, archived when done) | Same job as the design desk plus a plans folder | Same | 2026-11-20 |
| **BMAD Method** (product, architect, developer "agents"; a game module) | Large; its game module doesn't cover s&box; v7 changes often (its own words); copying big outside instruction sets is the mistake Böckeler warns about | A project on Unity, Unreal, Godot or Phaser wants its game templates | 2026-11-20 |
| **Kiro**, and other tools' agent features (Cline's checkpoints, VS Code's workspace search) | A separate IDE or tool, not Claude Code, which has `/rewind` and searches the repo itself | Never, while Claude Code is the builder | 2026-11-20 (Cline, VS Code: 2026-12-08) |
| **Matt Pocock's skills as a plugin** | Updates itself, renames skills often, assumes an issue tracker and TypeScript | Adapted copies are in `starter/.claude/skills/` instead | 2026-11-19 |
| **CodeScene CodeHealth MCP** | Needs a paid licence; file-size limits, the smell list and the reviewer cover it | A big codebase where the reviewer misses decay | 2026-11-20 |
| **Repomix** (packs a repo into one file for a chat) and **Aider's repo map** | Claude Code reads the repo itself; `docs/SYSTEMS.md` holds only what the code doesn't say | Never, for Claude Code projects | 2026-11-20 (Aider: 2026-12-08) |
| **Cursor rule packs** (cursor.directory, awesome-cursorrules) | For another tool; strangers' rule sets don't fit and bloat the rules | Never | 2026-11-20 |
| **Semgrep** (static analysis rules) | Unit tests that read the source do the same for a few rules, with no extra tool | Many mechanical rules, or a language with good Semgrep support and no test project | 2026-11-20 |
| **dependency-cruiser** | JavaScript and TypeScript only | A JS/TS project (then it's a good fit) | 2026-11-20 |
| **ArchUnitNET, LukasNiessen repo** | Replaced by a brand-new rewrite on 5 Oct 2026 (code still named ArchUnitSharp) | Use TNG's ArchUnitNET (NuGet TngTech.ArchUnitNET) if source-reading tests stop being enough | 2026-11-20 |
| **`AGENTS.md` for Claude Code's own rules** | Claude Code reads it only when there's no `CLAUDE.md`. The starter's `AGENTS.md` is for other tools only (`WORKFLOW.md` §12) | Another tool builds the project as much as Claude Code does: then keep one shared `AGENTS.md` and put `@AGENTS.md` in `CLAUDE.md` (an import, not a symlink, on Windows) | 2026-11-20; the starter's file, 2026-12-22 |
| **Parallel builders, worktrees, sandboxes, cloud agents** | One editor and one editor connection on one PC: only one builder can test at a time. One code-only job for another AI tool is different: `WORKFLOW.md` §12 | Code-only work with no shared editor | 2026-11-19 |
| **Unattended script loops ("Ralph")** | Needs strong automatic checks first; scripted use has its own usage terms | The automatic checks can play the game through and are strong | 2026-11-19 |
| **Issue trackers, triage labels, pull requests, stacked diffs** | Team machinery; one builder commits to the main branch | A second person joins | 2026-11-19 |
| **Forum threads as sources** | Opinions, not primary sources; useful at most as pointers to check against the docs | Never as a source | 2026-11-20 |
| **Chatbot-made link lists** | Five wrong or misleading claims in about 80 entries (batch 2) | Never trust; check every claim | 2026-11-20 |
| **Claude Code's sandbox** (limits what commands can reach) | Works on macOS, Linux and WSL2, not plain Windows (still true in the setup docs on 2026-12-08) | The project runs on one of those, or Windows support arrives | 2026-12-08 |
| **Other builders' own workflows** (Codex, Cursor plugins such as pstack) | Made for a different builder; their ideas are judged one at a time instead | The builder changes | 2026-11-21 |
| **Formal verification** (TLA+, Lean) | Heavy, and a game's rules change often; tests cover them | A small, stable core that must never be wrong (for example, network message ordering) | 2026-11-20 |
| **Big skill packs installed whole** (pstack, superpowers, Addy Osmani's agent-skills, ECC, softaworks agent-toolkit) | Whole methods for other set-ups; overlap your own skills; much of it the model already knows; superpowers orders skill use on every task in capitals; ECC keeps its own hidden memory | Never whole: read them for single ideas | 2026-11-21 |
| **Skill installers and directories** (Vercel's `npx skills`, skills.sh, "awesome" skill lists, Composio, Command Code) | You write your own skills; the lists are links and copies, with nothing for a niche engine | The engine's or a library's own makers publish a skill | 2026-11-21 |
| **"Karpathy guidelines" `CLAUDE.md`** (multica-ai / forrestchang) | Not written by Karpathy; its four ideas are already principles 9, 10 and 14 | Never | 2026-11-21 |
| **Other engines' agent kits** (Unity's agent plugin, unity-mcp, godot-mcp, Godot Director, Tea Leaves, GUT, gdUnit4, GameCI) and **browser test tools** (Playwright) | Built for another engine or for web pages; s&box has its own editor tool server and test runner (`SBOX.md`). Unity's plugin is licensed for Unity-dependent projects only | A project on that engine, or a browser game: then judge each one | 2026-12-08 |
| **g3** (a standalone coding agent with a coach that checks its work) | A whole coding agent of its own, in place of Claude Code; the `review` skill already gives fresh reviewers | The builder changes | 2026-12-08 |
| **Autoloop** (a plugin for Claude Code, Codex CLI and opencode) | Turns a labelled GitHub issue into a planned, reviewed and tested pull request: team machinery (like issue trackers, above), and little used so far. The `review` skill already gives fresh reviewers | A second person joins and work runs through GitHub issues | 2026-12-08 |
| **Serena** and **HYMMA/csharp-lsp-mcp** (code look-ups through a C# language server, as an extra tool server) | Anthropic's `csharp-lsp` plugin does the same job inside Claude Code (`FAILURE_MODES.md` §3); csharp-lsp-mcp wraps the very same `csharp-ls`. Each adds a separate tool server; Serena also needs .NET 10 and, on Windows, PowerShell 7 | The official plugin doesn't work on s&box code | 2026-12-08 |
| **coffeegrind123/claude-sbox-setup** (a community editor add-on with Hammer, asset and model tools) | Its set-up patches the engine's own code and turns off the whitelist checks for tool packages, from a separate engine checkout that's rebuilt; still "in active development". The built-in server and Facepunch's skill need none of that | Facepunch's tools can't do something a project needs, and the add-on installs without patching the engine | 2026-12-08 |
| **VS Code extensions for s&box** (Facepunch's "S&box Tools": attach a debugger, check `.addon` files; alexistb2904's "S&box API Tools": autocomplete and warnings, v0.1.0) | For a person typing code in VS Code. Here Claude Code writes the code and checks APIs with the `sbox-docs` server and the editor's compile | Someone on the project writes code by hand: try Facepunch's own first | 2026-12-08 |
