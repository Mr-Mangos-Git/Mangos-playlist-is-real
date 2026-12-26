# Planning pack

🔶 A short list for the desk. Use one copy of the public playbook for both the desk and the
builder. The new route needs a clean trial. [Record the result](../TRIAL.md).

## Download one version

1. For a review branch, use its own repository and commit throughout. For the main version,
   open [the project](https://github.com/Mr-Mangos-Git/Mangos-playlist-is-real). Click its
   latest commit, copy the full commit ID (the long string of letters and numbers), then
   choose **Browse files → Code → Download ZIP** from that version. If the menu is missing,
   paste the ID in place of `COMMIT` in
   `https://github.com/Mr-Mangos-Git/Mangos-playlist-is-real/archive/COMMIT.zip`.
2. Extract the ZIP into a new folder outside the game. Find **Status** in [README](../README.md).
   Keep the version, commit ID and folder together. Keep the previous copy until the new one works.
3. Add these **17 Markdown files** from the same copy to **Files** or **Context**. If the picker
   flattens the folders, all the filenames below are distinct.

| Folder | Files |
|---|---|
| Top level | `README.md`, `START_HERE.md`, `OPS_MANAGER.md`, `TRIAL.md` |
| `setup/` | `PLANNING_PACK.md`, `SETUP_WINDOWS.md` |
| `starter/` | `PROMPTS.md`, `GAME_DESIGN.md`, `ROADMAP.md` |
| `starter/docs/` | `NOTES_LOG.md` |
| `guide/` | `WORKFLOW.md`, `REVIEW.md`, `SBOX.md`, `CLAUDE_CODE.md`, `MODELS_AND_EFFORT.md`, `FAILURE_MODES.md`, `GIT_AND_GITHUB.md` |

The starter files here are blank examples. The game's live design and progress come from its
own folder. Keep them separate. The builder needs the full extracted starter, including its
hidden files. Don't assemble a game from Project attachments.

## Version note for the desk

Send this with the first message, filling in the two blanks. Keep a local copy for the next chat.

```
My playbook is [version] at [full commit ID]. Check README Status against my version,
list missing planning files and name the first setup check. Use this copy until we agree
to update. If you can't read it or two copies disagree, stop and tell me.
```

The ID records which download you used. Reading Status alone cannot authenticate it. Ask the
builder to confirm the same source and ID before copying files. For a ZIP, keep its download
address and identify it as a ZIP. If the source is uncertain, get a fresh copy at that ID.

## Updating

Treat uploads as snapshots. Finish the current step, check the new version in a separate
folder, then replace the old set together. Refresh the instructions too. Start a fresh chat,
send the new note and verify the filenames and Status. If the check fails, stay on the old set.
Updating attachments does not update a game. Review changes to project files separately.

A classic Project can also import selected GitHub files where supported. [Sync is manual](https://support.claude.com/en/articles/10167454-use-the-github-integration).
Check the version again after syncing. For a coordinator Project, use the ZIP and Context.
[Repositories in every thread](https://code.claude.com/docs/en/claude-projects#prerequisites)
requires access a reader may lack. No repository write access is needed for the ZIP route.
