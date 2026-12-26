---
name: sbox-library
description: >-
  Checked map of what s&box offers for making games, one reference file per topic - what exists and which to pick, old patterns to avoid (Unity habits, Citizen, HudPainter, the old HTTP editor address, pre-Slang shaders), traps, small examples, and where Facepunch's docs and code show more. Covers the sbox-cli editor tools for AI agents, project set-up, scenes and components, s&box C#, testing, networking ([Sync], RPCs, host authority), input and the PlayerController, physics, Razor UI, assets, maps and terrain, sound, game loops and saving, platform services, weapons, NPCs and navmesh, effects, Workshop publishing and performance. Not written yet: dedicated servers, AnimGraph, shaders, addons and mounts, editor widgets, extras. Use before planning or writing s&box code, scenes or content, when an s&box API, editor tool or feature is unfamiliar, when the editor or a tool behaves unexpectedly, or after an s&box update. Facepunch's own sbox-cli skill covers driving the editor; this one covers what to build with.
---

# s&box library

**s&box 26.12.18 · checked 2026-12-21 (lines changed from v0.49 on: 2026-12-22 to 26) · from Mango's vibe-coding playbook v0.68.** A map with checked
notes, not a copy of Facepunch's docs. Topics are written one by one; the rest point to the docs.

## How to use it

1. Find the task in the table below and read that one topic file. Follow only the links you need.
2. **Topic not written yet:** find the feature in [`references/catalogue.md`](references/catalogue.md)
   and read its doc page (the links end in `.md`, which gives the page as text). Check every API as
   `docs/CODING_STANDARDS.md` §1 says.
3. **Is the project's s&box newer than the tag above?** (`editor_status` shows `EngineVersion`.) Read
   [`references/whats-new.md`](references/whats-new.md), and before trusting a topic, check the types on
   its `API types:` line for Obsolete (the type's API page, or compile warning `CS0618`). More than one
   release behind: tell the owner the LIBRARY UPDATE prompt (`PROMPTS.md`) is due.
4. **Labels:** ✅ worked in one of our projects ("lab run on 26.12.18": tried in the real editor, in our
   small test project, on that s&box version; "our own test": tried by us, in one project or
   another, on the version named if there is one); 🟡 from Facepunch's docs or code, not yet tried by us;
   🔶 a draft (only a news post says it, or our guess): say so when you rely on it.
5. **Driving the editor** is Facepunch's own skill (`sbox-cli --skill`); `agent-tools` adds what it
   lacks. This library is about what to build with.
6. **A note was wrong, missing or stale?** Work round it, record it in `docs/GOTCHAS.md`, and add an entry
   to `docs/PLAYBOOK_SUBMISSIONS.md` naming the topic. Don't edit this folder: an update replaces it whole.
7. **Code that uses a `System` type needs a `using` line.** A project made from a template doesn't import
   `System`: a file that uses `Math`, `MathF`, `Action`, `Guid`, `HashCode` or any other type from `System`
   needs `using System;` (`@using System` in a `.razor` file). Topic `csharp-in-sbox`, "`using` lines".

## Tasks to topics

✓ = written. Otherwise use the catalogue's section of the same name.

| When the task is about… | Topic |
|---|---|
| The editor connection; finding and calling its tools; screenshots; **"does it compile?"**; **a two-player test on one PC**; building in the scene with the tools; a game's own editor tools; reading the docs and API as text | [`agent-tools`](references/agent-tools.md) ✓ |
| Starting a project: templates, folders, project settings, players and lobby options, .NET version; moving or renaming an asset; playing the game outside the editor; what Facepunch rewards | [`project-setup`](references/project-setup.md) ✓ |
| Scenes, GameObjects, components and their lifecycle (what runs when), finding and spawning things, prefabs, what's saved, tags, game-wide systems, loading scenes, changing or reverting one prefab instance | [`scene-components`](references/scene-components.md) ✓ |
| **Anything multiplayer:** who may change what, `[Sync]`, RPCs, reading client input on the host (`Connection.Down`, `GetAnalog`, `AimAngles`), spawning for everyone, a player per connection, lobbies, rejoining after a drop, culling (who gets object updates), the host leaving (the two-player test itself: `agent-tools`) | [`networking-basics`](references/networking-basics.md) ✓ |
| What C# s&box allows (error `SB500`), attributes, waiting and async, statics and hot reload, the code generator, console commands, built-in scripting, repeatable random choices from a seed | [`csharp-in-sbox`](references/csharp-in-sbox.md) ✓ |
| Checking work: which check for what, reading `compile_status`, unit tests (with the engine too), play-mode checks through the tools, test commands, the second instance and the host leaving, testing split screen and overhead play, bots through the same controls, scripted presses, slow motion and hit-stop | [`testing-and-verifying`](references/testing-and-verifying.md) ✓ |
| **A player:** `PlayerController` and its settings (crouch, first person), the camera, the Human body and clothing (`Dresser`), input actions, gamepads, button icons, rebinding, custom moves and moving platforms, host checks and corrections for owner movement, whether prediction and replay are built in | [`input-and-player`](references/input-and-player.md) ✓ |
| **Views and controls** for a top-down camera, facing the mouse, world clicks, drag selection, Use prompts and holds, fading obstructions or split-screen play | [`input-and-player`](references/input-and-player.md) ✓ |
| Rigidbodies, colliders, triggers and collisions, **traces** (a shot, line of sight), hitboxes, collision tags, fixed update, surfaces, water, joints, 2D, vehicles, seats, drivers and passengers | [`physics`](references/physics.md) ✓ |
| **A HUD** or menu in Razor, when a panel updates (`BuildHash`), the mouse cursor, world panels, Painter (crosshairs and selection boxes), split-screen HUDs, styling, icons, localisation, keyboard focus, gamepad navigation and long item lists (`VirtualGrid`) | [`ui-razor`](references/ui-razor.md) ✓ |
| **Models and content from sbox.game** (`Cloud.Model`, installing packages), dev models, your own data assets (`GameResource`), files and saves from code, materials, the Asset Workshop, level and prefab pickers, metadata and prefab thumbnails | [`assets-and-content`](references/assets-and-content.md) ✓ |
| Building an arena, solid walls and crates, Mapping, Hammer conversion, lighting bakes, terrain, big maps and clutter, building in play, grid previews and occupied space, maps from code, terrain collision updates and additive loading | [`level-building`](references/level-building.md) ✓ |
| Pickup sounds in multiplayer, events, music, mixers, Doppler, occlusion, impact and scrape sounds, lip sync for talking characters | [`sound`](references/sound.md) ✓ |
| Menu and map startup, spawning, teams, rounds, synced timers, death, watching and respawn, cooldowns and effects over time, shared supplies, local saves, log files and which clock to stamp them with, cookies and Database records, saving a built world and its links | [`game-loop-and-saving`](references/game-loop-and-saving.md) ✓ |
| Best scores and leaderboards, stats, achievements, chat and voice, friends, parties, auth tokens and AI | [`platform-services`](references/platform-services.md) ✓ |
| **Guns, swords and other held items**, melee arcs, projectiles, explosions, inventory and starting gear, pickups, ammo, view models, hits and damage, sparks and bullet holes, player health, healing, armour and a moment of no damage, stacks and transfers between containers | [`weapons-and-inventory`](references/weapons-and-inventory.md) ✓ |
| **Chasing players** around walls, navmesh, agents, jump and ladder links, NPC animation and physics, `BaseNpc`, blocked routes, area costs and agent filters, NPC factions, senses, targets, weapons and ammo | [`navigation-and-npcs`](references/navigation-and-npcs.md) ✓ |
| Borealis lighting, reflections, weather, fog of war, minimaps, outlines, world text, 3D menu previews, hit effects, particles, decals, screen shake, gore settings, materials, tint, body groups, post-processing and graphics settings | [`visuals-and-effects`](references/visuals-and-effects.md) ✓ |
| **What goes in an upload**, missing files, size, `publishing_preview`, Steam Workshop, discovery, Play Fund, player insights, standalone export, export-only code (`STANDALONE`) | [`publishing-and-workshop`](references/publishing-and-workshop.md) ✓ |
| **Slow frames**, a low frame rate, stutter, garbage: the profiler and naming your own code in it, many characters, a slow HUD, a weak graphics card, thousands of props (big maps: `level-building`) | [`performance`](references/performance.md) ✓ |
| **Many players, many enemies, or friends on other PCs:** a play-test with friends before you publish, what the host's upload carries, sending less for hundreds of enemies or other moving objects, who gets an object or a message, joining a game in progress, measuring traffic, lag and fairness | [`networking-at-scale`](references/networking-at-scale.md) ✓ |
| Dedicated servers | `dedicated-servers` |
| Authoring AnimGraph 2 graphs | `animgraph` |
| Shaders (Slang), shader graph | `shaders` |
| Sandbox addons, Workshop addons, game mounts | `addons-and-mounts` |
| Editor tools and widgets, custom inspectors, ActionGraph | `editor-extending` |
| Movie Maker, video, demos, VR, 2D | `extras` |

Facepunch's docs (CC-BY-4.0) and engine code (MIT) are credited in [`CREDITS.md`](CREDITS.md).
