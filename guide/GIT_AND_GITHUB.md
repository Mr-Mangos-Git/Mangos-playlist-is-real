# Git and GitHub

Git keeps local save points. GitHub is one optional place for a separate copy. The builder
handles Git. You decide what leaves the PC. 🔶 The local setup, upload and recovery steps
below need a trial. See the [evidence notes](../starter/docs/EVIDENCE.md).

## Save points

| What you have | What it protects | What's still at risk |
|---|---|---|
| Edited files | Changes saved to this disk | The disk, unsaved work and accidental replacement |
| Git commit | Selected file versions and their history | Anything left out, plus losing the disk |
| Tag such as `m1` | A name for a particular commit | A candidate may still need human checks |
| Separate backup | Only what was actually copied and can be restored | Other files, services and local settings |

Before work, note the current commit and existing edits. Keep other people's changes intact.
If ownership is unclear, stop. Make small commits. Stage the intended paths with a separate
`git add`, inspect the staged changes, run the required checks and use a standalone
`git commit`. Compare the saved commit with the reviewed changes. Record the ID.

Keep a separate, private backup you control. Include work still in progress and any needed
local files. A [Git stash](https://git-scm.com/docs/git-stash), ignored files, downloaded assets,
player saves and account settings need separate attention. In a fresh game,
`docs/NOTES_LOG.md`, `docs/PLAYBOOK_SUBMISSIONS.md` and `docs/RETROS.md` stay local by default.
Transfer only what you need, privately. Confirm ignored paths really are untracked. Ignoring
a file doesn't remove it from existing history.

## GitHub

**Skip this to stay local.** To send a project to GitHub, use [FIRST UPLOAD](../starter/PROMPTS.md).
Use [Windows setup B2 and B8](../setup/SETUP_WINDOWS.md) for your own sign-in. Keep codes private.

1. Choose the owner, repository name and who may access it. Approve creation of an empty
   private destination separately. Creating a repository must send no game files.
2. The builder must show the signed-in account, exact push destination, owner and repository,
   private visibility, and intended branch and tags. Stop on an unexpected remote, existing
   content, unconfirmed settings or different account.
3. Review everything that would leave the PC, **including earlier commits**, author email,
   files deleted later and anything tags point to. Exclude secrets, local settings, raw notes
   and assets you cannot share. If anything is uncertain, keep it local.
4. Only after your explicit approval, recheck the destination and selected history, then
   [push those refs](https://git-scm.com/docs/git-push). Compare remote branch and tag IDs
   with the requested local IDs. For annotated tags, compare the tag and its target commit.
   Record what was sent. A matching message and date aren't enough.
5. Treat later uploads as separate actions with the same checks. A private game is still
   accessible to people and services with permission. Review access before inviting others.

## Safety

- **Before a restore**, select an exact commit and use a separate, empty folder. Preserve
  current work. Before opening the copy in the editor, verify it cannot write to real saves,
  cloud storage or shared services. A second folder alone doesn't isolate those. If unsure,
  stop before opening it and report just the file checks. Follow [RESTORE](../starter/PROMPTS.md).
- Test compilation, the named tests, required content and play on the recovered version.
  Report missing local files and tools. A rehearsal on this PC doesn't prove a clean PC works.
  A restore never needs to overwrite your working game.
- **For helper work**, keep the original folder and branch untouched. Fetch and inspect the
  proposed commit on a separate review branch. [Pull also integrates](https://git-scm.com/docs/git-pull).
  Check the combined result and recheck the base before an approved integration. Never
  clean up another person's edits.
- **Hooks** check selected actions in Claude Code. Check the actual diff and tests yourself
  via the report. Never assume another tool has the same checks.
- **Line endings.** This playbook's `.gitattributes` specifies LF for listed text files
  in Git and on checkout. An older Windows copy may still have CRLF. Inspect
  `git ls-files --eol`. Merge compatible rules without replacing existing attributes.
  Avoid sweeping changes to unrelated files or binary game assets.

## This playbook's repo

[The public playbook](https://github.com/Mr-Mangos-Git/Mangos-playlist-is-real) is separate
from your game. Never push game files there. To offer a lesson, follow
[the submission guide](../submissions/README.md) and share only an approved, redacted excerpt.
