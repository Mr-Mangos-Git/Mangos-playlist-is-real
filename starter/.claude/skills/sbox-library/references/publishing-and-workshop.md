# Publishing and the Steam Workshop

Label: 🟡 sourced (✅ and 🔶 where marked) | s&box 26.12.18 | Last checked: 2026-12-21 (undated sections: 2026-12-21) | Sources: Facepunch publishing, FAQ and export docs (9ac735b), sbox-publishing skill, ProjectPublisher and publishing_preview at the tag, 29 Sep and 13 Oct 2026 news
API types: Sandbox.DataModel.ProjectConfig, Sandbox.ResourceLibrary, Sandbox.Model

## Contents
- What s&box offers, and which to pick
- What goes in a game upload
- Check an upload with the preview tool
- Export-only code
- Finding players and the Play Fund
- Old patterns: don't use
- Traps
- Small examples
- Read more

## What s&box offers, and which to pick

**Checking an upload?** Run `sbox-cli --skill sbox-publishing` and follow it. Use the
project's open editor with MCP enabled. See [agent-tools](agent-tools.md) for the connection.

| Goal | Use |
|---|---|
| Check game size and missing files | Run `publishing_preview` through `call_tool`, or use **Project Settings → Publishing** and **Review Published Content** in the publishing wizard |
| Let people play a game, map or addon in s&box | The owner publishes from the project menu in the editor's title bar, **Publish..** (docs `getting-started/publishing`, line 10). Players can find these on Steam Workshop |
| Share a folder of assets | **Publish Asset Pack…** on an eligible folder under the project's Assets root. This publishes a pack to Steam Workshop |
| Ship a separate executable | Standalone export is in preview. Distribution needs Valve approval for the game and a Facepunch standalone licence. Replace default Human and retired Citizen models and their clothing before shipping. Release on Steam before or alongside other stores. See [export terms](https://sbox.game/dev/doc/exporting.md) |

Complete the dated checklist for the intended route in `docs/ASSETS.md`. Recheck current terms,
rights, credits, approval records and the actual package before the owner shares it. Access to
the exporter or a store page alone gives no distribution permission.

## What goes in a game upload

"Resources" means three things here: the top-level `Assets/Resources/` folder, the
**Resource Files** rules (the `Resources` field in the `.sbproj`), and the `resources`
argument of the preview tool, which tests rules without saving them.

Check **Only publish referenced assets** (`PublishUsedAssetsOnly` in the `.sbproj`).
The minimal and player controller game templates enable it. Older games can still have
it off, which starts with all candidate assets (and then `!` rules don't work: see Small
examples). Preview before changing that choice.

With it **on**, the publisher starts with the following and follows their dependencies,
including indirect ones. One included prefab can bring in large models and textures.

- Scenes configured for startup, map startup, dedicated server startup, system, menu
  and loading. The last two are in `PackageManifest.Reachability.cs:81–82`.
- Assets referenced by project settings.
- Everything in the top-level `Resources/` folder of each asset directory, normally
  `Assets/Resources/`. A nested `Assets/old/Resources/` doesn't count.
- Assets selected by **Resource Files** (the `Resources` field). Matching loose files
  also go in unchanged.

**Code-only loads need a decision.** A path in C# doesn't pull a file into the upload.
Add a rule for the path or move the file under `Assets/Resources/` and update the load
path (moving a file: `project-setup`, "Traps"). The wizard's **Warnings & suggestions** can pick up exact paths, simple interpolated
paths and `ResourceLibrary.GetAll<T>()` queries. Review dynamic names yourself. A suggestion
only changes the selection when you include it.

The publisher also collects localization JSON, fonts, game project settings and cursor
images separately. Project Slang shader files have their own publishing step. Check the
report even if you have accounted for every scene.

The Steam Workshop item for a game also carries compiled `.cll` code archives. It excludes
`.server.cll` archives. The preview below measures content before the final upload.

## Check an upload with the preview tool

Facepunch's `sbox-publishing` skill gives the steps: preview the saved settings, preview
the proposed rules, compare, show the owner, wait for a yes, then save only the agreed
fields and preview again. **Never publish or delete assets as part of the check.** What
the skill leaves out:

1. Call `publishing_preview` through `call_tool`. Empty `arguments` preview the saved
   settings. For a proposal, pass the **complete** `resources` text and
   `publishUsedAssetsOnly`.
2. The reply gives counts and a `ReportPath`. Read that local JSON file: check `Errors` and
   `EstimateIssues` first.
3. Compare `IncludedCount`, `ExcludedCount` and `IncludedBytes` between the two reports.
   Then look at the files in `Included` and `Excluded`: `Dependencies` shows what a big file
   pulls in, and `AdditionalImpact` what adding an excluded file would cost. Read
   `CodeWarnings`, `RecommendedRules` and `RequiredDespiteExclusions` too.

## Export-only code

🟡 Last checked 2026-12-21 · [Standalone code](https://sbox.game/dev/doc/exporting/standalone-code.md),
`StandaloneExporter.Compile.cs:7–16`, `Project.Compiling.cs:61,93–97`, `ProjectPublisher.cs:145–146`.
The exporter defines `STANDALONE` and turns off the API allow-list (topic `csharp-in-sbox`) for
that compilation. Wrap export-only code in `#if STANDALONE` and `#endif`. Put the `using` lines,
types and calls that a normal s&box build can't compile inside the block. Supply an s&box
alternative under `#else` if needed. A runtime check still leaves the code in the s&box build.
The editor skips that block unless the project adds `STANDALONE` under **Symbols**
(`CompilerConfiguration.cs:25–26,142`). By default `compile_status` can stay
clean even when the block has errors. Run an export to find them: it fails and the console lists the errors
(`Utility.Projects.Compile.cs:78–85`).

Leave **Game Exporting → Disable Whitelist** off if you also publish to s&box. Enabling it
makes the project standalone-only and the s&box publisher refuses it.

## Finding players and the Play Fund

- 🟡 The Workshop is a distribution channel. The [FAQ](https://sbox.game/dev/doc/getting-started/faq.md)
  lists games, maps and addons. Publishing alone does not enrol a package in the Play Fund.
- 🟡 [Apply for the Play Fund](https://sbox.game/dev/doc/getting-started/monetization.md) from the game or map’s
  **PlayFund** settings with permission to edit the organisation’s finances. Earnings start after approval.
- 🔶 The 13 Oct 2026 discovery plans mention popularity, recommendations, multiplayer and streamers.
- 🔶 The 29 Sep 2026 post describes a player insights page with metrics for your game.
  Check the game's dashboard for the metrics available to the owner.

## Old patterns: don't use

- Avoid assuming all of `Assets/` ships. Check the project's flag. For a few missing files
  try narrow rules and compare costs before switching off referenced-only publishing.
- Don't strip `resources/` from load paths as in Unity. This folder is a publishing convention.
- Older guides may describe a Play Fund opt-in. Check the application status under
  **PlayFund** before counting on earnings. 🟡

## Traps

- 🟡 **Empty and omitted differ.** Omit `resources` for the project's rules. Sending
  `""` tests **no extra rules**. Unsaved UI edits aren't read. An open settings window can
  later overwrite a file edit. Sources `PublishingTools.cs:16–19`, `sbox-publishing` lines 13–23.
- 🟡 **An exclusion can lose.** A required dependency, configured scene or top-level
  Resources file still ships. Check `RequiredDespiteExclusions` before assuming a saving.
  Sources `sbox-publishing` lines 17–19, `PublishingTools.cs:65`.
- 🟡 **Preview size is an estimate.** The tool may compile assets and write caches.
  It saves no settings and uploads nothing. It reports uncompressed bytes without compiled
  game code or final upload hashes.
  Source `PublishingTools.cs:16`.
- 🟡 **An identical built-in file can be skipped.** For a project override at the same
  path, the publisher compares length and content hash. Source `PackageManifest.cs:473–521`.
- 🟡 **Published from the editor's publish wizard, a new Workshop item starts Unlisted** unless the
  owner picks another **Visibility** there. Unlisted means anyone can download it, but it isn't listed
  (`PublishPage.1a.WorkshopChoices.cs:82–83,323`, `ProjectPublisher.Workshop.cs:716–720`,
  `Storage.cs:119–129`; read 2026-12-22, not run).
- 🟡 **Cloud assets don't track later edits.** A model bundled from the cloud needs
  a rebuild and another publish to update for players. Source Facepunch Cloud Assets, line 32.

## Small examples

🟡 Resource Files from Facepunch's Publishing page. A plain pattern includes, `!` excludes
and the last matching rule wins. The last line restores the tutorial. `!`, `#` and a trailing
`/` work only with **Only publish referenced assets** on: with it off they are read as plain
text. `*` also crosses folders: `*.scene` matches `scenes/main.scene` (`ResourceRules.cs:20–27`,
`PackageManifest.cs:263`, `ResourceExclusionTests.cs:18`; checked 2026-12-22).

```text
scenes/*.scene
!scenes/dev*.scene
!scenes/tests/
scenes/dev_tutorial.scene
```

🟡 From the same page, load `Assets/Resources/models/hat.vmdl` with
`Model.Load( "resources/models/hat.vmdl" )`.

Example `call_tool` input for a proposal with just one rule (✅ lab run on 26.12.18, with another path: the tool took
it). Check the live schema and substitute the project's full proposed list before comparing with the saved preview.

```json
{"name":"publishing_preview","arguments":{"resources":"models/hat.vmdl","publishUsedAssetsOnly":true}}
```

## Read more

- [Publishing](https://sbox.game/dev/doc/getting-started/publishing.md), [Cloud assets](https://sbox.game/dev/doc/assets/resources/cloud-assets.md), [Standalone export and approval](https://sbox.game/dev/doc/exporting.md)
- [ResourceLibrary API](https://sbox.game/api/Sandbox.ResourceLibrary.md), [Model API](https://sbox.game/api/Sandbox.Model.md)
- [Shipped skill](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Launcher/SboxCli/skills/sbox-publishing/SKILL.md), [Preview report fields](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Tools/Mcp/PublishingTools.cs), [Publisher](https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Tools/Utility/ProjectPublisher)
