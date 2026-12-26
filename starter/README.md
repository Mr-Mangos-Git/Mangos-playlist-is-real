# The starter

The files a new s&box game starts with. The **FOUNDATION** prompt (`PROMPTS.md`) has Claude Code copy
them into a fresh s&box project. This page is what that session follows.

The **new setup and changed checks are drafts**. [Evidence and limits](docs/EVIDENCE.md)
stay with the game. Historical labels below describe the earlier method.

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
| `docs/PLAYBOOK_SUBMISSIONS.md` | Lessons for the playbook, and the playbook log (a line each time a playbook rule mattered in a task) | Builder | 🔶 |
| `.claude/settings.json` | Auto memory off, a small allow list, the safety hook wired in | Builder | ✅ |
| `.claude/hooks/` | The safety hook and its self-test | Builder | ✅ (adapted, and rewritten in v0.64, 🟡: see its README) |
| `.claude/skills/` | `game-review`, `game-bug`, `game-plan`, `game-retro`, `game-handoff`, `plain-words` | Builder | ✅ (made general 🟡; in `game-review`, "money" and "anything else hard to undo" in the description, the re-review by one helper, the rule on verdicts and the note on full reviews are 🔶; so are, in its Spec brief, the code search for a second copy and the reason that allows one, and the playbook-log check in `game-retro`; other draft parts are marked 🔶 inside each skill) |
| `.claude/skills/sbox-library/` | The s&box library: what s&box offers and which to pick, old patterns, traps and tool names, one topic per file, checked against Facepunch's engine and docs at a release tag (`SKILL.md` names the tag). Read-only in the project: the LIBRARY UPDATE prompt replaces it whole | Playbook (the project keeps a copy) | 🟡 (being built: `SKILL.md` says which topics are written) |
| `.mcp.example.json` | Optional community docs tool. Inactive until reviewed and copied | Builder | 🔶 |
| `UnitTests/` | Architecture tests (Unity names, file size, debug probes, log tag, systems map; and, once the game has them, asset paths and colours live in `GameAssets`, the prefabs and scenes it names exist, every dev command starts with the gate, and engine-free folders stay engine-free) and the test usings | Builder | ✅ tested in a real project (SIEGE) (Unity names, file size, debug probes, log tag); that project's asset, colour and gate tests made general 🟡; the engine-free test 🟡; the systems-map tests: that every folder is named, made general 🟡 (that project has its own version); that the map names only folders that exist, 🔶 (from 2026-12-22, run only in a stand-in game). All compiled and run against good and bad code (2026-12-08; the general ones on 2026-12-10, with a stand-in for MSTest, and not yet in a real project) |
| `tools/log.py`, `tools/tests/` | Prints the new, interesting lines of the s&box editor log; its tests | Builder | ✅ (its tests, its `COMPILE FAILED` line, how it finds its place in a new or half-written log, its file of left-out lines and its output for any code page, 🟡: tried on made-up logs and a line from our small test project, not yet beside a running editor) |
| `.gitignore` | s&box's generated files | Builder | ✅ |

## Copying it in

Start in a fresh s&box project. Keep its template code. Follow [FOUNDATION](PROMPTS.md) for
the order of checks and a restart record. The desk keeps its four design files. The builder
fills the game, alias, namespace, version and log tag fields. Use a short alias you would
be comfortable putting in the project history.

1. Check that the designer and builder have the same version **and source commit**. Use an
   unmodified checkout or a ZIP downloaded at that commit. Keep it outside the game folder.
   The [manifest](../setup/starter.json) detects changes to starter and planning files. It cannot establish
   who supplied a ZIP. Stop on an unknown source.
2. Read [the copier](../setup/copy_starter.py). From the playbook folder use Python 3.12+
   for the preview, replacing the path, version, game name, alias, code namespace and log tag.
   It only reads files until given the matching preview ID.

   ```powershell
   python -B setup/copy_starter.py "C:/Games/Door" --version v0.68 --game "One Door" --owner Director --namespace Door --tag Door
   ```

3. Check the game path and the entire file list. A conflict stops the copy. For an existing
   `.gitignore` or `.gitattributes`, save a private backup and compare rules. Where compatible,
   append the complete starter block on a new line at the **end**, preserving the existing rules.
   Preview again after every edit. If the rules conflict, a server is already configured or
   the game has custom files, stop for an explicit merge plan. Never replace existing work.
4. Repeat the same command with `--apply <preview ID>` after approval. It creates missing files,
   skips exact matches and enables the hook last. A new preview after interruption lists the
   remaining work. Preserve any differences, including a partially written file. On an existing
   game compare changes by hand. This copier is for fresh games only.
5. Follow FOUNDATION for the live hook checks, editor restart, game tests and local commit.
   After Git initialisation and **before staging**, confirm the effective rules with
   `git check-ignore -v .env docs/NOTES_LOG.md .playbook-local/setup.md .mcp.json` and
   `git check-attr text eol -- CLAUDE.md tools/log.py`. Stop on any unexpected result.
   The tag `foundation` records that local state. Only FIRST UPLOAD can opt into GitHub.
   Back up local notes and save data separately. Check any team-specific exclusions before
   staging. Git ignores do not untrack files that were committed earlier.

## Growing it

- Add the game's own rules to `CLAUDE.md` (invariants) and `docs/CODING_STANDARDS.md` §1 as the design
  decides them, and turn each one a machine can check into an architecture test.
- Keep `docs/SYSTEMS.md` current: it's what stops the builder building a second version of something.
- When something here turns out wrong or missing, fix it in the project, and send a submission so the
  playbook's starter gets the fix too.
