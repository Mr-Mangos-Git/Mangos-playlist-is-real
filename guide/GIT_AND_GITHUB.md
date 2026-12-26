# Git and GitHub

Git is the project's save-point system; GitHub keeps a copy off the PC. The person never needs to
type a git command: the builder does it. ✅ unless marked.

## Save points

- **Three layers of saving:** files on disk (every edit, at once); **git commits** (a save point
  at the end of every finished step); **GitHub** (a copy of all of it off the PC, so a dead hard
  drive can't take the project with it).
- **Push after every commit.** A save point that's only on the PC isn't a backup.
- **Tags** mark known good versions (a playable milestone gets one, such as `m3` or `phase-1`).
  "Go back to the last tag" always works.
- **Going back never deletes:** git adds a new commit that undoes the old ones, so the later work
  stays in the history.
- **Small commits, one step each,** with a message that says what and why. A stray change is easy
  to see and undo.
- **Experiments go on a branch;** the main branch always compiles.

## GitHub

- **Every game gets its own private repo,** made by the builder in the first session
  (`gh repo create <name> --private`) and checked to be private.
- **The GitHub CLI (`gh`)** lets the builder push without passwords. Install it with
  `winget install GitHub.cli`. Signing in: the builder can run
  `gh auth login --hostname github.com --git-protocol https --web` in the background, read the
  one-time code from its output, and give the person the code and https://github.com/login/device.
  (Typing `gh auth login` in a terminal panel can stop at a question the person may not see.)
  After installing `gh`, restart Claude Code so it finds it.
- **The person's check:** now and then, open the repo page on GitHub; the latest commit's message and
  date should match the builder's last report. That's the proof the backup works.
- **Reading on the phone:** GitHub's app or website shows every file, so the person can read the
  design and progress files away from the PC.
- **The desk's files are committed as they are** by the builder whenever they've changed, so
  GitHub always has the latest design.

## Safety

- The safety hook blocks git commands that destroy work or rewrite pushed history (force-push,
  hard reset, deleting branches or tags, rebasing, amending), GitHub deletes, and making a private
  repo public. If the person really wants one, the builder shows the command and the person runs it.
- **Line endings:** the repos use LF. A script that rewrites a file on Windows writes it with
  `newline=''` (Python), or every line shows as changed.

## This playbook's repo

- It's public, so anyone can read it, and only its owner changes it: https://github.com/Mr-Mangos-Git/Mangos-playlist-is-real.
- **Your own game's repo is private.** On a personal GitHub account, anyone you invite to a private repo
  can also change it; GitHub offers no read-only invite there 🟡 (GitHub docs, "Permission levels for a
  personal account repository", checked 2026-12-08). For read-only access, move the repo into a free
  GitHub organisation, where members can be given the Read role 🟡.
- Lessons for the playbook: `submissions/README.md` says how to send them. Never open an issue about a
  game that isn't out.
