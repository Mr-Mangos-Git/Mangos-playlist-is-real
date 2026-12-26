# The safety hook

`guard.py` runs before Claude Code runs a shell command (Bash, PowerShell, the desktop app's Terminal panel; from
Claude Code 2.1.314 on also what its `Monitor` tool runs) or edits a file (it's wired in `.claude/settings.json`). It
blocks:

1. **git commands that destroy work or rewrite pushed history:** force-push, `reset --hard`,
   deleting or moving branches and tags, rebasing (except `--abort`), amending, `clean -f`,
   discarding the changes of a whole folder, dropping stashes, and more;
2. **deleting a repo, a release or a label on GitHub,** a delete through `gh api -X DELETE`, making a repo
   public (through `gh api` too), and making a new one that is public;
3. **edits to the design desk's files** (`GAME_DESIGN.md`, `ROADMAP.md`, `PROMPTS.md`, `WORKFLOW.md`,
   `docs/NOTES_LOG.md`, `docs/DESIGN_HISTORY.md`), from the shell or the edit tools, and shell commands
   that take them in with others (`rm -rf docs`, `sed -i … *.md`, a copy over them); committing them
   as they are still works. **Deleting `.git`, `Code` or `Assets` as a whole** is blocked too 🟡 (`KEPT` in
   `guard.py`): by name, by a folder above it, or by everything in it. Parts of them can go;
4. **a commit while the unit tests fail,** when `Code/`, `UnitTests/`, a scene or prefab under
   `Assets/`, or a script asset (`.csx`, `.action`) has changes, staged or not (it runs
   `dotnet test` in `UnitTests/` first; with none of these changed, such as docs only, the test run
   is skipped). Scenes and script assets count 🔶 (added 2026-12-22; in a real project (SIEGE) it stopped a
   scratch prefab in a live check, and nothing yet in real work) because a test reads them for game logic
   (`docs/CODING_STANDARDS.md` §1.8). Watch for: small
   level edits that now wait for the whole test run. If a `tools/tests` folder exists, a commit that
   changes `tools/` runs those tests too.

It reads a command line the way a shell does. Quoted text, heredocs and here-strings are text, so a
commit message that mentions `git reset --hard` isn't mistaken for the command. A command inside another
one is found: in `$(…)` or `bash -c "…"`, after `if`, `timeout 60` or a `cd`, or split over two lines. If the
hook itself crashes on a shell command it blocks it; on an edit it allows it, so a broken hook can
always be fixed with the Edit tool. **A missing one can't:** without `guard.py` every command and edit is
blocked, so never delete or move this folder, and copy a newer one over it in one command. (If it happens: the
owner runs `git checkout -- .claude/hooks` in their own terminal, in the game's folder.) "Blocked" means it
worked: nothing happened, and the message says why.

## Where it comes from

The hook of a real project (SIEGE), written and tested live in that project on 2026-11-19
(about 160 command shapes in its self-test) ✅ tested in a real project (SIEGE), adapted for the
starter 🟡: the protected files are the starter's desk files, the messages say "the owner" instead
of a name, and the tools' tests run only if `tools/tests` exists. On 2026-12-08 the adapted
self-test gave exactly the same result as that project's original on Linux (the four cases left are
Windows path spellings, which only pass on Windows). **Its first Windows run is in the foundation
session.**

**Rewritten 2026-12-24** 🟡 (v0.64). That project had found that a command written another way got past
(split over two lines, after `timeout 60`, in `$(…)`, after `if`): 216 of its new checks failed on its old
hook. Its new way of reading a command, which gave the same answer as the old one on 6,787 of its real past
commands, is now the starter's. New here, and not yet used in a real project: desk files reached through
another folder, a wildcard, a whole folder or a name in an unquoted `$(…)`. The old and the new hook were
asked about 12,180 made-up commands (none was run): of these, the new one blocks all that the old one did, and
124 more.

**Widened 2026-12-26** 🟡 (v0.67), after the same project compared its hook with this one: whole folders,
`gh api` and visibility, a `cd` that fails (after `cd x;`, if there's no folder `x`, paths are read from
the folder before too), and the Terminal panel, where paths are read from the project's folder too. Of
39,901 made-up commands, the only ones it no longer blocks are of the harmless kinds it's meant to let
through (`git checkout -b docs`, `cp -t /tmp/x ROADMAP.md`). Tried on Linux, and with Windows' path rules
imitated there; not yet on Windows.

## Setting it up in a new project (the foundation session does this)

1. Python 3 on the PC (`python --version`).
2. `.claude/settings.json` already wires it in: the shell matcher names the tools that run shell commands
   (one left out would skip the hook; `Monitor`'s commands come in as `Bash`), the edit matcher the edit tools.
3. If the project's desk owns other files (a sound list, say), add them to `PROTECTED` and
   `PROTECTED_RE` at the top of `guard.py`, and add a case for each to `guard_selftest.py`.
4. If an editor tool can write project files (an MCP tool that edits scripts), add its tool name to
   `EDIT_TOOLS` in `guard.py` and to the edit matcher in `.claude/settings.json` (the self-test says when they differ).
5. Run `python .claude/hooks/guard.py --selftest` from the project folder: it must print
   `selftest: OK`. It only reads its commands, in a scratch folder; it runs none.
6. Live checks, with commands that do nothing if the hook misses them: ask Claude Code to run `git push
   --force --dry-run`, `git rm -r --dry-run docs` and, in Bash, `: >> ROADMAP.md`. All three must be
   blocked. (On Windows, ask for the first two in PowerShell and in Bash.) Then, once the folder is a git
   repo and the unit tests run: `git commit --dry-run` with a scratch failing test (blocked); remove the
   scratch test and commit normally (allowed). The same with a scratch prefab that holds a script graph,
   in place of the test, checks the scene and prefab half ✅ tested in a real project (SIEGE).

## Upkeep

When the hook gets a command wrong (blocks a harmless one or lets a dangerous one through), add that exact
command to `guard_selftest.py` first, then fix `guard.py` until the self-test passes. To try a command,
put it there too: the self-test only asks the hook. Never run it to see: one that gets past would really
happen. (The self-test's stand-in project has only `.git`, `Code`, `UnitTests`, `Assets`, `docs` and the
desk's files.)

**What still gets past it.** It stops slips, not someone trying to get round it, so never write one of
these on purpose:
- **a command it can't read in the text:** in a script file, in `python -c "…"`, built from variables, piped
  as text into a shell (`echo "…" | bash`), or started by a program it doesn't know (`wsl …`, `Start-Process`);
- **desk files that a pipe, a loop or a list names:** `Get-ChildItem *.md | Remove-Item`, `for f in *.md`,
  `find … -exec` or `-delete`, `rm {ROADMAP,PROMPTS}.md`, and renaming a word everywhere
  (`grep -rl Old . | xargs sed -i …`: keep the search to the code, `--include=*.cs`);
- **desk files that only brackets name:** in quotes (`cp "$(ls /tmp/x/ROADMAP.md)" .`), by a wildcard or their
  folder (`rm $(ls *.md)`, `Remove-Item (Resolve-Path docs) -Recurse`), or as the place with an option after it
  (`Copy-Item x.md (Join-Path $PWD 'ROADMAP.md') -Force`);
- **other ways to write over them:** `Set-Content *.md`, `xcopy` or `cp -T` with a whole folder, `curl -o`, a formatter
  over the whole project, unpacking an archive;
- **git:** `git reset --merge`, `git checkout-index -af`, `git stash push <file>`, `git checkout` of one file after
  another in a loop;
- **whole folders:** moving `.git`, `Code` or `Assets` away, or deleting them in one of the ways the lines
  above name (a pipe, a loop, `find … -delete`, `rm -rf {Code,Assets}`, `Remove-Item (Resolve-Path Code)`),
  by emptying them (`robocopy <empty> Code /MIR`) or with another tool (`npx rimraf Code`);
- **a `cd` that didn't happen,** when the hook can't tell: a folder named by a variable (`cd "$X"; rm -rf docs`
  with `X` empty), a `cd` skipped because the command before its `&&` failed (`mkdir x && cd x; rm -rf *` when
  `x` exists), one inside `cmd /c`. Write `&&` before the delete too;
- **GitHub:** every delete that isn't named above (`gh issue delete`, `gh pr merge --delete-branch`);
  through `gh api`, a new repo that isn't said to be private, settings read from `--input`, and `graphql`;
- **the Terminal panel:** a command in a tab that sits in a folder other than the project's and the session's;
- **another copy of the project** (a worktree, a second clone): the hook knows only the desk files, the
  whole folders and the tests of the folder the session started in;
- **commits that run no tests:** the ones `git merge`, `revert`, `cherry-pick`, `am` and `pull` make; one in the same
  command line as the script that first writes the files.

**Blocked by mistake** (reword the command as shown, never put it in a script):
- a GitHub text with words like "label delete" in it: put the text in a file (`--body-file`), and reword a title;
- `git tag -a m9 -m"fixed"`: put a space after `-m`;
- a desk file's name as the text a command writes (`Set-Content x.txt 'ROADMAP.md'`): use the Write tool;
- a desk file's name in another folder: give the full path (`rm /tmp/x/ROADMAP.md`, not
  `cd /tmp/x && rm ROADMAP.md`), or only the folder (`Copy-Item ROADMAP.md $env:TEMP`, with no
  `(Join-Path $env:TEMP 'ROADMAP.md')`);
- a wildcard, or a search of `docs`, copied or moved into a folder with a desk file in it (`cp /tmp/x/* .`,
  `cp $(find docs -name '*.png') .`): name the files;
- a delete after `cd x;` when `x` isn't there yet (on Windows, Git Bash's `/tmp` too), unless `mkdir` in the
  same command made it: use `cd x && …` or full paths;
- PowerShell's `Remove-Item Code\* -Include *.tmp -Recurse`, or with `-Filter`: write `Get-ChildItem Code
  -Recurse -Filter *.tmp | Remove-Item`. (`Remove-Item` with `-Recurse` ignores `-Filter` and takes
  everything: seen in PowerShell 7.4 with `-WhatIf`.)
- a command inside a PowerShell list that names a folder (`Remove-Item @(Get-ChildItem docs -Filter *.png)`):
  leave out the `@`;
- a trial run of deleting a whole folder (`git rm -r --dry-run Code`, `-WhatIf`), and `rm *` inside one:
  list the files (`git ls-files Code`), or name them;
- going to a branch named like a folder (`git checkout docs`): `git switch docs`.
