# Which parts of the code depend on each other?

Use `/game-map` to see the structure you have now, or compare it with another version.
It groups code by responsibility, shows who uses each part and points to the source behind
each arrow. You don't need a player action, a running game or two versions to get started.

**Optional experiment.** Nothing in the starter calls it. No new step, permission, check or
log entry. The builder (Claude Code) reads the code and replies in chat. It's a focused reading
of the source, so ask about any gaps before relying on it.

## Same game, different structure

Imagine three folders in one C# project. Enemies deal damage, Combat owns health and the HUD
is the on-screen display. In both versions one hit takes the player from 100 to 75 health.
Can we test the damage calculation without bringing the screen code along?

**Read A → B as “the code in A uses something defined in B.”** The arrow points towards
the dependency. When the HUD reads health, the arrow points **from HUD to Combat**.

**Before.** Combat calls the health bar to refresh it. The health bar also reads Combat.
That two-way dependency means you need both folders to compile either one.

```mermaid
flowchart LR
    Enemies -->|calls Damage| Combat
    Combat -->|calls Refresh| Hud[HUD]
    Hud -->|reads Health| Combat
```

**After.** The HUD reads a value supplied by Combat. Combat has no reference back to the HUD.

```mermaid
flowchart LR
    Enemies -->|calls Damage| Combat
    Hud[HUD] -->|reads health| Combat
```

| What changed | Evidence in this example |
|---|---|
| Removed | `Combat/Health.cs` no longer stores a `HealthBar` or calls `HealthBar.Refresh`. |
| Changed | `Hud/HealthBar.cs` now reads `IReadHealth.Current` instead of `Health.Current`. Both belong to Combat, so the arrow keeps its direction. |
| Unchanged | `Enemies/Bite.cs` still calls `Health.Damage`. Only Combat writes the health value. |

**The useful change is removing the call back into the HUD.** Adding an interface alone
wouldn't fix the loop. A plain result can work too. These are source dependencies inside
one project. The code that creates the objects is outside this three-folder picture.

**Check the boundary.** In an isolated test, compile Combat without HUD and apply 25 damage
to 100 health. The first version should need the missing display type. The second should
compile and give 75. A playtest alone could look identical both times.

## Try it once without installing anything

Copy the [command text](game-map.md) from **Map code dependencies** to the end into your
builder's chat. Replace `$ARGUMENTS` with a question like this:

> Map the current inventory code. Who uses it, who can change item counts, and does it depend
> on the screen or the save format?

No project available? Replace `$ARGUMENTS` with this example instead:

> Before, Save calls Inventory to list items and Inventory calls Save to write changes.
> After, Save still calls Inventory, but a new Session module tells Save when to write.
> Compare these three code areas. Which dependency disappeared?

Expect the Inventory → Save → Inventory loop to disappear. Session → Save is new.
The builder should label this an illustration, with no claim to have run a test.

## Keep it as a command if it helped

1. As the game owner, save the **whole** [game-map.md](game-map.md) file, including its header,
   as `.claude/commands/game-map.md` **inside your game**. On GitHub use **Download raw file**.
   Create the `commands` folder if needed. If a command or skill called `game-map` already
   exists, use the paste option instead of replacing it.
2. In Claude Code, pick one example. Substitute your own code area or version names.

   | Request | What you get |
   |---|---|
   | `/game-map` | A top-level map of the current code on disk. |
   | `/game-map Inventory` | What Inventory uses and which parts use it. |
   | `/game-map Combat latest commit` | The change from the previous commit, excluding local edits. |
   | `/game-map Combat from tag demo to tag new-hud` | Two saved versions of the same area. |
   | `/game-map Inventory working tree changes` | Last commit compared with files on disk, including relevant new files. |
   | `/game-map Combat +play` | The code map plus one separate gameplay check. |

3. If your chat displays the diagram as text, read the summary or use a local Markdown
   preview with Mermaid support. Keep private code out of public diagram sites and issues.
   To remove the command, remove only the file you added.

**Keep it if it uncovers a surprise or changes a decision.** If it only repeats what you
knew, skip it.

*The [systems map](../../starter/docs/SYSTEMS.md) supplies starting names. See also the
[code structure rules](../../starter/docs/CODING_STANDARDS.md#2-shape-of-the-code).
References checked 2026-12-26: [Claude Code manual invocation](https://code.claude.com/docs/en/skills)
and [GitHub's Mermaid preview](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams).*
