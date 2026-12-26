# Visuals and effects

Label: 🟡 sourced (✅ and 🔶 where marked) | s&box 26.12.18 | Last checked: 2026-12-21 | Sources: Facepunch docs 9ac735b, engine 3a6f0cfc and its minimal scene
API types: Sandbox.Light, Sandbox.DirectionalLight, Sandbox.AmbientLight, Sandbox.PointLight, Sandbox.SpotLight, Sandbox.SkyBox2D, Sandbox.EnvmapProbe, Sandbox.LightModulator, Sandbox.Fog, Sandbox.VolumetricFogVolume, Sandbox.CameraComponent, Sandbox.ScreenPanel, Sandbox.RenderTextureAsset, Sandbox.Texture, Sandbox.UI.Image, Sandbox.UI.ScenePanel, Sandbox.Highlight, Sandbox.HighlightOutline, Sandbox.TextRenderer, Sandbox.BaseCombatWeapon, Sandbox.Surface, Sandbox.Decal, Sandbox.DecalDefinition, Sandbox.Gib, Sandbox.ParticleEffect, Sandbox.ParticleEmitter, Sandbox.ParticleBoxEmitter, Sandbox.ParticleSpriteRenderer, Sandbox.BeamEffect, Sandbox.TracerEffect, TemporaryEffect, Sandbox.ModelRenderer, Sandbox.SceneObject, Sandbox.Material, Sandbox.PostProcessVolume, Sandbox.Tonemapping, Sandbox.Bloom, Sandbox.BasePostProcess, Sandbox.CameraEffectSystem, Sandbox.Mapping.EnvShake, Sandbox.Application, Sandbox.Engine.Settings.RenderSettings, Sandbox.Scene, Sandbox.GameObject, Sandbox.Component.INetworkVisible

## Contents
- What s&box offers, and which to pick
- Light, sky, fog and weather
- Hit effects, particles and cleanup
- A minimap, fog of war and menu previews
- Outlines, world text and screen shake
- Materials, parts and post-processing
- Old patterns to avoid · Traps · Small examples · Read more

## What s&box offers, and which to pick

🟡 Borealis renders with Vulkan. Choose by what needs to change.
Sources below are relative to `engine/Sandbox.Engine/Scene/Components/` unless specified.

| What changes | Start here |
|---|---|
| How a surface catches light | A material on the model. For a custom surface use Shader Graph or Slang |
| The view through one camera | Post-processing on that camera. For an area use a volume |
| A mark on a surface, a puff, or a travelling line | A decal, a particle effect, or a tracer |
| A second view of the same world | A camera writing to a texture |
| A model separate from the world | A UI scene panel with its own camera |

## Light, sky, fog and weather

🟡 Start in the saved scene. Look for the existing **DirectionalLight** (sun and shadows),
**SkyBox2D** (sky material) and **EnvmapProbe** (reflections) before adding any.
Facepunch's `game/templates/game.minimal/Assets/scenes/minimal.scene:13,31,37` shows all three.
Follow [agent-tools](agent-tools.md) for discovery. Through `call_tool`, use `create_game_object`,
`add_component` and `set_component` as needed. Use `set_editor_camera` and
`editor_camera_screenshot` to check the shadows and reflections from play height, then
`save_scene` (`game/addons/tools/Code/Mcp/Scene.cs:189,227,253,472,520,585`).
See [level-building](level-building.md) for baking.

- 🟡 Use `AmbientLight` for fill, `PointLight` for all directions or `SpotLight` for a cone.
  Adjust `Intensity` for brightness and `Temperature` for warmth (`Light/Light.cs:148-217`).
  `LightModulator` filters direct light through a texture. Visible glass needs its own renderer
  (`Light/DirectionalLight.cs:17-21`, `Light/PointLight.cs:6`, `Light/SpotLight.cs:4`, `Light/LightModulator.cs:6-7`).
- **Don't add an `EnvmapProbe` unless you bake it or set its `Mode` to `Realtime`.** A new one is `Baked` with nothing
  baked, which is worse than none: a metal ball that reflected the scene's `SkyBox2D` turned dark grey, and with a new
  `Realtime` probe it showed the sky again. ✅ lab run on 26.12.18. The sky makes a probe of its own (`Render/SkyBox2D.cs:31–43`). 🟡
- 🟡 Probe `Mode`: baked, realtime or custom texture. For realtime check `UpdateStrategy`: by default it draws once,
  when it's switched on. Every frame is expensive. `ContactHardening` sharpens reflections near the reflecting surface
  (`Light/EnvmapProbe.cs:16-25,48-55,121-125,276`).
- 🟡 Add `Fog` as a post effect for distance or height fog. Each can run independently.
  Use `VolumetricFogVolume` for a bounded region (`PostProcessing/Fog.cs:65-77,120`,
  `Render/VolumetricFogVolume.cs:10-17`).
- 🔶 Day, night and weather. Drive the sun's rotation and `LightColor` from the time of day.
  The scene's sun reaches each player only in the scene they get on joining, so rotate it on every
  machine from a time they share: a value the host syncs on a networked object, not on the sun
  (see "Who writes what" in [networking-basics](networking-basics.md)). Blend fog and use a local
  `ParticleBoxEmitter` for rain. Check roofs, stale reflections, baked light (it won't follow the
  sun), and that every machine shows the same time (`Light/DirectionalLight.cs:111`, `Light/Light.cs:152`,
  `Particles/Emitter/ParticleBoxEmitter.cs:9-11`, `engine/Sandbox.Engine/Scene/GameObject/GameObject.Network.cs:43-47`).

## Hit effects, particles and cleanup

🟡 For a spark and a hole, check the **hit surface** first. With `BaseCombatWeapon`,
`OnShootImpact` runs per pellet on each peer. The default plays the surface sound and
looks up `PrefabCollection.BulletImpact` and `BulletImpactDecal`, falling back to the base
surface for each. The decal needs a valid hit object. A missing prefab can leave one effect
absent. See `game/core/surfaces/metal.surface:13-19` and `Game/Weapon/BaseCombatWeapon.Effects.cs:132-137,180-200,218-243`.

- 🟡 Keep damage on the host. The impact clones are local. Don't network-spawn them or
  play the same impact again. For a separate trace, `BaseCombatWeapon.ImpactEffect` takes a
  trace result and skips misses and dedicated servers (same file, 157-169,251-263,
  `BaseCombatWeapon.Shooting.cs:64-66`). See [weapons-and-inventory](weapons-and-inventory.md).
- 🟡 `Decal` projects onto a surface. Give `Decals` one or more `DecalDefinition` assets.
  It picks an entry. For a temporary mark use positive `LifeTime` with `Looped` off
  (`Render/Decal.cs:7-19,218-222,265-282`).
- 🟡 `ParticleEffect` simulates. Add an emitter for a burst or stream, or call `Emit` yourself.
  Add a renderer such as `ParticleSpriteRenderer` to see it. For a changing beam use
  `BeamEffect`, for a line travelling to a hit use `TracerEffect`
  (particle docs below, `Effects/BeamEffect.cs:7-9`, `Effects/TracerEffect.cs:4-6`).
- 🟡 Put `TemporaryEffect` on the disposable object. It destroys that whole object after
  `DestroyAfterSeconds` and by default waits for active effects on it and its children.
  Emitters loop by default, and a looping emitter keeps it alive: turn `Loop` off for a one-off burst (`Effects/TemporaryEffect.cs:19-24,49-76`,
  `Particles/Emitter/ParticleEmitter.cs:11,272-280`).
- 🔶 When a player turns gore off, override `OnShootImpact` and choose a neutral effect
  on that client. Skip the default path, which can also place splatter. Gate cosmetic pieces,
  stains and hidden parts together. Test opposite settings on two clients with the same damage and collisions.
  A `Gib` is a prop. Positive `FadeTime` starts a delayed fade in play
  (`Game/Weapon/BaseCombatWeapon.Effects.cs:137,237`, `Game/Gib.cs:10-20,31-41`).

## A minimap, fog of war and menu previews

🟡 For a minimap keep the player's camera main. Aim a second active `CameraComponent` down,
clear its `IsMainCamera`, enable `Orthographic` and choose the span with `OrthographicHeight`.
Use `RenderTags` or `RenderExcludeTags` to limit what it draws. Set the HUD `ScreenPanel.TargetCamera`
to the player's camera so the map cannot capture its own HUD. Without a target the panel
uses main cameras (`Camera/CameraComponent.cs:40-44,117-143,653-655,692`, `UI/ScreenPanel.cs:20`).
Add the map camera on the local player's machine only, flagged `NotNetworked` ([why](networking-basics.md#traps)), or
disable it on other players' copies (check `IsProxy`, as the player controller's camera code does;
[when](networking-basics.md#what-sbox-offers-and-which-to-pick)). A camera in a networked player
prefab exists on every machine, once for each player (`Game/PlayerController/PlayerController.Camera.cs:67`,
`engine/Sandbox.Engine/Scene/Networking/NetworkObject.cs:189-193`).

- 🟡 Assign a `RenderTextureAsset` to `RenderTexture`, or leave it empty and assign a runtime
  texture from `Texture.CreateRenderTarget` to `RenderTarget`. The asset texture takes
  precedence. Assigning an ordinary texture throws. Without a valid target it can draw to the
  window. Display the resulting texture in a HUD `Image`. Use a smaller target for a low-resolution view
  (`Camera/CameraComponent.cs:159-186,699-711,736-738,963-967`, `engine/Sandbox.UI/Controls/Image.cs:15-24`).
- 🟡 For an isolated menu preview use `Sandbox.UI.ScenePanel`. Give it visible dimensions.
  With `RenderScene.CreateObject()` create a camera aimed at the model, a model renderer and a light.
  For a still preview use `RenderOnce` and call `RenderNextFrame()` after changing the model
  (`engine/Launcher/PanelGallery/Gallery/ScenePanelPage.cs:22-37`,
  `engine/Sandbox.Engine/Systems/UI/Controls/ScenePanel.cs:33-36,81-84,123-124,191,234`).
- 🔶 Fog of war. Keep separate masks for explored ground and current sight. Shade the map
  with an overlay, or sample the masks at reconstructed world positions in a post effect.
  Hide live markers too. Keep the last permitted position in a separate local marker.
  Test that hidden movement changes neither the marker nor what the host discloses
  (custom post-processing guide, `PostInput.WorldPosition`, and visibility sources below).
- 🟡 Drawing fog hides nothing from a cheater: what the host sends, the player's machine has.
  By default every networked object's updates go to every player. How to limit that
  (`AlwaysTransmit`, `Component.INetworkVisible`) and what still arrives is in "Traps" in
  [networking-basics](networking-basics.md): read it before building fog of war for several
  players. The engine's visibility checks measure from a camera position each player's machine
  sends, which a cheater can fake. Check what each player actually receives
  (under `engine/Sandbox.Engine/`, see `Scene/GameObject/GameObject.Network.cs:105-122`,
  `Scene/Scene/Scene.Network.cs:436,475-489,528-544` and
  `Systems/Networking/System/NetworkSystem.Message.cs:705-735`).

## Outlines, world text and screen shake

- 🟡 Add **HighlightOutline** to the selected object and **Highlight** to the viewing camera.
  Enable post-processing. By default it uses enabled renderers on the object and descendants.
  With `OverrideTargets` supply `Targets`. Check `Width`, `ObscuredColor` and `InsideObscuredColor`
  before revealing anything through walls (`PostProcessing/Effects/HighlightOutline.cs:4-5,25-35,56-63`,
  `Highlight.cs:56-80`).
- 🟡 For damage numbers set `TextRenderer.Text`. With `Billboard` set to `None`, check the object's
  own rotation. Pick `TextRenderer.BillboardMode.Always` to face the viewer, or `YOnly` to stay
  upright. Seen from straight above, `YOnly` text can vanish (`Render/TextRenderer.cs:132-157,358,484-498`).
- 🟡 For one viewer call `AddShake` only on that client and camera. The effect offsets the
  view without changing aim. Zero duration runs until stopped. For a shared event,
  `Sandbox.Mapping.EnvShake.StartShake` and `StopShake` are broadcasts. A placed `EnvShake` has
  `On` set by default, so it starts on every machine with the scene. View strength falls
  with distance unless `GlobalShake` is on. Check `ShakeView`, `ShakePhysics` and `Rumble`
  separately. Physics still uses the radius (`Camera/CameraComponent.Effects.cs:26-31`,
  `Map/EnvShake.cs:13-20,48-67,81-90,262-270`, `engine/Sandbox.Engine/Scene/GameObjectSystems/CameraEffectSystem.cs:6-7,176`).

## Materials, parts and post-processing

- 🟡 On one `ModelRenderer` choose an authored `MaterialGroup`, a whole `MaterialOverride`, or
  `SetMaterialOverride(material, target)` for materials tagged with the target attribute.
  A whole override takes precedence over groups. Use `ClearMaterialOverrides()` to reset.
  For swappable parts use `SetBodyGroup(name, choice)` with names from the model. Unknown
  choices silently do nothing. To hide a part, check for an authored empty choice.
  For colours, materials or parts that everyone should see, sync the choice and apply it on
  each machine: see "Who writes what" and the "Sounds and effects are local" point in
  [networking-basics](networking-basics.md)
  (`Render/ModelRenderer.cs:73,97-111,164-177`, `Render/ModelRenderer.Materials.cs:15-16,39-51`).
- 🟡 For a surface, Shader Graph's **File > Create Material** makes a `.vmat`. Save the
  `.shdrgrph`, sibling `.shader` and referenced assets together. Reusable functions use
  `.shdrfunc`. Saving can overwrite hand edits to generated shaders. On older graphs check
  custom nodes first, then check generated C# names after saving (saving guide below and
  `game/editor/ShaderGraph/README.md:11-13`).
- 🟡 For sway, the surface's `Displace` and world-space `Vertex` hooks run in colour and shadow
  passes. Mesh paint can anchor part of the mesh. 🔶 To react to a passing character supply
  the character position to the shader too. Check both silhouettes (`docs/rendering/shaders/vertex-hooks.md:10-28,45-47`).
- 🟡 Put effects such as `Bloom` or `Tonemapping` on the camera, or on a `PostProcessVolume`
  for an area. Check `EnablePostProcessing`, volume priority and blend distance. For an
  overhead view set `PostProcessAnchor` to the followed object to sample volumes there
  (`Camera/CameraComponent.PostProcess.cs:90-96`, `PostProcessing/PostProcessVolume.cs:17-33`).
- 🟡 For custom full-screen effects, implement `IPostProcess.Shade` in Slang and schedule
  the draw in a `BasePostProcess<T>` component's `Render()`. Read blended settings with
  `GetWeighted`. Set attributes each render. Use `BlitMode.WithBackbuffer` when sampling
  scene colour, `Simple` to skip that copy otherwise (custom post-processing guide below).

## Old patterns to avoid

- 🟡 Replace `GradientFog` and `CubemapFog` with `Fog`, `EnvmapProbe.RenderDynamically` with `Mode`, and
  `LegacyParticleSystem` with `ParticleEffect` plus an emitter (`Render/GradientFog.cs:6`, `Camera/CubemapFog.cs:7`,
  `Light/EnvmapProbe.cs:219-220`, `Effects/ParticleSystem.cs:4-13`).
- 🟡 Skip `Decal.ColorTexture`, `NormalTexture` and `RMOTexture` (`Render/Decal.cs:19-23`).
  The manual `ScenePanel.World` and `.Camera` paths are obsolete too (`ScenePanel.cs:19-30` above).
- 🟡 Replace pre-Borealis shader recipes. In a hand-written `.shader` use Slang with
  `sbox.surface.v1` for a surface or `sbox.post.v1` for a post effect (`docs/rendering/shaders/index.md:10-21`).

## Traps

- 🟡 **A tint above white cannot brighten a dark texture.** The scene object
  stores colour channels in the 0–1 range and scales bright RGB down to preserve hue.
  Change the material or use emission for light-independent colour
  (`Render/ModelRenderer.cs:55`, `engine/Sandbox.Engine/Systems/SceneSystem/SceneObject.cs:318-328`,
  `docs/rendering/shaders/material.md:20,34`).
- 🟡 **Graphics settings depend on where the game runs.** `Application.RenderSettings`
  returns null in the editor and on the platform. In standalone builds check `ShadowQuality`
  and `RenderScale` (used when the upscaler is Off or FSR1), then `Apply()` to save. Avoid obsolete `UpscalerRenderScale`
  (`engine/Sandbox.Engine/Application.cs:278-284`, `engine/Sandbox.Engine/Systems/Render/Settings/RenderSettings.cs:78,137-152,269-275`).

## Small examples

🔶 Minimap sketch. Connect a runtime target to a sized HUD `Sandbox.UI.Image` once.
Rebind on resize. Remove the extra camera before disposing a texture you created.
Check that the map stays visible without a second full-screen view
(`game/addons/benchmark/Code/PostProcessRtStress.cs:46-54,65-69`, `engine/Sandbox.UI/Controls/Image.cs:15-24`).

```csharp
mapCamera.RenderTarget = target;
mapCamera.CustomSize = target.Size;
mapImage.Texture = target;
```

## Read more

- [Borealis rendering](https://sbox.game/dev/doc/rendering.md) · [Particle effects](https://sbox.game/dev/doc/rendering/effects/particle-effect.md)
- [Saving Shader Graph files](https://sbox.game/dev/doc/rendering/shader-graph/saving.md) · [Vertex hooks](https://sbox.game/dev/doc/rendering/shaders/vertex-hooks.md) · [Custom post-processing](https://sbox.game/dev/doc/rendering/post-processing/creating-postprocesses.md)
- [CameraComponent API](https://sbox.game/api/Sandbox.CameraComponent.md) · [ModelRenderer API](https://sbox.game/api/Sandbox.ModelRenderer.md)
- Facepunch source at 26.12.18 · [Impact effects](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Engine/Scene/Components/Game/Weapon/BaseCombatWeapon.Effects.cs#L132) · [Scene panel](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Engine/Systems/UI/Controls/ScenePanel.cs#L81)
