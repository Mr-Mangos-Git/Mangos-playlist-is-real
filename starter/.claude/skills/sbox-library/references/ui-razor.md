# UI: Razor panels, the HUD, Painter, styling

Label: 🟡 (✅ tested, 🔶 draft) | s&box 26.12.18 | Last checked: 2026-12-21 (undated sections: 2026-12-21; our own tests: 2026-12-26) | Sources: the engine at the tag
(`engine/Sandbox.UI`, `engine/Sandbox.Engine/Systems/UI`, `Scene/Components/UI`, `Utility/Mouse.cs`,
the UI tests), Facepunch's Sandbox game UI (`game/addons/sandbox/Code/UI`) and menu, the editor's `ui`
tools, docs `ui/` (commit 9ac735b), project build notes
API types: Sandbox.PanelComponent, Sandbox.UI.Panel, Sandbox.ScreenPanel, Sandbox.WorldPanel, Sandbox.WorldInput, Sandbox.Painter, Sandbox.CameraComponent, Sandbox.Mouse, Sandbox.MouseVisibility, Sandbox.UI.Label, Sandbox.UI.IconPanel, Sandbox.Language, Sandbox.Input, Sandbox.Rect, Sandbox.Fill, Sandbox.Stroke, Sandbox.UI.VirtualGrid

## Contents
- What s&box offers, and which to pick
- When a panel redraws: BuildHash
- Finding the player the HUD shows
- A HUD for each local player
- Drawing a selection box
- The mouse cursor
- Navigating long item menus
- Styling
- Old patterns: don't use
- Traps
- Small examples
- With the editor's tools
- Read more

## What s&box offers, and which to pick

| You need | Pick | Not |
|---|---|---|
| Text, lists, bars, buttons, menus on screen | A Razor **`PanelComponent`** (`MyHud.razor` + `MyHud.razor.scss`) on a GameObject with a **`ScreenPanel`** (the component can sit on a child of it) | `HudPainter`, `Camera.Hud` (obsolete) |
| A screen or label in the world | The same, with **`WorldPanel`** (`PanelSize` 512×512; `Billboard`, a `TextRenderer.BillboardMode`: `Always` faces the camera, `YOnly` stays upright, e.g. name tags); to click it, a **`WorldInput`** component on the player's camera | `LookAtCamera` (obsolete from 26.12.11) |
| Shapes drawn every frame: crosshair, radial bars, markers over things | **`Painter`**: `using var painter = Scene.Camera.BeginHud();` (below the UI) or `BeginOverlay()` (above it); or a panel's own `OnDraw( Painter )` | Panels rebuilt each frame |
| A reusable piece inside a panel | A plain `.razor` with no `@inherits` (it's a `Panel`), used as `<MyPiece Health=@(30) />` | A `PanelComponent` inside markup: `<MyHud />` doesn't work |
| Words in several languages | Label text starting with `#` (a token in `Localization/<lang>/*.json`); `Language.GetPhrase( "token", data )` for placeholders | Hard-coded text |
| Hover help | `Tooltip` on any panel (styled with class `tooltip`) | — |
| Button icons for the player's device | `Input.GetGlyph`: topic `input-and-player` | — |

`PanelComponent` doesn't run on a dedicated server: UI code is client-only. 🟡

## When a panel redraws: BuildHash

- Each frame the panel calls `BuildHash()` and rebuilds the markup **only if the number changed**. The
  base returns 0, so with no override the markup builds once and never again. 🟡
- The hash must change whenever anything shown changes. **A list's `Count` is wrong for a capped list:**
  a feed kept at five entries has `Count == 5` forever. Hash each entry's id
  or text, or a counter you bump on every change. The Sandbox-only `PickupFeed` adds each entry in a loop;
  `System.HashCode.Combine` takes up to 8 values, `new System.HashCode()` with `Add` takes any number. 🟡
  Write the `System.` or add `@using System`: a template project doesn't import it (topic `csharp-in-sbox`).
- **An exception inside `BuildHash` is only a warning** ("Error calculating hash"), and the panel stops
  updating: guard nulls in it. 🟡
- `StateHasChanged()` asks for a rebuild next frame; call it on the main thread (it asserts). Clicks and
  other mouse events on a panel also rebuild it. 🟡
- Disabling a `PanelComponent` destroys its panel; enabling makes a new one, so children you added by
  hand (`AddChild`) are gone. 🟡

## Finding the player the HUD shows

🟡 For one local player spawned at runtime, find the player in code. The Sandbox-only player
sets a static reference when `!IsProxy` and clears it on destroy. Its HUD reads that reference.
Your own component could do the same or use `Scene.GetAll<MyPlayer>().FirstOrDefault( p => !p.IsProxy )`.
`MyPlayer` and the docs' `Player.Local.Health` stand for game code.

Messages for everyone's HUD (a kill feed line) come from the host: `[Rpc.Broadcast( NetFlags.HostOnly )]`,
or any client can fake one. The Sandbox-only feed uses a plain broadcast that only its host code calls;
add `HostOnly` in yours. 🟡 Put that RPC on a HUD saved in the scene or on a networked object. An RPC finds
its target by object id, and a scene-saved HUD has the same id on every machine (the Sandbox feed's RPC sits
on its HUD object, saved as `Snapshot`). A HUD each machine makes in code has a different id on each, so the
call finds no object there and only logs a warning ([networking-basics](networking-basics.md#traps)). 🔶 (read in the engine,
`Rpc.Wire.cs:156–161`, `game/addons/sandbox/Code/UI/Feed.razor.cs:31–32`; not run with a HUD, and not traced on
a dedicated server)

## A HUD for each local player

🟡 Last checked 2026-12-21 · `ScreenPanel.cs:20,25,30,128,142–158`, `EngineUIInput.cs:15`, `UISystem.cs:202–206`,
`CameraComponent.cs:36,585–586,642–657`, `Scene.Camera.cs:6`, `CameraComponent.Hud.cs:7,20`.
- `ScreenPanel.TargetCamera` only picks which camera **draws** the panel. Left empty, every camera
  with `IsMainCamera` draws it, and that flag is **on for every new camera**: add a second camera
  (a split-screen view, a minimap) and each untargeted screen panel shows in both. Set `TargetCamera`
  on every screen panel, or turn the flag off on extra cameras. A camera also skips a panel whose
  object has a tag excluded by the camera for that frame (set with `RenderExcludeTags`). `Timing` picks whether the panel draws before or
  after post-processing (after by default). `HideInScreenshots` skips drawing during screenshot capture.
- **A screen panel is laid out on the whole window, even with `TargetCamera` set**, and clicks are
  tested against that layout: `left: 0; bottom: 0` is laid out at the window's corner, not the view's.
- Each camera keeps its own HUD drawing, and `Scene.Camera` is one camera: its `BeginHud()` paints one view.

🔶 Untried in split screen. One screen panel per local player, with `TargetCamera` set to that
player's camera. Give each HUD its own player (the first `!IsProxy` can't tell local players apart).
In the `.scss`, make the HUD's root fill the window (`position: absolute; width: 100%; height: 100%`,
as the Sandbox-only `HudLayer.razor.scss`) and give `.view` `position: absolute`. Fit `.view` to
the view each frame (`ScaleFromScreen` turns window pixels into layout pixels, `Panel.Layout.cs:42`):

```razor
@using Sandbox.UI
@inherits PanelComponent
<root>
	<div class="view" @ref="_view">
		<div class="health">@(Player?.Health ?? 0)</div>
	</div>
</root>

@code
{
	[Property] public CameraComponent Cam { get; set; }   // this player's camera
	[Property] public MyPlayer Player { get; set; }       // this player's body
	Panel _view;   // set by @ref, as in the Sandbox-only SpawnMenuIcon.razor

	protected override void OnUpdate()
	{
		if ( !Cam.IsValid() || _view is null ) return;
		var r = Cam.ScreenRect;
		var s = Panel.ScaleFromScreen;
		_view.Style.Left = r.Left * s;
		_view.Style.Top = r.Top * s;
		_view.Style.Width = r.Width * s;
		_view.Style.Height = r.Height * s;
	}
	protected override int BuildHash() => System.HashCode.Combine( Player?.Health );
}
```

🔶 Then check where things land, not only the values: put a mark in each corner of the box and look
at both views. The code doesn't show whether a camera's UI drawing starts at the window's corner or
the view's. If the second view's marks are shifted or missing, set `Left` and `Top` to 0 (clicks still
test the window spot: keep that HUD unclickable). Paint each player's own marks (crosshair, markers)
with `Cam.BeginHud()`, which starts at the view's corner: the surer route. Pair devices and views in
[input-and-player](input-and-player.md#local-players-on-one-pc).

## Drawing a selection box

🟡 Last checked 2026-12-21 · `Mouse.cs:29–35,102`, `Rect.cs:296–300`, `CameraComponent.Hud.cs:16–20`,
`CameraComponent.cs:760–765,831–835`, `Input.Actions.cs:126–141`, `Painter.Shapes.cs:72,86,503–504`,
`Painter.State.cs:8`, `Stroke.cs:107`, `ui/painter/destinations.md:14–22,49–53`. Mouse pixels start at
the window corner; the HUD and `ScreenPixelToRay` at the view's. Under the default `Auto`, with no
clickable panel showing, the mouse is captured: no cursor, and `Mouse.Position` adds up movement instead
of following the pointer. A box with no width or height draws nothing. A panel that takes pointer
events keeps the press from the game unless the hovered panel's `ButtonInput` is `PanelInputType.Game`
or, in play, no panel wants the cursor visible. Releases still reach the game in play
(`InputContext.cs:355–366`, `EngineUIInput.cs:123–148`).

🔶 While selecting is possible, set `Mouse.Visibility = MouseVisibility.Visible` ([overhead camera](input-and-player.md#a-fixed-or-overhead-camera-and-clicks-in-the-world)).
Keep a `bool dragging` and a `Vector2 start`. On `Input.Pressed` for your select action, if
`cam.ScreenRect.IsInside( Mouse.Position )`, save `Mouse.Position - cam.ScreenRect.TopLeft` as `start`
and set `dragging`. Each frame while `dragging`, in `OnUpdate`, with `cam` that player's camera:

```csharp
var current = ( Mouse.Position - cam.ScreenRect.TopLeft ).Clamp( Vector2.Zero, cam.ScreenRect.Size );
var box = Rect.FromPoints( start, current );   // either drag direction; kept inside this view
using var painter = cam.BeginHud();
painter.Stroke = Stroke.Solid( color );        // fill stays none, the default
painter.Rect( box );
```

🔶 On `Input.Released`, do nothing unless `dragging` is set (a menu click sends a release with no press).
Then clear it. If the box is under a few pixels wide and high, treat it as a click: one pick with
`cam.ScreenPixelToRay( start )`. Otherwise use the box to
[select the group](input-and-player.md#selecting-a-group-and-giving-an-order). Cancel if the view goes away.

## The mouse cursor

With `Mouse.Visibility` at its default `Auto`, the cursor appears (and mouse-look stops) whenever a
visible screen panel has `pointer-events: all`, or a child that does. So a HUD with one clickable
element steals the mouse. Keep HUD elements at the default (no pointer events); set
`pointer-events: all` only on menus while they're open. `MouseVisibility.Hidden` keeps mouse-look and
turns off screen UI clicks; `Visible` always shows the cursor. World panels never count. Panels get no
clicks at all without `pointer-events: all`. 🟡

## Navigating long item menus

🟡 Last checked 2026-12-21 · `Panel.Input.cs:140–223,229–237`, `UISystem.Focus.cs:7–28`, `Input.Controller.cs:13`,
`UISystem.FocusTraversal.cs:14–40`, `GridLayout.cs:98–103`, `VirtualGrid.cs:14`,
`EngineUIServices.cs:50–66`, [VirtualGrid](https://sbox.game/dev/doc/ui/virtualgrid.md), `BaseVirtualPanel.cs:86–87,251–254,304–338`.
Set `AcceptsFocus` on your own panels (`Button`, `Checkbox` and `Tab` have it).
`Focus()` takes effect on the next frame.
`FocusNext()` and `FocusPrevious()` follow `TabIndex` order; Tab skips a negative `TabIndex`. Enter or
Space clicks a focused `Button`, `Checkbox` or `Tab`. The pad's virtual cursor is on by default
(`Input.EnableVirtualCursor`): the left stick moves the pointer, A clicks **at the pointer, not the
focused control**, and the right stick scrolls. Enable [menu clicks](#the-mouse-cursor).
Size `VirtualGrid` in styles. Supply `Items`, one `ItemSize` and an `Item` template. The docs say
any `IEnumerable<T>` works. The engine takes `IEnumerable<object>`, so a list of value types such
as `List<int>` won't convert. **A cell is deleted when it scrolls away or the item at its position
changes** (insert, remove, sort).
🔶 For D-pad menus, set `Input.EnableVirtualCursor = false` while open and confirm the focused item on
your own select action. Keep the selected ID in the menu and restore the highlight when its cell is
rebuilt, and focus it once it exists. Public code can't ask the grid for an unbuilt item's position.
Of the keys, only Tab moves focus by itself (`RootPanel.cs:293`). From your own D-pad actions call
`InputFocus.Current?.FocusNext()` or `InputFocus.Current?.FocusPrevious()`: they move from the panel
you call them on (`Panel.Input.cs:203–214`). With nothing focused, `InputFocus.Current` is null and
they do nothing, so focus an item when the menu opens (`InputFocus.cs:17–19`). They scroll the new
focus into view but step one cell at a time in tab order. At the top visible row `FocusPrevious()`
may leave the grid. Test moving up there and check tab order after cells are rebuilt.

## Styling

- `MyHud.razor.scss` beside `MyHud.razor` loads by itself; the root element is named after the class
  (Sandbox-only `Feed.razor.scss` uses `Feed {`). `@import` of a shared file works. From 26.12.11 a
  missing or misnamed one (`MyHud.scss`) is skipped with no warning: if no style applies, check the name. 🟡
- Flexbox by default. **CSS grid works** (`display: grid`, `grid-template-columns`, `minmax`,
  `repeat`), and so do `position: fixed`, `gap`, `transition`, `filter`, `backdrop-filter`: the docs'
  property table still says `display` is only flex, none or contents. 🟡
- Scale: the `ScreenPanel` scales the UI as if the screen were 1080 high (`ConsistentHeight`). 🟡
- Icons: `<i>settings</i>` draws Material Symbols. Old CSS asking for the "Material Icons" families still
  resolves to Material Symbols, but some icon names changed on 24 Nov and the engine has no list of
  renames. An old name shows as its word, or as other icons, often with letters beside them (`play_circle_filled`): look up the
  new one (fonts.google.com/icons). ✅ lab run on 26.12.18, 13 old names

## Old patterns: don't use

| Old | Now | Engine message |
|---|---|---|
| `HudPainter` | `Painter` | "Use Painter.Begin( commandList ) or CameraComponent.BeginHud()/BeginOverlay() instead." |
| `Scene.Camera.Hud.DrawRect( rect, color )` | `using var painter = Scene.Camera.BeginHud(); painter.Fill = color; painter.Rect( rect );` (fill, stroke, text style are settings on the painter) | "Use BeginHud() instead. Dispose the painter to submit its drawing." |
| `Camera.Overlay` | `BeginOverlay()` | "Use BeginOverlay() instead…" |
| A panel's old draw overrides | `OnDraw( Painter painter )` | "Override OnDraw(Painter painter) instead." |
| `Mouse.Visible = true` | `Mouse.Visibility = MouseVisibility.Visible` (the old `false` meant `Auto`, not hidden) | None (a bare `[Obsolete]`); its doc comment says "DEPRECATED. Use Mouse.Visibility instead." |
| The `WorldInput` class | The `WorldInput` component | "Use the WorldInput component, this class does nothing." |
| `WorldPanel.LookAtCamera = true` | `Billboard = TextRenderer.BillboardMode.Always` (old scenes upgrade by themselves) | "Use Billboard" (from 26.12.11) |
| Blazor's `@bind-Value` | `Value:bind=@MyValue` | Facepunch's own razor |

The docs' `hudpainter` page says `Camera.Hud` "still works for now": it compiles with an obsolete
warning; treat it as gone. 🟡

## Traps

- **Always write `@inherits PanelComponent`** on a HUD file. Without it the file is a `Panel`, and
  overriding `OnUpdate` or `OnStart` fails with "no suitable method found to override" (`Panel` has
  `Tick()` and `OnAfterTreeRender( bool firstTime )` instead). ✅ A project hit this in `dotnet build` and
  the cause is confirmed in the engine's Razor compiler.
- **Text next to an `@expression` in one `<label>`** comes out whole, also after the value changes.
  ✅ lab run on 26.12.18, five ways of writing it. A real project (SIEGE) once saw text dropped there, and nobody knows
  why. If you see it too, build the string in C#, `<label>@($"HP {Health}")</label>`. 🔶
- **A double click presses twice.** `onclick` runs at each release (`PanelInput.cs:672`), the second time on whatever is
  under the mouse by then: a "sure?" button that has just appeared there, or a button behind a list that closed.
  ✅ our own test on 26.12.18. After a press that asks "sure?", put the harmless answer where the first button was;
  after one that closes a list, have nothing to press behind it. Test each new button with two quick presses on one spot.
- **An emptied number box answers "0".** A `TextEntry` with `Numeric` turns empty text into a number when it loses the
  focus, before your `onblur` runs (0, or `MinValue` if that is higher; `TextEntry.cs:752–761`, `FixNumeric`). ✅ our own test on 26.12.18. Where empty means "no change", use `CharacterRegex="[0-9]"` without `Numeric`. Test the box emptied,
  half typed, and left without Enter.
- **A painter must be disposed** (`using var`) or nothing draws, and the camera's drawing is cleared
  every frame: paint every frame. Each `BeginHud()` must be disposed before the next. 🟡
- **Marks that follow a moving thing** (markers over units): paint from `OnPreRender`, once camera and
  objects have moved, at `cam.PointToScreenPixels( pos, out var behind )`; skip if `behind`. Painting
  suits many small marks better than a panel each (the docs say the same of a panel's own drawing). 🟡
  Last checked 2026-12-21 · docs `ui/painter/destinations.md:45,68–75`
- **The HUD exists only in play:** the `ui` tools answer "Nothing has UI" until `play_start`. 🟡
- `ScreenPanel.ZIndex` (100) orders several screen panels; higher draws on top. 🟡

## Small examples

A minimal HUD panel (docs `ui/razor-panels`, lines 21 to 39). 🟡

```razor
@using Sandbox;
@using Sandbox.UI;
@inherits PanelComponent

<root>
	<div class="title">@MyStringValue</div>
</root>

@code
{
	[Property, TextArea] public string MyStringValue { get; set; } = "Hello World!";
	protected override int BuildHash() => System.HashCode.Combine( MyStringValue );
}
```

A five-line kill feed whose hash follows the entries, not the count (pattern from the Sandbox-only
`Vitals/PickupFeed.razor` `BuildHash`, lines 33 to 53; the rest is ours). `MyPlayer` stands for your
own player component with a `Health` value. 🔶 untried

```razor
@inherits PanelComponent

<root>
	<div class="health">@(Local?.Health ?? 0)</div>
	<div class="feed">
		@foreach ( var k in _kills )
		{
			<div class="line">@($"{k.Killer} killed {k.Victim}")</div>
		}
	</div>
</root>

@code
{
	record Kill( int Id, string Killer, string Victim );
	readonly List<Kill> _kills = new();
	int _nextId;

	MyPlayer Local => Scene.GetAll<MyPlayer>().FirstOrDefault( p => !p.IsProxy );

	public void AddKill( string killer, string victim )   // called from the host's broadcast
	{
		_kills.Add( new Kill( _nextId++, killer, victim ) );
		if ( _kills.Count > 5 ) _kills.RemoveAt( 0 );
	}

	protected override int BuildHash()
	{
		var h = new System.HashCode();
		h.Add( Local?.Health );
		foreach ( var k in _kills ) h.Add( k.Id );
		return h.ToHashCode();
	}
}
```

A crosshair with Painter (docs `ui/painter/destinations`, lines 56 to 63). 🟡

```csharp
protected override void OnUpdate()
{
	using var painter = Scene.Camera.BeginHud();
	painter.Fill = Color.White;
	painter.Stroke = Stroke.Solid( Color.Black, 1 );
	painter.Circle( painter.Bounds.Center, 3 );
}
```

## With the editor's tools

The `ui` toolset works on a playing scene (`play_start` first). Since the person may not be able to
check the screen: `ui_panel_dump` (the panel tree with screen rectangles: does it exist, is it laid out,
what text does it hold; dump before and after a change to see a stale `BuildHash`), `ui_screenshot` (one
panel; "has no size" means hidden or not laid out), `ui_matched_rules` (why a style lost: the last rule
wins), `ui_hit_test` (what's covering a button), `ui_pixels` (exact colours), `text_measure`.
`ui_probe` and `ui_probe_batch` try CSS on a throwaway panel; `ui_set_style` and `ui_set_pseudo` change a
live panel but **save nothing**: write the fix into the `.scss`. Costs: `ui_batch_stats`, `perf_ui`.
The whole frame with the HUD: `camera_screenshot`. Tool detail: topic `agent-tools`. 🟡

## Read more

- Razor panels, BuildHash, binds: https://sbox.game/dev/doc/ui/razor-panels.md
- Clicks, pointer-events, tooltips: https://sbox.game/dev/doc/ui/interactions.md
- Painter: https://sbox.game/dev/doc/ui/painter.md and
  https://sbox.game/dev/doc/ui/painter/destinations.md
- CSS properties (`display` row is stale): https://sbox.game/dev/doc/ui/styling-panels/style-properties.md
- Localisation: https://sbox.game/dev/doc/ui/localization.md
- Sandbox-only HUD (feed, scoreboard, nameplates, painted vitals):
  https://github.com/Facepunch/sbox-public/tree/26.12.18/game/addons/sandbox/Code/UI
- How rebuilds work: https://github.com/Facepunch/sbox-public/blob/26.12.18/engine/Sandbox.UI/Panel/Panel.Razor.cs
