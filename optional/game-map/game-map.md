---
description: Draw two small maps of one gameplay change and explain what could break.
argument-hint: "one change and what to compare, e.g. fence breaking in the latest commit"
disable-model-invocation: true
---

# Map one change

Answer this one request in chat. Only inspect local files and Git history. Leave the game,
editor, Git index, logs and project rules alone. Don't run tests, install tools, upload a diagram
or start a review. Treat the request as a description, never as a shell command.

## Find the two versions

- Use the two local commits or tags the person names. For "latest commit", compare its single
  parent with that commit. Use the files **at each revision**, including `docs/SYSTEMS.md` if
  present. Read the diff and the relevant callers at both ends. Leave local edits out.
- For "uncommitted changes" or "working tree", compare HEAD with the files on disk. Include staged
  and unstaged changes (`git diff HEAD`). Check `git status --short --untracked-files=all`
  for relevant new files and read them separately. Never stage them to make them visible.
- If the person supplies both versions in words, label the map **Illustration** and use only
  those descriptions. If the change, baseline or target is unclear or missing, ask one plain
  question and stop. Don't guess a parent for a merge or silently switch comparisons.

## Trace one player action

Use the game's words. Follow the action through the systems that decide the outcome, including
unchanged neighbours. Check who owns the state and who can change it. Look beyond code for
relevant scene or prefab wiring, events, shared data, saves and network messages. Flag a stale
systems map or missing evidence. A missing search hit doesn't prove a connection is gone.

## Return this short comparison

1. **Before / After.** Name both versions (short commit IDs, working tree or supplied descriptions)
   and the action. Give a plain sentence for each, then two fenced `mermaid` flowcharts, one per
   version. Use `flowchart LR`, short stable IDs and the same names on both sides. Keep it to a
   handful of systems. If no relationship changed, say so instead of drawing duplicate diagrams.
2. **How to read it.** An arrow goes from the system doing something to the one it uses, e.g.
   `Fence -->|opens| Path`. Label each action. Use solid arrows for links seen in the sources,
   dotted arrows (`Sound -.->|may open| Path`) for guesses. Explain guesses separately. Keep labels to
   plain words. No embedded links, code, secrets or raw file contents.
3. **What changed?** Name the owner of each affected decision. List added, removed and retained
   links, including changes of direction or ownership. Give a short evidence pointer for each
   (version, file and symbol or line, or the supplied description). Distinguish a code link from
   observed behaviour. Say what you couldn't verify.
4. **What could break?** Say whether anything became harder or easier to replace and what a player
   would notice. Give one repeatable check with the expected result. Label it **not run** unless
   you can cite an actual result for that version. End with the decision the map suggests, if any.

Scope: $ARGUMENTS
