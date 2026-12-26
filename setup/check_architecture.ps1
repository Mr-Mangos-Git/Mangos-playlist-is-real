# Run in a fresh PowerShell 7.6+ process. The game input is plain text.
# Only the assertions and the two files containing the starter checks are compiled.
$ErrorActionPreference = 'Stop'
$starter = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../starter')).Path
$folder = [System.IO.Directory]::CreateTempSubdirectory('playbook-check-')
$root = $folder.FullName
$previous = [Environment]::CurrentDirectory
try {
    @'
namespace Sandbox { }
namespace Microsoft.VisualStudio.TestTools.UnitTesting {
    public sealed class TestClassAttribute : System.Attribute { }
    public sealed class TestMethodAttribute : System.Attribute { }
    public static class Assert {
        public static void Fail(string message) { throw new System.Exception(message); }
        public static void IsTrue(bool value, string message = "Expected true") { if (!value) Fail(message); }
        public static void IsFalse(bool value, string message = "Expected false") { if (value) Fail(message); }
        public static void AreEqual<T>(T expected, T actual, string message = "Values differ") {
            if (!System.Object.Equals(expected, actual)) Fail(message + ": " + expected + " vs " + actual);
        }
    }
}
'@ | Set-Content -LiteralPath "$root/Stubs.cs"
    Add-Type -Path @("$root/Stubs.cs", "$starter/UnitTests/GlobalUsings.cs",
                     "$starter/UnitTests/ArchitectureTests.cs")
    [Environment]::CurrentDirectory = $root
    New-Item -ItemType Directory -Path "$root/Code", "$root/docs" | Out-Null
    Set-Content -LiteralPath "$root/Fixture.sbproj" -Value '{}'
    Copy-Item -LiteralPath "$starter/docs/SYSTEMS.md" -Destination "$root/docs/SYSTEMS.md"
    Set-Content -LiteralPath "$root/Code/Example.CS" -Value 'class Example { string Hint = "Log.Info()"; }'
    $suite = [ArchitectureTests]::new()
    $methods = @([ArchitectureTests].GetMethods() | Where-Object {
        $_.CustomAttributes.AttributeType.Name -eq 'TestMethodAttribute'
    })
    if ($methods.Name -notcontains 'SystemsMapNamesEveryCodeFolder') { throw 'Missing guard control' }
    foreach ($method in $methods) { $method.Invoke($suite, @()) | Out-Null }
    if ([ArchitectureTests].GetField('_root','NonPublic,Static').GetValue($null) -ne $root) {
        throw 'The architecture checks looked at the wrong project'
    }
    Write-Output "$($methods.Count) architecture methods passed on a synthetic project."
    # A harmless example in a string should pass, but a real untagged call must fail.
    Set-Content -LiteralPath "$root/Code/Example.CS" -Value 'class Example { void Run() { Log.Info("hello"); } }'
    [ArchitectureTests].GetField('_sources','NonPublic,Static').SetValue($null, $null)
    $detected = $false
    try { $suite.LogLinesStartWithTheTag() }
    catch {
        if ($_.Exception.GetBaseException().Message -notlike '*Example.CS:1*') { throw }
        $detected = $true
    }
    if (-not $detected) { throw 'The untagged call passed unexpectedly' }
    Write-Output 'Negative control detected the untagged log call.'
}
finally {
    [Environment]::CurrentDirectory = $previous
    if ($folder.Parent.FullName -eq [System.IO.Path]::TrimEndingDirectorySeparator([System.IO.Path]::GetTempPath()) -and
        $folder.Name.StartsWith('playbook-check-')) {
        Remove-Item -LiteralPath $root -Recurse -Force
    }
}
