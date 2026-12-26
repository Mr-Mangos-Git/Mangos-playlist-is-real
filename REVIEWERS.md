# Reviewing Mango's vibe-coding playbook

Thank you for looking at this.

**What it is.** A guide and starter kit for making games in s&box by directing AI. You say what the game should be, and
Claude writes all the code. It has three parts: how to run a project, a set of starter files, and a library of checked
facts about s&box.

**Who it's for.** Someone with a game idea and a Windows PC who doesn't write code.

**What stage it's at.** Version 0.68, an early release. It grew out of one real game, SIEGE, which is still being built.
Each rule is marked ✅ tested, mostly in that game or in a small test project, 🟡 taken from a trusted source, or
🔶 a draft guess. Most of the s&box facts are 🟡: read in Facepunch's docs and code, not tried. There's no record yet of a
new game started from the starter files. That is the biggest gap.

**Before you start**

- Reading is enough. If you'd like to try the set-up as well, that helps even more: we have no record of
  anyone new doing it.
- Pick the part below that fits you, and only the questions you like. One good answer beats six quick ones.
- The pages say "the owner" for the person who runs this playbook. "The desk" is the Claude chat that plans, and "the
  builder" is Claude Code, which writes the code.
- Using your own AI tool to help you read is fine. Please say so in your notes.

**Already known, so no need to report**

- Security, and who owns AI-written code, are set aside for later. No licence is given yet, so please
  read, review and try it out, but ask before you publish or sell anything built with its files.
- Six s&box topics aren't written: dedicated servers, AnimGraph, shaders, addons and mounts, editor tools, and extras such
  as VR and video.
- Art, audio, balance, accessibility and publishing are starting points only.
- Friends joining from their own PCs hasn't been tried. The network numbers for hundreds of enemies come from a
  simulator.

## If you know s&box

An hour or two. Start with [`guide/SBOX.md`](guide/SBOX.md). Then read
[`starter/docs/CODING_STANDARDS.md`](starter/docs/CODING_STANDARDS.md) and the s&box library: its
[`SKILL.md`](starter/.claude/skills/sbox-library/SKILL.md) lists the topics, so pick the ones you know best.

1. [`networking-basics`](starter/.claude/skills/sbox-library/references/networking-basics.md): which rules on who controls
   what, or on the host leaving, are wrong or misleading today?
2. [`networking-at-scale`](starter/.claude/skills/sbox-library/references/networking-at-scale.md): do 19 Mbit/s for 300
   enemies with 16 players, and the ways to send less, match your experience?
3. `CODING_STANDARDS.md`, sections 1 and 2: which "musts" would you drop for a general game? What about keeping every
   gameplay number in one `Tuning` class?
4. [`csharp-in-sbox`](starter/.claude/skills/sbox-library/references/csharp-in-sbox.md) and
   [`scene-components`](starter/.claude/skills/sbox-library/references/scene-components.md): which trap that costs people
   days is missing?
5. [`ArchitectureTests.cs`](starter/UnitTests/ArchitectureTests.cs): what would these checks wrongly block, and what would
   they miss?
6. If you have more time: make a fresh s&box project and do steps 1 to 4 of "Copying it in" in
   [`starter/README.md`](starter/README.md), leaving out the `.claude` folder. Restart the editor, then run the tests as
   [`starter/docs/TESTING.md`](starter/docs/TESTING.md) section 3 says (they need the .NET 11 SDK). Does it compile, and do
   they pass? (Three checks may name the template's own code: an untagged log line, a folder that isn't in
   `docs/SYSTEMS.md`, or a command without the gate. That's expected; list them.)

## If you direct AI, or run software projects

An hour or so. Read [`guide/WORKFLOW.md`](guide/WORKFLOW.md) and [`guide/REVIEW.md`](guide/REVIEW.md), then skim
[`guide/PRINCIPLES.md`](guide/PRINCIPLES.md) and [`guide/FAILURE_MODES.md`](guide/FAILURE_MODES.md).

1. Which rule costs more time than it saves, and which would you cut first?
2. What goes wrong in your projects that these pages miss?
3. Is the review procedure too heavy for one person on a Claude Pro plan?
4. Where does a rule claim more than its evidence?

**Optional experiment:** [Map dependencies between parts of the code](optional/game-map/README.md).
Can you see what depends on a feature and what you could replace or test on its own?
You can skip this without reporting anything.

## If you're new to this

About half an hour. Read [`README.md`](README.md), then [`START_HERE.md`](START_HERE.md), then
[`setup/SETUP_WINDOWS.md`](setup/SETUP_WINDOWS.md). Stop whenever you'd give up, and tell us
where.

1. After ten minutes, close it. What is this, who is it for, and what would you do first?
2. What do you think it would cost you, in money and in evenings?
3. In `SETUP_WINDOWS.md`, which is the first step you wouldn't dare do alone, and why?
4. In your own words, what's the difference between the operations manager and Claude Code?
5. Read the FOUNDATION prompt in [`starter/PROMPTS.md`](starter/PROMPTS.md). What would you want to know before pasting it?
6. Which words did you have to look up or skip?

## Sending feedback

- **On GitHub:** open the [Issues tab](https://github.com/Mr-Mangos-Git/Mangos-playlist-is-real/issues) and press
  **New issue**. You need a free GitHub account, and anyone can read what you post.
  If your notes say anything about a game of yours that isn't out, or anything else private, don't post them there.
- **Or reply to whoever sent you the link.**
- Plain notes are perfect. For each point: the page, what's wrong or unclear, and how sure you are. A link or a test
  result helps most.
- Only the owner changes the files, so please send notes, not pull requests.
