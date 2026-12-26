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
	// Document an allowance in docs/DECISIONS.md. Its cap may only shrink.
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
		Pass( found, $"a .cs or .razor file has at most {MaxLines} lines. Separate responsibilities by topic "
			+ "(§2). Files already larger have an allowance that may only shrink" );
	}

	// Folders whose code reads only what it is given and static tables (Tuning), never the engine: a rules engine, a
	// simulation, a bot's brain. Empty at first; a plan that makes such an area adds its folder here, such as
	// "Code/Rules" (the game-plan skill, test seams), so tests, bots and balance runs can use that code (§2).
	static readonly string[] EngineFreeFolders = { };

	/// <summary>What engine-free code must not reach for: input, the clock, the scene, the network, sounds, logging,
	/// the dev gate, asset paths and live components.</summary>
	const string EngineNames = @"(?:Input|Time|Scene|Game|Networking|Connection|Sound|Log|DevMode|GameAssets)";
	static readonly Regex EngineState = new( @"(?<![\w.])(?:Sandbox\s*\.\s*)?" + EngineNames + @"\s*\."
		+ @"|\busing\s+(?:static\s+|\w+\s*=\s*)(?:global::)?Sandbox\s*\.\s*" + EngineNames + @"\s*;"
		+ @"|\b(?:TimeSince|TimeUntil|RealTimeSince|RealTimeUntil|Component|GameObject|GameObjectSystem|Rpc|Sync)\b" );

	static IEnumerable<Match> EngineReferences( string bare )
	{
		foreach ( Match m in EngineState.Matches( bare ) ) yield return m;
		foreach ( Match alias in Regex.Matches( bare, @"\busing\s+(\w+)\s*=\s*(?:global::)?Sandbox\s*;" ) )
		{
			var access = @"\b" + Regex.Escape( alias.Groups[1].Value ) + @"\s*(?:\.|::)\s*" + EngineNames + @"\s*\.";
			foreach ( Match m in Regex.Matches( bare, access ) ) yield return m;
		}
	}

	[TestMethod]
	public void EngineFreeAreasTouchNoEngineState()
	{
		var found = new List<string>();
		foreach ( var folder in EngineFreeFolders )
		{
			var prefix = folder.TrimEnd( '/' ) + "/";
			var files = Sources().Where( f => f.Rel.StartsWith( prefix, StringComparison.Ordinal ) ).ToList();
			System.Console.WriteLine( $"Engine-free folder {folder}: {files.Count} source files checked." );
			if ( files.Count == 0 ) found.Add( folder + ": no code here any more; update EngineFreeFolders" );
			foreach ( var f in files )
				foreach ( var m in EngineReferences( f.Bare ) ) found.Add( f.Where( m.Index ) + "  " + m.Value.Trim() );
		}
		Pass( found, "code in an engine-free folder (EngineFreeFolders) reads only what it is given and static tables such "
			+ "as Tuning: no input, clock, scene, network, sounds, logging or live components, so tests, bots and balance "
			+ "runs can use it (§2). Pass the value in instead" );
	}

	// ------------------------------------------------------------------ §4 comments and logs

	static IEnumerable<int> UntaggedLogs( SourceFile f, string expected )
	{
		string tag = "(\\$@?|@\\$?)?\"" + Regex.Escape( expected );
		var tagged = new Regex( "^\\s*" + tag );
		var eitherWay = new Regex( "^\\s*[^?;]*\\?\\s*" + tag + "[^\"]*\"\\s*:\\s*" + tag );
		// Find the call in code, then inspect the literal at the same position in the view with strings.
		foreach ( Match m in Regex.Matches( f.Bare, @"\bLog\s*\.\s*(?:Info|Warning|Error|Trace)\s*\(" ) )
		{
			var args = f.NoComments.Substring( m.Index + m.Length );
			if ( !tagged.IsMatch( args ) && !eitherWay.IsMatch( args ) ) yield return m.Index;
		}
	}

	[TestMethod]
	public void LogLinesStartWithTheTag()
	{
		var found = Sources().SelectMany( f => UntaggedLogs( f, LogTag ).Select( index => f.Where( index ) ) ).ToList();
		Pass( found, $"every log line starts with \"{LogTag}\", so tests and tools/log.py can find it (§4)" );
	}

	static readonly Regex Probe = new( @"\[DEBUG-\w+" );

	[TestMethod]
	public void NoDebugProbesLeft()
	{
		var found = new List<string>();
		foreach ( var f in Sources() )
			foreach ( Match m in Probe.Matches( f.NoComments ) ) found.Add( f.Where( m.Index ) + "  " + m.Value );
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
		var mapped = MapFolders( map );
		foreach ( var name in CodeFolders() )
		{
			if ( name is "obj" or "bin" or "Properties" ) continue;
			if ( !mapped.Contains( name ) ) found.Add( "Code/" + name );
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
		MapFolders( map ).Contains( name );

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

	static List<string> NamedButMissing( string map, IEnumerable<string> folders ) =>
		MapFolders( map ).Except( folders ).Select( name => "Code/" + name ).ToList();

	// Both directions use the same parser. Put spaces and & inside backticks. A dotted folder needs a trailing /.
	static List<string> MapFolders( string map ) => Regex
		.Matches( map, @"(?<=`)Code/(?<folder>[\w &.-]+)(?:(?<slash>/)|`)|(?<![\w/\\.-])Code/(?<folder>[\w-]+(?:\.[\w-]+)*)(?:(?<slash>/)|" + EndOfFolderName + ")" )
		.Where( m => m.Groups["slash"].Success || !m.Groups["folder"].Value.Contains( '.' ) )
		.Select( m => m.Groups["folder"].Value ).Distinct().ToList();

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
	static List<SourceFile> GameAssetsFiles() => Sources().Where( f => f.Types.Any( t => t.Assets ) ).ToList();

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
		foreach ( var f in Sources() )
			foreach ( Match m in StringLiteral.Matches( f.NoComments ) )
				if ( !f.InAssets( m.Index ) && AssetPathShape.IsMatch( m.Groups[1].Value ) ) found.Add( f.Where( m.Index ) + "  \"" + m.Groups[1].Value + "\"" );
		Pass( found, "every asset path lives in GameAssets (§1.2). Add it there and use its name" );
	}

	/// <summary>A new colour value. Named colours (Color.White) and blends of colours are fine.</summary>
	static readonly Regex NewColour = new( @"\bnew\s+(?:Sandbox\.)?Color(?:32)?\s*\("
		+ @"|\bColor(?:32)?\s+\w+\s*=>?\s*new\s*\("
		+ @"|\bColor\.(?:FromBytes|FromRgb|FromRgba|FromHsv|Parse)\s*\(" );

	[TestMethod]
	public void ColourValuesLiveInGameAssets()
	{
		var holders = GameAssetsFiles();
		if ( holders.Count == 0 ) return; // no GameAssets class yet: nothing to check
		var found = new List<string>();
		foreach ( var f in Sources() )
			foreach ( Match m in NewColour.Matches( f.Bare ) )
				if ( !f.InAssets( m.Index ) ) found.Add( f.Where( m.Index ) );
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
				if ( f.InAssets( m.Index ) && !present.Contains( m.Groups[1].Value ) ) found.Add( f.Where( m.Index ) + "  " + m.Groups[1].Value );
		Pass( found, "every prefab and scene that GameAssets names exists under Assets/ (a missing one only logs a "
			+ "warning and leaves things invisible). Fix the path or add the file (§1.2)" );
	}

	// The nearest enclosing type owns the literal. Neighbours and nested classes get no exemption.
	static IEnumerable<(int Start, int End, bool Assets)> TypeBodies( string bare )
	{
		foreach ( Match m in Regex.Matches( bare, @"\b(class|struct|interface|enum|record(?:\s+struct|\s+class)?)\s+@?(\w+)[^{;]*\{" ) )
		{
			int start = m.Index + m.Length;
			int end = start, depth = 1;
			for ( ; end < bare.Length && depth > 0; end++ )
			{
				if ( bare[end] == '{' ) depth++;
				if ( bare[end] == '}' ) depth--;
			}
			yield return (start, end, m.Groups[1].Value == "class" && m.Groups[2].Value == "GameAssets");
		}
	}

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
		+ @"|Mathf|Quaternion|NetworkBehaviour|ServerRpc|ClientRpc|SyncVar|OnCollisionEnter)\b"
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
		Assert.IsTrue( NewColour.IsMatch( "Color c = new( 1, 0.5f, 0 );" ) );
		Assert.IsTrue( NewColour.IsMatch( "Color32 Blue => new( 0, 0, 255 );" ) );
		Assert.IsTrue( NewColour.IsMatch( "var c = Color.Parse( \"#ff0000\" );" ) );
		Assert.IsFalse( NewColour.IsMatch( "var c = Color.White.WithAlpha( 0.5f );" ) );
	}

	[TestMethod]
	public void TheEngineCheckCatchesEngineCalls()
	{
		foreach ( var engine in new[] { "var a = Sandbox.Time.Now;", "var b = global::Sandbox.Time.Now;",
			"using Clock = Sandbox.Time; var t = Clock.Now;", "using SB = Sandbox; var t = SB.Time.Now;",
			"using static Sandbox.Time; var t = Now;", "float t = Time.Now;", "if ( Input.Pressed( \"jump\" ) )", "var go = Scene.CreateObject();",
			"class Brain : Component", "TimeUntil ready;", "Log.Info( \"[Game] x\" );", "if ( Networking.IsHost )", "[Sync] int Hp;" } )
			Assert.IsTrue( EngineReferences( engine ).Any(), engine );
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
		Assert.IsFalse( MapNamesFolder( "lib/Code/Rules", "Rules" ), "a dependency cannot stand in for this game's folder" );
		Assert.IsTrue( MapNamesFolder( "`Code/My Rules/`", "My Rules" ) );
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

	[TestMethod]
	public void ProseAndLiveCallsAreDifferent()
	{
		var source = new SourceFile( "Code/Notes.CS",
			"// [DEBUG-old]\nvar sample = \"Call Log.Info(\\\"example\\\")\";\n"
			+ "var text = \"\"\"\nMonoBehaviour and Log.Info()\n\"\"\";\n"
			+ "int gameObject = 1;\nLog.Info( \"oops\" );" );
		Assert.AreEqual( "Code/Notes.CS:7", source.Where( UntaggedLogs( source, "[Example]" ).Single() ) );
		Assert.IsFalse( UnityOnly.IsMatch( source.Bare ) || Probe.IsMatch( source.NoComments ) );
		var razor = new SourceFile( "Code/Help.RAZOR", "<div>Log.Info() MonoBehaviour</div>\n"
			+ "@* @code { Log.Info(\"ignored\"); } *@\n@code {\nvoid Run() { Log.Info(\"[DEBUG-left]\"); }\n}" );
		Assert.AreEqual( "Code/Help.RAZOR:4", razor.Where( UntaggedLogs( razor, "[Example]" ).Single() ) );
		Assert.IsFalse( UnityOnly.IsMatch( razor.Bare ) );
		Assert.AreEqual( "Code/Help.RAZOR:4", razor.Where( Probe.Match( razor.NoComments ).Index ) );
		Assert.IsTrue( IsSource( razor.Rel ) && IsSource( source.Rel ) );
		var live = new SourceFile( "Code/Example.cs", "/* MonoBehaviour */\nclass Example : MonoBehaviour {}" );
		Assert.AreEqual( "Code/Example.cs:2", live.Where( UnityOnly.Match( live.Bare ).Index ) );
		foreach ( string tag in new[] { "[Door]", "[Test]" } )
			Assert.IsFalse( UntaggedLogs( new SourceFile( "Log.cs", "Log.Info( $\"" + tag + " {value}\" );" ), tag ).Any() );
	}

	[TestMethod]
	public void AssetsBelongToATypeInsteadOfAFile()
	{
		var f = new SourceFile( "Code/Items.cs", "class GameAssets { string A = \"models/one.vmdl\"; "
			+ "class Child { Color C = new(1,0,0); } } class Other { string B = \"models/two.vmdl\"; }" );
		Assert.IsTrue( f.InAssets( f.Bare.IndexOf( " A =", StringComparison.Ordinal ) ) );
		foreach ( string field in new[] { " C =", " B =" } )
			Assert.IsFalse( f.InAssets( f.Bare.IndexOf( field, StringComparison.Ordinal ) ) );
		foreach ( int n in new[] { MaxLines - 1, MaxLines, MaxLines + 1 } )
			Assert.AreEqual( n, new SourceFile( "Test.cs", new string( '\n', n ) ).LineCount );
	}

	// ------------------------------------------------------------------ reading the source

	static void Pass( List<string> found, string rule )
	{
		if ( found.Count == 0 ) return;
		Assert.Fail( $"Rule broken: {rule}. Written in {Standards}.\n  " + string.Join( "\n  ", found.Distinct() ) );
	}

	sealed class SourceFile
	{
		public string Rel, NoComments, Bare;
		public int LineCount;
		public List<(int Start, int End, bool Assets)> Types;

		public SourceFile( string rel, string text )
		{
			Rel = rel;
			text = text.Replace( "\r\n", "\n" ).Replace( '\r', '\n' );
			LineCount = text.Count( c => c == '\n' ) + (text.Length > 0 && !text.EndsWith( "\n" ) ? 1 : 0);
			bool razor = rel.EndsWith( ".razor", StringComparison.OrdinalIgnoreCase );
			NoComments = Scanner.Run( text, false, razor );
			Bare = Scanner.Run( text, true, razor );
			Types = TypeBodies( Bare ).ToList();
		}

		public bool InAssets( int index ) => Types.LastOrDefault( t => t.Start <= index && index < t.End ).Assets;
		public string Where( int index ) => $"{Rel}:{1 + NoComments.Take( index ).Count( c => c == '\n' )}";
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

	static bool IsSource( string path ) => path.EndsWith( ".cs", StringComparison.OrdinalIgnoreCase )
		|| path.EndsWith( ".razor", StringComparison.OrdinalIgnoreCase );

	static List<SourceFile> Sources()
	{
		if ( _sources is not null ) return _sources;
		var code = IOPath.Combine( Root, "Code" );
		_sources = System.IO.Directory.EnumerateFiles( code, "*", System.IO.SearchOption.AllDirectories )
			.Where( IsSource )
			.Select( p => IOPath.GetRelativePath( Root, p ).Replace( '\\', '/' ) )
			.Where( r => !r.Contains( "/obj/" ) && !r.Contains( "/bin/" ) && !r.Contains( "/Properties/" ) )
			.OrderBy( r => r )
			.Select( r => new SourceFile( r, IOFile.ReadAllText( IOPath.Combine( Root, r ) ) ) )
			.ToList();
		Assert.IsTrue( _sources.Count > 0, "Found no source files in " + code );
		int owners = _sources.Count( f => f.Types.Any( t => t.Assets ) );
		int commands = _sources.Sum( f => ConCmdRx.Matches( f.Bare ).Count );
		System.Console.WriteLine( $"Architecture scan: {_sources.Count} source files. "
			+ "GameAssets checks: " + (owners == 0 ? "inactive" : $"{owners} files with an owner") + ". "
			+ "Dev gate: " + (commands == 0 ? "inactive" : $"{commands} commands") + ". "
			+ "Engine-free checks: " + (EngineFreeFolders.Length == 0 ? "inactive" : string.Join( ", ", EngineFreeFolders )) );
		foreach ( var f in _sources )
		{
			System.Console.WriteLine( $"Scanned {f.Rel}" );
			if ( f.Rel.EndsWith( ".razor", StringComparison.OrdinalIgnoreCase ) )
				System.Console.WriteLine( $"Review {f.Rel}: scanned explicit code blocks only. Check inline expressions." );
			foreach ( Match m in Regex.Matches( f.Bare, @"\bgameObject\b" ) )
				System.Console.WriteLine( $"Review {f.Where( m.Index )}: gameObject can be a local name." );
		}
		return _sources;
	}

	/// <summary>
	/// Mask comments and optionally the inside of strings. Keep both views aligned for matching a code
	/// token in one and reading its literal arguments in the other. This is a source check, with the limits
	/// listed in docs/CODING_STANDARDS.md §7. It does not replace a C# or Razor compiler.
	/// </summary>
	sealed class Scanner
	{
		readonly string _s;
		readonly bool _blank;
		readonly StringBuilder _o = new();
		int _i;

		Scanner( string s, bool blank ) { _s = s; _blank = blank; }

		public static string Run( string s, bool blankStrings, bool razor = false )
		{
			var x = new Scanner( s, blankStrings );
			if ( razor ) x.Razor();
			else x.Code( false );
			return x._o.ToString();
		}

		char At( int i ) => i < _s.Length ? _s[i] : '\0';

		// Restrict Razor enforcement to explicit C# blocks. HTML may contain quotes and examples of code.
		void Razor()
		{
			var block = new Regex( @"@\*|<!--|@(?:code\b|functions\b)?\s*\{" );
			while ( _i < _s.Length )
			{
				var match = block.Match( _s, _i );
				MaskTo( match.Success ? match.Index : _s.Length );
				if ( !match.Success ) return;
				if ( match.Value == "@*" ) { Skip( "*@" ); continue; }
				if ( match.Value == "<!--" ) { Skip( "-->" ); continue; }
				MaskTo( match.Index + match.Length );
				Code( true );
			}
		}

		void MaskTo( int end )
		{
			for ( ; _i < end; _i++ ) _o.Append( _s[_i] == '\n' ? '\n' : ' ' );
		}

		void Code( bool untilBrace )
		{
			int depth = 0;
			while ( _i < _s.Length )
			{
				char c = _s[_i], n = At( _i + 1 );
				if ( untilBrace && c == '{' ) depth++;
				if ( untilBrace && c == '}' && depth-- == 0 ) return;
				if ( c == '/' && n == '/' ) { int end = _s.IndexOf( '\n', _i ); MaskTo( end < 0 ? _s.Length : end ); continue; }
				if ( c == '/' && n == '*' ) { Skip( "*/" ); continue; }
				if ( c == '@' && n == '*' ) { Skip( "*@" ); continue; }
				if ( c == '"' && n == '"' && At( _i + 2 ) == '"' ) { RawString(); continue; }
				if ( c == '$' && n == '"' && At( _i + 2 ) == '"' && At( _i + 3 ) == '"' ) { _o.Append( c ); _i++; continue; }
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
			MaskTo( e );
		}

		// Raw strings can contain single quotes, double quotes and newlines. Review interpolated raw holes by hand.
		void RawString()
		{
			int start = _i;
			while ( At( _i ) == '"' ) _i++;
			string delimiter = _s[start.._i];
			_o.Append( delimiter );
			int end = _s.IndexOf( delimiter, _i, StringComparison.Ordinal );
			if ( end < 0 ) return;
			while ( _i < end ) Put( _s[_i++] );
			_o.Append( delimiter );
			_i += delimiter.Length;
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
