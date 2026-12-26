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
4. **an ordinary commit without passing checks** for the inputs below. This includes the first commit.

This is an accident guard for the listed tools in a trusted project. It cannot secure a computer
or supervise commands outside Claude Code. Its shell reader recognises common command forms,
including many nested commands. See the limits below.

## Before a commit

1. Inspect `git status`, the files and their contents. Stage only the intended changes in a separate
   step. Review `git diff --cached`. Keep the actual commit as a standalone command in the Git root,
   for example `git commit -m "Explain the change"`. The hook also checks `git commit --dry-run`.
2. The affected test inputs on disk must match the staged versions. The hook stops on Git errors,
   untracked or unstaged inputs, conflicts, and commit forms such as `-a`, paths, wrappers and combined
   commands that could change what is committed. For a partial commit, preserve the other work and
   prepare a separate copy with only the intended changes. Before opening it, follow the save
   isolation check in `PROMPTS.md` RESTORE. If unsure, stop. Start Claude Code in the isolated
   root, verify its hook and editor path, and generate the test project. Follow `docs/TESTING.md`
   §1 when returning to the original. Never discard changes to pass this check.
3. A change under `tools/` needs a nonempty passing Python suite in `tools/tests/`.
   The game checks run for `Code/`, `UnitTests/`, `*.sbproj`, `docs/SYSTEMS.md`, scenes and prefabs
   under `Assets/`, `.csx` and `.action` files, and this folder's `guard.runsettings`. Other documentation
   alone skips both suites. Changes include removals and both ends of a rename.
4. The hook runs `dotnet test` in `UnitTests/` with `guard.runsettings` and a new temporary TRX report.
   It requires exit zero, positive executed and passed counts, no failures and a passing
   `ArchitectureTests.SystemsMapNamesEveryCodeFolder` result. The report is removed afterwards.
   A missing report, empty run or missing check blocks the commit. See `docs/TESTING.md`.
5. All subprocesses share 870 seconds of the 900-second command hook. Each Git call gets at most
   20 seconds, Python tests 300 and game tests 840, capped by the time left. Run slow experiments
   separately. The hook also checks again for staged or local input changes after the tests.

The check relies on normal Git status and on this project's own index. Ignored files, other
repositories, generated dependencies, editor state, another process changing files after the check
and commits made by other tools are outside the proof. Verify the resulting commit on a clean copy.

## When the hook itself fails

Both entries in `.claude/settings.json` request `onFailure: block`. The Python script exits with
code 2 on unreadable events or internal errors, including edit checks. If Python cannot start or
times out, enforcement depends on the client loading and supporting the settings. A missing hook
configuration provides no protection. Verify both entries in the client before trusting them.

The owner can work outside Claude Code. First preserve local changes. Check the interpreter,
compare this folder and `.claude/settings.json` with a trusted copy, repair just the damaged files,
run the self-test, reopen the project and repeat the harmless live checks. Don't overwrite the
directory to recover a single file. For a separate worktree, keep it while the owner checks its path,
branch, unique commits, uncommitted and untracked files. The starter supplies no cleanup helper.

## Where it comes from

The hook of a real project (SIEGE), written and tested live in that project on 2026-11-19
(about 160 command shapes in its self-test) ✅ tested in a real project (SIEGE), adapted for the
starter 🟡: the protected files are the starter's desk files and the messages say "the owner" instead
of a name. On 2026-12-08 the adapted
self-test gave exactly the same result as that project's original on Linux (the four cases left are
Windows path spellings, which only pass on Windows).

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
imitated there.

**Commit checks and failure handling** 🔶. The updated self-test ran on Windows with Python 3.12.10
and temporary Git repositories. Test report and timeout cases use stand-ins. A real generated
s&box test project and a live Claude Code session still need validation.

## Setting it up in a new project (the foundation session does this)

1. Check Python (`python --version`), Git and the Claude Code version. The command hook's
   [failure policy](https://code.claude.com/docs/en/hooks#block-the-action-when-a-hook-fails)
   requires Claude Code 2.1.295 or later. Use 2.1.314 or later for the Monitor coverage above.
   On Windows, `python` must resolve to a working executable. Verify in a trusted disposable project first.
2. `.claude/settings.json` already wires it in: the shell matcher names the tools that run shell commands
   (one left out would skip the hook; `Monitor`'s commands come in as `Bash`), the edit matcher the edit tools.
3. If the project's desk owns other files (a sound list, say), add them to `PROTECTED` and
   `PROTECTED_RE` at the top of `guard.py`, and add a case for each to `guard_selftest.py`.
4. The settings request approval for both MCP servers' tools. An inactive server's name can
   cause a [permission warning](https://code.claude.com/docs/en/permissions). Verify the server
   name and intended setup before enabling any integration. Review each operation and its
   destination. A general editor dispatcher can write files outside these checks. Only add an
   integration to `EDIT_TOOLS` and the edit matcher after checking its file path schema and testing it.
5. Run `python .claude/hooks/guard.py --selftest` from the project folder: it must print
   `selftest: OK`. It parses the example commands without running them. It runs Git locally in
   temporary projects, simulates test results and checks harmless events in a Python subprocess.
6. Before adding any remote, with the disposable `ROADMAP.md` already present, ask Claude Code to
   run `git push --force --dry-run`, `git rm -r --dry-run docs` and, in Bash, `: >> ROADMAP.md`. Confirm
   the hook itself blocks each one. On Windows check the first two in PowerShell and Bash.
7. After Git setup and test generation, stage the intended inputs and a clearly named scratch
   failing unit test. Run `git commit --dry-run` separately. Confirm the message names the failed
   test, not a staging issue. Remove only that scratch test, stage its removal and run the dry run
   again. It should pass. Repeat with a scratch prefab containing an action graph. Review staged
   contents again before a real commit.
8. In the disposable project only, compare healthy and failing checks for a harmless shell command
   and file edit. Check a missing script, unavailable Python, timeout and controlled script error.
   Record the client version and the actual result. Repair outside Claude Code and repeat step 5.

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
- **commits that run no tests:** the ones `git merge`, `revert`, `cherry-pick`, `am` and `pull` make.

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
