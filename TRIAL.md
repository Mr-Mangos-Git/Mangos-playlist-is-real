# First game trial 🔶

**Goal** · Find a key and open one locked door. A second press must never award a second win.
This is an exercise for a new game. There is no evidence yet that a beginner has completed it.

## The first loop

1. Give the planning chat the [planning pack](setup/PLANNING_PACK.md) and the message below.
   Complete [local setup](setup/SETUP_WINDOWS.md) in a fresh project. Keep the existing movement.
   A template that already lets you walk is the starting point.
2. Review the proposed rules and save one design update using [the handoff](guide/WORKFLOW.md).
   Copy **FOLD** from [the prompt book](starter/PROMPTS.md) into Claude Code. Read the result.
3. Start a fresh session in that same game folder. Paste **NORMAL START**. The builder should
   change the game, test it, name the candidate version and tell you exactly what to try.
4. Play the four cases below. Report the version and the first surprise. Send **PT2** with
   your notes to the builder, then take the result to the desk. Stop with **WRAP**.
5. Tomorrow close both chats, reopen the game and resume from `PROGRESS.md`. Explain what
   remains untested. Rehearse a restore only after confirming separate save storage.

### What to say to the planner

> I want a tiny game. I can see a locked door and find a key. The key opens it once and
> disappears. I should know why the door is locked, even with the sound muted. A fresh round
> resets the puzzle. Give me one small task, what to paste where and what I should observe.
> Keep it local. Stop before account changes, sharing or touching existing saves.

### What counts as a pass

| Try this | Expected result |
|---|---|
| Use the door with no key | It stays locked. A visible clue explains why. No win. |
| Collect the key and try again | One key spent, one opening and one win. |
| Press twice quickly | Still one win. No second cost, animation or opening sound. |
| Start another round, then repeat after a restart | Key returns and door locks. The same rules still work. |

**For the builder.** Keep the state and the decision to unlock in a small plain C# rule.
Input asks it to try the door. The scene shows the outcome. Test all four transitions without
a running scene, then check real controls, collisions, visuals and audio in the editor.
A screenshot cannot prove a sound. Until a player confirms it, record who will listen,
the tag and which tasks depend on that result.

## Observer's sheet

Get consent. Use an anonymous ID. Watch a new director who has only the public instructions
and the goal. Record hints and rescues. Stop for a risk to data, unexpected sharing or an
agreed spending limit. Then give a different player just the goal and watch what they try.

| Record | Observation |
|---|---|
| Attempt, revision, route, template, tool versions and prior experience | |
| Start, first confusing step, first playable version and stopping point | |
| Active minutes, wait time, actual spend if known, allowance stops | |
| Hints, manual rescues, failed checks, abandoned steps and rework | |
| Four results, controls and audio, player feedback and missed defects | |
| Next-day resume and separate restore result | |
| First change to the instructions and next person to try it | |

For this trial only, count three practices separately — planning, the systems map and
the extra review pair. For each, count eligible tasks, uses, skips with reasons, minutes,
defects caught, false alarms and defects found later. Include uneventful and failed runs.
Compare similar low-risk changes with and without the extra pair. Keep all required reviews
and safety checks. Report anonymous totals, exceptions and one example of a miss.

**Decide what to keep.** Record all attempts. Once the safe route works, compare the short
and full routes with different beginners on the same task and versions. Keep the same safety
checks. Look at unassisted completion, time to first play, recovery and escaped defects.
Repeat before generalising. A single successful run is a case study. If the author has to
take over, improve that step first. Share only a [redacted summary](submissions/README.md).
