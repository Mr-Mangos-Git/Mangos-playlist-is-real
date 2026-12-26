# The starter

The files a new s&box game starts with. The **FOUNDATION** prompt (`PROMPTS.md`) has Claude Code copy
them into a fresh s&box project and set them up; this page is what that session follows.

## What's here

| Path | What it is | Owner after copying | Label |
|---|---|---|---|
| `CLAUDE.md` | The builder's rules: files, session start, the target and the fence, invariants, definition of done, the report | Builder | ✅ tested in a real project (SIEGE), made general 🟡; in the definition of done, the review setting, "money" and "anything else hard to undo" in step 3, and saying when it's a good time to play and not stopping for a play-test in step 7, are 🔶; so are the extra check §5c names in step 2, the changed-file check in step 4 with its line on changed tests, the reuse and tidy lines in "The target and the fence", and everything in "Lessons for the playbook" after its first sentence (drafts, the playbook log) |
| `AGENTS.md` | Short rules for any other AI tool that opens the project (Codex reads it by itself in a project it trusts). Claude Code doesn't load it while there's a `CLAUDE.md` | Builder | 🔶 (cut down from a real project's (SIEGE) longer one) |
| `GAME_DESIGN.md`, `ROADMAP.md` | The design and the build order (templates) | Design desk | ✅ |
| `PROMPTS.md` | The prompt book: FOUNDATION, NORMAL START, FOLD, WRAP, PT, PT2, RETRO, SURVEY, TIDY and more | Design desk | ✅ / 🟡 / 🔶 per prompt |
| `PROGRESS.md` | Where the build is, next steps, backlog, notes for the desk | Builder | ✅ (the "Last run" line is 🔶) |
| `docs/CODING_STANDARDS.md` | How the code is written; the reviewer's checklist | Builder | ✅ (parts marked 🔶 or 🟡 inside) |
| `docs/SYSTEMS.md` | The map of what exists and where (so new work reuses it) | Builder | 🔶 (a real project's (SIEGE) `ARCHITECTURE.md` does this ✅) |
| `docs/TERMS.md`, `docs/DECISIONS.md`, `docs/adr/`, `docs/plans/` | Words, small decisions, big decisions, milestone plans | Builder | ✅ |
| `docs/TESTING.md`, `docs/GOTCHAS.md` | How to test this game; traps (seeded with general s&box ones) | Builder | ✅ (parts marked 🔶 or 🟡 inside) |
| `docs/NOTES_LOG.md` | The owner's notes, word for word | Design desk | ✅ |
| `docs/PLAYTESTS.md`, `docs/RETROS.md` | Play-test and retro logs | Builder | ✅ |
| `docs/ASSETS.md` | Every asset the team didn't make: source, licence, AI tool | Builder | ✅ tested in a real project (SIEGE) |
| `docs/PLAYBOOK_SUBMISSIONS.md` | Lessons for the playbook, and the playbook log (a line each time a playbook rule mattered in a task) | Both | 🔶 |
| `.claude/settings.json` | Auto memory off, a small allow list, the safety hook wired in | Builder | ✅ |
| `.claude/hooks/` | The safety hook and its self-test | Builder | ✅ (adapted, and rewritten in v0.64, 🟡: see its README) |
| `.claude/skills/` | `game-review`, `game-bug`, `game-plan`, `game-retro`, `game-handoff`, `plain-words` | Builder | ✅ (made general 🟡; in `game-review`, "money" and "anything else hard to undo" in the description, the re-review by one helper, the rule on verdicts and the note on full reviews are 🔶; so are, in its Spec brief, the code search for a second copy and the reason that allows one, and the playbook-log check in `game-retro`; other draft parts are marked 🔶 inside each skill) |
| `.claude/skills/sbox-library/` | The s&box library: what s&box offers and which to pick, old patterns, traps and tool names, one topic per file, checked against Facepunch's engine and docs at a release tag (`SKILL.md` names the tag). Read-only in the project: the LIBRARY UPDATE prompt replaces it whole | Playbook (the project keeps a copy) | 🟡 (being built: `SKILL.md` says which topics are written) |
| `.mcp.json` | The `sbox-docs` tool server, version pinned | Builder | ✅ |
| `UnitTests/` | Architecture tests (Unity names, file size, debug probes, log tag, systems map; and, once the game has them, asset paths and colours live in `GameAssets`, the prefabs and scenes it names exist, every dev command starts with the gate, and engine-free folders stay engine-free) and the test usings | Builder | ✅ tested in a real project (SIEGE) (Unity names, file size, debug probes, log tag); that project's asset, colour and gate tests made general 🟡; the engine-free test 🟡; the systems-map tests: that every folder is named, made general 🟡 (that project has its own version); that the map names only folders that exist, 🔶 (from 2026-12-22, run only in a stand-in game). All compiled and run against good and bad code (2026-12-08; the general ones on 2026-12-10, with a stand-in for MSTest, and not yet in a real project) |
| `tools/log.py`, `tools/tests/` | Prints the new, interesting lines of the s&box editor log; its tests | Builder | ✅ (its tests, its `COMPILE FAILED` line, how it finds its place in a new or half-written log, its file of left-out lines and its output for any code page, 🟡: tried on made-up logs and a line from our small test project, not yet beside a running editor) |
| `.gitignore` | s&box's generated files | Builder | ✅ |

## Copying it in (what the foundation session does)

1. **Make the s&box project first** in the editor (New Project), so its own files exist.
2. **Copy everything except `.claude/` and this `README.md` first,** then `.claude/` last: once
   `.claude/settings.json` is in, the safety hook blocks writes to the design desk's files, which is
   intended from then on.
3. **Keep the s&box template's files.** Merge `.gitignore` (keep both sets of lines).
4. **Fill the placeholders in the builder's files:** `<GAME>`, `<OWNER>`, `<Namespace>` (the namespace the
   template's code uses, or one made from the game's name if it has none), `<Tag>` (a short log tag), plus
   `LogTag` in `UnitTests/ArchitectureTests.cs` and `TAG` in `tools/log.py`, and the playbook's version and
   date in `CLAUDE.md`'s first note. The design desk fills the placeholders in its own files
   (`GAME_DESIGN.md`, `ROADMAP.md`, `PROMPTS.md`, `docs/NOTES_LOG.md`) during the first design talk.
5. **The skills keep their `game-` prefix** (it avoids clashing with Claude Code's built-in commands).
   Rename them only if the owner wants to.
6. **Check everything works:** the hook's self-test and its first three live checks
   (`.claude/hooks/README.md`), the unit tests after an editor restart, the editor connection, the
   `sbox-docs` server (the owner may have to restart Claude Code in the folder and approve it) and
   Facepunch's s&box skill.
7. **Git and a private GitHub repo:** the hook's two commit checks (the second is the first
   commit), tag `foundation`, push.

## Growing it

- Add the game's own rules to `CLAUDE.md` (invariants) and `docs/CODING_STANDARDS.md` §1 as the design
  decides them, and turn each one a machine can check into an architecture test.
- Keep `docs/SYSTEMS.md` current: it's what stops the builder building a second version of something.
- When something here turns out wrong or missing, fix it in the project, and send a submission so the
  playbook's starter gets the fix too.
