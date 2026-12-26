using System.Linq;
using System.Runtime.CompilerServices;
using System.Text;
using System.Text.RegularExpressions;
using SysJson = System.Text.Json;
using IOFile = System.IO.File;
using IOPath = System.IO.Path;

/// <summary>
/// Architecture tests: the code keeps the rules marked [test] in docs/CODING_STANDARDS.md. They read the
/// source files in Code/ (and, for §1.8, the project's file names, scenes and prefabs), not the compiled game, so they also catch a
/// rule broken in code no test runs.
/// Each failure names the rule in plain words, where it is written, and every place that breaks it.
/// Adapted from a real project's (SIEGE) tested architecture tests (Mango's vibe-coding playbook, starter/). The GameAssets,
/// dev-command and engine-free checks switch on by themselves once the game has that class, its first command
/// or an entry in EngineFreeFolders. Add the game's own rules here as they're decided.
/// </summary>
[TestClass]
public class ArchitectureTests
{
	// The tag every log line starts with (docs/CODING_STANDARDS.md §4). The foundation session sets it.
	const string LogTag = "[Game]";

	// Files allowed over the line limit, each only up to its length when the allowance was given.
	// This list may only shrink: split the file into partial files by topic, then lower or remove its entry.
	static readonly Dictionary<string, int> LongFiles = new()
	{
	};

	const int MaxLines = 500;
	const string Standards = "docs/CODING_STANDARDS.md";

	// ------------------------------------------------------------------ §2 shape of the code

	[TestMethod]
	public void FilesStayUnderTheLineLimit()
	{
		var found = new List<string>();
		foreach ( var f in Sources() )
		{
			int lines = f.LineCount;
			if ( LongFiles.TryGetValue( f.Rel, out int cap ) )
			{
				if ( lines > cap ) found.Add( $"{f.Rel}: {lines} lines, more than its allowance of {cap}" );
				else if ( lines < cap )
					found.Add( $"{f.Rel} is now {lines} lines: lower its LongFiles entry in UnitTests/ArchitectureTests.cs to "
						+ (lines > MaxLines ? lines.ToString() : "nothing (remove it)") );
			}
			else if ( lines > MaxLines ) found.Add( $"{f.Rel}: {lines} lines" );
		}
		Pass( found, $"a .cs or .razor file stays under {MaxLines} lines; split a big class into partial files by topic "
			+ "(§2). Files already larger have an allowance that may only shrink" );
	}

	// Folders whose code reads only what it is given and static tables (Tuning), never the engine: a rules engine, a
	// simulation, a bot's brain. Empty at first; a plan that makes such an area adds its folder here, such as
	// "Code/Rules" (the game-plan skill, test seams), so tests, bots and balance runs can use that code (§2).
	static readonly string[] EngineFreeFolders = { };

	/// <summary>What engine-free code must not reach for: input, the clock, the scene, the network, sounds, logging,
	/// the dev gate, asset paths and live components.</summary>
	static readonly Regex EngineState = new( @"(?<![\w.])(?:Input|Time|Scene|Game|Networking|Connection|Sound|Log|DevMode|GameAssets)\s*\."
		+ @"|\b(?:TimeSince|TimeUntil|RealTimeSince|RealTimeUntil|Component|GameObject|GameObjectSystem|Rpc|Sync)\b" );

	[TestMethod]
	public void EngineFreeAreasTouchNoEngineState()
	{
		var found = new List<string>();
		foreach ( var folder in EngineFreeFolders )
		{
			var files = Sources().Where( f => f.Rel.StartsWith( folder.TrimEnd( '/' ) + "/" ) ).ToList();
			if ( files.Count == 0 ) found.Add( folder + ": no code here any more; update EngineFreeFolders" );
			foreach ( var f in files )
				foreach ( Match m in EngineState.Matches( f.Bare ) ) found.Add( f.Where( m.Index ) + "  " + m.Value.Trim() );
		}
		Pass( found, "code in an engine-free folder (EngineFreeFolders) reads only what it is given and static tables such "
			+ "as Tuning: no input, clock, scene, network, sounds, logging or live components, so tests, bots and balance "
			+ "runs can use it (§2). Pass the value in instead" );
	}

	// ------------------------------------------------------------------ §4 comments and logs

	[TestMethod]
	public void LogLinesStartWithTheTag()
	{
		var call = new Regex( @"\bLog\.(Info|Warning|Error|Trace)\s*\(" );
		string tag = "(\\$@?|@\\$?)?\"" + Regex.Escape( LogTag );
		var tagged = new Regex( "^\\s*" + tag );
		var eitherWay = new Regex( "^\\s*[^?;]*\\?\\s*" + tag + "[^\"]*\"\\s*:\\s*" + tag ); // cond ? "[Tag] a" : "[Tag] b"
		var found = new List<string>();
		foreach ( var f in Sources() )
			foreach ( Match m in call.Matches( f.NoComments ) )
			{
				var args = f.NoComments.Substring( m.Index + m.Length );
				if ( !tagged.IsMatch( args ) && !eitherWay.IsMatch( args ) ) found.Add( f.Where( m.Index ) );
			}
		Pass( found, $"every log line starts with \"{LogTag}\", so tests and tools/log.py can find it (§4)" );
	}

	[TestMethod]
	public void NoDebugProbesLeft()
	{
		var found = new List<string>();
		foreach ( var f in Sources() )
			foreach ( Match m in Regex.Matches( f.Text, @"\[DEBUG-\w+" ) ) found.Add( f.Where( m.Index, f.Text ) + "  " + m.Value );
		Pass( found, "temporary [DEBUG-xxxx] probes are removed before the commit (§4)" );
	}

	// ------------------------------------------------------------------ §1.5 the systems map stays honest

	[TestMethod]
	public void SystemsMapNamesEveryCodeFolder()
	{
		var mapPath = IOPath.Combine( Root, "docs", "SYSTEMS.md" );
		Assert.IsTrue( IOFile.Exists( mapPath ), "docs/SYSTEMS.md is missing: it is the map of the game's systems (§1.5)" );
		var map = WithoutPlaceholders( IOFile.ReadAllText( mapPath ) );
		var found = new List<string>();
		foreach ( var name in CodeFolders() )
		{
			if ( name is "obj" or "bin" or "Properties" ) continue;
			if ( !MapNamesFolder( map, name ) ) found.Add( "Code/" + name );
		}
		Pass( found, "every folder under Code/ is a system named in docs/SYSTEMS.md (write it as Code/<Folder>), "
			+ "so later work can find it and reuse it (§1.5)" );
	}

	/// <summary>The first-level folders under Code/ that hold at least one file, at any depth. An empty folder doesn't
	/// count: git keeps none, so it would be on this PC and missing from every fresh copy of the project. (A folder
	/// left with only files git ignores still counts here: delete it.)</summary>
	static List<string> CodeFolders() => System.IO.Directory
		.EnumerateDirectories( IOPath.Combine( Root, "Code" ) )
		.Where( dir => System.IO.Directory.EnumerateFiles( dir, "*", System.IO.SearchOption.AllDirectories ).Any() )
		.Select( dir => IOPath.GetFileName( dir ) ).ToList();

	/// <summary>True when the map names Code/&lt;name&gt; as a whole folder name: "Code/UIKit" doesn't name Code/UI, and
	/// a file or a file pattern at Code/ level ("Code/Save.cs", "Code/Match*.cs") doesn't name a folder. Bold or italic
	/// marks after the name ("**Code/Items**") are fine.</summary>
	static bool MapNamesFolder( string map, string name ) =>
		Regex.IsMatch( map, @"(?<!\w)Code/" + Regex.Escape( name ) + EndOfFolderName );

	// What may follow a folder's name in the map: no more of a name, and no file name or file pattern.
	const string EndOfFolderName = @"(?![\w-]|\*[\w.`])(?!\.(?:\w|\*(?!\*)))";

	[TestMethod]
	public void SystemsMapNamesOnlyFoldersThatExist()
	{
		var mapPath = IOPath.Combine( Root, "docs", "SYSTEMS.md" );
		if ( !IOFile.Exists( mapPath ) ) return; // SystemsMapNamesEveryCodeFolder reports a missing map
		var found = NamedButMissing( WithoutPlaceholders( IOFile.ReadAllText( mapPath ) ), CodeFolders() );
		Pass( found, "docs/SYSTEMS.md names only Code/ folders that exist and hold a file: fix or remove the row (a system "
			+ "that is only planned goes in its plan; a file at Code/ level is written like Code/Save.cs) (§1.5)" );
	}

	/// <summary>The Code/ folders the map names that aren't among those given. The given ones are taken out of the text
	/// first, so a folder that is given, written with its exact name, is never reported, even when MapFolders couldn't
	/// read its name whole (a name with a space or "&amp;").</summary>
	static List<string> NamedButMissing( string map, IEnumerable<string> folders )
	{
		foreach ( var name in folders )
			map = Regex.Replace( map, @"(?<!\w)Code/" + Regex.Escape( name ) + EndOfFolderName, "" );
		return MapFolders( map ).Select( name => "Code/" + name ).ToList();
	}

	/// <summary>The first-level folders under Code/ that the map names: "Code/Items/Item*.cs" and "Code/Items" both name
	/// Items. A file or a file pattern at Code/ level ("Code/Save.cs", "Code/Match*.cs") names none, and neither does
	/// "Code/" inside a longer path ("lib/Code/Other"). A name with a dot counts only with a slash after it
	/// ("Code/Game.Tools/"): without one it can't be told from a file.</summary>
	static List<string> MapFolders( string map ) => Regex
		.Matches( map, @"(?<![\w/\\.-])Code/([\w-]+(?:\.[\w-]+)*)(?:(/)|" + EndOfFolderName + ")" )
		.Where( m => m.Groups[2].Success || !m.Groups[1].Value.Contains( '.' ) )
		.Select( m => m.Groups[1].Value ).Distinct().ToList();

	[TestMethod]
	public void TheSystemsMapReadsFolderNames()
	{
		var map = "| Items | `Code/Items/Item*.cs` |\n| Menus | `Code/UIKit` |\n| Saving | `Code/Save.cs` |\n"
			+ "| Match | `Code/Match*.cs`, `Code/Rules.*` |\n| Net | lives in Code/Net. |\n| Tools | `Code/Game.Tools/` |\n"
			+ "Write it as `Code/`. **Code/Bold** counts. MyCode/Shared, lib/Code/Other and Code/Items/ again add none.";
		Assert.AreEqual( "Items,UIKit,Net,Game.Tools,Bold", string.Join( ",", MapFolders( map ) ), "folders are read once "
			+ "each, with or without a file after them; a file or a pattern at Code/ level, an empty name, MyCode/ and "
			+ "Code/ inside a longer path name no folder" );
		Assert.AreEqual( "Code/Ghost", string.Join( ",", NamedButMissing(
			"`Code/My Items/` `Code/R&D/` `Code/UIKit/Menu*.cs` `Code/Ghost/`", new[] { "My Items", "R&D", "UIKit" } ) ),
			"a folder that is given is never reported, whatever its name; one that isn't is" );
	}

	/// <summary>The map without the template's <placeholder> text, whose example row would otherwise name a folder.</summary>
	static string WithoutPlaceholders( string map ) => Regex.Replace( map, @"<[^<>\n]*>", "" );

	// ------------------------------------------------------------------ §1.2 one home for asset paths and colours

	/// <summary>The files that make up the GameAssets class (it may be split into partial files).</summary>
	static List<SourceFile> GameAssetsFiles() => Sources().Where( f => GameAssetsClassRx.IsMatch( f.Bare ) ).ToList();

	/// <summary>A string that is an asset path: a file with an asset's extension, or a path in an asset folder.</summary>
	static readonly Regex AssetPathShape = new(
		@"^[\w./-]+\.(prefab|sound|scene|vmdl|vmat|vpcf|vtex|vsnd|png|jpe?g|svg|wav|mp3|ogg|shader|ttf|otf)$"
		+ @"|^(models|materials|sounds|prefabs|scenes|textures|particles|fonts)/", RegexOptions.IgnoreCase );

	static readonly Regex StringLiteral = new( "\"([^\"\\r\\n]*)\"" );

	[TestMethod]
	public void AssetPathsLiveInGameAssets()
	{
		var holders = GameAssetsFiles();
		if ( holders.Count == 0 ) return; // no GameAssets class yet: nothing to check
		var found = new List<string>();
		foreach ( var f in Sources().Except( holders ) )
			foreach ( Match m in StringLiteral.Matches( f.NoComments ) )
				if ( AssetPathShape.IsMatch( m.Groups[1].Value ) ) found.Add( f.Where( m.Index ) + "  \"" + m.Groups[1].Value + "\"" );
		Pass( found, "every asset path lives in GameAssets (§1.2). Add it there and use its name" );
	}

	/// <summary>A new colour value. Named colours (Color.White) and blends of colours are fine.</summary>
	static readonly Regex NewColour = new( @"\bnew\s+Color(32)?\s*\(|\bColor\.(FromBytes|FromRgb|FromRgba|FromHsv|Parse)\s*\(" );

	[TestMethod]
	public void ColourValuesLiveInGameAssets()
	{
		var holders = GameAssetsFiles();
		if ( holders.Count == 0 ) return; // no GameAssets class yet: nothing to check
		var found = new List<string>();
		foreach ( var f in Sources().Except( holders ) )
			foreach ( Match m in NewColour.Matches( f.Bare ) ) found.Add( f.Where( m.Index ) );
		Pass( found, "every colour value lives in GameAssets (§1.2; UI styles in .scss excepted). Add it there and use "
			+ "its name" );
	}

	// ------------------------------------------------------------------ §1.2 what GameAssets names exists

	[TestMethod]
	public void PrefabsAndScenesInGameAssetsExist()
	{
		var holders = GameAssetsFiles();
		if ( holders.Count == 0 ) return; // no GameAssets class yet: nothing to check
		var assets = IOPath.Combine( Root, "Assets" );
		var present = System.IO.Directory.Exists( assets )
			? System.IO.Directory.EnumerateFiles( assets, "*", System.IO.SearchOption.AllDirectories )
				.Select( p => IOPath.GetRelativePath( assets, p ).Replace( '\\', '/' ) )
				.ToHashSet( StringComparer.OrdinalIgnoreCase )
			: new HashSet<string>( StringComparer.OrdinalIgnoreCase );
		var found = new List<string>();
		foreach ( var f in holders )
			foreach ( Match m in PrefabOrScenePathRx.Matches( f.NoComments ) )
				if ( !present.Contains( m.Groups[1].Value ) ) found.Add( f.Where( m.Index ) + "  " + m.Groups[1].Value );
		Pass( found, "every prefab and scene that GameAssets names exists under Assets/ (a missing one only logs a "
			+ "warning and leaves things invisible). Fix the path or add the file (§1.2)" );
	}

	static readonly Regex GameAssetsClassRx = new( @"\bclass\s+GameAssets\b" );

	/// <summary>A prefab or scene path in a string, in any folder, such as "prefabs/item.prefab", "ui/hud.prefab" or
	/// "resources/scenes/menu.scene". A path built with {braces} and a mounted one ("mount://...") are skipped.</summary>
	static readonly Regex PrefabOrScenePathRx = new( "\"((?![a-z]+://)[^\"\\r\\n{}]+\\.(?:prefab|scene))\"",
		RegexOptions.IgnoreCase );

	// ------------------------------------------------------------------ §1.4 dev commands are gated

	/// <summary>The first line of every dev console command. DevMode is the game's one dev gate: open in the
	/// editor and in local builds, closed in a published build (§1.4).</summary>
	static readonly Regex DevGateRx = new( @"^\s*if\s*\(\s*!\s*DevMode\.Allow\s*\(\s*\)\s*\)\s*return\s*;" );

	/// <summary>Commands allowed without the gate, by name. Only one that can switch dev features off belongs
	/// here, with a comment saying why.</summary>
	static readonly HashSet<string> UngatedCommands = new();

	[TestMethod]
	public void DevCommandsStartWithTheGate()
	{
		var found = new List<string>();
		foreach ( var f in Sources() )
			foreach ( var (index, name) in UngatedCommandsIn( f.Bare, f.NoComments ) )
				found.Add( f.Where( index ) + "  " + name );
		Pass( found, "every dev console command starts with `if ( !DevMode.Allow() ) return;`, so it does nothing "
			+ "in a published build (§1.4)" );
	}

	/// <summary>An attribute list holding ConCmd anywhere in it: [ConCmd( "x" )], [Sandbox.ConCmd( "x" )],
	/// [Title( "x" ), ConCmd( "y" )].</summary>
	static readonly Regex ConCmdRx = new( @"\[[^\[\]]*?\b(?:Sandbox\.)?ConCmd(?:Attribute)?\b[^\]]*\]" );
	static readonly Regex ConCmdNameRx = new( "\\b(?:Sandbox\\.)?ConCmd(?:Attribute)?\\s*\\(\\s*\"(?<name>[^\"]*)\"" );

	/// <summary>The [ConCmd] methods whose body doesn't start with the gate. bare and noComments are two views of
	/// one file that line up: the attribute and the body are read from bare, the name from noComments.</summary>
	static IEnumerable<(int Index, string Name)> UngatedCommandsIn( string bare, string noComments )
	{
		foreach ( Match m in ConCmdRx.Matches( bare ) )
		{
			var named = ConCmdNameRx.Match( noComments.Substring( m.Index, m.Length ) );
			string name = named.Success ? named.Groups["name"].Value : "(unnamed)";
			if ( UngatedCommands.Contains( name ) ) continue;
			int after = m.Index + m.Length;
			int body = bare.IndexOf( '{', after );
			int arrow = bare.IndexOf( "=>", after, StringComparison.Ordinal );
			bool gated = body >= 0 && (arrow < 0 || body < arrow) && DevGateRx.IsMatch( bare.Substring( body + 1 ) );
			if ( !gated ) yield return (m.Index, name);
		}
	}

	// ------------------------------------------------------------------ §1.8 game logic lives in Code/

	// Files with game logic outside Code/ that the game keeps on purpose, each with its reason in docs/DECISIONS.md:
	// script assets (.csx), ActionGraph files (.action), and scenes or prefabs with a graph set on a component. Paths
	// from the project folder, such as "Assets/scripts/sign.csx" or "Assets/scenes/menu.scene".
	static readonly HashSet<string> AllowedLogicFiles = new( StringComparer.OrdinalIgnoreCase )
	{
	};

	[TestMethod]
	public void GameLogicLivesInCode()
	{
		Pass( LogicOutsideCode( ProjectFiles( Root ), r => IOFile.ReadAllText( IOPath.Combine( Root, r ) ) ),
			"game logic lives in Code/ as C#, where tests and reviews can see it: no script assets (.csx), ActionGraph "
			+ "files (.action, visual scripting), or a graph set on a component in a scene or prefab under Assets/ (§1.8). "
			+ "If this task made it, write it in C# instead. If not, don't rewrite or remove it here: §1.8 says who to ask, "
			+ "and how to list the file in AllowedLogicFiles meanwhile" );
	}

	[TestMethod]
	public void TheLogicCheckFindsScriptsAndGraphs()
	{
		var files = new[] { "Assets/scripts/sign.csx", "Assets/door.action", "Assets/scripts/host.server.csx",
			"Assets/Scripts/Loud.CSX", "Code/Game.cs", "Assets/maps/main.scene", "Assets/actions.txt" };
		Assert.AreEqual( "Assets/scripts/sign.csx,Assets/door.action,Assets/scripts/host.server.csx,Assets/Scripts/Loud.CSX",
			string.Join( ",", LogicOutsideCode( files, _ => null ) ), "script assets and action graphs are found, in any "
			+ "case; code, scenes and other files are left alone" );
	}

	[TestMethod]
	public void TheLogicCheckFindsGraphsInScenesAndPrefabs()
	{
		// A graph set on a component is saved inside the scene or prefab: an event property holds an object with
		// "Variables" and "Nodes" (shape of Facepunch's game/addons/benchmark/Assets/scenes/actiongraph.scene, 26.12.18);
		// an event with no graph is null.
		var graph = "{ \"GameObjects\": [ { \"Components\": [ { \"OnComponentEnabled\": { \"__version\": 9, "
			+ "\"Variables\": [], \"Nodes\": [ { \"Id\": 0 } ], \"Links\": [] }, \"OnComponentStart\": null } ] } ] }";
		var nullEvents = "{ \"GameObjects\": [ { \"Components\": [ { \"OnComponentEnabled\": null, "
			+ "\"OnComponentUpdate\": null } ], \"Children\": [] } ] }";
		var files = new Dictionary<string, string>
		{
			["Assets/scenes/graph.scene"] = graph,
			["Assets/Prefabs/Door.PREFAB"] = graph,
			["Assets/scenes/events_null.scene"] = nullEvents,
			["Assets/scenes/variables_only.scene"] = "{ \"Components\": [ { \"Variables\": [ 1, 2 ] } ] }",
			["Assets/scenes/nodes_elsewhere.scene"] = "{ \"A\": { \"Variables\": [] }, \"B\": { \"Nodes\": [] } }",
			["Assets/scenes/broken.scene"] = "{ \"OnComponentEnabled\": { \"Variables\": [], \"Nodes\": [ ",
			["Assets/scenes/allowed.scene"] = graph,
			["Code/graph.scene"] = graph,
			["Assets/notes.txt"] = graph,
		};
		AllowedLogicFiles.Add( "Assets/scenes/allowed.scene" );
		try
		{
			Assert.AreEqual( "Assets/scenes/graph.scene,Assets/Prefabs/Door.PREFAB,Assets/scenes/broken.scene",
				string.Join( ",", LogicOutsideCode( files.Keys, r => files[r] ) ), "a scene or prefab under Assets/ that "
				+ "holds a graph is found, by name, in any case, even if its JSON is damaged; null events, an object with only "
				+ "one of the two keys, a listed file and graphs outside scenes and prefabs under Assets/ are left alone" );
		}
		finally { AllowedLogicFiles.Remove( "Assets/scenes/allowed.scene" ); }
	}

	/// <summary>The files that keep game logic outside Code/: script assets and ActionGraph files by their extension, and
	/// scenes and prefabs under Assets/ that hold a graph (read gives a file's text from its path).</summary>
	static List<string> LogicOutsideCode( IEnumerable<string> files, Func<string, string> read ) => files
		.Where( r => !AllowedLogicFiles.Contains( r ) )
		.Where( r => r.EndsWith( ".csx", StringComparison.OrdinalIgnoreCase ) || r.EndsWith( ".action", StringComparison.OrdinalIgnoreCase )
			|| (IsSceneOrPrefabInAssets( r ) && HoldsActionGraph( read( r ) )) )
		.ToList();

	static bool IsSceneOrPrefabInAssets( string rel ) => rel.StartsWith( "Assets/", StringComparison.OrdinalIgnoreCase )
		&& (rel.EndsWith( ".scene", StringComparison.OrdinalIgnoreCase ) || rel.EndsWith( ".prefab", StringComparison.OrdinalIgnoreCase ));

	/// <summary>A graph set on a component is saved inside the scene or prefab as an object with a "Variables" list and a
	/// "Nodes" list; an event with no graph is null. Searches the whole JSON; a file that isn't valid JSON is searched
	/// as text, so a damaged file isn't passed over.</summary>
	static bool HoldsActionGraph( string json )
	{
		if ( string.IsNullOrEmpty( json ) || !json.Contains( "\"Nodes\"" ) ) return false;
		try
		{
			var options = new SysJson.JsonDocumentOptions { MaxDepth = 4096, AllowTrailingCommas = true,
				CommentHandling = SysJson.JsonCommentHandling.Skip };
			using var doc = SysJson.JsonDocument.Parse( json, options );
			var todo = new Stack<SysJson.JsonElement>();
			todo.Push( doc.RootElement );
			while ( todo.Count > 0 )
			{
				var e = todo.Pop();
				if ( e.ValueKind == SysJson.JsonValueKind.Array ) foreach ( var x in e.EnumerateArray() ) todo.Push( x );
				if ( e.ValueKind != SysJson.JsonValueKind.Object ) continue;
				if ( e.TryGetProperty( "Variables", out var v ) && v.ValueKind == SysJson.JsonValueKind.Array
					&& e.TryGetProperty( "Nodes", out var n ) && n.ValueKind == SysJson.JsonValueKind.Array ) return true;
				foreach ( var p in e.EnumerateObject() ) todo.Push( p.Value );
			}
			return false;
		}
		catch ( SysJson.JsonException ) { return GraphShape.IsMatch( json ); }
	}

	static readonly Regex GraphShape = new( "\"Variables\"\\s*:\\s*\\[[\\s\\S]*?\"Nodes\"\\s*:\\s*\\[" );

	/// <summary>Every file in the project, as a path from the project folder. Skips folders whose name starts with a dot
	/// (.git, .sbox, .claude, .vs), Libraries/ (other people's code), and obj/ and bin/ (build output).</summary>
	static IEnumerable<string> ProjectFiles( string dir )
	{
		foreach ( var f in System.IO.Directory.EnumerateFiles( dir ) )
			yield return IOPath.GetRelativePath( Root, f ).Replace( '\\', '/' );
		foreach ( var d in System.IO.Directory.EnumerateDirectories( dir ) )
		{
			var name = IOPath.GetFileName( d );
			if ( name.StartsWith( "." ) || name is "Libraries" or "obj" or "bin" ) continue;
			foreach ( var f in ProjectFiles( d ) ) yield return f;
		}
	}

	// ------------------------------------------------------------------ §1 s&box is not Unity

	static readonly Regex UnityOnly = new(
		@"\b(?:UnityEngine|MonoBehaviour|ScriptableObject|SerializeField|HideInInspector|StartCoroutine|WaitForSeconds"
		+ @"|Mathf|Quaternion|NetworkBehaviour|ServerRpc|ClientRpc|SyncVar|OnCollisionEnter|gameObject)\b"
		+ @"|\bTime\.(?:deltaTime|time|fixedDeltaTime|timeScale|unscaledDeltaTime)\b"
		+ @"|\bDebug\.Log\w*\s*\("
		+ @"|\bVector[23]\.(?:zero|one|up|down|left|right|forward|back)\b"
		+ @"|\btransform\.(?:position|rotation|localPosition|localRotation|forward|parent)\b"
		+ @"|\bvoid\s+(?:Awake|FixedUpdate|LateUpdate|OnEnable|OnDisable)\s*\(\s*\)"
		+ @"|\bInput\.(?:GetKey|GetKeyDown|GetKeyUp|GetAxis|GetAxisRaw|GetButton|GetButtonDown|GetButtonUp|GetMouseButton|GetMouseButtonDown)\s*\("
		+ @"|\bPhysics\.(?:Raycast|SphereCast|OverlapSphere)\b"
		+ @"|\bResources\.Load\b" );

	[TestMethod]
	public void NoUnityOnlyNames()
	{
		var found = new List<string>();
		foreach ( var f in Sources() )
			foreach ( Match m in UnityOnly.Matches( f.Bare ) ) found.Add( f.Where( m.Index ) + "  " + m.Value.Trim() );
		Pass( found, "s&box is not Unity: these names don't exist in s&box. Use s&box's own (OnUpdate, "
			+ "OnFixedUpdate, Time.Delta, Log.Info, MathX or MathF, Rotation, WorldPosition, Vector3.Zero, Input.Down, "
			+ "Scene.Trace, [Property], [Sync], [Rpc.Host]) and check it in the s&box docs or this project's own code" );
	}

	[TestMethod]
	public void TheUnityCheckCatchesUnityNames()
	{
		foreach ( var unity in new[] { "class A : MonoBehaviour {", "x += speed * Time.deltaTime;", "Debug.Log( \"hi\" );",
			"var r = Quaternion.identity;", "void FixedUpdate() { }", "if ( Input.GetKeyDown( KeyCode.E ) )",
			"transform.position = p;", "Mathf.Clamp( a, 0, 1 )", "[SerializeField] int hp;" } )
			Assert.IsTrue( UnityOnly.IsMatch( unity ), unity );
		foreach ( var sbox in new[] { "protected override void OnFixedUpdate()", "x += speed * Time.Delta;",
			"Log.Info( \"[Game] hi\" );", "var r = Rotation.Identity;", "void Start() => Request();", "if ( Input.Pressed( \"use\" ) )",
			"WorldPosition = p;", "MathX.Clamp( a, 0, 1 )", "MathF.Sqrt( d )", "var rb = GetComponent<Rigidbody>();" } )
			Assert.IsFalse( UnityOnly.IsMatch( sbox ), sbox );
	}


	// ------------------------------------------------------------------ the checker checks itself

	[TestMethod]
	public void TheGateCheckCatchesUngatedCommands()
	{
		string Ungated( string code ) => string.Join( ",", UngatedCommandsIn( code, code ).Select( c => c.Name ) );
		Assert.AreEqual( "", Ungated( "[ConCmd( \"game_a\" )]\nstatic void A()\n{\n\tif ( !DevMode.Allow() ) return;\n\tGo();\n}" ),
			"a command that starts with the gate passes" );
		Assert.AreEqual( "game_b", Ungated( "[ConCmd( \"game_b\" )] static void B() { Go(); }" ), "a command with no gate" );
		Assert.AreEqual( "game_c", Ungated( "[ConCmd( \"game_c\", ConVarFlags.Server )] static void C() => Go();" ),
			"an expression body can't start with the gate" );
		Assert.AreEqual( "game_d", Ungated( "[ConCmd( \"game_d\" )] static void D() { Go(); if ( !DevMode.Allow() ) return; }" ),
			"the gate must come first" );
		Assert.AreEqual( "(unnamed)", Ungated( "[ConCmd] static void E() { Go(); }" ), "a command without a name is checked too" );
		Assert.AreEqual( "game_f", Ungated( "[Sandbox.ConCmd( \"game_f\" )] static void F() { Go(); }" ), "a qualified attribute" );
		Assert.AreEqual( "game_g", Ungated( "[Title( \"x\" ), ConCmd( \"game_g\" )] static void G() { Go(); }" ),
			"ConCmd second in an attribute list" );
		Assert.AreEqual( "", Ungated( "[ConVar( \"game_h\" )] public static int H { get; set; }" ), "a ConVar is not a command" );
	}

	[TestMethod]
	public void TheAssetCheckReadsPrefabAndScenePaths()
	{
		var code = "A = \"prefabs/item.prefab\"; B = \"scenes/main.scene\"; C = $\"prefabs/{x}.prefab\"; "
			+ "D = \"models/a.vmdl\"; E = \"resources/prefabs/hat.prefab\"; F = \"ui/hud.prefab\"; "
			+ "G = \"mount://gmod/maps/x.bsp.scene\";";
		var paths = PrefabOrScenePathRx.Matches( code ).Select( m => m.Groups[1].Value );
		Assert.AreEqual( "prefabs/item.prefab,scenes/main.scene,resources/prefabs/hat.prefab,ui/hud.prefab",
			string.Join( ",", paths ), "prefab and scene paths in any folder are read; built, mounted and other assets are left alone" );
	}

	[TestMethod]
	public void TheOneHomeChecksKnowAssetsAndColours()
	{
		foreach ( var path in new[] { "prefabs/item.prefab", "ui/icons/coin.png", "sounds/hit.sound", "models/box" } )
			Assert.IsTrue( AssetPathShape.IsMatch( path ), path );
		foreach ( var text in new[] { "[Game] match started", "player_speed", "#menu.play", "Hello there" } )
			Assert.IsFalse( AssetPathShape.IsMatch( text ), text );
		Assert.IsTrue( NewColour.IsMatch( "var c = new Color( 1, 0.5f, 0 );" ) );
		Assert.IsTrue( NewColour.IsMatch( "var c = Color.Parse( \"#ff0000\" );" ) );
		Assert.IsFalse( NewColour.IsMatch( "var c = Color.White.WithAlpha( 0.5f );" ) );
	}

	[TestMethod]
	public void TheEngineCheckCatchesEngineCalls()
	{
		foreach ( var engine in new[] { "float t = Time.Now;", "if ( Input.Pressed( \"jump\" ) )", "var go = Scene.CreateObject();",
			"class Brain : Component", "TimeUntil ready;", "Log.Info( \"[Game] x\" );", "if ( Networking.IsHost )", "[Sync] int Hp;" } )
			Assert.IsTrue( EngineState.IsMatch( engine ), engine );
		foreach ( var pure in new[] { "float reach = Tuning.Player.Range;", "return state with { Hp = hp - damage };",
			"var t = view.TimeLeft;", "Vector3 d = a - b;", "var next = GameRules.Step( state, input );",
			"float round = Tuning.Game.RoundTime;" } )
			Assert.IsFalse( EngineState.IsMatch( pure ), pure );
	}

	[TestMethod]
	public void TheSystemsMapIgnoresPlaceholders()
	{
		var map = WithoutPlaceholders( "| <for example: Match> | <`Code/Core/MatchManager*.cs`> |\n| Items | `Code/Items/` |" );
		Assert.IsFalse( map.Contains( "Code/Core" ), "the template's example row names no folder" );
		Assert.IsTrue( map.Contains( "Code/Items" ), "a real row still does" );
	}

	[TestMethod]
	public void TheSystemsMapMatchesWholeFolderNames()
	{
		var map = "| Items | `Code/Items/` |\n| Menus | `Code/UIKit/Menu*.cs` |\n| Saving | `Code/Save.cs` |\n"
			+ "| Match | `Code/Match*.cs`, `Code/Rules.*` |\nThe net code lives in Code/Net. Shared helpers: MyCode/Shared.\n"
			+ "Bold and slanted names count: **Code/Bold**, *Code/Slanted*, **all of Code/Loud.**";
		Assert.IsTrue( MapNamesFolder( map, "Items" ) && MapNamesFolder( map, "UIKit" ), "a folder written in full is named" );
		Assert.IsTrue( MapNamesFolder( map, "Net" ), "also at the end of a sentence" );
		Assert.IsTrue( MapNamesFolder( map, "Bold" ) && MapNamesFolder( map, "Slanted" ) && MapNamesFolder( map, "Loud" ),
			"and in bold or italics" );
		Assert.IsFalse( MapNamesFolder( map, "UI" ), "Code/UIKit doesn't name Code/UI" );
		Assert.IsFalse( MapNamesFolder( map, "Item" ), "Code/Items doesn't name Code/Item" );
		Assert.IsFalse( MapNamesFolder( map, "Save" ), "a file Code/Save.cs doesn't name a folder Code/Save" );
		Assert.IsFalse( MapNamesFolder( map, "Match" ) || MapNamesFolder( map, "Rules" ), "nor does a file pattern" );
		Assert.IsFalse( MapNamesFolder( map, "Shared" ), "MyCode/Shared isn't Code/Shared" );
	}

	[TestMethod]
	public void ScannerStripsCommentsAndStrings()
	{
		var src = "int a; // [Sync] in a comment\n/* [Rpc.Broadcast] */ var s = \"[Sync] // not a comment\";\n"
			+ "var t = $\"x {( b ? \"y\" : \"z\" )} w\"; var c = '\"'; [Sync] int d;";
		var bare = Scanner.Run( src, blankStrings: true );
		var kept = Scanner.Run( src, blankStrings: false );
		Assert.AreEqual( bare.Length, kept.Length, "both views line up, so one index finds the same line in each" );
		Assert.AreEqual( 1, Regex.Matches( bare, @"\[Sync\]" ).Count, "only the real attribute is left" );
		Assert.IsFalse( bare.Contains( "Rpc" ), "block comments go" );
		Assert.IsTrue( kept.Contains( "\"[Sync] // not a comment\"" ), "a // inside a string is not a comment" );
		Assert.IsTrue( kept.Contains( "\"y\"" ) && kept.Contains( " w\"" ), "interpolated strings with strings inside" );
		Assert.AreEqual( src.Count( c => c == '\n' ), bare.Count( c => c == '\n' ), "line numbers stay right" );
	}

	// ------------------------------------------------------------------ reading the source

	static void Pass( List<string> found, string rule )
	{
		if ( found.Count == 0 ) return;
		Assert.Fail( $"Rule broken: {rule}. Written in {Standards}.\n  " + string.Join( "\n  ", found.Distinct() ) );
	}

	sealed class SourceFile
	{
		public string Rel, Text, NoComments, Bare;
		public int LineCount;
		/// <summary>"Code/X.cs:12" for an index into NoComments or Bare (they line up), or into the text given.</summary>
		public string Where( int index, string view = null ) => $"{Rel}:{1 + (view ?? NoComments).Take( index ).Count( c => c == '\n' )}";
	}

	static string _root;
	static List<SourceFile> _sources;

	/// <summary>The project folder: found from this file's own path (the test DLL runs from the s&amp;box install).</summary>
	static string Root => _root ??= FindRoot();

	static string FindRoot( [CallerFilePath] string here = "" )
	{
		foreach ( var start in new[] { IOPath.GetDirectoryName( here ), Environment.CurrentDirectory, AppContext.BaseDirectory } )
			for ( var d = start; !string.IsNullOrEmpty( d ); d = IOPath.GetDirectoryName( d ) )
				if ( System.IO.Directory.Exists( d ) && System.IO.Directory.EnumerateFiles( d, "*.sbproj" ).Any() ) return d;
		Assert.Fail( "Could not find the project folder (the one with the .sbproj file) from " + here );
		return null;
	}

	static List<SourceFile> Sources()
	{
		if ( _sources is not null ) return _sources;
		var code = IOPath.Combine( Root, "Code" );
		_sources = System.IO.Directory.EnumerateFiles( code, "*", System.IO.SearchOption.AllDirectories )
			.Where( p => p.EndsWith( ".cs" ) || p.EndsWith( ".razor" ) )
			.Select( p => IOPath.GetRelativePath( Root, p ).Replace( '\\', '/' ) )
			.Where( r => !r.Contains( "/obj/" ) && !r.Contains( "/Properties/" ) )
			.OrderBy( r => r )
			.Select( r =>
			{
				var text = IOFile.ReadAllText( IOPath.Combine( Root, r ) ).Replace( "\r\n", "\n" );
				return new SourceFile
				{
					Rel = r, Text = text, LineCount = IOFile.ReadAllLines( IOPath.Combine( Root, r ) ).Length,
					NoComments = Scanner.Run( text, blankStrings: false ), Bare = Scanner.Run( text, blankStrings: true ),
				};
			} )
			.ToList();
		Assert.IsTrue( _sources.Count > 0, "Found no source files in " + code );
		return _sources;
	}

	/// <summary>
	/// Removes comments (//, /* */, razor @* *@) and, if asked, blanks the inside of strings, so a rule never
	/// matches text in a comment or a message. Newlines are kept, so line numbers stay right. Handles verbatim
	/// and interpolated strings (with strings inside the braces) and char literals.
	/// </summary>
	sealed class Scanner
	{
		readonly string _s;
		readonly bool _blank;
		readonly StringBuilder _o = new();
		int _i;

		Scanner( string s, bool blank ) { _s = s; _blank = blank; }

		public static string Run( string s, bool blankStrings )
		{
			var x = new Scanner( s, blankStrings );
			x.Code( false );
			return x._o.ToString();
		}

		char At( int i ) => i < _s.Length ? _s[i] : '\0';

		void Code( bool untilBrace )
		{
			int depth = 0;
			while ( _i < _s.Length )
			{
				char c = _s[_i], n = At( _i + 1 );
				if ( untilBrace && c == '{' ) depth++;
				if ( untilBrace && c == '}' && depth-- == 0 ) return;
				if ( c == '/' && n == '/' ) { while ( _i < _s.Length && _s[_i] != '\n' ) _i++; continue; }
				if ( c == '/' && n == '*' ) { Skip( "*/" ); continue; }
				if ( c == '@' && n == '*' ) { Skip( "*@" ); continue; }
				int prefix = c == '"' ? 0 : (c is '$' or '@') && n == '"' ? 1 : (c is '$' or '@') && (n is '$' or '@') && At( _i + 2 ) == '"' ? 2 : -1;
				if ( prefix >= 0 ) { Str( prefix ); continue; }
				if ( c == '\'' && CharLiteral() ) continue;
				_o.Append( c );
				_i++;
			}
		}

		void Skip( string end )
		{
			int e = _s.IndexOf( end, _i + 2, StringComparison.Ordinal );
			e = e < 0 ? _s.Length : e + end.Length;
			for ( ; _i < e; _i++ ) if ( _s[_i] == '\n' ) _o.Append( '\n' );
		}

		void Str( int prefix )
		{
			string head = _s.Substring( _i, prefix );
			bool verbatim = head.Contains( '@' ), interpolated = head.Contains( '$' );
			_o.Append( _s, _i, prefix + 1 );
			_i += prefix + 1;
			while ( _i < _s.Length )
			{
				char c = _s[_i], n = At( _i + 1 );
				if ( c == '"' && verbatim && n == '"' ) { Put( c ); Put( n ); _i += 2; continue; }
				if ( c == '"' ) { _o.Append( c ); _i++; return; }
				if ( c == '\\' && !verbatim ) { Put( c ); Put( n ); _i += 2; continue; }
				if ( c == '\n' && !verbatim ) return; // unterminated: never swallow the file
				if ( interpolated && c == '{' && n == '{' ) { Put( c ); Put( n ); _i += 2; continue; }
				if ( interpolated && c == '{' )
				{
					_o.Append( c );
					_i++;
					Code( true );
					if ( _i < _s.Length ) { _o.Append( '}' ); _i++; }
					continue;
				}
				Put( c );
				_i++;
			}
		}

		bool CharLiteral()
		{
			int end = _s.IndexOf( '\'', _i + 1 + (At( _i + 1 ) == '\\' ? 2 : 1) );
			if ( end < 0 || end - _i > 8 ) return false; // an apostrophe in razor text, not a char
			for ( int k = _i; k <= end; k++ ) Put( k == _i || k == end ? '\'' : _s[k] );
			_i = end + 1;
			return true;
		}

		void Put( char c ) => _o.Append( _blank && c != '\n' ? ' ' : c );
	}
}
