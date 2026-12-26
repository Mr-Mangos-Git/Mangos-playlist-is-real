# Not yet covered

Areas no project of ours has worked through yet. What's here is a **starting point** 🔶, not a
method. Claude: when work goes into one of these areas, say it isn't covered yet, research it fresh
from primary sources (the tool maker's docs), keep the first attempt small, and write up what you
learn privately. Share an approved, redacted excerpt only if you choose.

## Art and 3D models

- **Plan before making art** 🔶. Work out what art costs in performance before any is made: how much is
  on screen at once, how far the camera is, what each model costs to draw and animate.
- **Placeholders first:** stock assets keep the game playable while the real art
  is decided (✅ tested in a real project (SIEGE)). Every asset path lives in one assets class, so swapping art later is a data change,
  not a code hunt (✅ tested in a real project (SIEGE) for keeping the paths in one class; a
  swap isn't recorded yet).
- **Licences, always.** Before using any free or AI-made asset, check its
  licence and record the source and licence in `docs/ASSETS.md` (✅ tested in a real project
  (SIEGE) for keeping that file, by its rule for free premade assets; 🔶 for AI-made ones; the
  starter has the template).
- **Pictures from an AI image tool** 🔶 (not tried yet). Good for the mood, a concept sheet for
  each asset, and a starting point for painting textures; not for textures as they come. Claude
  writes an **image brief**: what the picture is for, its size, the style (never a living artist's
  name or another game's), the background, the file name and folder. The person makes it in their
  image tool and saves it where the brief says. Giving the tool a screenshot of the game at its
  real camera to restyle gives a better target than a picture from scratch. Each picture kept
  gets a row in `docs/ASSETS.md`: the tool under "AI-made? With which tool", the prompt and the
  date under "Where from". The licence rule above applies.
  *Source: the playbook's own idea; the starter's `docs/ASSETS.md`. Last checked 2026-12-22.*
- **Blender:** community tools exist that let Claude drive Blender through an MCP server 🔶. Not judged
  yet: check who makes it, what it can do on your PC, and pin its version before using one.
- **AI 3D generators** (text or image to 3D): many exist, free and paid; quality, licence and
  polygon count vary a lot. Try free ones first on one small asset (a tree, a rock), and check it in
  the engine at the game's real camera distance before making more.
- **Getting models into s&box:** check the s&box docs for the current import route and formats before
  promising anything. **sbox.cool** (a community site, not Facepunch's) offers material, terrain and
  model import tools in the browser and through a web API (an API key, with limits by plan) 🔶: not
  judged yet; check what it costs and what it does to the files on one small asset first (its "Tools
  API" page, checked 2026-12-08).

## Audio

How s&box plays sound is in the starter's s&box library, topic `sound` 🟡. Finding or making the sounds: nothing
yet. Same rules: licences recorded, one asset path home, try one sound end to end first.

## Performance at scale

- **Measure before you fix the design's numbers** 🔶. Record the PC, the resolution and the settings with
  every number.
- Profile in the editor, don't guess; don't game on the PC during a measurement.
- **The editor connection measures for you** 🟡: `perf_overview` (frame times, what limits the frame rate,
  hitches, top CPU and GPU costs), the other `perf_` tools, and `profiler_capture` and `profiler_compare`
  (two captures side by side, such as before and after a change). `perf_overview`, `perf_gpu`,
  `profiler_capture` and `profiler_compare` ran in our small test project (lab only, 26.12.18)
  (`perf_overview`'s GPU list can miss the biggest pass); the other `perf_` tools aren't tried yet. What to
  read in them and what to fix first is in the starter's s&box library, topic `performance`.

## Networking beyond a few players

The starter's rule is that the host decides (`docs/CODING_STANDARDS.md` §1.7). Beyond that, each game
plans its own networking, with a written decision record for each choice.

- **Traffic, a play-test with friends on other PCs, lag and fairness** 🟡: the starter's s&box
  library, topic `networking-at-scale` (2026-12-24). Read and simulated, not yet tried with friends:
  log what the first evening shows. A dedicated server isn't covered yet.
- **Testing with lag** (lab only, 26.12.18): a second window on one PC, and made-up lag. How is in
  the library, topic `testing-and-verifying`, "A second instance and the host leaving".

## Accessibility

Nothing tried yet. Microsoft's **Xbox Accessibility Guidelines** (XAG v3.2) are a public checklist
of 23 guidelines for designing and testing any game 🟡 (docs.xbox.com, "Xbox Accessibility
Guidelines", checked 2026-12-10). Cheaper planned from the start than added later:

- **Important information by sound and sight,** not one alone (XAG 103).
- **Readable text and strong contrast** (XAG 101 and 102).
- **A way to turn off or reduce** camera shake, head bob and motion blur (XAG 117), and no fast
  flashing (XAG 118).
- **Controls through s&box input actions,** which players can rebind; raw keys can't be rebound
  (XAG 107; s&box docs, `gameplay/input/raw-input`, checked 2026-12-10).

## Other languages

Nothing tried yet 🟡. If the game may ever be translated, decide before the menus and HUD grow:
finding every piece of text later is slow. In s&box, a label whose text starts with `#`
(`#menu.play`) shows that token's text in the player's language, from a JSON file of tokens for each
language, and `Language.GetPhrase` fills in placeholders such as `{Name}` (s&box docs,
`ui/localization`, checked 2026-12-10). Check the longest language in the real layout (XAG 101,
above). An idea from outside review 3.

## Balance

For tuning a game with simulations, such as bot-against-bot matches. Nothing tested yet 🔶; the idea
came from outside review 3. Watch for a simulation that agrees with itself
but not with players.

- **Run the game's own rule code,** not a copy of the rules written for the simulation: a copy
  drifts from the game and misses its bugs. The starter's pure static rules make this possible, and
  its engine-free test keeps a folder of them pure (the starter's `docs/CODING_STANDARDS.md` §2).
- **Compare two tunings on the same starts:** the same random seeds for both, so the difference is
  the tuning, not luck.
- **Include the simplest strategy a player would really use,** not only the best one a bot can find,
  and record what each strategy did.
- **A play-test still decides.**

## Saved data and player progress

For a game that keeps anything between sessions: progress, unlocks, settings. Not tried yet 🔶;
the idea came from outside review 1. What s&box offers for it, with code, is in the starter's s&box library, topic `game-loop-and-saving` 🟡.

- **Before opening a second copy**, verify isolated local and cloud save destinations.
  A separate checkout may still write to the same data. If uncertain, stop before opening
  it. Follow [the recovery checks](GIT_AND_GITHUB.md#safety).
- **Where saves live** 🟡: game code can't use `System.IO`. `FileSystem.Data` reads and writes files in a
  folder that belongs to the running game, and the "Storage (UGC)" page shows another way to keep
  saved games. Check both pages before planning (s&box docs, `assets/file-system` and
  `assets/storage-ugc`, checked 2026-12-08).
- **Only properties are saved** 🟡: `FileSystem.Data.WriteJson` and `ReadJson` keep a class's
  properties (`{ get; set; }`) and leave plain fields out unless told otherwise. Make every value a
  save keeps a property (s&box docs, `assets/file-system`, "Reading and Writing Json", checked
  2026-12-10).
- **A version number in the save file from the very first save,** so later code knows what it's
  reading.
- **Reading a save is a pure function** (text in, game data out), so unit tests can feed it saves.
- **Keep synthetic or sanitised examples** of each old format. Test expected values, migration,
  damaged data and future versions. Keep real player files out of the repo.
- **Change the format only with an upgrade step** that turns an old save into the new shape. Try it on
  copies first, never on the only copy.
- **A hard-to-undo area:** every change to how saves are written or read gets a review, light at
  least (`PRINCIPLES.md` 17; the levels are in `REVIEW.md`, 🔶), and a decision record.

## Publishing and money

Before adopting the kit for release, [check permission from the playbook author](../README.md)
and third-party credits. Check permissions and package contents before giving even a private
test build to anyone. Mark unverified steps as open.

s&box's docs cover publishing, monetisation (the Play Fund) and exporting standalone games 🟡
(https://sbox.game/dev/doc/getting-started/). Read them when the game gets close, with the topic
`publishing-and-workshop` of the starter's s&box library; nothing tested in a game yet.

- **Before a release, play it the way players will** 🔶: the published game in s&box, not the editor,
  and on a second PC if you can. Dev commands are off there, and anything that only worked because of
  the editor shows up. How to upload a copy that players can't see yet isn't in s&box's docs (checked
  2026-12-08). Check the current wizard before the first upload. Stop if visibility is uncertain.
- **What an upload will include** 🟡: the editor connection's `publishing_preview` builds the same
  list as **Project Settings → Publishing** without uploading anything, and s&box's
  `sbox-publishing` skill (`sbox-cli --skill sbox-publishing`) walks through checking it: nothing
  needed left out, nothing huge put in (s&box's skill, checked 2026-12-09).
- **Assets that only code loads** 🟡: with **Only publish referenced assets** on, s&box doesn't scan
  code. An asset loaded only by its path from code (such as a `GameAssets` path that no scene or
  prefab uses) isn't uploaded unless it's in the top-level `Resources/` folder (the load path keeps
  `resources/`) or matches a **Resource Files** rule. The wizard's **Warnings & suggestions** list
  picks up many such paths, but only suggests: check it before every upload (s&box docs,
  `getting-started/publishing`, checked 2026-12-10).
- **A standalone release** (outside s&box, for example on its own Steam page) 🟡 is still a preview.
  Each game needs Valve's approval and a standalone licence from Facepunch before any build is
  shared, and the Human and Citizen player models and their clothing must be replaced with your own
  (s&box docs, `exporting`, checked 2026-12-10). Steam's content survey then asks about AI-made
  content that ships and that players see or hear, not about AI tools used to work faster, and
  about the safeguards on anything AI makes while the game runs, such as s&box's AI service
  (Steamworks, "Content Survey" §3, checked 2026-12-10).

## AI inside the game

s&box has its own API for AI in a game's code (`Sandbox.Services.Ai`): NPC dialogue, hints, answers
shaped to a C# type, and tools that let the model read game state 🟡. It's paid from the **player's**
s&box AI credits, not the developer's, and a model asking for an action doesn't give it the right to
do it: the game's own rules still decide. Nothing tried yet (s&box docs, `services/ai`, checked
2026-12-08). This is separate from the AI tools that help build the game (`SBOX.md` §2).

## Other engines and other kinds of project

The workflow (desk and builder, the files, the checks, the review, the retro) isn't s&box-specific.
For another engine, replace `SBOX.md` with that engine's version of each section, look for the
engine's own agent skill and docs server, and write the engine's "not like X" traps into the
architecture tests. `TURNED_DOWN.md` notes which outside frameworks have templates for Unity, Unreal,
Godot and Phaser.
