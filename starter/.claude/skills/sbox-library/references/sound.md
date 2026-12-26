# Sound

Label: 🟡 sourced (🔶 where marked) | s&box 26.12.18 | Last checked: 2026-12-21 (undated sections: 2026-12-21) | Sources: Facepunch docs on sound, media and RPCs (9ac735b), engine audio, scene components, sound simulation and surfaces at the tag
API types: Sandbox.Sound, Sandbox.SoundEvent, Sandbox.SoundFile, Sandbox.SoundHandle, Sandbox.GameObject, Sandbox.SoundPointComponent, Sandbox.SoundBoxComponent, Sandbox.SoundscapeTrigger, Sandbox.AudioListener, Sandbox.MusicComponent, Sandbox.MusicPlayer, Sandbox.Audio.Mixer, Sandbox.DspVolume, Sandbox.Surface, Sandbox.CollisionSoundSystem, Sandbox.RigidbodyFlags, Sandbox.LipSync, Sandbox.BaseSoundComponent, Sandbox.SkinnedModelRenderer, Sandbox.Speech.Synthesizer

## Contents
- What s&box offers, and which to pick
- A pickup everyone hears once
- Playback and scene components
- Lip sync for recorded speech
- Mixers and sound simulation
- Physical audio
- Old patterns: don't use
- Traps
- Small examples
- Read more

## What s&box offers, and which to pick

| Task | Pick |
|---|---|
| One pickup at a fixed spot | A `.sound` event and `Sound.Play( soundEvent, position )` |
| An engine loop on a vehicle | `GameObject.PlaySound` and a handle to stop it |
| A menu click | Tick **UI** on the sound event, so it plays flat rather than from a spot in the world |
| A fountain, a long river, a change of ambience | Sound Point, Sound Box or `SoundscapeTrigger` |
| One audio resource without event settings | `SoundFile.Load` then `Sound.PlayFile` after checking the file |
| Background music set up in the editor | Music component with a SoundFile track |
| Music or a stream from code | `MusicPlayer` with a mounted file or URL |
| A crate hitting or scraping concrete | Set up the surfaces first |
| Text read aloud at run time | `Sandbox.Speech.Synthesizer` (see Traps) |

## A pickup everyone hears once

`Sound.Play` plays on the machine that calls it. A networked coin doesn't replicate the call.
For one player play the event at the coin's world position. For multiplayer use this sequence.
🟡 Trigger and RPC docs, `Sound.Play.cs` and `CollisionEventSystem.cs`.

1. Give the coin a networked root (`NetworkMode.Object`) and a trigger collider. In the
   trigger listener return unless `Networking.IsHost`. Find the player up the hierarchy.
   Check and set a collected flag before awarding anything. Two child colliders can enter.
2. Award the point on the host. A score on a client-owned player needs
   `[Sync( SyncFlags.FromHost )]`. See [networking-basics](networking-basics.md).
3. Call the static broadcast below once with the event path and current position. Then
   destroy the coin on the host. The RPC needs no surviving coin and the sender already
   runs the broadcast locally. A second `Sound.Play` would double the sound for the host.

## Playback and scene components

- Put one or more files in a `SoundEvent`. Set volume, pitch and variation there. Random
  shuffles through the set before repeating. Assign a `[Property]` in the editor or pass the
  full event path. A short name can pick the first of several matches.
- Use `fadeInTime` in seconds. Keep the returned `SoundHandle` for pitch, volume, pause,
  seeking or `Stop( seconds )` to fade out. The blend property is spelled `SpacialBlend`.
- `GameObject.PlaySound` follows the object, with an optional local offset. Stop a loop
  explicitly or use `GameObject.StopAllSounds` while it's still attached. Losing the parent
  can just detach the sound.
- **Sound Point** starts on enable by default and can repeat at random intervals.
  `StopOnNew` lets another start interrupt playback. **Sound Box** plays from the closest
  point in its region. `AudioListener` moves the listening position away from the camera
  while keeping the camera's direction by default.
- **Soundscape triggers** use the listener. Sphere and box take priority over point.
  `StayActiveOnExit` defaults to true, so leaving all triggers can keep the last ambience.
- Enabling another `MusicComponent` crossfades to its track. Turn off `StopOnDisable` to let
  the track play across scene changes.
- `MusicPlayer` starts at the world origin. Set `ListenLocal = true` for background music
  and dispose the player when done. See the media docs for Opus, Vorbis, MP3 and WAV.
  AAC depends on Windows decoders.

## Lip sync for recorded speech

🟡 Last checked 2026-12-21 · `LipSyncComponent.cs:10–46`, `SoundPointComponent.cs:12,42`,
`SkinnedModelRenderer.Voice.cs:20–33,38–92,160–172`, `SoundEvent.cs:24,30,42,47,173–219`,
`SpeechLayer.cs:53–62,86–97`, `Sound.Play.cs:41–72`, tools `SoundEditor/Window.cs:119–146,154`,
`SoundFile.Visemes.cs:6–8`.
For an existing sound, add **Lip Syncing** (`LipSync`). Set `Sound` to the playing component,
such as a `SoundPointComponent`, and `Renderer` to the character's `SkinnedModelRenderer`
(with the tools, [by code](agent-tools.md#traps)). Start the line from your game. `LipSync` always analyses the audio as it plays. Disabling
`LipSync` also stops the line its Sound component is playing.

From code, `renderer.SpeakSound(soundEvent, mouth)` starts playback itself. The sound
follows the mouth object or, by default, the renderer's object. Only this route uses a viseme
track (timed mouth shapes). In the sound editor choose **Generate Lip Sync**, then save the sound.
Without a saved track it analyses the audio as it plays.
Use one route per renderer: an enabled `LipSync` sets the renderer's voice every frame, which
stops a line started with `SpeakSound` (the engine's NPC speech uses `SpeakSound` too).
**Multiplayer:** `SpeakSound` plays only on the calling machine. A multi-file event can pick
different files on different machines, including on a Sound component.
**Sound but no movement?** Check the model has viseme morphs.

🔶 Follow the NPC speech example. Have the host pick one `SoundFile` from the event's `Sounds`
list and send it with `Volume.GetValue()` and `Pitch.GetValue()` to a method on the character.
Use `[Rpc.Broadcast( NetFlags.HostOnly )]` so only the host can call it. Inside, call
`renderer.SpeakSound( file, volume, pitch, mouth )`. Only volume and pitch carry over.
If your event changes distance, falloff or mixer, set them on the returned handle.
Check that everyone hears the same line.

## Mixers and sound simulation

Group sounds in the editor's **Mixer** dock. Save `Mixer.config` with project settings. The
reset tree puts Music, Game (default), UI and Voice under Master. Each mixer can mute, solo,
change volume and run processors. Route the whole event with `SoundEvent.DefaultMixer`
(a mixer handle) or one play with `SoundHandle.TargetMixer` (a `Sandbox.Audio.Mixer`).
`Mixer.FindMixerByName` can return null. 🟡 `Systems/Audio` and the editor's Mixer dock.

| Symptom | Check |
|---|---|
| No distance effect | UI events disable attenuation, air absorption, occlusion and reverb. For a world sound pass a position. Physical falloff is full within `MinDistance`, then halves with each doubling. Use Curve for your own response |
| A moving source sounds flat | World events default to Doppler on. Check event `Doppler`, handle `DopplerScale` and mixer `Doppler`. The first listener supplies the shift. Local sounds and streams skip it |
| You hear straight through a wall | Check the wall's physics collision and surface, event and handle `OcclusionEnabled`, and mixer `Occlusion`. Simulation uses the surface's `AudioSurface` to muffle frequencies |
| A doorway changes the sound | With diffraction enabled the engine looks for paths around obstructions. There is a shared search budget and a path isn't guaranteed |
| A room has no reverb | Check `ReverbEnabled` and mixer `Reverb`. Active DSP volumes can take over from automatic room processing. A `DspVolume` selects a preset and mixer |

🟡 Sources for these checks are `Sound.Play.cs`, `Systems/Audio/Acoustics/AcousticOcclusion.cs`
and `Scene/GameObjectSystems/SoundSimulationSystem*.cs`.

## Physical audio

- **Impacts.** Give the surfaces `ImpactSoft` and `ImpactHard` sounds. Both bodies must allow
  collision sounds. The queue discards absolute normal speeds below 100 units per second
  and keeps the faster hit per surface. At 130 or above it uses Hard if assigned. Otherwise
  it tries Soft, which can be empty. Check `RigidbodyFlags.DisableCollisionSounds` on both
  bodies. Networked impacts already broadcast a surface name hash (legacy peers use an index). 🟡 `CollisionSoundSystem.cs:109–139` and
  `Surface.Effects.cs`.
- **Scrapes.** Friction and slip drive the sound. The other surface's `RoughnessFactor`
  below this one's `RoughThreshold` selects `ScrapeSmooth`, otherwise `ScrapeRough`.
  Each can fall back to the other. Weak contacts can be silent and the system caps scrapes
  at four voices. 🟡 `CollisionSoundSystem.Friction.cs` and `Surface.Effects.cs`.

## Old patterns: don't use

| Obsolete | Use |
|---|---|
| Event or handle `Occlusion`, `Reflections` | `OcclusionEnabled`, `ReverbEnabled`. Drop `Transmission` and `OcclusionRadius` |
| `Decibels` and the decibels overload of `PlayFile` | Current file overload with volume and pitch |
| `RandomExclusive` | `Random` |
| Handle `ElapsedTime`, `SetParent`, `ClearParent` | `Time`, `Parent` |
| Mixer `Spacializing`, `OcclusionTags` | `Spatializing`, `BlockingTags` |

## Traps

- 🟡 **Missing event or bad file.** Playback can return null. Check `handle.IsValid()`
  before editing it. After `Stop()`, disposal can come later. `Sound.StopAll` also stops
  `Game.Music`. See `Sound.Play.cs` and `SoundHandle.cs`.
- 🟡 **A sound fades out in a busy scene.** Check `Mixer.MaxVoices`. The mixer ranks sounds
  by loudness without counting occlusion. A sound can lose its place and fade out.
  While the loading screen is up, active-scene sounds without `ListenLocal` play on unheard.
  See `SoundHandle.cs`, lines 621–626, and `MixingThread.cs`, lines 245–282.
- 🟡 **Text to speech depends on the player's machine.** With `Sandbox.Speech.Synthesizer`,
  `new Synthesizer().WithText( text ).Play()` builds the whole line, then returns a `SoundHandle`. It
  speaks with the voices installed on the player's system (`InstalledVoices`, `TrySetVoice`), through
  .NET's `System.Speech`. Like `MusicPlayer`'s, the sound starts at the world origin: check the handle
  as in the first trap, then set `ListenLocal = true` or its `Position`. Test it on each system you ship to, and keep the game
  playable without it. See `Speech.Synthesis.cs`, `Sound.Play.cs` and `SoundHandle.cs`.
- 🟡 **The event preview sounds different.** Check the scene component's overrides and use
  Test Sound. On the mixer, setting either `BlockingTags` or `IgnoredTags` replaces the
  inherited pair. Leave both empty to inherit both. See `BaseSoundComponent.cs` and `Mixer`.
- 🟡 **Works locally, silent after upload.** With Only publish referenced assets on, include
  code-only paths via Resource Files or `Assets/Resources/`. Keep `resources/` in the path.
  Check the audio licence too. Sandbox's Envato recordings are excluded from its code
  licence. See [assets-and-content](assets-and-content.md) and [credits](../CREDITS.md).

## Small examples

🟡 Facepunch's static RPC example, with the docs' host-only flag for a confirmed pickup.
Put this method in a static class. Supply a path to a `.sound` your project includes.

```csharp
[Rpc.Broadcast( NetFlags.HostOnly )]
public static void PlaySoundAllClients( string soundName, Vector3 position )
{
    Sound.Play( soundName, position );
}
```

🟡 From Facepunch's Playing Sounds page. Assign the event in the inspector, then use the
second line inside a component method when a step lands.

```csharp
[Property] public SoundEvent FootstepSound { get; set; }
```

```csharp
var handle = GameObject.PlaySound( FootstepSound, Vector3.Up * 64f );
```

## Read more

- [Playing sounds](https://sbox.game/dev/doc/sound/playing-sounds.md), [static RPCs](https://sbox.game/dev/doc/networking/rpc-messages.md) and [music](https://sbox.game/dev/doc/media/audio.md)
- [SoundEvent API](https://sbox.game/api/Sandbox.SoundEvent.md) and [SoundHandle API](https://sbox.game/api/Sandbox.SoundHandle.md)
- [Scene emitters](https://github.com/Facepunch/sbox-public/tree/26.12.18/engine/Sandbox.Engine/Scene/Components/Audio) and [occlusion](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Engine/Systems/Audio/Acoustics/AcousticOcclusion.cs)
- [Impacts](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Engine/Scene/GameObjectSystems/CollisionSoundSystem.cs) and [scrapes](https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.Engine/Scene/GameObjectSystems/CollisionSoundSystem.Friction.cs)
