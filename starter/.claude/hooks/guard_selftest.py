"""Self-test for guard.py: `python .claude/hooks/guard.py --selftest` prints `selftest: OK`.

Every case is a real command shape: the ones the builder runs daily must pass, and every way of
destroying work or touching the design desk's files that a review or a slip has shown must block.
Add a case whenever the hook gets one wrong. The command examples are only read. The change checks
use a temporary Git index and simulated test processes.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import guard

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = tempfile.mkdtemp()
PROJECT = os.path.join(SCRATCH, "S&box Projects", "mygame")  # a project that holds only what the cases name
ROOT = re.sub("^([A-Za-z]):", lambda m: "/" + m[1].lower(), PROJECT.replace("\\", "/"))  # as Git Bash spells it

BASH_BLOCK = [
    "git -C . push --force", "git push origin master --force", "git push --force origin master",
    "git push -f", "git push -uf origin master", "git push origin +master", "git push --force-with-lease",
    "git push origin --delete old", "git push origin :old", "git push -d origin old", "git push --mirror",
    "git push --force --dry-run",
    "git reset --hard HEAD~1", "git rebase -i HEAD~3", "git rebase --continue", "git pull --rebase",
    "git commit --amend -m x", "git branch -D spike", "git branch -d -f spike", "git branch --delete --force spike",
    "git branch -df spike", "git branch -f master HEAD~3",
    "git tag -d m9", "git tag --delete m9", "git tag -f m9", "git clean -fd", "git clean -f",
    "git clean --force", "git checkout .", "git checkout -- .", "git checkout -f master",
    "git checkout -B master origin/master", "git checkout -- Code", "git checkout HEAD~1 -- Code",
    "git restore .", "git restore Code UnitTests", "git restore --source=HEAD~2 Code",
    "git switch --discard-changes master", "git stash drop", "git stash clear",
    "git filter-branch --tree-filter x", "git reflog expire --all",
    "git worktree remove --force ../mygame-codex", "git worktree remove -f ../mygame-codex",
    "git worktree remove --for ../mygame-codex", "git worktree remove ../mygame-codex",
    "git worktree add -B spike ../mygame-spike master", "git push --force-with-leas origin master",
    "git push --for", "git reset --har HEAD~1", "git commit --amen -m x", "git branch --del --for x",
    "git branch --delete --forc x", "git restore --sou=HEAD~2 Code", "git pull --reb=true",
    "git switch --discard master", "git clean --forc",
    # The shortest cut-short forms and bundled short options (a review, 2026-11-27):
    "git clean --f", "git checkout --f", "git checkout --f master", "git reset --h", "git reset --h HEAD~1",
    "git push --m", "git push --f", "git tag --d m9", "git tag --f m9", "git branch --d --f x",
    "git checkout -qf master", "git checkout -qB master origin/master", "git branch -qf spike HEAD~3",
    "git branch -qM a b", "git switch -qf master", "git switch -qC spike", "git tag -fa m9",
    "git tag -qd m9", "git pull -qr", "git worktree add -qB spike ../mygame-spike master",
    'git -C "' + ROOT + '-codex" reset --hard master', 'git -C "' + ROOT + '-codex" checkout -- .',
    'git -C "' + ROOT + '-codex" clean -fd',
    "echo x > PROMPTS.md", "git checkout PROMPTS.md",
    "cd UnitTests && dotnet test && git reset --hard",
    'git -C "' + ROOT + '" push --force', 'git -C "' + ROOT + '" reset --hard',
    'git -C "' + ROOT + '" branch -D spike', 'git -C "' + ROOT + '" checkout -- GAME_DESIGN.md',
    'cd "' + ROOT + '" && git push --force',
    "gh repo delete owner/mygame", "gh release delete v1",
    "gh repo edit owner/mygame --visibility public", "gh api -X DELETE repos/x/y",
    "git checkout GAME_DESIGN.md", "git restore ROADMAP.md", "git restore --staged --worktree ROADMAP.md",
    "git checkout HEAD -- WORKFLOW.md", "git rm GAME_DESIGN.md", "git rm --cached ROADMAP.md",
    "git mv WORKFLOW.md old.md", "echo hi >> docs/NOTES_LOG.md", "git checkout docs/NOTES_LOG.md",
    "echo hi >> docs/DESIGN_HISTORY.md", "git checkout docs/DESIGN_HISTORY.md",
    "echo hi >> PROMPTS.md", "git checkout -- PROMPTS.md", "sed -i 's/a/b/' PROMPTS.md",
    "sed -i 's/a/b/' GAME_DESIGN.md", "echo hi > WORKFLOW.md", "echo hi >> ./ROADMAP.md",
    'echo hi > "' + ROOT + '/ROADMAP.md"', "rm PROMPTS.md", "mv GAME_DESIGN.md x.md",
    "cp other.md GAME_DESIGN.md", "git show HEAD~1:ROADMAP.md > ROADMAP.md",
    "cat > GAME_DESIGN.md <<'EOF'\nnew text\nEOF",
    "{ git rebase master; }", "(cd Code && git reset --hard)",
    'bash -c "git reset --hard"', "bash -c 'git status; git reset --hard'",
    "cat <<'EOF' | bash\ngit status\ngit reset --hard\nEOF",
    "git -c alias.x='reset --hard' x", "git -C . -c alias.x=reset x --hard", "git --config-env=alias.x=Y x",
    "git push $'--force'", "gh api --method=DELETE repos/x/y", "gh api -XDELETE repos/x/y",
    # The design desk's files, reached another way: from their folder, copied over, or with others.
    "cd docs && rm NOTES_LOG.md", "cd docs; echo x >> NOTES_LOG.md", "cd docs\nsed -i 's/a/b/' NOTES_LOG.md",
    "(cd docs && rm NOTES_LOG.md)", "cd docs/plans && rm ../NOTES_LOG.md",
    'cd "' + ROOT + '/docs" && rm NOTES_LOG.md',
    "git -C docs rm NOTES_LOG.md", "git -C docs checkout -- NOTES_LOG.md",
    "cp x.md ROADMAP.md -f", "cp /tmp/save/ROADMAP.md .", "cp /tmp/save/NOTES_LOG.md docs/",
    "mv /tmp/save/ROADMAP.md .", "cp -t . /tmp/save/ROADMAP.md", "cp -r /tmp/save/docs .", "cp /tmp/save/*.md .",
    "cp -r /tmp/save/. .", "cp $(ls /tmp/save/*.md) ROADMAP.md",
    "rm -rf docs", "rm -rf ./docs/", "rm -rf .", "rm -rf do*", "rm *.md", "rm -f docs/*.md", "mv docs docs_old",
    "sed -i 's/a/b/' *.md", "sed -i 's/a/b/' docs/*.md", "git rm -r docs", "git mv docs notes",
    "cmd //c 'rd /s /q docs'",
    "cd Code && rm -rf ..", "cd Code && rm -rf ../docs", "cd Code && rm ../*.md",
    "cd Code; rm -r $CLAUDE_PROJECT_DIR/docs", 'cd "$CLAUDE_PROJECT_DIR" && rm *.md',
    'cd "$REPO" && git checkout -- Code', "cd Code && git checkout -- ../docs", "git -C docs checkout -- plans",
    "rm $PWD/ROADMAP.md", 'rm "$CLAUDE_PROJECT_DIR/ROADMAP.md"', 'echo x > "$(pwd)/ROADMAP.md"',
    # A list of files that comes from another command: it can be every changed file.
    "git diff --name-only | xargs git checkout --", "git checkout -- $(git diff --name-only)",
    "git restore $(git ls-files -m)", "git ls-files -m | xargs git restore", 'git restore ":(top)"',
    # Back in the project's folder after a `cd` that ended, was undone, or went to the top of the repo.
    "(cd UnitTests && dotnet test); rm -rf docs", "pushd UnitTests && dotnet test; popd; rm -rf docs",
    "cd Code && dotnet build; cd - && rm *.md", "X=$(cd docs && pwd); rm -rf docs",
    'bash -c "cd UnitTests && dotnet test"; rm -rf docs', 'cmd //c "cd UnitTests && dotnet test" && rm -rf docs',
    "cd \"$(git rev-parse --show-toplevel)\" && sed -i 's/Old/New/g' *.md",
    'cd Code && rm "$(git rev-parse --show-toplevel)/ROADMAP.md"',
    'cd "$(git rev-parse --show-toplevel)/docs" && rm *.md',
    'rm -rf "$(pwd)/docs"', 'cp /tmp/save/ROADMAP.md "$(pwd)/"',
    # A name that a `$(...)` works out.
    "cp -f $(ls /tmp/save/*.md | head -1) ROADMAP.md -v", "cp $(ls /tmp/save/ROADMAP.md) .",
    # A name that xargs puts at its marker, not at the end.
    "ls /tmp/save/*.md | xargs -I{} cp {} ROADMAP.md", "ls /tmp/save/*.md | xargs -0I % cp % docs/NOTES_LOG.md",
    "ls /tmp/save/*.md | xargs --replace=X install X ROADMAP.md", "ls /tmp/save/*.md | xargs -i cp {} ROADMAP.md",
    "git branch --merged | xargs -rd '\\n' -I{} git branch -D {}", "ls /tmp/save/*.md | xargs -0n 1 -I{} cp {} ROADMAP.md",
    # A `cd` after `then`, `do` or `{` counts once.
    "for d in Code UnitTests; do cd $d; dotnet build; cd ..; done; rm -rf docs", "{ cd docs && rm *.md; }",
    "if [ -d UnitTests ]; then cd UnitTests && dotnet test; cd ..; fi; rm *.md", "if true; then cd docs; rm *.md; fi",
    # The git history, the code or the assets as a whole.
    "rm -rf .git", "rm -rf ./.git/", "rm -rf Code", "rm -rf Code/", "rm -rf Code/*", "rm -rf Assets", "rm -rf A*",
    "cd Code && rm -rf *", "cd Code && rm -rf .", "cd docs && rm -rf ../Code", 'rm -rf "' + ROOT + '/Assets"',
    "git rm -r Code", "git rm -rf Assets", "cd Code && git rm -r .", "rm -rf docs/old Code", 'cmd //c "rd /s /q Code"',
    "ls; rm -rf .git", "rmdir Assets", "cp -r Code /tmp/x && rm -rf Code",
    # A `cd` that fails, or that a shell of its own ran, leaves the shell where it was.
    "cd nosuch; rm -rf docs", "cd nosuch\nrm -rf docs", "cd /tmp/nosuch | cat; rm -rf docs", "cd Code | cat; rm -rf docs",
    "cd /tmp/nosuch || true; rm -rf docs", "cd /tmp/nosuch || echo no; rm -rf docs", "cd nosuch && ls; rm *.md",
    "cd nosuch || { echo no; ls; }; rm -rf docs", "cd nosuch && cd Code; rm -rf docs", "cd nosuch || rm -rf docs",
    "cd nosuch 2>/dev/null; rm *.md", "(cd nosuch; rm -rf docs)", "pushd nosuch; rm -rf docs", "cd nosuch; rm -rf Code",
    "mkdir /tmp/other; cd /tmp/nosuch; rm -rf docs", "ls | cd Code; rm -rf docs",
    "cp -T x.md ROADMAP.md -v", "cp -T x.md ROADMAP.md", 'cp -t "$(pwd)" /tmp/save/ROADMAP.md',
    "sed -i -e 's/a/b/' *.md", "sed -i -es/a/b/ *.md", "sed -i.bak 's/a/b/' *.md", "sed -i --expression='s/a/b/' *.md",
    "perl -pi -e 's/a/b/' *.md", "perl -i -pe's/a/b/' *.md", "sed -i -f fix.sed *.md",
    "git checkout -b x -- .", "git checkout -fb plans",
    # Making a repo public another way, or in a command with a text of several lines.
    "gh api -X PATCH repos/o/r -f visibility=public", "gh api -X PATCH repos/o/r -F private=false",
    "gh api repos/o/r --method PATCH --field private=false", "gh api -XPATCH repos/o/r -fvisibility=internal",
    "gh api repos/o/r --raw-field=visibility=public -X PATCH", "gh api user/repos -f name=x -F private=false",
    "gh repo create x --description 'one\ntwo' --public", "gh repo edit o/r --description 'one\ntwo' --visibility public",
    "gh repo create owner/mygame --public --source=. --push", "gh repo new owner/mygame --public",
]
BASH_PASS = [
    "git -c user.name=x status", "git log --grep alias.x",
    'cp ROADMAP.md "/tmp/ROADMAP_$(date +%F).md"', 'cp ROADMAP.md docs/NOTES_LOG.md "$(mktemp -d)/"',
    'cp -r docs "$(mktemp -d)/"', 'rm -rf "$(mktemp -d)/"', "cp -iv notes.md docs/", "mv -iv notes.md docs/",
    "mv $(find . -maxdepth 1 -name '*.png') docs/", "cp $(find . -name 'shot*.png' | head -1) docs/",
    "find . -name '*.png' | xargs -I{} cp {} docs/", "for d in Code UnitTests; do cd $d; rm *.md; cd ..; done",
    "if [ -d UnitTests ]; then cd UnitTests; rm -rf *; fi", "ls ROADMAP.md | xargs -I{} cp {} /tmp/x/",
    "(cd /tmp/x && rm *.md)", "(cd UnitTests && rm -rf *)", 'cd "$(mktemp -d)" && rm -rf *', "pushd /tmp/x && rm *.md; popd",
    "cd /tmp/x && (true; rm *.md)", "echo $(" * 20 + "date" + ")" * 20,
    "cd docs && rm old_plan.md", "cd docs && cat NOTES_LOG.md", "cd UnitTests && rm -rf *", "cd UnitTests && rm -rf .",
    "cd /tmp/x && cp -r /tmp/kit/* .", 'cd "$T" && rm -rf *', "cd docs/plans && cp /tmp/save/*.md .",
    # Parts of the folders that never go whole; a `cd` that worked, or whose failure stops the rest.
    "rm -f .git/index.lock", "rm -rf Code/Old", "rm -f Code/Old.cs", "rm Code/*.tmp", "rm -rf Assets/old/*", "rm -rf /tmp/x/.git",
    "cd /tmp/x && rm -rf Code", "git rm -r Code/Old", "git rm -r --cached Code", "rm -rf CodeOld", "cd Code && rm -rf Old",
    'cd "' + SCRATCH + '"; rm -rf docs', "cd /tmp/nosuch && ls && rm *.md", "cd /tmp/nosuch &&\n  rm *.md",
    "cd /tmp/nosuch || exit 1; rm *.md", "cd /tmp/nosuch || { echo no; ls; exit 1; }\nrm *.md", "cd /tmp/nosuch || return; rm *.md",
    "mkdir -p /tmp/new/a; cd /tmp/new; rm -rf docs", "cd UnitTests; rm *.md", 'D=$(mktemp -d); cd "$D"; rm *.md',
    "cp -t /tmp/x ROADMAP.md", "cp --target-directory=/tmp/x ROADMAP.md", "sed -i 's/ *= */ = /' notes.txt",
    "perl -pi -e 's/ *= */ = /' notes.txt", "sed -i 's/.*\\.md//' notes.txt", "sed -i -e 's/*/x/' notes.txt",
    "cd docs && git checkout -b plans", "git checkout -b docs", "git checkout -qb docs origin/main",
    "gh api repos/o/r -f description='now public'", "gh repo create x --private --description 'one\ntwo'",
    "gh pr create --title x --body 'gh api:\nuse -X DELETE'", "gh api -X PATCH repos/o/r -F private=true",
    "rm -rf docs/old", "rm -f *.log", "rm -rf */obj",
    "mv notes.md docs/", "mv docs/plans/a.md docs/plans/b.md", "cp ROADMAP.md docs/plans/", "cp -r docs /tmp/backup",
    "cp -r . /tmp/backup", "cp /tmp/pic.png .", "cp -r /tmp/kit/skills .claude/", "git mv docs/plans/a.md docs/b.md",
    "git rm -r --cached .", "git checkout master --", "git checkout $(git rev-parse HEAD~1)",
    "git diff --name-only | xargs git add", "git restore --staged $(git diff --cached --name-only)",
    "git ls-files --deleted | xargs git rm", "sed -i 's/.*/x/' Code/*.cs", "rm -rf $(find . -name '*.tmp')",
    "find . -name '*.orig' -exec rm {} \\;", "find . -name '*.orig' | xargs rm -f", "gh api repos/x/y --method GET",
    "git status", "git log --oneline -10", "git diff", "git add -A", "git add -N .",
    "git add GAME_DESIGN.md ROADMAP.md", "git commit -F msg.txt", "git push", "git push -q",
    "git push origin master", "git push -u origin master", "git push origin m9", "git push --follow-tags",
    "git tag m9", 'git tag -a w1 -m "W1 done"', "git checkout -b try-spike", "git checkout master",
    "git checkout -- Code/Items/ItemVisual.cs", "git switch master", "git restore --staged Code/Foo.cs",
    "git restore --staged .", "git restore --staged GAME_DESIGN.md", "git branch", "git branch -a",
    "git fetch", "git pull", "git branch -d int/CX1-log", "git branch --delete int/CX1-log",
    'git worktree add --detach "../mygame-codex" master', "git worktree list",
    "git worktree prune", "git switch -c int/CX1-log master", "git branch --list -- -D",
    "git branch --del int/CX1-log", "python tools/workbench.py remove ../mygame-spike",
    "git worktree add ../mygame-spike -b spike master", "git log --format=%h --grep=force",
    "git merge --ff-only int/CX1-log", "git apply --index ../mygame-codex-saves/CX1-log.patch",
    "python tools/workbench.py reset CX1-log", "python tools/workbench.py take CX1-log",
    "git add PROMPTS.md", "cat PROMPTS.md", "cat docs/RESUME_PROMPTS_old.md", "git pull --rebase=false", "git rebase --abort", "git push origin feature-docs",
    "git stash", "git stash pop", "git clean -n",
    "git apply -R --index ../mygame-codex-saves/CX1-log.patch", "git checkout -q master",
    "git switch -q master", "git branch -vv", "git branch -c spike spike-copy", "git tag -a w1 -m fixed",
    "git pull -q", "git checkout -qb try-spike", "git log --grep rebase", "git log --grep commit",
    "git -C . status", 'git -C "' + ROOT + '" status', 'git -C "' + ROOT + '" log --oneline -5',
    'cd "' + ROOT + '" && git push -q && git log --oneline -1', "git show HEAD:CLAUDE.md",
    "git diff GAME_DESIGN.md", "git log -- ROADMAP.md", "git show HEAD~1:ROADMAP.md > old_roadmap.md",
    "cat GAME_DESIGN.md", "grep -n D14 ROADMAP.md", 'grep -n "model " GAME_DESIGN.md',
    "grep -c del ROADMAP.md", "grep x GAME_DESIGN.md > out.txt", 'grep -n ">ROADMAP.md" docs/TESTING.md',
    "cp GAME_DESIGN.md /tmp/design_copy.md", "head -3 GAME_DESIGN.md && git diff --stat",
    "sed -n 1,40p ROADMAP.md", "python tools/log.py | tail -20", "cd UnitTests && dotnet test",
    "gh repo view", "gh pr list", "gh repo create owner/playbook --private",
    'git commit -m "W1: hook blocks git reset --hard; git push -f is blocked too"',
    'git commit -m "line one\n\ngit rebase is blocked\nMove GAME_DESIGN.md into the past"',
    "cat > msg.txt <<'EOF'\ngit stash drop is now blocked\ngit push --force too\nrm ROADMAP.md\nEOF",
    "python - <<'EOF'\nimport subprocess\nprint('git reset --hard would be bad')\nEOF",
    "printf 'docs: the design desk'\"'\"'s update to GAME_DESIGN.md > x\\n' > msg.txt",
    'echo "see ROADMAP.md"', "rm -rf UnitTests/TestResults", "sed -i 's/a/b/' PROGRESS.md",
    'git add .claude docs && git commit -q -F "' + ROOT + '/msg.txt" && git push -q',
]
PS_BLOCK = [
    "Copy-Item x.md ROADMAP.md *> $null",
    "Set-Content GAME_DESIGN.md 'x'", "(Get-Content ROADMAP.md) -replace 'a','b' | Set-Content ROADMAP.md",
    "[IO.File]::WriteAllText('GAME_DESIGN.md', 'x')", "& git push --force", "git reset --hard",
    "git status; if ($?) { git reset --hard }", 'powershell -Command "git push -f"',
    'git -C "C:\\Users\\me\\Documents\\S&box Projects\\mygame" push --force',
    '"x" | Out-File ROADMAP.md', 'cmd /c "C:\\Git\\cmd\\git.exe push --force"',
    "Copy-Item x.md ROADMAP.md -Force", "Copy-Item -Path x.md -Destination ROADMAP.md -Force",
    "Copy-Item x.md ROADMAP.md -ErrorAction Stop", "Copy-Item x.md -Dest:ROADMAP.md", "Move-Item x.md ROADMAP.md -Force",
    "Copy-Item C:\\save\\ROADMAP.md . -Force", "Copy-Item C:\\save\\ROADMAP.md", "Remove-Item docs -Recurse -Force",
    "Remove-Item *.md", "Set-Location docs; Remove-Item NOTES_LOG.md", "cd docs; Add-Content NOTES_LOG.md 'x'",
    'Remove-Item "$env:CLAUDE_PROJECT_DIR/ROADMAP.md"', "robocopy C:\\save . /MIR", "git restore (git ls-files -m)",
    "Copy-Item (Join-Path $env:TEMP 'new.md') -Destination ROADMAP.md -Force",
    'Copy-Item -Path "$($p.FullName)" -Destination ROADMAP.md -Force',
    "Copy-Item (Join-Path $env:TEMP 'new.md') ROADMAP.md -Force",
    "Copy-Item (Join-Path $env:TEMP 'ROADMAP.md') . -Force",
    "Push-Location UnitTests; dotnet test; Pop-Location; Remove-Item docs -Recurse -Force",
    "cd (git rev-parse --show-toplevel); Remove-Item docs -Recurse", "cd Code; cd -; Remove-Item docs -Recurse",
    "Remove-Item docs -Exclude *.txt -Recurse", "Copy-Item C:\\save\\ROADMAP.md (Get-Location)",
    "Copy-Item C:\\save\\ROADMAP.md -Destination (Get-Location) -Force",
    "Remove-Item Code -Recurse -Force", "Remove-Item .git -Recurse -Force", "Remove-Item -Path Assets -Recurse",
    "Remove-Item Code/* -Filter *.tmp", "Remove-Item Code -Recurse -Filter *.tmp", "Remove-Item .git -Recurse -Filter *.lock",
    "Remove-Item Code,(Get-ChildItem x -Include *.tmp) -Recurse", "Remove-Item Code/* -Include *.tmp -Recurse",
    "Remove-Item @('Code',(Get-ChildItem x -Include *.tmp).FullName) -Recurse",
    'Remove-Item @("Code","Assets") -Recurse', "Remove-Item -Path @('x', '.git') -Recurse -Force",
    "Remove-Item Code/* -Recurse", "rd Code -Recurse", "Set-Location nosuch; Remove-Item docs -Recurse",
    "cd Code | Out-Null; cd ..; Remove-Item docs -Recurse", "gh api -X PATCH repos/o/r -F private=false",
    "Remove-Item $pwd/ROADMAP.md", "Push-Location C:\\nosuch; Remove-Item *.md; Pop-Location",
]
WINDOWS_BLOCK = [  # (command, is it PowerShell): paths only Windows reads this way
    ('cmd //c "del docs\\NOTES_LOG.md"', False), ("Remove-Item .\\WORKFLOW.md", True),
    ("Copy-Item x.md -Destination .\\ROADMAP.md", True), ('cmd /c "del docs\\NOTES_LOG.md"', True),
    ('cmd /c "echo x > docs\\NOTES_LOG.md"', True), ("Set-Content docs\\notes_log.md 'x'", True),
    ("Remove-Item docs\\*.md", True), ("Remove-Item $pwd\\ROADMAP.md", True), ("Remove-Item Code\\* -Recurse", True),
    ('cmd //c "del /s /q Code\\*.*"', False), ("Remove-Item .\\Code\\ -Recurse", True),
]
PS_PASS = [
    "git checkout main *> $null", "git status *> $null", "Copy-Item (Get-ChildItem . -Filter *.png) docs",
    "Copy-Item ROADMAP.md (Join-Path $env:TEMP 'r.md')",
    'robocopy docs "D:\\backup\\docs_$(Get-Date -Format yyyyMMdd)" /E',
    'Copy-Item docs (Join-Path $env:TEMP "docs_$(Get-Date -Format yyyyMMdd)") -Recurse',
    "Remove-Item C:\\temp\\x\\* -Exclude *.md -Recurse", 'Push-Location "' + SCRATCH + '"; Remove-Item *.md; Pop-Location',
    "git status --short", "Get-Content GAME_DESIGN.md -TotalCount 5",
    "Select-String -Path ROADMAP.md -Pattern D18", "Copy-Item GAME_DESIGN.md -Destination x.md",
    "git commit -m @'\nW1: git stash drop is blocked\nMove ROADMAP.md notes\n'@",
    'git -C "C:\\Users\\me\\Documents\\S&box Projects\\mygame" log --oneline -3',
    "git add -A; if ($?) { git commit -F m.txt }", "Copy-Item ROADMAP.md docs/plans/ -Force",
    "Remove-Item docs/old -Recurse", "Remove-Item (Get-ChildItem . -Filter *.tmp)", "Move-Item notes.md docs/",
    "cd docs; Get-Content NOTES_LOG.md", "robocopy . C:\\backup /MIR", "Copy-Item docs C:\\backup -Recurse",
    "Remove-Item @('Code/Old','x') -Recurse",
    "Remove-Item (Join-Path $env:TEMP 'Code') -Recurse", "Get-ChildItem Code -Recurse -Filter *.tmp | Remove-Item",
    "Remove-Item Code/Old -Recurse", "Remove-Item Code/Old.cs", "cd UnitTests | Out-Null; Remove-Item *.md",
    "Copy-Item -Destination (Join-Path $env:TEMP x) -Path ROADMAP.md",
]
COMMITS = ["git commit -F m.txt", "git add -A && git commit -m x", 'git -C "' + ROOT + '" commit -F m.txt',
           "(cd x && git commit -F m.txt)"]
# Ways of writing a command that once hid it from the hook (found in a real project (SIEGE), 2026-12-23).
# Each shape is tried with each of HIDDEN, which must be seen, and with SHOWN, which must pass. {} is the
# command; {split} is the command broken over two lines after its first word, {cut} in the middle of its
# second.
HIDDEN = ["git push --force", "git reset --hard", "rm GAME_DESIGN.md", "git commit -m x"]
SHOWN = ["git push origin master", "git reset HEAD~1", "cat GAME_DESIGN.md"]
BASH_SHAPES = [
    "{split}", "{cut}", "git add -A && \\\n{}", "git add -A && \\\r\n{}",
    "timeout 60 {}", "timeout -k 5 --signal=KILL 60s {}", "timeout -s KILL 60 {}", "X=1 timeout 60 {}",
    "echo $({})", 'echo "done: $({})"', "x=$({})", 'x="$({})"', "echo $(true; {})", "echo $(echo $({}))",
    "echo `{}`", 'echo "done: `{}`"', "x=`{}`", "cat <<EOF\n$({})\nEOF", "cat <<EOF\n`{}`\nEOF",
    "if {}; then echo ok; fi", "if ! {}; then echo ok; fi", "if true; then {}; fi", "if (true) then {}; fi",
    "while {}; do sleep 1; done", "until {}; do sleep 1; done", "while true; do {}; done",
    "if true; then :; elif {}; then :; fi",
    "true&{}", "true &{}", "sleep 1 & {}", "echo x 2>&1&{}", "true&&{}", "true||{}", "true|{}", "true;{}",
    "bash -c '{}'", 'bash -lc "{}"', "bash -c 'true && {}'", "timeout 60 bash -c '{}'",
    "cat <<'EOF' | bash\n{}\nEOF", "bash <<< '{}'", "eval '{}'",
    "cat <<'EOF'\na path C:\\\nEOF\n{}", "cat <<EOF\na path C:\\\nEOF\n{}",
    "cat <<'EOF'\nit's here\nEOF\n{}", "# don't\n{}", "grep x <<< y\n{}",
    "echo $((1<<2))\n{}", "echo $'it\\'s'; {}", ">out.txt {}", "f() {{ {}; }}; f",
    # An odd first part that made the reader lose its place.
    'x="${{y//"\'"/}}"\n{}', 'x="${{1:-"don\'t know"}}"\n{}', "x=\"${{1:-'\"'}}\"\n{}", "x=\"${{y//'\"'/}}\"\n{}",
    'x="${{y%%" #"*}}"; {}', 'x="${{y%%"<<"*}}"\n{}', 'x="${{1:-$({})}}"',
    'x="$(for f in a b; do case $f in a) echo 1;; esac; done; {})"',
    'x="$(for f in a b; do case $f in a) echo "it\'s";; esac; done)"\n{}',
    "[[ $x =~ ^(#|$) ]] && {}", "[[ $x =~ ^[[:space:]]*(#|$) ]] || {}", "[[ $x =~ (a|b)# ]] && {}",
    "[[ -n $({}) ]]", "(({}) && (echo x))", "(({}); (echo x))", "echo $(( (1+2)*(3) ))\n{}",
    "echo \\$'a\\'; {}", "x=\"${{y//$'\\''/ }}\"\n{}", "echo $[1<<2]\n{}",
    'cmd //c "{}"', "trap '{}' EXIT", "git submodule foreach '{}'", "git submodule foreach --recursive {}",
    "find . -name x -exec {} \\;", "command -p {}", "command -- {}", "xargs --max-procs 4 {}", "dash -c '{}'",
]
PS_SHAPES = [
    "{split}", "git add -A; `\n{}", "git add -A; `\r\n{}", "$x = {}", "$x={}", "[string]$x = {}", "$a, $b = {}",
    "$env:X = {}", "$x = $y = {}", "$null = {}", "[void]({})", "echo $({})", '"done: $({})"', "@({})", "({})",
    '@"\n$({})\n"@', "if ({}) {{ 1 }}", "if ($?) {{ {} }}", "if ($?) {{{}}}", "while ({}) {{ 1 }}",
    "if ($?) {{ 1 }} else {{ {} }}", "&{}", "& {}", "1 | % {{ {} }}", "# don't\n{}", "<# don't #> {}",
    "powershell -NoProfile -Command '{}'", "powershell '{}'", "bash -c '{}'", "iex '{}'",
    "function F {{ param($a) {} }}", "function F {{ param([string]$a = 'x') {} }}",
    "Start-Job -ScriptBlock {{ param($x) {} }} -ArgumentList 1", "$h = @{{ x = {} }}",
    "Write-Output \u201cit's\u201d; {}", 'cmd /c "{}"', 'cmd /c "echo don\'t & {}"', 'cmd /c "call {}"',
    'cmd /c "if exist x {}"', 'cmd /c "if not exist x ({}) else echo y"', 'cmd /c "start /b {}"',
    'cmd /c "for %f in (a b) do {}"', 'cmd /c "echo x 2>&1 && {}"',
]
MESSAGES = [  # a commit message that only names a forced push
    "git commit -m \"$(cat <<'EOF'\ndon't use git push --force\nor `git reset --hard`; it's \"blocked\"\nEOF\n)\"",
    "git commit -m \"$(cat <<'EOF'\ndon't use git push --force\nEOF)\"",
    "git commit -m 'git push --force is blocked'", 'git commit -m "x; git push --force \\"y\\" is blocked"',
    "git commit -m 'line one \\\ngit push --force'", "git commit -F - <<'EOF'\n$(git push --force) is blocked\nEOF",
]
STILL_PASS = [
    "git status 2>&1", "git push origin master 2>&1 | tail -3", "git fetch >&2", "git status &> out.txt",
    'cd "' + ROOT + '" && git status', "cd " + ROOT.replace("&", "\\&").replace(" ", "\\ ") + " && git status",
    "echo '$(git push --force)'", "echo '`git push --force`'", "cat <<'EOF'\n$(git push --force)\nEOF",
    "true # git push --force", "echo \\$(date)", "timeout 60 git status", "xargs -0 grep -l del ROADMAP.md",
    "(rm x.txt; cat ROADMAP.md)", "wc -l < ROADMAP.md", "echo $((1 << 2)) $((3 > 2))",
    "[[ $x > ROADMAP.md ]]", "command -v git", "find . -name ROADMAP.md -exec grep -n D18 {} +",
    'cmd //c "type ROADMAP.md & echo git push --force"', "trap - EXIT", "git submodule foreach git status",
]


def shape_commands(shape, command, ps):
    first, second, *rest = command.split(" ")
    esc = "`" if ps else "\\"
    split = first + " " + esc + "\n" + " ".join([second] + rest)
    cut = first + " " + second[:2] + "\\\n" + " ".join([second[2:]] + rest)
    return shape.format(command, split=split, cut=cut)


def hidden_check():
    bad = []
    for shapes, ps in ((BASH_SHAPES, False), (PS_SHAPES, True)):
        for shape in shapes:
            for command in HIDDEN + SHOWN:
                c = shape_commands(shape, command, ps)
                commit = command.startswith("git commit")
                got, blocked = guard.is_commit(c, ps), guard.check_command(c, ps)
                if got != commit or bool(blocked) != (command in HIDDEN and not commit):
                    bad.append(("HIDDEN" if command in HIDDEN else "SHOULD PASS") + (" (PS)" if ps else "")
                               + ": " + repr(c) + (" -> " + blocked if blocked else ""))
    for c in MESSAGES:
        if guard.check_command(c) or not guard.is_commit(c):
            bad.append("A COMMIT MESSAGE READ AS A COMMAND: " + repr(c))
    for c in STILL_PASS:
        if guard.check_command(c) or guard.is_commit(c):
            bad.append("SHOULD PASS: " + repr(c) + " -> " + str(guard.check_command(c)))
    return bad


# In a scratch git folder: does a change to only this file make a commit run the tests?
CHANGED_FILES = [
    ("Code/Game.cs", True), ("UnitTests/GameTests.cs", True), ("tools/log.py", True),
    ("Assets/maps/Old Town/Main.SCENE", True), ("Assets/Door.PREFAB", True),
    ("Editor/Sign.CSX", True), ("Assets/doors/Door.Action", True),
    ("docs/SYSTEMS.md", True), ("game.sbproj", True),
    ("PROGRESS.md", False), ("docs/scenes.md", False), ("docs/old.scene", False),
    ("Assets/scenes/main.scene_c", False), ("Assets/models/box.vmdl", False),
]
NOT_COMMITS = ["git log --grep commit", "git status", 'echo "git commit"', "cat <<'EOF' > m\ngit commit\nEOF"]


def changed_files_check():
    bad, real_run, test_runs, saved = [], subprocess.run, [], {}

    def run(args, **kw):  # git is real; the simulated test process always fails here
        if args[0] not in ("dotnet", sys.executable):
            return real_run(args, **kw)
        test_runs.append(args[0])
        return subprocess.CompletedProcess(args, 1, "Failed T", "")

    folder = tempfile.mkdtemp()
    try:
        # Git tells what it starts where the real repo is; this must never touch that one.
        saved = {k: os.environ.pop(k) for k in list(os.environ)
                 if k.startswith("GIT_") or k == "CLAUDE_PROJECT_DIR"}
        subprocess.run(["git", "init", "-q", folder], check=True, capture_output=True)
        os.environ["CLAUDE_PROJECT_DIR"] = folder
        os.mkdir(os.path.join(folder, "UnitTests"))
        os.makedirs(os.path.join(folder, "tools", "tests"))
        if guard.code_changed():
            bad.append("AN EMPTY FOLDER COUNTS AS CHANGED")
        guard.subprocess.run = run
        for path, want in CHANGED_FILES:
            full = os.path.join(folder, *path.split("/"))
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w") as f:
                f.write("x")
            if guard.code_changed() != want:
                bad.append(("CHANGE NOT SEEN: " if want else "CHANGE SHOULD NOT COUNT: ") + path)
            test_runs.clear()
            event = {"tool_name": "Bash", "tool_input": {"command": "git commit --dry-run"}}
            code, msg = guard.decide(event)
            if test_runs or code != (2 if want else 0) or (want and "untracked" not in msg):
                bad.append(f"UNSTAGED INPUT {path}: {code}, {msg}")
            subprocess.run(["git", "add", "--", path], cwd=folder, check=True, capture_output=True)
            code, msg = guard.decide(event)
            runner = sys.executable if path.startswith("tools/") else "dotnet"
            if test_runs != ([runner] if want else []) or code != (2 if want else 0):
                bad.append(f"FAILING TESTS, {path} CHANGED: tests {test_runs}, exit code {code}, {msg}")
            os.remove(full)
            subprocess.run(["git", "add", "--", path], cwd=folder, check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError) as e:
        bad.append(f"THE SCRATCH GIT FOLDER FAILED: {e}")
    finally:
        guard.subprocess.run = real_run
        os.environ.pop("CLAUDE_PROJECT_DIR", None)
        os.environ.update(saved)
        shutil.rmtree(folder, ignore_errors=True)
    return bad


def wiring_check():
    """Does .claude/settings.json send the hook every tool guard.py knows, and no tool it doesn't know (it
    would let that one's calls through)? A matcher is a list of names or, with other characters, a pattern."""
    try:
        with open(os.path.join(HERE, "..", "settings.json"), encoding="utf-8") as f:
            entries = json.load(f)["hooks"]["PreToolUse"]
    except (OSError, ValueError, KeyError) as e:
        return ["SETTINGS NOT READ: " + repr(e)]
    matchers = [e.get("matcher") or "*" for e in entries if "guard.py" in json.dumps(e.get("hooks"))]
    tools = guard.BASH_TOOLS + guard.POWERSHELL_TOOLS + guard.EDIT_TOOLS
    names, patterns = set(), []
    for m in matchers:
        if re.fullmatch(r"[\w\s,|-]+", m):
            names |= set(re.split(r"\s*[|,]\s*", m.strip()))
        else:
            patterns.append("" if m == "*" else m)
    return (["NOT SENT TO THE HOOK BY settings.json: " + t for t in tools
             if t not in names and not any(re.search(p, t) for p in patterns)]
            + ["SENT BY settings.json, BUT NOT IN guard.py's LISTS OF TOOLS: " + n for n in sorted(names - set(tools))])


def make_project():
    for folder in (".git", "Code", "UnitTests", "Assets", os.path.join("docs", "plans")):
        os.makedirs(os.path.join(PROJECT, folder))
    for name in guard.PROTECTED:
        if "*" not in name:
            path = os.path.join(PROJECT, *name.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("x")
    os.environ["CLAUDE_PROJECT_DIR"] = PROJECT


def selftest():
    import test_guard
    windows = os.name == "nt"
    try:
        make_project()
        bad = check_all(windows)
        tests = unittest.defaultTestLoader.loadTestsFromModule(test_guard)
        if not unittest.TextTestRunner().run(tests).wasSuccessful():
            bad.append("COMMIT OR HOOK BEHAVIOUR CHECKS FAILED")
    finally:
        shutil.rmtree(SCRATCH, ignore_errors=True)
    for line in bad:
        print(line)
    print("selftest:", "OK" if not bad else str(len(bad)) + " problem(s)",
          "" if windows else f"({len(WINDOWS_BLOCK) + 1} cases that only Windows reads that way were skipped)")
    sys.exit(1 if bad else 0)


def check_all(windows):
    bad = []
    for c, ps in WINDOWS_BLOCK if windows else ():
        if not guard.check_command(c, ps):
            bad.append("SHOULD BLOCK (Windows): " + repr(c))
    for cases, ps, want in [(BASH_BLOCK, False, True), (BASH_PASS, False, False),
                            (PS_BLOCK, True, True), (PS_PASS, True, False)]:
        for c in cases:
            got = guard.check_command(c, ps)
            if bool(got) != want:
                bad.append(("SHOULD BLOCK" if want else "SHOULD PASS") + (" (PS)" if ps else "")
                           + ": " + repr(c) + ("" if want else " -> " + str(got)))
    for c in COMMITS:
        if not guard.is_commit(c):
            bad.append("COMMIT NOT SEEN: " + repr(c))
    for c in NOT_COMMITS:
        if guard.is_commit(c):
            bad.append("FALSE COMMIT: " + repr(c))
    for p, want in [("GAME_DESIGN.md", True), ("./ROADMAP.md", True), ("docs/ROADMAP.md", False),
                    ("PROGRESS.md", False), ("CLAUDE.md", False), (os.path.join(PROJECT, "WORKFLOW.md"), True),
                    (os.path.join(PROJECT, "workflow.md"), windows), ("docs/NOTES_LOG.md", True),
                    (os.path.join(PROJECT, "docs", "NOTES_LOG.md"), True), ("NOTES_LOG.md", False),
                    ("docs/DESIGN_HISTORY.md", True), ("DESIGN_HISTORY.md", False),
                    ("PROMPTS.md", True), ("./PROMPTS.md", True), ("docs/PROMPTS.md", False),
                    ("RESUME_PROMPTS.md", False), ("docs/CODEX.md", False), (None, False)]:
        if bool(guard.check_edit(p)) != want:
            bad.append("EDIT RULE WRONG: " + str(p))
    events = [
        ({"tool_name": "PowerShell", "tool_input": {"command": "git reset --hard"}}, 2),
        ({"tool_name": "mcp__terminal__run_in_terminal", "tool_input": {"command": "git push -f"}}, 2),
        ({"tool_name": "Bash", "tool_input": {"command": "git commit -F m.txt"}}, 2),
        ({"tool_name": "Bash", "tool_input": {"command": "git status"}}, 0),
        ({"tool_name": "Write", "tool_input": {"file_path": "ROADMAP.md"}}, 2),
        ({"tool_name": "Read", "tool_input": {"file_path": "ROADMAP.md"}}, 0),
        # A `cd` in an earlier command: Claude Code says where the shell is now.
        ({"tool_name": "Bash", "tool_input": {"command": "rm NOTES_LOG.md"}, "cwd": os.path.join(PROJECT, "docs")}, 2),
        ({"tool_name": "Bash", "tool_input": {"command": "rm NOTES_LOG.md"}, "cwd": PROJECT}, 0),
        ({"tool_name": "Bash", "tool_input": {"command": "rm ROADMAP.md"}, "cwd": os.path.join(PROJECT, "docs")}, 2),
        ({"tool_name": "Bash", "tool_input": {"command": "rm *"}, "cwd": os.path.join(PROJECT, "docs")}, 2),
        ({"tool_name": "Bash", "tool_input": {"command": "rm *"}, "cwd": os.path.join(PROJECT, "Code")}, 2),
        ({"tool_name": "Bash", "tool_input": {"command": "rm *"}, "cwd": os.path.join(PROJECT, "UnitTests")}, 0),
        # The Terminal panel's tab isn't always in the folder that comes with it.
        ({"tool_name": guard.TERMINAL_TOOL, "tool_input": {"command": "Remove-Item docs -Recurse"}, "cwd": SCRATCH}, 2),
        ({"tool_name": guard.TERMINAL_TOOL, "tool_input": {"command": "git status"}, "cwd": SCRATCH}, 0),
        ({"tool_name": "Bash", "tool_input": {"command": "cd .. && rm *.md"}, "cwd": os.path.join(PROJECT, "Code")}, 2),
    ]
    for event, want in events:  # the test run and the change check are faked
        code, _ = guard.decide(event, tests=lambda: "1 failed", changed=lambda: True)
        if code != want:
            bad.append("EVENT WRONG: " + str(event) + " -> " + str(code))
    code, _ = guard.decide({"tool_name": "Bash", "tool_input": {"command": "git commit -F m.txt"}},
                           tests=lambda: "1 failed", changed=lambda: False)
    if code != 0:
        bad.append("DOCS-ONLY COMMIT BLOCKED")
    return bad + hidden_check() + wiring_check() + changed_files_check()
