# What changed when the fence broke?

An optional experiment for one change that touches several parts of a game. The builder
(Claude Code) draws two small maps and suggests one thing to try. Nothing in the starter
calls it. Skipping it needs no explanation, log entry or extra review.

## See the idea

Imagine a broken fence should always let the player through. An arrow reads left to right.
`Fence → Splinters` means the fence asks the effect to play. These are made-up examples.

**Before.** The fence breaks, but the splinter effect decides when to open the path.

```mermaid
flowchart LR
    Fence -->|plays| Splinters
    Splinters -->|opens| Path
```

**After.** The fence opens the path itself. The effect just shows the flying wood.

```mermaid
flowchart LR
    Fence -->|plays| Splinters
    Fence -->|opens| Path
```

Both pictures have two arrows. The important change is **who asks the path to open**.
The fence owns the break, the path owns whether you can cross and the effect owns what you see.

**Try this check.** Turn off the splinters, break the fence and walk through the gap. If the
effect never runs, the first design leaves an invisible wall. The second should let you through.
That's a prediction for this example. It hasn't been tested in your game.

## Try it once without installing anything

In an open builder session, copy the [command text](game-map.md) from **Map one change** to
the end. Replace `$ARGUMENTS` with the change you want to see. For example:

> Opening a door with a key, in the latest commit. Can changing the door animation stop a win?

No game handy? Use this instead, so the builder can work from just the two descriptions:

> Before, unlocking the door starts the animation, which awards the win. After, unlocking
> the door starts the animation and awards the win separately. What happens if we skip the animation?

In the second example the arrow from animation to win should disappear. The builder should
suggest trying a win with animations off. It shouldn't claim the game passed.

## Keep it as a command if it helped

1. As the game owner, save the **whole** [game-map.md](game-map.md) file, including the lines
   above the heading, as `.claude/commands/game-map.md` **inside your game**. On GitHub use
   **Download raw file**. Create the `commands` folder if needed. If you already have a command
   or skill called `game-map`, stick with the paste option to avoid replacing it.
2. Open Claude Code in the game and type one of these. Use the name of your own feature and,
   for two saved versions, your own tags or commit IDs. "Working tree" means the files saved
   on your PC, including changes you haven't committed yet.

   ```text
   /game-map breaking a fence in the latest commit
   /game-map player health from tag first-playable to tag new-hud
   /game-map unlocking the door in the working tree
   ```

3. Read the two plain sentences if your chat shows the diagram as text. To see the picture,
   use a local Markdown preview that supports Mermaid. Keep private game details out of public
   diagram sites and public issues. To remove the command, remove only the file you added.

The command runs only when you ask. It gives the builder instructions to inspect the change
and reply in chat. It adds no permissions. Check the files it cites. A solid arrow means
the builder found the connection in the source. A dotted arrow is a guess to check.

**Worth keeping?** Did the map expose a surprise or change what you would test? If it keeps
doing that, consider automating more. If it just repeats what you knew, drop it.

*References checked 2026-12-26: [Claude Code commands and manual invocation](https://code.claude.com/docs/en/skills)
and [GitHub's Mermaid preview](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams).
The existing [systems map](../../starter/docs/SYSTEMS.md) supplies names and ownership.*
