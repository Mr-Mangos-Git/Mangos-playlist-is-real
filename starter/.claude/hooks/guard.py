#!/usr/bin/env python3
"""The project's safety hook for Claude Code (a PreToolUse hook). Adapted from the hook of a real project
(SIEGE): README.md here says what was tested, and what still gets past it.

Before Claude Code runs a tool, it:
  1. shell commands (Bash, Monitor, PowerShell, the Terminal panel): blocks git commands that destroy
     work or rewrite pushed history, the GitHub deletes in GH_RULES, and making a repository public;
  2. shell commands: blocks writes to, and reverts of, the design desk's files (PROTECTED below), and
     deleting the git history, the code or the assets as a whole (KEPT);
  3. Edit, Write and any tool added to EDIT_TOOLS: blocks edits to those files;
  4. shell commands: on `git commit` while Code/, UnitTests/, a scene or prefab in Assets/, or a
     script asset (GAME_FILES below) has changes, runs the unit tests first and blocks the commit
     if they fail (or can't run); likewise the Python tools' tests
     (tools/tests) while tools/ has changes, if that folder exists.

Branches and worktrees: making them is allowed; removing them only in
the forms that can't lose work: `git branch -d` (git refuses an unmerged branch) and
`python tools/workbench.py remove <folder>` (refuses a worktree with changes, or whose commit is on
no branch); plain `git worktree remove` is blocked. (tools/workbench.py comes from a Codex helper
set-up that the playbook doesn't include; a project without it simply can't
remove worktrees from Claude Code, which is the safe default.)
Git accepts a long option cut short (`--for`, even `--f`, for `--force`) and short options bundled
(`-qf` = `-q -f`), so options are read that way too.

It reads a command line the way a shell does (quotes, here-strings, heredocs, `git -C "<path>"`),
so text inside a commit message is never taken for a command, and a command inside `$(...)`,
`bash -c "..."`, `if ...` or after `timeout 60` is (the shapes: guard_selftest.py). If it crashes on a
shell command it blocks it; on an edit it allows it, so a broken hook can always be fixed with the Edit
tool.

Exit code 0 lets the tool run; exit code 2 blocks it and shows the message to Claude.
`python .claude/hooks/guard.py --selftest`, run from the project folder, checks every rule.
"""
import fnmatch
import functools
import glob
import json
import os
import re
import subprocess
import sys

# The design desk writes these; the builder commits them as they are but never edits them.
PROTECTED = ("GAME_DESIGN.md", "ROADMAP.md", "PROMPTS.md", "WORKFLOW.md", "docs/NOTES_LOG.md",
             "docs/DESIGN_HISTORY.md")
PROTECTED_RE = re.compile(r"(?<![A-Za-z0-9_])(?:GAME_DESIGN|ROADMAP|PROMPTS|WORKFLOW|NOTES_LOG|DESIGN_HISTORY)"
                          r"\.md\b", re.IGNORECASE)  # the same names as PROTECTED

# Folders that are never deleted whole; parts of them can go.
KEPT = (".git", "Code", "Assets")

# A change to any of these runs the unit tests before a commit. The scenes, prefabs and script assets
# are here because the "logic lives in Code/" test reads them (docs/CODING_STANDARDS.md §1.8).
# In git's own path rules `*` also matches folders, and (icase) ignores capitals.
GAME_FILES = ("Code", "UnitTests", ":(icase)Assets/*.scene", ":(icase)Assets/*.prefab",
              ":(icase)*.csx", ":(icase)*.action")

BASH_TOOLS = ("Bash",)  # Claude Code sends the commands its Monitor tool starts as Bash ones
TERMINAL_TOOL = "mcp__terminal__run_in_terminal"  # the desktop app's Terminal panel
POWERSHELL_TOOLS = ("PowerShell", TERMINAL_TOOL)
EDIT_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
SHELLS = ("bash", "sh", "dash", "zsh", "pwsh", "powershell", "cmd")

# Commands that change or remove the files they name (Bash and PowerShell spellings).
DELETE_VERBS = {"rm", "del", "erase", "unlink", "shred", "remove-item", "ri", "rd", "rmdir"}
MOVE_VERBS = {"mv", "move", "ren", "rename", "rename-item", "rni", "move-item", "mi"}
WRITE_VERBS = DELETE_VERBS | MOVE_VERBS | {
    "truncate", "tee", "tee-object", "set-content", "sc", "add-content", "ac", "out-file",
    "clear-content", "clc", "new-item", "ni", "dd"}
# Commands that copy: only where they put it is written (the last file named, or -Destination).
COPY_VERBS = {"cp", "copy", "copy-item", "cpi", "xcopy", "robocopy", "install", "rsync"}
# A copy's or a move's options that say where to, and its other options with a value of their own
# (PowerShell's may be cut short; a name in `files` is one more file).
WHERE_TO = re.compile(r"(?:-des\w*|(?-i:-t)|--target-directory)(?:[:=](.+))?", re.IGNORECASE)  # cp's -T is another
HAS_VALUE = re.compile(r"-(?P<files>pat\w*|lit\w*|lp)|-(?:fil\w*|in\w+|exc\w*|cred\w*|froms\w*|tos\w*"
                       r"|(?:error|warning)\w+|ea|wa|ev|wv|ov|ob|out\w+)|-S|--suffix", re.IGNORECASE)
CD_VERBS = {"cd", "chdir", "pushd", "set-location", "push-location", "sl"}
BACK_VERBS = {"popd", "pop-location"}
MAKE_VERBS = {"mkdir", "md", "new-item", "ni"}
# Words that can stand in front of the real command, and commands that run the command after them
# (with their options that take a value).
LEAD = {"{", "!", "if", "then", "elif", "else", "elseif", "while", "until", "do", "time", "coproc",
        "return", ".", "sudo", "command", "builtin", "exec", "nohup", "env", "xargs", "timeout", "nice",
        "stdbuf", "setsid", "winpty"}
VALUE_OPTIONS = {"sudo": ("-u", "-g", "-p", "-C", "-D", "-h"), "exec": ("-a",), "env": ("-u", "-C"),
                 "xargs": ("-n", "-I", "-P", "-d", "-L", "-s", "-a", "-E", "--max-args",
                           "--max-procs", "--delimiter", "--arg-file"), "command": (), "nice": ("-n",),
                 "timeout": ("-s", "-k", "--signal", "--kill-after"), "stdbuf": ("-i", "-o", "-e"),
                 "time": ("-f", "-o")}
ASSIGNMENT = re.compile(r"\w+(\[[^\]]*\])?\+?=")
# Words after which a new command starts inside one command (`function f { git ... }`).
STARTERS = ("{", "then", "do", "else", "-exec", "-execdir", "-ok", "-okdir")
GH_RULES = [  # read in the words after `gh`; a text among them may have several lines
    (r"\b(repo|release|label)\s+delete\b", "deleting something on GitHub"),
    (r"^api\b.*(-X|--method)[\s=]*DELETE\b", "deleting something on GitHub"),
    (r"^api\b.*(-f|--field|--raw-field)[\s=]*(visibility=(public|internal)|private=false)\b",
     "changing who can see the GitHub repository"),
    (r"^repo\s+edit\b.*--visibility", "changing who can see the GitHub repository"),
    (r"^repo\s+(create|new)\b.*--public\b", "making a GitHub repository that everyone can see"),
]
FORCE = "force-pushing"
DISCARD = "throwing away uncommitted changes"
REWRITE = "rewriting history"
WHOLE = "deleting " + ", ".join(KEPT[:-1]) + " or " + KEPT[-1] + " as a whole"


def project_dir():
    return os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


# ------------------------------------------------------------------ reading a command line

class Inner(str):
    """A word from inside a `$(...)` or brackets. The command around them has it too, after a `$()`."""


def own(words):
    """A command's own words, without the ones inside its `$(...)`."""
    return [w for w in words if not isinstance(w, Inner)]


def stands_for(inner):
    """What stands in a command for a `$(...)` with these words in it."""
    return {"pwd": "$PWD", "get-location": "$PWD", "git rev-parse --show-toplevel": "$CLAUDE_PROJECT_DIR"}.get(
        " ".join(inner).lower(), "$()")


# In a Reader's `commands`, round the ones that a shell of their own runs: a `cd` in them ends with them.
IN, OUT = ([], "(", []), ([], ")", [])
# What stands between two commands there: it says whether the second one runs when the first one fails.
JOINS = {join: ([], join, []) for join in ("&&", "||", "|", "&", ";")}


def verb_of(word):
    w = re.split(r"[\\/]", word.lower())[-1]
    return w[:-4] if w.endswith(".exe") else w


def strip_lead(words):
    """The words from the real command on: past `then`, `X=1`, `timeout 60`, `xargs -n 1`, ..."""
    while words:
        v = verb_of(words[0])
        if ASSIGNMENT.match(words[0]):
            words = words[1:]
        elif v == "return" and re.fullmatch(r"(\d+|\$\?)?", "".join(words[1:])):
            break
        elif v in LEAD:
            words, mark = words[1:], None
            while v in VALUE_OPTIONS and words and words[0].startswith("-"):
                m = v == "xargs" and re.fullmatch(r"(?:-[0oprtx]*([iI])|--replace=?)(.*)", words[0])
                if m:  # `-I{}`, `-0I {}`, `-i`, `--replace=X`: the marker that a name takes the place of
                    mark = m[2] or (words[1] if m[1] == "I" and words[1:] else "{}")
                two = m and m[1] == "I" and not m[2] or v == "xargs" and re.fullmatch(r"-[0oprtx]+[nPdLsaE]", words[0])
                words = words[2 if two or words[0] in VALUE_OPTIONS[v] else 1:]
            if v == "timeout":
                words = words[1:]
            elif v == "xargs":  # it adds words this can't see, as a `$(...)` does: at the end, or at its marker
                words = [type(w)(w.replace(mark, "$()")) for w in words] if mark else [*words, "$()"]
        else:
            break
    return words


def commands_in(words):
    """Every command these words hold, each once: the words themselves, and what follows a starter word."""
    starts = [list(words)] + [words[k + 1:] for k, w in enumerate(words) if w in STARTERS]
    found = [w for w in map(strip_lead, starts) if w]
    return [w for k, w in enumerate(found) if w not in found[:k]]


def shell_script(words):
    """What a command gives a shell to run (`bash -c "..."`, `eval ...`): (text, which shell)."""
    v, rest = verb_of(words[0]), words[1:]
    if v == "eval":
        return " ".join(rest), "bash"
    if v == "trap":
        return (rest[0] if rest else ""), "bash"
    if v == "git":
        sub, args = git_parts(rest)
        if sub == "submodule" and "foreach" in args:
            args = args[args.index("foreach") + 1:]
            return " ".join(args[1:] if args[:1] == ["--recursive"] else args), "bash"
    if v in ("iex", "invoke-expression"):
        return " ".join(w for w in rest if w.lower() != "-command"), "powershell"
    if v in ("pwsh", "powershell"):  # with no option that says so, what's left is a command too
        while rest and rest[0][:1] in ("-", "/"):
            name = "-" + rest[0][1:].lower()
            if len(name) > 1 and "-command".startswith(name):
                return " ".join(rest[1:]), "powershell"
            takes_value = name.startswith(("-ex", "-ep", "-w", "-v", "-in", "-o", "-ps", "-conf"))
            rest = rest[2 if takes_value else 1:]
        return " ".join(rest), "powershell"
    if v == "cmd":
        k = next((k for k, w in enumerate(rest) if re.match(r"//?[ck]$", w, re.I)), None)
        return (" ".join(rest[k + 1:]) if k is not None else ""), "cmd"
    if v in SHELLS:
        k = next((k for k, w in enumerate(rest) if re.fullmatch(r"-[a-zA-Z]*c[a-zA-Z]*", w)), None)
        after = [w for w in rest[k + 1:] if not w.startswith("-")] if k is not None else []
        return (after[0] if after else ""), "bash"
    return "", ""


def strip_cmd_lead(words):
    """The same as strip_lead for Windows' cmd: past `call`, `start /b`, `if exist x`, ..."""
    while words:
        v = words[0].lower()
        if v in ("", "call", "do", "else"):
            words = words[1:]
        elif v == "start":
            words = words[1:]
            while words and (not words[0] or words[0].startswith("/")):
                words = words[1:]
        elif v == "if":
            words = words[1:]
            while words and words[0].lower() in ("/i", "not"):
                words = words[1:]
            one = bool(words) and "==" in words[0].strip("=")  # a==b
            two = bool(words) and words[0].lower() in ("exist", "defined", "errorlevel")
            words = words[1 if one else 2 if two else 3:]
        else:
            break
    return words


class Reader:
    """Reads a command line the way the shell does. `commands` gets every command in it as (words with
    the quotes gone, the text as written, the files it redirects to), the ones inside `$(...)`,
    backticks, brackets, `bash -c "..."` and a heredoc fed to a shell included. With `quoted`, the
    text is a heredoc's or a here-string's: only its `$(...)` and backticks are commands."""

    def __init__(self, text, powershell, depth=0, quoted=False):
        if depth > 8:
            raise RecursionError
        self.s, self.ps, self.depth = text.replace("\r\n", "\n"), powershell, depth
        if powershell:  # it reads curly quotes as plain ones
            self.s = re.sub("[\u201c-\u201e]", '"', re.sub("[\u2018-\u201b]", "'", self.s))
        self.esc = "`" if powershell else "\\"
        self.ends = " \t\n;|&>(),{}" if powershell else " \t\n;|&<>()"  # what ends a word
        self.commands, self.words = [], []  # words: the ones of the commands at this level of brackets
        if quoted:
            self.in_quotes(0, "")
        else:
            self.script(0, "", [])

    def sub(self, text, powershell, quoted=False):
        """Read a text that a shell of its own runs. Returns its words."""
        reader = Reader(text, powershell, self.depth + 1, quoted)
        self.commands += [IN, *reader.commands, OUT]
        return [Inner(w) for w in reader.words]

    def cmd_script(self, text):
        """Read a command line of Windows' cmd: only `"` quotes there, and a backslash is just that."""
        text = re.sub(r"\d?>>?&\d", "", text)
        for part in re.findall(r'(?:"[^"]*"?|\^.|[^&|()\n"^])+', text):
            words, redirects, into = [], [], False
            for w in re.findall(r'(?:"[^"]*"?|[^\s<>"])+|>>?|<', part):
                if w in (">", ">>"):
                    into = True
                    continue
                w = w.replace('"', "").replace("^", "")
                (redirects if into else words).append(w if words or into else w.lstrip("@"))
                into = False
            if redirects:
                self.commands.append(([], part, redirects))
            for command in commands_in(strip_cmd_lead(words)):
                self.add(command, part)

    def add(self, command, text):
        """Keep a command, and read what it gives another shell to run."""
        self.commands.append((command, text, []))
        script, shell = shell_script(command)
        if script and shell == "cmd":
            self.commands.append(IN)
            self.cmd_script(script)
            self.commands.append(OUT)
        elif script:
            self.sub(script, shell == "powershell")

    def nest(self, i, close, heredocs):
        """Read the commands from i to the closing bracket. Returns (the place after it, their words)."""
        first, around, self.words = len(self.commands), self.words, []
        i = self.script(i, close, heredocs)
        inner, self.words = [Inner(w) for w in self.words], around
        if not self.ps:  # bash's brackets are a shell of their own, PowerShell's aren't
            self.commands[first:] = [IN, *self.commands[first:], OUT]
        return i, inner

    def backticks(self, i):
        j = i + 1
        while j < len(self.s) and self.s[j] != "`":
            j += 2 if self.s[j] == "\\" else 1
        return j + 1, self.sub(re.sub(r"\\([$`\\\"])", r"\1", self.s[i + 1:j]), False)

    def arithmetic(self, i):
        """The place after `((...))`, or 0 when this `((` is two brackets with commands in them."""
        depth = 0
        for j in range(i, len(self.s)):
            if self.s[j] == "(":
                depth += 1
            elif self.s[j] == ")":
                depth -= 1
                if depth == 1:  # the inner bracket closes: only `))` makes it arithmetic
                    if self.s[j + 1:j + 2] != ")":
                        return 0
                    self.sub(self.s[i + 2:j], False, quoted=True)
                    return j + 2
        return 0

    def substitution(self, i):
        """A `$(...)` or backticks starting at i: (the place after it, its words), or None."""
        if self.s.startswith("$(", i):
            end = 0 if self.ps or not self.s.startswith("$((", i) else self.arithmetic(i + 1)
            return (end, []) if end else self.nest(i + 2, ")", [])
        if not self.ps and self.s[i] == "`":
            return self.backticks(i)
        return None

    def single(self, i, escapes):
        """The place after a single-quoted text starting at i (`$'it\\'s'` has escapes)."""
        s, j = self.s, i + 1
        while j < len(s) and (s[j] != "'" or (self.ps and s[j + 1:j + 2] == "'")):
            j += 2 if s[j] == "'" or (escapes and s[j] == "\\") else 1
        return j + 1

    def parameter(self, i):
        """The place after a bash `${...}` inside double quotes, whose own quotes come in pairs."""
        s, i = self.s, i + 2
        while i < len(s) and s[i] != "}":
            if s[i] == "\\":
                i += 2
            elif s[i] == '"':
                i, _ = self.in_quotes(i + 1, '"')
            elif s[i] == "'":
                i = self.single(i, s[i - 1] == "$")
            elif s.startswith("${", i):
                i = self.parameter(i)
            else:
                inner = self.substitution(i)
                i = inner[0] if inner else i + 1
        return i + 1

    def in_quotes(self, i, close):
        """Read double-quoted text from i. Returns (the place after the closing quote, the text)."""
        s, out = self.s, []
        while i < len(s):
            if s[i] == close:
                if not (self.ps and s[i + 1:i + 2] == close):  # "" is a quote in PowerShell
                    break
                out.append(close)
                i += 2
            elif s[i] == self.esc and i + 1 < len(s):
                keep = not self.ps and s[i + 1] not in '$`"\\\n'
                out.append("\\" + s[i + 1] if keep else "" if s[i + 1] == "\n" else s[i + 1])
                i += 2
            elif not self.ps and s.startswith("${", i):
                j = self.parameter(i)
                out.append(s[i:j])
                i = j
            else:
                inner = self.substitution(i)
                out.append(stands_for(inner[1]) if inner else s[i])
                i = inner[0] if inner else i + 1
        return i + 1, "".join(out)

    def word(self, i, ends):
        """Read one word from i. Returns (the place after it, the word, words from a `$(...)` in it)."""
        s, out, extra, dollar = self.s, [], [], -1  # dollar: the place after a `$` that isn't escaped
        while i < len(s) and s[i] not in ends:
            c = s[i]
            here = re.compile(r"@(['\"])[ \t]*\n").match(s, i) if self.ps else None
            if here:  # a here-string
                close = s.find("\n" + here.group(1) + "@", here.end() - 1)
                close = len(s) if close < 0 else close
                out.append(s[here.end():close])
                if here.group(1) == '"':
                    self.sub(out[-1], True, quoted=True)
                i = close + 3
            elif c == self.esc and i + 1 < len(s):
                if self.ps and s[i + 1] == "\n":
                    break
                out.append("" if s[i + 1] == "\n" else s[i + 1])
                i += 2
            elif c == "'":
                escapes = not self.ps and dollar == i
                if escapes:
                    out.pop()
                j = self.single(i, escapes)
                out.append(s[i + 1:j - 1])
                i = j
            elif c == '"':
                i, text = self.in_quotes(i + 1, '"')
                out.append(text)
            elif s.startswith("${", i):
                i, text, more = self.word(i + 2, "}")
                out.append("${" + text + "}")
                extra += more
                i += 1
            elif not self.ps and re.compile(r"\$\[[^\]\n]*\]").match(s, i):  # $[1<<2], old arithmetic
                j = s.index("]", i)
                self.sub(s[i + 2:j], False, quoted=True)
                out.append("$[]")
                i = j + 1
            else:
                inner = self.substitution(i)
                if inner:
                    i, words = inner
                    extra += words
                    out.append(stands_for(words))
                else:
                    out.append(c)
                    i += 1
                    dollar = i if c == "$" else -1
        return i, "".join(out), extra

    def heredoc_bodies(self, i, heredocs, close):
        """Read the bodies of the heredocs started on the line before i: (the place after, the bodies)."""
        s, bodies = self.s, []
        while heredocs:
            delim, tabs, plain = heredocs.pop(0)
            body, joined = [], ""
            while i < len(s):
                j = s.find("\n", i)
                j = len(s) if j < 0 else j
                line = s[i:j].lstrip("\t") if tabs else s[i:j]
                if line == delim:
                    if not joined:
                        i = j + 1
                        break
                    self.sub(s[j + 1:], False)  # bash reads on here; be safe and read it both ways
                elif close == ")" and line.startswith(delim) and ")" in line[len(delim):] and not joined:
                    i = j - len(line) + len(delim)
                    break
                body.append(line)
                joined = plain and re.search(r"(?<!\\)(\\\\)*\\$", line)
                i = j + 1
            bodies.append("\n".join(body))
            if plain:
                self.sub(bodies[-1], False, quoted=True)
        return i, bodies

    def script(self, i, close, heredocs):
        """Read commands from i up to the closing bracket. Returns the place after it."""
        s, n, ps = self.s, len(self.s), self.ps
        words, redirects, fed = [], [], []
        start, line_start, cases, piped = i, len(self.commands), 0, False

        def flush():
            nonlocal start
            text = s[start:i].strip()
            start = i + 1
            if redirects:
                self.commands.append(([], text, list(redirects)))
            for command in commands_in(words):
                self.add(command, text)
            self.words += words
            words.clear()
            redirects.clear()

        def feed():  # a heredoc or here-string fed to a shell is commands, not text
            nonlocal line_start
            shells = {verb_of(w[0]) for w, _, _ in self.commands[line_start:] if w} & set(SHELLS)
            for text in fed if shells else ():
                self.sub(text, bool(shells & {"pwsh", "powershell"}))
            fed.clear()
            line_start = len(self.commands)

        while i < n:
            c = s[i]
            if c in ")}" and c == close and not (c == ")" and cases):
                break
            if (c in "()<>&|#" and not ps and words and "]]" not in words  # a pattern in [[ ... ]]
                    and strip_lead(words)[:1] == ["[["] and not (c == "#" and s[i - 1].isspace())):
                i += 1
                continue
            if c in ")}" and (ps or c == ")"):  # a `case` pattern's bracket, or a stray one
                flush()
                i += 1
            elif c == self.esc and s[i + 1:i + 2] == "\n":  # the command goes on on the next line
                i += 2
            elif c == "\n":
                flush()
                if self.commands[-1:] and self.commands[-1] not in JOINS.values():  # `cd x &&`, then a new line
                    self.commands.append(JOINS[";"])
                i, bodies = self.heredoc_bodies(i + 1, heredocs, close)
                start = i
                fed += bodies
                if not piped:
                    feed()
            elif c.isspace() or (ps and c == ","):
                i += 1
            elif ps and s.startswith("<#", i):
                i = (s.find("#>", i) + 2) if "#>" in s[i:] else n
            elif c == "#":
                i = s.find("\n", i) if "\n" in s[i:] else n
            elif c == "&" and not ps and s[i + 1:i + 2] == ">":
                i += 1
            elif c in ";|&":
                call = c == "&" and ps and not words  # PowerShell's `& git ...`
                flush()
                join = c * 2 if c != ";" and s[i + 1:i + 2] == c else c
                if not call:
                    self.commands.append(JOINS[join])
                i += len(join)
                start = i
                piped = c == "|"
            elif c == "{" and ps:
                in_word = s[i - 1:i] == "@"
                i, _ = self.nest(i + 1, "}", heredocs)
                if not in_word:
                    i -= 1
                    flush()
                    i += 1
            elif c in "<>" and not ps and s[i + 1:i + 2] == "(":
                i, inner = self.nest(i + 2, ")", [])
                words += ["$()", *inner]
            elif c == "(":
                end = self.arithmetic(i) if not ps and s.startswith("((", i) else 0
                if end:
                    i = end
                    continue
                empty = s[i + 1:].lstrip()[:1] == ")"
                i, inner = self.nest(i + 1, ")", heredocs)
                if ps and words and words[-1].lower() == "param":  # `{ param($a) git ... }`
                    words.clear()
                    continue
                if ps and words and words[-1] == "@":  # `Remove-Item @("a","b")`: a list of plain words
                    inner = [str(w) for w in inner]
                if ps or strip_lead(words):  # `Remove-Item (Join-Path . x)`: its words count too
                    words += [stands_for(inner), *inner] if words else inner[-1:]
                if not ps and (empty or cases or not strip_lead(words)):  # `f() {`, `if (true) then`
                    i -= 1
                    flush()
                    i += 1
            elif s.startswith("<<<", i) and not ps:
                i += 3
                while s[i:i + 1] in (" ", "\t"):
                    i += 1
                i, text, _ = self.word(i, self.ends)
                fed.append(text)
            elif s.startswith("<<", i) and not ps:
                m = re.compile(r"<<(-?)[ \t]*((?:\\.|'[^']*'|\"[^\"]*\"|[^\s;|&<>()'\"\\])+)").match(s, i)
                if m:
                    heredocs.append((re.sub(r"['\"\\]", "", m.group(2)), bool(m.group(1)),
                                     not re.search(r"['\"\\]", m.group(2))))
                i = m.end() if m else i + 2
            elif c in "<>":
                m = re.compile(r"(<>?|>>?\|?)(&?)[ \t]*").match(s, i)
                i, target, _ = self.word(m.end(), self.ends)
                if ">" in m.group(1) and target and not (m.group(2) and re.fullmatch(r"\d*-?", target)):
                    redirects.append(target)
            elif ps and c == "=" and words and (words[0][:1] in ("$", "[") or len(words) == 1):
                # `$x = git ...`, `@{ x = git ... }`
                flush()
                i += 1
            else:
                target = ps and (words[0][:1] if words else c) in ("$", "[")
                j, word, extra = self.word(i, self.ends + ("=" if target else ""))
                if j == i:  # nothing a word can start with
                    i += 1
                    continue
                stream = word.isdigit() or (ps and word == "*")  # the 2 of `2>&1`; PowerShell's `*>`
                if not (stream and s[j:j + 1] in ("<", ">") and s[j:j + 1]):
                    if not words and word == "$()" and extra:  # `$(which git) push`
                        word, extra = extra[-1], []
                    if not ps and word in ("case", "esac") and not strip_lead(words):
                        cases = max(0, cases + (1 if word == "case" else -1))
                    words += [word] + (extra if words else [])
                i, piped = j, False
        flush()
        feed()
        return i + 1 if i < n and s[i] == close and close else i


def full_paths(word, folders=()):
    """Where a path may point, read from each of `folders`: where the command starts, or where a `cd` in
    it went (the project's folder if that isn't known)."""
    word, out = word.strip("\"'"), set()
    for w in {word, word.split("=")[-1] or word}:
        w = re.sub(r"^\$(\{?PWD\}?(?=[\\/]|$)|\(\)(?=[\\/]))", ".", w, flags=re.I)  # `$()/x`: from `$(pwd)/x`
        w = re.sub(r"^\$(\{?|env:)CLAUDE_PROJECT_DIR\}?(?=[\\/]|$)", lambda m: project_dir(), w)
        w = os.path.expanduser(re.sub(r"^/([a-zA-Z])/", r"\1:/", w))  # Git Bash's /c/... is C:/...
        out |= {os.path.normcase(os.path.abspath(os.path.join(f, w))) for f in folders or [project_dir()]}
    return out


def in_project(full):
    """A full path as seen from the project's folder: `docs/x.md`; "" for that folder itself or one it
    lies in; None for anything else."""
    root = os.path.normcase(os.path.abspath(project_dir()))
    if full.startswith(root + os.sep):
        return full[len(root) + 1:]
    above = full == root or root.startswith(full.rstrip(os.sep) + os.sep) or fnmatch.fnmatchcase(root, full)
    return "" if above else None


def is_protected(word, folders=()):
    """One of the design desk's files by name, read from the project's folder and from `folders` (a name in
    PROTECTED may hold a *, for files with a date in their name)."""
    seen = {in_project(p) for p in full_paths(word, {project_dir(), *folders})} - {None}
    return any(fnmatch.fnmatchcase(p, os.path.normcase(name)) for p in seen for name in PROTECTED)


@functools.lru_cache
def desk_files(root):
    """The design desk's files that exist, as seen from the project's folder."""
    return [os.path.normcase(os.path.relpath(f, root))
            for name in PROTECTED for f in glob.glob(os.path.join(glob.escape(root), name))]


def takes_in_protected(word, folders=()):
    """A folder (`docs`, `.`) or a wildcard (`*.md`) with one of the design desk's files in it."""
    if not word or "$()" in word or re.fullmatch(r"-.*|/[a-zA-Z?]", word):  # /q: one of cmd's options
        return False
    seen = {in_project(p) for p in full_paths(word, folders)} - {None}
    return any(fnmatch.fnmatchcase(f, p) or fnmatch.fnmatchcase(f, os.path.join(p, "*"))
               for f in desk_files(os.path.abspath(project_dir())) for p in seen)


def takes_in_kept(word, folders=()):
    """One of the KEPT folders as a whole: by name, by a folder above it, or by everything in it."""
    if not word or "$()" in word or re.fullmatch(r"-.*|/[a-zA-Z?]", word):
        return False
    for path in {in_project(p) for p in full_paths(word, folders)} - {None}:
        path = re.sub(r"[\\/](\*+|\*\.\*)$", "", path)  # `Code/*`
        if any(fnmatch.fnmatchcase(k, path or "*") for k in map(os.path.normcase, KEPT)
               if os.path.exists(os.path.join(project_dir(), k))):
            return True
    return False


def is_broad(word, folders=()):
    """A path that covers many files: `.`, a wildcard, the repo root, or a folder."""
    w = word.strip("\"'")
    if w in (".", "./", ".\\") or w.startswith(":") or "*" in w:  # `:/`, `:(top)`: git's own path rules
        return True
    return any(os.path.isdir(p) for p in full_paths(w, {project_dir(), *folders}))


# ------------------------------------------------------------------ the rules

def git_parts(words):
    """For git's arguments (after `git`): (subcommand, the words after it)."""
    i = 0
    while i < len(words) and words[i].startswith("-"):
        i += 2 if words[i] in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") else 1
    return (words[i], words[i + 1:]) if i < len(words) else ("", [])


# The long options the rules below look for. Git takes any unambiguous start of a long option
# (`--for` = `--force`, `--force-with-leas`, `--har`), so a word that starts one of these is read
# as the shortest one it starts (blocking an ambiguous one too, which git would refuse anyway).
LONG_OPTIONS = ("--force", "--force-with-lease", "--force-if-includes", "--force-create", "--hard",
                "--amend", "--delete", "--mirror", "--prune", "--rebase", "--discard-changes",
                "--worktree", "--staged", "--source")


def long_option(word):
    name, sep, value = word.partition("=")
    if name.startswith("--") and len(name) > 2 and name not in LONG_OPTIONS:  # `--f` too
        starts = [o for o in LONG_OPTIONS if o.startswith(name)]
        if starts:
            name = min(starts, key=len)
    return name + sep + value


def short(letters):
    """A word of short options holding any of these letters: git reads `-qf` as `-q -f`."""
    return "-[a-zA-Z]*[" + letters + "][a-zA-Z]*"


def check_git(words, folders=()):
    sub, rest = git_parts(words)
    before = words[:len(words) - len(rest)]
    if any(re.match(r"(--config-env=)?alias\.", w, re.I) for w in before):
        return "a git alias made on the command line (it hides what git will run)"
    for k, w in enumerate(before[:-1]):
        if w == "-C":
            folders = full_paths(before[k + 1], folders)
    rest = [type(w)(long_option(w)) for w in rest]

    def has(pattern, among=None):
        return any(re.fullmatch(pattern, w) for w in (rest if among is None else among))

    paths = rest[rest.index("--") + 1:] if "--" in rest else [w for w in rest if not w.startswith("-")]
    if sub == "push":
        if has(r"--force(-with-lease(=.*)?|-if-includes)?|-[a-zA-Z]*f[a-zA-Z]*|\+.+"):
            return FORCE
        if has(r"--delete|--mirror|--prune|-[a-zA-Z]*d[a-zA-Z]*|:.+"):
            return "deleting a branch or tag on GitHub"
    elif sub == "reset" and has(r"--hard"):
        return "a hard reset (it throws away work)"
    elif sub == "rebase" and not (rest and rest[0] in ("--abort", "--quit")):
        return "a rebase (it rewrites history)"
    elif sub == "pull" and (has(r"--rebase(=(true|merges|interactive|i))?|" + short("r"))):
        return "a rebasing pull (it rewrites history)"
    elif sub == "commit" and has(r"--amend"):
        return "amending a commit (it rewrites history)"
    elif sub == "branch":
        opts = rest[:rest.index("--")] if "--" in rest else rest  # after `--` come names, not options
        if has(r"-[a-zA-Z]*D[a-zA-Z]*", opts) or (has(r"-[a-zA-Z]*d[a-zA-Z]*|--delete", opts)
                                                   and has(r"-[a-zA-Z]*f[a-zA-Z]*|--force", opts)):
            return "force-deleting a branch (`git branch -d` is allowed: it refuses an unmerged one)"
        if has(short("fMC") + "|--force", opts):
            return "moving or overwriting a branch"
    elif sub == "tag":
        if has(short("d") + "|--delete"):
            return "deleting a tag"
        if has(short("f") + "|--force"):
            return "moving an existing tag"
    elif sub == "clean" and has(short("f") + "|--force"):
        return "git clean (it deletes untracked files)"
    elif sub == "switch" and has(short("fC") + "|--force|--discard-changes|--force-create"):
        return DISCARD
    elif sub == "checkout":
        if has(short("f") + "|--force"):
            return DISCARD
        if has(short("B")):
            return "moving or overwriting a branch"
        if has(short("b")) and "--" not in rest:
            return None  # the names are a new branch and where it starts, not files
        if any(is_protected(p, folders) for p in paths):
            return "reverting one of the design desk's files"
        if any(is_broad(p, folders) for p in paths) or ("--" in rest and "$()" in paths):
            return DISCARD  # `$()`: a list of files from a `$(...)` or through xargs
    elif sub == "restore":
        staged_only = has(r"--staged|-S") and not has(r"--worktree|-W")
        if not staged_only:
            files = [w for w in paths if not re.match(r"--source=", w)]
            if any(is_protected(p, folders) for p in files):
                return "reverting one of the design desk's files"
            if any(is_broad(p, folders) for p in files) or "$()" in files:
                return DISCARD
    elif sub == "worktree" and rest and rest[0] == "remove":
        return ("removing a worktree with git (use `python tools/workbench.py remove <folder>`, which "
                "refuses one with changes or with a commit on no branch)")
    elif sub == "worktree" and rest and rest[0] == "add" and has(short("B")):
        return "moving or overwriting a branch"
    elif sub == "stash" and rest and rest[0] in ("drop", "clear"):
        return "deleting stashed work"
    elif sub in ("filter-branch", "filter-repo"):
        return REWRITE
    elif sub == "update-ref" and has(short("d")):
        return REWRITE
    elif sub == "reflog" and rest and rest[0] in ("expire", "delete"):
        return "deleting git's record of past commits"
    elif sub in ("rm", "mv"):
        files = [w for w in own(rest) if not w.startswith("-")]
        files = [] if has("--cached") else files[:-1] if sub == "mv" else files
        if any(is_protected(w, folders) for w in rest) or any(takes_in_protected(w, folders) for w in files):
            return "removing or moving the design desk's files"
        if sub == "rm" and any(takes_in_kept(w, folders) for w in files):
            return WHOLE
    return None


def named(args):
    """The files that a delete, a copy or a move names, and the place an option of it says to put them."""
    files, place, args = [], None, list(args)
    while args:
        w = args.pop(0)
        where, value = WHERE_TO.fullmatch(w), HAS_VALUE.fullmatch(w)
        if where:
            place = where.group(1) or (args.pop(0) if args else None)
        elif value:
            if args and value.group("files"):
                files.append(args[0])
            args = args[1:]
        elif not re.fullmatch(r"-.*|/[a-zA-Z?]{1,2}(:.*)?", w):
            files.append(w)
    return files, place


def sed_script(args):
    """Where the script stands in the arguments of `sed` or `perl` (-1: none has a place of its own)."""
    for k, w in enumerate(args):
        if re.fullmatch(r"-\w*e|--expression", w):
            return k + 1
        if re.match(r"-\w*?e\w*\W|--expression=|--file|-f", w):  # in the same word, or in a file
            return -1
    return next((k for k, w in enumerate(args) if not w.startswith("-")), -1)


def writes_protected(words, text, folders=()):
    v, args = verb_of(words[0]), words[1:]
    files, place = named(own(args))
    by_option = place is not None
    if v in WRITE_VERBS and any(is_protected(w, folders) for w in args):
        return True
    if v in DELETE_VERBS and any(takes_in_protected(w, folders) for w in files):
        return True
    if v in COPY_VERBS | MOVE_VERBS and args:
        if v == "robocopy" and len(files) > 1:  # everything in the first folder goes to the second
            files, place = ["*"], files[1]
        elif place is None:
            place = files.pop() if len(files) > 1 else "."
        if v in MOVE_VERBS and any(takes_in_protected(w, folders) for w in files):
            return True
        if any("$()" in f for f in files):  # its name is somewhere inside the brackets
            files += [w for w in args if isinstance(w, Inner) and w.strip("./\\")]
        landing = [] if "$()" in place else [
            os.path.join(place, re.split(r"[\\/]", f.rstrip("\\/"))[-1]) for f in files]
        last = "" if by_option and not isinstance(args[-1], Inner) else args[-1]
        if is_protected(last, folders) or any(is_protected(p, folders) or takes_in_protected(p, folders)
                                                  for p in landing) or is_protected(place, folders):
            return True
    if v in ("sed", "perl") and any(re.fullmatch(r"-\w*i\S*|--in-place(=.*)?", w) for w in args):
        script = sed_script(args)
        return any(is_protected(w, folders) or ("*" in w and k != script and takes_in_protected(w, folders))
                   for k, w in enumerate(args))
    return bool(re.search(r"\[?(system\.)?io\.file\]::(write|append|delete|move|copy|replace)", text, re.I)
                and PROTECTED_RE.search(text))


def check_command(command, powershell=False, cwd=None):
    """Return a reason string if the command line must be blocked, else None. `cwd`: where it starts, or a
    list of the folders it may start in."""
    start = set().union(*(full_paths(f) for f in (cwd if isinstance(cwd, (list, tuple)) else [cwd or project_dir()])))
    been, around = [start], []  # the folders this shell went to; the shells around it
    failed = set()  # where the newest `cd` leaves the shell if it fails
    undo, braces = None, False  # in `cd x || exit` and `cd x || { ...; exit; }`: where the `cd` went
    join, made = ";", set()  # the join before this command; the folders made in this line
    try:
        commands = Reader(command, powershell).commands
    except RecursionError:
        return "commands nested too deep to check"
    for k, (words, text, redirects) in enumerate(commands):
        entry = commands[k]
        if entry == IN:
            around.append((been, failed, undo, join))
            been, failed, undo, join = been[-1:], set(), None, ";"
        elif entry == OUT:
            been, failed, undo, join = around.pop()
        elif entry in JOINS.values():
            join = text
            if join != "&&" and failed:
                undo, braces = been[-1] if join == "||" else None, False
                been[-1], failed = been[-1] | failed, set()
            continue
        folders = been[-1]
        if any(is_protected(t, folders) for t in redirects):
            return "changing one of the design desk's files from the shell"
        v = verb_of(words[0]) if words else ""
        after = next((c[1] for c in commands[k + 1:] if c in JOINS.values() or c == OUT), "")
        reason = None
        if undo and words:
            braces = braces and text[:1] != "}" or text[:1] == "{"
            if v in ("exit", "return"):  # from here on the `cd` worked
                been[-1] = undo
            if v in ("exit", "return") or not braces:
                undo = None
        if v in BACK_VERBS or (v in CD_VERBS and words[1:2] == ["-"]):
            been[1:] = been[1:-1]
        elif v in CD_VERBS:
            to = [w for w in own(words[1:]) if not re.fullmatch(r"-.*|/[dD]", w)]
            if to:
                there = full_paths(to[0], folders)
                failed = failed | (set() if there_is(to[0], there, made) else folders)
                if not powershell and "|" in (join, after):  # bash gives each part of a pipe a shell of its own
                    there = there | folders
                been += [there]
        elif v == "git":
            reason = check_git(words[1:], folders)
        elif v == "gh":
            reason = next((r for p, r in GH_RULES if re.search(p, " ".join(words[1:]), re.I | re.S)), None)
        elif words and writes_protected(words, text, folders):
            reason = "changing one of the design desk's files from the shell"
        elif v in DELETE_VERBS and any(takes_in_kept(w, folders) for w in named(own(words[1:]))[0]):
            reason = WHOLE
        elif v in MAKE_VERBS:
            made |= {p for w in own(words[1:]) if not w.startswith("-") for p in full_paths(w, folders)}
        if reason:
            return reason
    return None


def there_is(word, paths, made):
    """Is there a folder to go to? One that a variable or a `$(...)` names is taken to be there."""
    return "$" in word or any(os.path.isdir(p) or any((m + os.sep).startswith(p + os.sep) for m in made)
                              for p in paths)


def is_commit(command, powershell=False):
    return any(words and verb_of(words[0]) == "git" and git_parts(words[1:])[0] == "commit"
               for words, _, _ in Reader(command, powershell).commands)


def check_edit(path):
    if path and is_protected(path):
        return "editing " + os.path.basename(path) + ", which the design desk writes"
    return None


def changed_in(*paths):
    r = subprocess.run(["git", "status", "--porcelain", "--untracked-files=normal", "--", *paths],
                       cwd=project_dir(), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.returncode != 0 or bool(r.stdout.strip())


def code_changed():
    return changed_in(*GAME_FILES, "tools")


def run_tests():
    """Return None if the tests pass, else a plain-words problem plus the tail of the output.
    The game's tests run when one of GAME_FILES changed, the tools' tests when tools/ did."""
    if changed_in("tools"):
        failed = run_tool_tests()
        if failed:
            return failed
    if not changed_in(*GAME_FILES):
        return None
    if not os.path.isdir(os.path.join(project_dir(), "UnitTests")):
        return "there is no UnitTests folder, so the tests could not run."
    try:
        r = subprocess.run(["dotnet", "test"], cwd=os.path.join(project_dir(), "UnitTests"),
                           capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=840)
    except FileNotFoundError:
        return "dotnet was not found, so the tests could not run."
    except subprocess.TimeoutExpired:
        return "the tests took more than 14 minutes and were stopped."
    if r.returncode == 0:
        return None
    # Drop compiler warnings: the bridge add-on alone prints dozens, and they hide the failure.
    lines = [l for l in (r.stdout + r.stderr).strip().splitlines() if ": warning " not in l]
    failed = [l for l in lines if re.search(r"^\s*(Failed|error)\b|\berror [A-Z]+\d+", l)]
    return "\n".join((failed[:15] + ["..."] + lines[-25:]) if failed else lines[-40:]) \
        or "the tests failed without printing anything."


def run_tool_tests():
    if not os.path.isdir(os.path.join(project_dir(), "tools", "tests")):
        return None  # no tool tests in this project
    try:
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tools/tests"],
                           cwd=project_dir(), capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=300)
    except subprocess.TimeoutExpired:
        return "the tools' tests took more than 5 minutes and were stopped."
    if r.returncode == 0:
        return None
    return ("The tools' tests (python -m unittest discover -s tools/tests) failed:\n"
            + "\n".join((r.stdout + r.stderr).strip().splitlines()[-30:]))


GIT_HINT = ("If the owner asked for this in this session, show them the exact command and let them "
            "run it themselves; otherwise find another way. See CLAUDE.md, Git safety.")
DESK_HINT = ("Tell the owner in plain words what you think should change, and note it under 'Notes for the "
             "design desk' in PROGRESS.md.")
SHELL_HINT = ("They are " + ", ".join(PROTECTED) + ". If you didn't mean one of them, name the files you do "
              "mean, not a whole folder or a wildcard; after a `cd`, use `&&` or full paths. ")
CD_HINT = "If you meant another folder: after a `cd`, use `&&` or full paths. "
BLOCKED = "Blocked by the project's safety rules (.claude/hooks/guard.py): "


def decide(data, tests=run_tests, changed=code_changed):
    """Return (exit code, message) for one PreToolUse event."""
    tool = data.get("tool_name", "")
    tin = data.get("tool_input", {}) or {}
    if tool in BASH_TOOLS + POWERSHELL_TOOLS:
        command = tin.get("command", "") or ""
        ps = tool in POWERSHELL_TOOLS
        cwd = data.get("cwd")
        if tool == TERMINAL_TOOL:  # the session's folder comes with it, and a tab may be in the project's
            cwd = [cwd or project_dir(), project_dir()]
        reason = check_command(command, ps, cwd)
        if reason:
            return 2, BLOCKED + reason + ".\n" + (
                SHELL_HINT + DESK_HINT if "design desk" in reason else CD_HINT + GIT_HINT if reason == WHOLE else GIT_HINT)
        if is_commit(command, ps) and changed():
            failed = tests()
            if failed:
                return 2, ("Blocked by the project's safety rules: the unit tests failed, so the commit "
                           "did not happen. Fix them first (cd UnitTests, dotnet test; "
                           "docs/TESTING.md). Details:\n" + failed)
    elif tool in EDIT_TOOLS:
        reason = check_edit(tin.get("file_path") or tin.get("notebook_path") or tin.get("path"))
        if reason:
            return 2, BLOCKED + reason + ".\n" + DESK_HINT
    return 0, ""


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    raw = sys.stdin.buffer.read().decode("utf-8", "replace")
    try:
        data = json.loads(raw or "{}")
    except json.JSONDecodeError:
        sys.exit(0)  # Not a tool event we understand: never block on it.
    try:
        code, message = decide(data)
    except Exception as e:  # A bug here must not let a shell command through unchecked.
        if data.get("tool_name") in BASH_TOOLS + POWERSHELL_TOOLS:
            code, message = 2, ("Blocked: the project's safety hook (.claude/hooks/guard.py) itself "
                                "failed (" + type(e).__name__ + ": " + str(e) + "). Fix the hook "
                                "with the Edit tool (edits are not locked), then retry.")
        else:
            code, message = 0, ""
    if message:
        print(message, file=sys.stderr)
    sys.exit(code)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        from guard_selftest import selftest
        selftest()
    main()
